"""
ViolationRepository — sole owner of MongoDB access for the `violations`
collection. Routes and services never issue raw Motor queries directly;
they call this repository, keeping persistence concerns out of business logic.
"""

import uuid
from datetime import datetime, timezone
from typing import Optional

from motor.motor_asyncio import AsyncIOMotorDatabase

from app.models.violation import ViolationCreate, ViolationUpdate


class ViolationRepository:
    def __init__(self, db: AsyncIOMotorDatabase):
        self._collection = db.violations

    async def create(self, data: ViolationCreate) -> dict:
        now = datetime.now(timezone.utc)
        doc = {
            "violation_id": str(uuid.uuid4()),
            "schema_version": "1.0",
            "status": "open",
            "acknowledged_by": None,
            "acknowledged_at": None,
            "remarks": None,
            "created_at": now,
            "updated_at": now,
            **data.model_dump(),
        }
        await self._collection.insert_one(doc)
        return doc

    async def get_by_id(self, violation_id: str) -> Optional[dict]:
        return await self._collection.find_one({"violation_id": violation_id})

    async def update(self, violation_id: str, data: ViolationUpdate) -> Optional[dict]:
        update_fields = {k: v for k, v in data.model_dump(exclude_unset=True).items()}
        if not update_fields:
            return await self.get_by_id(violation_id)

        update_fields["updated_at"] = datetime.now(timezone.utc)
        if update_fields.get("status") == "acknowledged":
            update_fields["acknowledged_at"] = datetime.now(timezone.utc)

        await self._collection.update_one({"violation_id": violation_id}, {"$set": update_fields})
        return await self.get_by_id(violation_id)

    async def list_paginated(
        self,
        page: int = 1,
        page_size: int = 20,
        camera_id: Optional[str] = None,
        status: Optional[str] = None,
        severity: Optional[str] = None,
        violation_type: Optional[str] = None,
        from_date: Optional[datetime] = None,
        to_date: Optional[datetime] = None,
    ) -> tuple[list[dict], int]:
        query: dict = {}
        if camera_id:
            query["camera_id"] = camera_id
        if status:
            query["status"] = status
        if severity:
            query["severity"] = severity
        if violation_type:
            query["violation_type"] = violation_type
        if from_date or to_date:
            query["timestamp"] = {}
            if from_date:
                query["timestamp"]["$gte"] = from_date
            if to_date:
                query["timestamp"]["$lte"] = to_date

        total = await self._collection.count_documents(query)
        cursor = (
            self._collection.find(query)
            .sort("timestamp", -1)
            .skip((page - 1) * page_size)
            .limit(page_size)
        )
        items = await cursor.to_list(length=page_size)
        return items, total

    async def get_stats_summary(self, from_date: datetime, to_date: datetime) -> dict:
        pipeline = [
            {"$match": {"timestamp": {"$gte": from_date, "$lte": to_date}}},
            {"$group": {"_id": "$violation_type", "count": {"$sum": 1}}},
        ]
        results = await self._collection.aggregate(pipeline).to_list(length=None)
        by_type = {r["_id"]: r["count"] for r in results}
        total = sum(by_type.values())
        return {"total_violations": total, "by_type": by_type}
