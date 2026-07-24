"""
DetectionSourceInterface — THE architectural boundary between this web app
and the AI model (YOLOv11), owned by a different team member.

Nothing outside this package should ever import MockDetectionSource or
YOLODetectionSource directly. Always depend on this interface, obtained via
services/detection_source/factory.py.

Contract (schema_version 1.0):
    Every DetectionSource must yield/return dicts shaped exactly like the
    example in database/mock_data/sample_detections.json:

    {
        "schema_version": "1.0",
        "camera_id": "camera-01",
        "timestamp": "2026-07-23T10:30:00",
        "detections": [
            {
                "class": "No Hard Hat",
                "confidence": 0.95,
                "bounding_box": {"x": 120, "y": 80, "width": 60, "height": 60}
            }
        ]
    }

When the real YOLOv11 pipeline is ready, implement YOLODetectionSource
against this same interface. No other file in the backend needs to change.
"""

from abc import ABC, abstractmethod
from typing import AsyncIterator, Optional


class DetectionSourceInterface(ABC):
    """Abstract base for any component that produces detection frames."""

    @abstractmethod
    async def get_latest_frame(self, camera_id: Optional[str] = None) -> dict:
        """Return a single latest detection frame (used by GET /api/v1/live)."""
        raise NotImplementedError

    @abstractmethod
    async def stream_frames(self) -> AsyncIterator[dict]:
        """
        Async generator yielding detection frames continuously.
        Used by the WebSocket layer (/ws/live) to broadcast to connected clients.
        """
        raise NotImplementedError
        yield  # pragma: no cover - makes this an async generator for type checkers

    @abstractmethod
    async def start(self) -> None:
        """Called once on app startup — connect to camera/model service, warm up, etc."""
        raise NotImplementedError

    @abstractmethod
    async def stop(self) -> None:
        """Called once on app shutdown — release resources cleanly."""
        raise NotImplementedError
