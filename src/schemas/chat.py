from datetime import datetime
from typing import Any
from pydantic import BaseModel, Field, field_validator


class ChatRequest(BaseModel):
    message: str = Field(
        ..., min_length=1, max_length=4000, description="Tin nhan cua user"
    )
    session_id: str | None = Field(
        None, description="ID session (tu tao moi neu bo trong)"
    )

    @field_validator("message")
    @classmethod
    def strip_message(cls, v: str) -> str:
        return v.strip()


class ToolCallInfo(BaseModel):
    tool: str
    args: dict[str, Any]
    result: dict[str, Any]


class UsageInfo(BaseModel):
    prompt_tokens: int
    completion_tokens: int
    total_tokens: int
    estimated_cost_usd: float


class ChatResponse(BaseModel):
    session_id: str
    reply: str
    tool_calls: list[ToolCallInfo] = Field(default_factory=list)
    usage: UsageInfo
    latency_ms: float


class MessageOut(BaseModel):
    role: str
    content: str
    created_at: datetime
    tool_calls: list[ToolCallInfo] = Field(default_factory=list)


class HistoryResponse(BaseModel):
    session_id: str
    messages: list[MessageOut]
    total: int


class HealthResponse(BaseModel):
    status: str
    version: str
    environment: str
