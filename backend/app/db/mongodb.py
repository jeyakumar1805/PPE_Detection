"""
MongoDB connection lifecycle using Motor (async driver).
A single client is created on app startup and reused everywhere via
get_database(). Never instantiate a new client per-request.
"""

import logging

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase

from app.config.settings import get_settings

logger = logging.getLogger(__name__)


class MongoDB:
    client: AsyncIOMotorClient | None = None
    database: AsyncIOMotorDatabase | None = None


mongodb = MongoDB()


async def connect_to_mongo() -> None:
    settings = get_settings()
    mongodb.client = AsyncIOMotorClient(settings.MONGO_URI)
    mongodb.database = mongodb.client[settings.MONGO_DB_NAME]
    await mongodb.database.command("ping")
    logger.info("Connected to MongoDB at %s (db=%s)", settings.MONGO_URI, settings.MONGO_DB_NAME)
    await _ensure_indexes()


async def close_mongo_connection() -> None:
    if mongodb.client:
        mongodb.client.close()
        logger.info("MongoDB connection closed")


async def _ensure_indexes() -> None:
    """Create indexes idempotently — safe to run on every startup."""
    db = mongodb.database
    assert db is not None

    await db.violations.create_index([("camera_id", 1), ("timestamp", -1)])
    await db.violations.create_index([("status", 1)])
    await db.violations.create_index([("violation_type", 1)])
    await db.violations.create_index([("violation_id", 1)], unique=True)

    await db.detections.create_index([("timestamp", -1)])

    await db.cameras.create_index([("camera_id", 1)], unique=True)
    await db.users.create_index([("username", 1)], unique=True)


def get_database() -> AsyncIOMotorDatabase:
    """FastAPI dependency — inject via Depends(get_database)."""
    assert mongodb.database is not None, "MongoDB not initialized — did startup run?"
    return mongodb.database
