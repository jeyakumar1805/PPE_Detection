"""
Factory + singleton accessor for the active DetectionSource.
This is the ONLY place that knows about both Mock and YOLO implementations.
Everything else (routes, websocket manager) depends on get_detection_source().
"""

from functools import lru_cache

from app.config.settings import get_settings
from app.services.detection_source.base import DetectionSourceInterface
from app.services.detection_source.mock_source import MockDetectionSource


@lru_cache
def get_detection_source() -> DetectionSourceInterface:
    settings = get_settings()

    if settings.DETECTION_SOURCE == "mock":
        return MockDetectionSource(interval_seconds=settings.MOCK_DETECTION_INTERVAL_SECONDS)

    if settings.DETECTION_SOURCE == "yolo":
        # Deferred import: yolo_source raises NotImplementedError on instantiation.
        # Keeping the import local means the mock path never even loads this module.
        from app.services.detection_source.yolo_source import YOLODetectionSource
        return YOLODetectionSource()

    raise ValueError(f"Unknown DETECTION_SOURCE config value: {settings.DETECTION_SOURCE!r}")
