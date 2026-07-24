"""
MockDetectionSource — generates realistic fake detection frames until
YOLOv11 is integrated. Implements DetectionSourceInterface exactly, so
swapping to YOLODetectionSource later requires zero changes elsewhere.
"""

import asyncio
import random
from datetime import datetime, timezone
from typing import AsyncIterator, Optional

from app.services.detection_source.base import DetectionSourceInterface

SCHEMA_VERSION = "1.0"

_CAMERAS = ["camera-01", "camera-02", "camera-03"]

# Each scenario is a plausible set of simultaneous detections.
_SCENARIOS = [
    [{"class": "Person", "confidence": 0.98}, {"class": "Hard Hat", "confidence": 0.94}, {"class": "Safety Vest", "confidence": 0.90}],
    [{"class": "Person", "confidence": 0.97}, {"class": "No Hard Hat", "confidence": 0.95}, {"class": "No Vest", "confidence": 0.92}],
    [{"class": "Person", "confidence": 0.96}, {"class": "Hard Hat", "confidence": 0.93}, {"class": "No Vest", "confidence": 0.89}],
    [{"class": "Person", "confidence": 0.95}, {"class": "No Hard Hat", "confidence": 0.91}, {"class": "Gloves", "confidence": 0.88}],
    [{"class": "Person", "confidence": 0.94}, {"class": "Ladder", "confidence": 0.85}, {"class": "No Hard Hat", "confidence": 0.90}],
    [{"class": "Person", "confidence": 0.99}, {"class": "Fall Detected", "confidence": 0.87}],
]


def _random_bbox() -> dict:
    x = random.randint(20, 400)
    y = random.randint(20, 250)
    return {"x": x, "y": y, "width": random.randint(60, 140), "height": random.randint(60, 160)}


def _build_frame(camera_id: str) -> dict:
    scenario = random.choice(_SCENARIOS)
    detections = [
        {**d, "bounding_box": _random_bbox()} for d in scenario
    ]
    return {
        "schema_version": SCHEMA_VERSION,
        "camera_id": camera_id,
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "detections": detections,
    }


class MockDetectionSource(DetectionSourceInterface):
    def __init__(self, interval_seconds: float = 2.0):
        self._interval = interval_seconds
        self._running = False

    async def start(self) -> None:
        self._running = True

    async def stop(self) -> None:
        self._running = False

    async def get_latest_frame(self, camera_id: Optional[str] = None) -> dict:
        return _build_frame(camera_id or random.choice(_CAMERAS))

    async def stream_frames(self) -> AsyncIterator[dict]:
        while self._running:
            for camera_id in _CAMERAS:
                yield _build_frame(camera_id)
            await asyncio.sleep(self._interval)
