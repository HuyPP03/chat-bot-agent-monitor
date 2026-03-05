import json
import time
from openai import AsyncOpenAI
from langfuse.decorators import observe, langfuse_context

from src.core.config import get_settings
from src.core.exceptions import LLMError
from src.core.logger import get_logger
from src.models.llm import TokenUsage, LLMCallRecord
from src.tools.registry import tool_registry

logger = get_logger(__name__)
settings = get_settings()

SYSTEM_PROMPT = """Ban la mot AI assistant thong minh va than thien.
Ban co the giup nguoi dung voi:
- Thoi tiet cac thanh pho (dung tool get_weather)
- Tinh toan so hoc (dung tool calculate)
- Xem gio hien tai (dung tool get_current_time)
- Tra loi cac cau hoi chung

Hay tra loi ngan gon, ro rang bang tieng Viet."""


class AgentResult:
    """Ket qua sau 1 luot chat."""

    __slots__ = ("reply", "tool_calls", "usage", "latency_ms")

    def __init__(
        self,
        reply: str,
        tool_calls: list[dict],
        usage: TokenUsage,
        latency_ms: float,
    ):
        self.reply = reply
        self.tool_calls = tool_calls
        self.usage = usage
        self.latency_ms = latency_ms


class ChatAgent:
    def __init__(self):
        self._client = AsyncOpenAI(api_key=settings.openai_api_key)

    @observe(name="chat_agent")
    async def run(
        self,
        user_message: str,
        session_id: str,
        history: list[dict],
    ) -> AgentResult:
        langfuse_context.update_current_trace(
            session_id=session_id,
            tags=["chatbot", settings.openai_model],
        )

        messages = [{"role": "system", "content": SYSTEM_PROMPT}]
        messages += history[-20:]  # gioi han context window
        messages.append({"role": "user", "content": user_message})

        tool_calls_made: list[dict] = []
        usage = TokenUsage()
        start = time.perf_counter()

        while True:
            response = await self._call_llm(messages)
            choice = response.choices[0]
            msg = choice.message

            # Cong don token
            usage.prompt_tokens += response.usage.prompt_tokens
            usage.completion_tokens += response.usage.completion_tokens

            # Khong co tool call -> xong
            if not msg.tool_calls:
                break

            # Xu ly tool calls
            messages.append(msg)
            for tc in msg.tool_calls:
                fn_name = tc.function.name
                fn_args = json.loads(tc.function.arguments)

                logger.info("tool_call", tool=fn_name, args=fn_args, session=session_id)
                result = await tool_registry.execute(fn_name, fn_args)

                tool_calls_made.append(
                    {
                        "tool": fn_name,
                        "args": fn_args,
                        "result": result,
                    }
                )
                messages.append(
                    {
                        "role": "tool",
                        "tool_call_id": tc.id,
                        "content": json.dumps(result, ensure_ascii=False),
                    }
                )

        latency_ms = (time.perf_counter() - start) * 1000

        # Cap nhat Langfuse
        langfuse_context.update_current_observation(
            usage={"input": usage.prompt_tokens, "output": usage.completion_tokens},
            metadata={
                "latency_ms": round(latency_ms, 1),
                "tool_calls": tool_calls_made,
            },
        )

        return AgentResult(
            reply=msg.content or "",
            tool_calls=tool_calls_made,
            usage=usage,
            latency_ms=round(latency_ms, 1),
        )

    @observe(name="llm_call")
    async def _call_llm(self, messages: list[dict]):
        try:
            return await self._client.chat.completions.create(
                model=settings.openai_model,
                messages=messages,
                tools=tool_registry.get_openai_schemas(),
                tool_choice="auto",
                temperature=settings.openai_temperature,
                max_tokens=settings.openai_max_tokens,
            )
        except Exception as e:
            raise LLMError(str(e)) from e
