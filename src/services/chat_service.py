import uuid
from motor.motor_asyncio import AsyncIOMotorDatabase

from src.agents.chat_agent import ChatAgent
from src.models.message import MessageModel, Role
from src.models.llm import LLMCallRecord
from src.repositories.message_repo import MessageRepository
from src.schemas.chat import ChatResponse, ChatRequest, ToolCallInfo, UsageInfo
from src.monitoring.metrics import (
    requests_total,
    errors_total,
    llm_duration,
    tokens_total,
    tool_calls_counter,
)
from src.core.logger import get_logger

logger = get_logger(__name__)
_agent = ChatAgent()


class ChatService:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.repo = MessageRepository(db)

    async def handle_chat(self, req: ChatRequest) -> ChatResponse:
        session_id = req.session_id or str(uuid.uuid4())

        # Lay lich su de truyen vao agent
        history = await self.repo.get_context_messages(session_id, limit=10)

        try:
            result = await _agent.run(
                user_message=req.message,
                session_id=session_id,
                history=history,
            )
        except Exception as e:
            errors_total.labels(error_type=type(e).__name__).inc()
            requests_total.labels(status="error").inc()
            raise

        # ── Luu vao MongoDB ────────────────────────────────────────────
        await self.repo.get_or_create_session(session_id)

        await self.repo.save_message(
            MessageModel(
                session_id=session_id,
                role=Role.USER,
                content=req.message,
            )
        )
        await self.repo.save_message(
            MessageModel(
                session_id=session_id,
                role=Role.ASSISTANT,
                content=result.reply,
            )
        )
        await self.repo.update_session_stats(session_id, result.usage.total)
        await self.repo.save_llm_call(
            LLMCallRecord(
                session_id=session_id,
                model="gpt-4o-mini",
                usage=result.usage,
                latency_ms=result.latency_ms,
                success=True,
            )
        )

        requests_total.labels(status="success").inc()
        llm_duration.observe(result.latency_ms / 1000)
        tokens_total.labels(type="prompt").inc(result.usage.prompt_tokens)
        tokens_total.labels(type="completion").inc(result.usage.completion_tokens)
        for tc in result.tool_calls:
            tool_calls_counter.labels(tool=tc["tool"]).inc()

        logger.info(
            "chat_handled",
            session=session_id,
            tokens=result.usage.total,
            latency_ms=result.latency_ms,
        )

        return ChatResponse(
            session_id=session_id,
            reply=result.reply,
            tool_calls=[ToolCallInfo(**tc) for tc in result.tool_calls],
            usage=UsageInfo(
                prompt_tokens=result.usage.prompt_tokens,
                completion_tokens=result.usage.completion_tokens,
                total_tokens=result.usage.total,
                estimated_cost_usd=result.usage.estimated_cost_usd,
            ),
            latency_ms=result.latency_ms,
        )

    async def get_history(self, session_id: str, limit: int = 20):
        return await self.repo.get_history(session_id, limit)
