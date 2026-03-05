from datetime import datetime
from enum import Enum
from typing import Any
from pydantic import BaseModel, Field
from bson import ObjectId


class Role(str, Enum):
    USER = "user"
    ASSISTANT = "assistant"
    TOOL = "tool"


class ToolCallRecord(BaseModel):
    """Ghi lai 1 lan goi tool."""

    tool_name: str
    arguments: dict[str, Any]
    result: dict[str, Any]
    duration_ms: float


class MessageModel(BaseModel):
    """1 tin nhan trong MongoDB collection 'messages'."""

    id: str | None = Field(default=None, alias="_id")
    session_id: str
    role: Role
    content: str
    tool_calls: list[ToolCallRecord] = Field(default_factory=list)
    created_at: datetime = Field(default_factory=datetime.utcnow)

    model_config = {"populate_by_name": True}

    def to_mongo(self) -> dict:
        data = self.model_dump(exclude={"id"})
        return data


class SessionModel(BaseModel):
    """1 session chat trong MongoDB collection 'sessions'."""

    id: str | None = Field(default=None, alias="_id")
    session_id: str
    user_id: str | None = None
    created_at: datetime = Field(default_factory=datetime.utcnow)
    updated_at: datetime = Field(default_factory=datetime.utcnow)
    message_count: int = 0
    total_tokens: int = 0
    metadata: dict[str, Any] = Field(default_factory=dict)

    model_config = {"populate_by_name": True}

    def to_mongo(self) -> dict:
        return self.model_dump(exclude={"id"})
