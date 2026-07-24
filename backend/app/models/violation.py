from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel, Field

from app.models.detection import BoundingBox


class ViolationSeverity(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"


class ViolationStatus(str, Enum):
    OPEN = "open"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"


class ViolationCreate(BaseModel):
    camera_id: str
    camera_name: Optional[str] = None
    timestamp: datetime
    violation_type: str
    detected_classes: list[str]
    confidence: float
    severity: ViolationSeverity
    bounding_boxes: list[BoundingBox] = Field(default_factory=list)
    image_path: Optional[str] = None


class ViolationUpdate(BaseModel):
    status: Optional[ViolationStatus] = None
    remarks: Optional[str] = None
    acknowledged_by: Optional[str] = None


class ViolationOut(BaseModel):
    violation_id: str
    camera_id: str
    camera_name: Optional[str] = None
    timestamp: datetime
    violation_type: str
    detected_classes: list[str]
    confidence: float
    severity: ViolationSeverity
    bounding_boxes: list[BoundingBox] = Field(default_factory=list)
    image_path: Optional[str] = None
    image_url: Optional[str] = None
    status: ViolationStatus
    acknowledged_by: Optional[str] = None
    acknowledged_at: Optional[datetime] = None
    remarks: Optional[str] = None
    created_at: datetime
    updated_at: datetime


class PaginatedViolations(BaseModel):
    items: list[ViolationOut]
    total: int
    page: int
    page_size: int
