"""
POST /api/v1/report — kicks off report generation (mocked as instant for now;
real PDF generation via report_service.py is Phase 7 per the roadmap).
GET  /api/v1/report/{id} — status/download link.
"""

import uuid
from datetime import datetime, timezone

from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from pydantic import BaseModel

from app.core.exceptions import NotFoundError
from app.core.security import get_current_user
from app.db.mongodb import get_database

router = APIRouter(prefix="/report", tags=["reports"])


class ReportRequest(BaseModel):
    from_date: datetime
    to_date: datetime
    format: str = "csv"  # csv | pdf


@router.post("")
async def generate_report(
    payload: ReportRequest,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> dict:
    report_id = str(uuid.uuid4())
    doc = {
        "report_id": report_id,
        "generated_by": current_user["user_id"],
        "date_range": {"from": payload.from_date, "to": payload.to_date},
        "format": payload.format,
        "file_path": None,  # populated once report_service.py (Phase 7) actually renders the file
        "status": "processing",
        "created_at": datetime.now(timezone.utc),
    }
    await db.reports.insert_one(doc)
    return {"report_id": report_id, "status": "processing"}


@router.get("/{report_id}")
async def get_report_status(
    report_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> dict:
    doc = await db.reports.find_one({"report_id": report_id})
    if not doc:
        raise NotFoundError(f"Report {report_id} not found")

    return {
        "report_id": doc["report_id"],
        "status": doc["status"],
        "download_url": f"/static/reports/{doc['file_path']}" if doc.get("file_path") else None,
    }
