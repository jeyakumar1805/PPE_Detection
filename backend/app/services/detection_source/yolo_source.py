"""
YOLODetectionSource — PLACEHOLDER ONLY.

This file is intentionally NOT implemented. It exists so the integration
seam is visible in the codebase from day one.

When the AI team's YOLOv11 pipeline is ready, implement this class against
DetectionSourceInterface (see base.py for the exact contract). It will most
likely:
  1. Connect to the model's inference service (local process, gRPC, or REST).
  2. Convert whatever the model returns into the schema_version 1.0 dict
     shape defined in base.py's docstring.
  3. Yield frames from stream_frames() the same way MockDetectionSource does.

No route, service, or frontend code needs to change when this is filled in —
only app/config/settings.py's DETECTION_SOURCE value flips from "mock" to "yolo".
"""

from typing import AsyncIterator, Optional

from app.services.detection_source.base import DetectionSourceInterface


class YOLODetectionSource(DetectionSourceInterface):
    def __init__(self, *args, **kwargs):
        raise NotImplementedError(
            "YOLODetectionSource is not implemented yet. "
            "This is a reserved placeholder for the AI team's integration."
        )

    async def start(self) -> None:
        raise NotImplementedError

    async def stop(self) -> None:
        raise NotImplementedError

    async def get_latest_frame(self, camera_id: Optional[str] = None) -> dict:
        raise NotImplementedError

    async def stream_frames(self) -> AsyncIterator[dict]:
        raise NotImplementedError
        yield  # pragma: no cover
