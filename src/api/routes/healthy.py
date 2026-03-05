from fastapi import APIRouter
from src.core.config import get_settings
from src.schemas.chat import HealthResponse

router = APIRouter(tags=["System"])
settings = get_settings()


@router.get("/health", response_model=HealthResponse)
async def health():
    return HealthResponse(
        status="ok",
        version=settings.app_version,
        environment=settings.app_env,
    )
