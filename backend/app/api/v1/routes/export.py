"""GET /api/v1/export — streams a CSV of violations for a given date range."""

import csv
import io
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.security import get_current_user
from app.db.mongodb import get_database
from app.db.repositories.violation_repository import ViolationRepository

router = APIRouter(prefix="/export", tags=["export"])


@router.get("")
async def export_violations(
    from_date: Optional[datetime] = None,
    to_date: Optional[datetime] = None,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> StreamingResponse:
    repo = ViolationRepository(db)
    items, _ = await repo.list_paginated(page=1, page_size=10000, from_date=from_date, to_date=to_date)

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(["violation_id", "camera_id", "timestamp", "violation_type", "severity", "confidence", "status"])
    for doc in items:
        writer.writerow(
            [
                doc["violation_id"],
                doc["camera_id"],
                doc["timestamp"],
                doc["violation_type"],
                doc["severity"],
                doc["confidence"],
                doc["status"],
            ]
        )
    buffer.seek(0)

    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": "attachment; filename=violations_export.csv"},
    )
