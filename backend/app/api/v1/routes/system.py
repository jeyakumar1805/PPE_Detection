"""GET /api/v1/system — health check covering DB connectivity and which
detection source / storage backend are currently active."""

import time

from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.config.settings import get_settings
from app.core.security import get_current_user
from app.db.mongodb import get_database
from app.models.camera import SystemHealth

router = APIRouter(prefix="/system", tags=["system"])

_start_time = time.monotonic()


@router.get("", response_model=SystemHealth)
async def get_system_health(
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> SystemHealth:
    settings = get_settings()

    try:
        await db.command("ping")
        db_status = "healthy"
    except Exception:
        db_status = "unreachable"

    return SystemHealth(
        status="healthy" if db_status == "healthy" else "degraded",
        db_status=db_status,
        detection_source_mode=settings.DETECTION_SOURCE,
        storage_backend=settings.STORAGE_BACKEND,
        uptime_seconds=round(time.monotonic() - _start_time, 1),
    )
