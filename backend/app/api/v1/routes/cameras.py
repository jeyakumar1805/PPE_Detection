"""GET /api/v1/cameras — camera registry and live status, used by the topbar
status indicator and the Live Monitoring page."""

from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.security import get_current_user
from app.db.mongodb import get_database
from app.models.camera import CameraOut

router = APIRouter(prefix="/cameras", tags=["cameras"])


@router.get("", response_model=list[CameraOut])
async def list_cameras(
    current_user: dict = Depends(get_current_user),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> list[CameraOut]:
    cursor = db.cameras.find({})
    docs = await cursor.to_list(length=100)
    return [CameraOut(**doc) for doc in docs]
