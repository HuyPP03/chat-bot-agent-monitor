from datetime import datetime
from motor.motor_asyncio import AsyncIOMotorDatabase

from src.models.message import MessageModel, SessionModel, Role
from src.models.llm import LLMCallRecord


class MessageRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self.messages = db["messages"]
        self.sessions = db["sessions"]
        self.llm_calls = db["llm_calls"]

    async def create_indexes(self) -> None:
        await self.messages.create_index("session_id")
        await self.messages.create_index("created_at")
        await self.sessions.create_index("session_id", unique=True)
        await self.llm_calls.create_index("session_id")

    async def get_or_create_session(self, session_id: str) -> SessionModel:
        doc = await self.sessions.find_one({"session_id": session_id})
        if doc:
            doc.pop("_id", None)
            return SessionModel(**doc)
        session = SessionModel(session_id=session_id)
        await self.sessions.insert_one(session.to_mongo())
        return session

    async def update_session_stats(
        self,
        session_id: str,
        tokens: int,
    ) -> None:
        await self.sessions.update_one(
            {"session_id": session_id},
            {
                "$inc": {"message_count": 1, "total_tokens": tokens},
                "$set": {"updated_at": datetime.utcnow()},
            },
        )

    async def save_message(self, message: MessageModel) -> None:
        await self.messages.insert_one(message.to_mongo())

    async def get_history(
        self,
        session_id: str,
        limit: int = 20,
    ) -> list[MessageModel]:
        cursor = (
            self.messages.find({"session_id": session_id})
            .sort("created_at", 1)
            .limit(limit)
        )
        docs = await cursor.to_list(length=limit)
        for d in docs:
            d.pop("_id", None)
        return [MessageModel(**d) for d in docs]

    async def get_context_messages(
        self,
        session_id: str,
        limit: int = 10,
    ) -> list[dict]:
        """Tra ve format sẵn cho OpenAI messages array."""
        messages = await self.get_history(session_id, limit)
        return [
            {"role": m.role.value, "content": m.content}
            for m in messages
            if m.role in (Role.USER, Role.ASSISTANT)
        ]

    async def save_llm_call(self, record: LLMCallRecord) -> None:
        await self.llm_calls.insert_one(record.to_mongo())
