from fastapi import APIRouter, Depends, HTTPException, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from src.core.dependencies import get_db
from src.core.exceptions import AppError
from src.schemas.chat import ChatRequest, ChatResponse, HistoryResponse, MessageOut
from src.services.chat_service import ChatService

router = APIRouter(prefix="/chat", tags=["Chat"])


def get_service(db: AsyncIOMotorDatabase = Depends(get_db)) -> ChatService:
    return ChatService(db)


@router.post("", response_model=ChatResponse, status_code=status.HTTP_200_OK)
async def chat(
    req: ChatRequest,
    service: ChatService = Depends(get_service),
):
    """Gui tin nhan va nhan phan hoi tu agent."""
    try:
        return await service.handle_chat(req)
    except AppError as e:
        raise HTTPException(
            status_code=400, detail={"code": e.code, "message": e.message}
        )
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/{session_id}/history", response_model=HistoryResponse)
async def get_history(
    session_id: str,
    limit: int = 20,
    service: ChatService = Depends(get_service),
):
    """Lay lich su tin nhan cua 1 session."""
    messages = await service.get_history(session_id, limit)
    return HistoryResponse(
        session_id=session_id,
        messages=[
            MessageOut(
                role=m.role.value,
                content=m.content,
                created_at=m.created_at,
            )
            for m in messages
        ],
        total=len(messages),
    )


@router.delete("/{session_id}", status_code=status.HTTP_204_NO_CONTENT)
async def clear_session(
    session_id: str,
    db: AsyncIOMotorDatabase = Depends(get_db),
):
    """Xoa lich su chat cua 1 session."""
    await db["messages"].delete_many({"session_id": session_id})
