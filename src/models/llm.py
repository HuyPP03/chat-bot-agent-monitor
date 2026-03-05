from datetime import datetime
from pydantic import BaseModel, Field


class TokenUsage(BaseModel):
    prompt_tokens: int = 0
    completion_tokens: int = 0

    @property
    def total(self) -> int:
        return self.prompt_tokens + self.completion_tokens

    @property
    def estimated_cost_usd(self) -> float:
        """GPT-4o-mini pricing: $0.15/1M input, $0.6/1M output."""
        input_cost = self.prompt_tokens / 1_000_000 * 0.15
        output_cost = self.completion_tokens / 1_000_000 * 0.60
        return round(input_cost + output_cost, 6)


class LLMCallRecord(BaseModel):
    """Ghi lai moi lan goi LLM API (luu vao collection 'llm_calls')."""

    session_id: str
    model: str
    usage: TokenUsage
    latency_ms: float
    success: bool
    error: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)

    def to_mongo(self) -> dict:
        return self.model_dump()
