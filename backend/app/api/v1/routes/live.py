"""
GET /api/v1/live — REST fallback for clients that can't hold a WebSocket
open (or for a quick manual check). The primary live channel is /ws/live.
"""

from typing import Optional

from fastapi import APIRouter, Depends

from app.core.security import get_current_user
from app.services.detection_source.base import DetectionSourceInterface
from app.services.detection_source.factory import get_detection_source

router = APIRouter(prefix="/live", tags=["live"])


@router.get("")
async def get_live_snapshot(
    camera_id: Optional[str] = None,
    current_user: dict = Depends(get_current_user),
    detection_source: DetectionSourceInterface = Depends(get_detection_source),
) -> dict:
    return await detection_source.get_latest_frame(camera_id=camera_id)
