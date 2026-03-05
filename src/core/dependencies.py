"""
src/core/dependencies.py
Dependency injection cho FastAPI (DB, Redis, Agent...).
"""

from functools import lru_cache
from fastapi import Depends
from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
from redis.asyncio import Redis

from src.core.config import Settings, get_settings


# ── MongoDB ────────────────────────────────────────────────────────────
_mongo_client: AsyncIOMotorClient | None = None


async def get_mongo_client(
    settings: Settings = Depends(get_settings),
) -> AsyncIOMotorClient:
    global _mongo_client
    if _mongo_client is None:
        _mongo_client = AsyncIOMotorClient(settings.mongodb_uri)
    return _mongo_client


async def get_db(
    client: AsyncIOMotorClient = Depends(get_mongo_client),
    settings: Settings = Depends(get_settings),
) -> AsyncIOMotorDatabase:
    return client[settings.mongodb_db]


# ── Redis ──────────────────────────────────────────────────────────────
_redis_client: Redis | None = None


async def get_redis(settings: Settings = Depends(get_settings)) -> Redis:
    global _redis_client
    if _redis_client is None:
        _redis_client = Redis.from_url(settings.redis_url, decode_responses=True)
    return _redis_client


# ── Cleanup ────────────────────────────────────────────────────────────
async def close_connections() -> None:
    global _mongo_client, _redis_client
    if _mongo_client:
        _mongo_client.close()
    if _redis_client:
        await _redis_client.aclose()
