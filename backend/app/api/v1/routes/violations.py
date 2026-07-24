"""Violations routes — list/filter, detail, and status updates (acknowledge/resolve)."""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, Query
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.exceptions import NotFoundError
from app.core.security import get_current_user
from app.db.mongodb import get_database
from app.db.repositories.violation_repository import ViolationRepository
from app.models.violation import PaginatedViolations, ViolationOut, ViolationUpdate
from app.services.storage_service.base import StorageServiceInterface
from app.services.storage_service.factory import get_storage_service

router = APIRouter(prefix="/violations", tags=["violations"])


async def _to_out(doc: dict, storage: StorageServiceInterface) -> ViolationOut:
    image_url = await storage.get_image_url(doc["image_path"]) if doc.get("image_path") else None
    return ViolationOut(**{**doc, "image_url": image_url})


@router.get("", response_model=PaginatedViolations)
async def list_violations(
    page: int = Query(1, ge=1),
    page_size: int = Query(20, ge=1, le=100),
    camera_id: Optional[str] = None,
    status: Optional[str] = None,
    severity: Optional[str] = None,
    violation_type: Optional[str] = None,
    from_date: Optional[datetime] = None,
    to_date: Optional[datetime] = None,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database),
    storage: StorageServiceInterface = Depends(get_storage_service),
) -> PaginatedViolations:
    repo = ViolationRepository(db)
    items, total = await repo.list_paginated(
        page=page,
        page_size=page_size,
        camera_id=camera_id,
        status=status,
        severity=severity,
        violation_type=violation_type,
        from_date=from_date,
        to_date=to_date,
    )
    out_items = [await _to_out(doc, storage) for doc in items]
    return PaginatedViolations(items=out_items, total=total, page=page, page_size=page_size)


@router.get("/{violation_id}", response_model=ViolationOut)
async def get_violation(
    violation_id: str,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database),
    storage: StorageServiceInterface = Depends(get_storage_service),
) -> ViolationOut:
    repo = ViolationRepository(db)
    doc = await repo.get_by_id(violation_id)
    if not doc:
        raise NotFoundError(f"Violation {violation_id} not found")
    return await _to_out(doc, storage)


@router.patch("/{violation_id}", response_model=ViolationOut)
async def update_violation(
    violation_id: str,
    payload: ViolationUpdate,
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database),
    storage: StorageServiceInterface = Depends(get_storage_service),
) -> ViolationOut:
    repo = ViolationRepository(db)

    if payload.status == "acknowledged" and not payload.acknowledged_by:
        payload.acknowledged_by = current_user["user_id"]

    doc = await repo.update(violation_id, payload)
    if not doc:
        raise NotFoundError(f"Violation {violation_id} not found")
    return await _to_out(doc, storage)
