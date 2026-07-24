from datetime import datetime
from typing import Optional

from pydantic import BaseModel, Field


class BoundingBox(BaseModel):
    x: int
    y: int
    width: int
    height: int


class DetectedObject(BaseModel):
    class_name: str = Field(alias="class")
    confidence: float
    bounding_box: Optional[BoundingBox] = None

    model_config = {"populate_by_name": True}


class DetectionFrame(BaseModel):
    """Matches the schema_version 1.0 contract produced by any DetectionSource."""

    schema_version: str = "1.0"
    camera_id: str
    timestamp: datetime
    detections: list[DetectedObject]
