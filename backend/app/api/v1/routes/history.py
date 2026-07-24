"""GET /api/v1/history — reuses ViolationRepository filtering for historical
time-range queries (thin wrapper; kept as its own route per the API spec
since the frontend calls it as a conceptually distinct "history" view)."""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.security import get_current_user
from app.db.mongodb import get_database
from app.db.repositories.violation_repository import ViolationRepository
from app.models.violation import PaginatedViolations, ViolationOut
from app.services.storage_service.base import StorageServiceInterface
from app.services.storage_service.factory import get_storage_service

router = APIRouter(prefix="/history", tags=["history"])


@router.get("", response_model=PaginatedViolations)
async def get_history(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    camera_id: Optional[str] = None,
    from_date: Optional[datetime] = None,
    to_date: Optional[datetime] = None,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database),
    storage: StorageServiceInterface = Depends(get_storage_service),
) -> PaginatedViolations:
    repo = ViolationRepository(db)
    items, total = await repo.list_paginated(
        page=page, page_size=page_size, camera_id=camera_id, from_date=from_date, to_date=to_date
    )
    out_items = []
    for doc in items:
        image_url = await storage.get_image_url(doc["image_path"]) if doc.get("image_path") else None
        out_items.append(ViolationOut(**{**doc, "image_url": image_url}))

    return PaginatedViolations(items=out_items, total=total, page=page, page_size=page_size)
