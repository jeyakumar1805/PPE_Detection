"""GET /api/v1/stats — aggregate numbers powering dashboard stat cards and charts."""

from datetime import datetime, timedelta, timezone

from fastapi import APIRouter, Depends, Query
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.security import get_current_user
from app.db.mongodb import get_database
from app.db.repositories.violation_repository import ViolationRepository

router = APIRouter(prefix="/stats", tags=["stats"])


@router.get("")
async def get_stats(
    days: int = Query(7, ge=1, le=90, description="Trend window in days"),
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> dict:
    repo = ViolationRepository(db)

    now = datetime.now(timezone.utc)
    today_start = now.replace(hour=0, minute=0, second=0, microsecond=0)
    window_start = now - timedelta(days=days)

    today_summary = await repo.get_stats_summary(today_start, now)
    window_summary = await repo.get_stats_summary(window_start, now)

    total_checks = window_summary["total_violations"] + 1  # avoid div-by-zero; placeholder until detection counts wired
    compliance_pct = max(0.0, 100.0 - (today_summary["total_violations"] / total_checks * 100))

    return {
        "total_violations_today": today_summary["total_violations"],
        "compliance_pct": round(compliance_pct, 2),
        "by_type": window_summary["by_type"],
        "window_days": days,
    }
