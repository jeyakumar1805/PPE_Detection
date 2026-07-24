from datetime import datetime
from enum import Enum
from typing import Optional

from pydantic import BaseModel


class CameraStatus(str, Enum):
    ONLINE = "online"
    OFFLINE = "offline"
    ERROR = "error"


class CameraOut(BaseModel):
    camera_id: str
    name: str
    location: Optional[str] = None
    status: CameraStatus
    last_heartbeat: Optional[datetime] = None


class SystemHealth(BaseModel):
    status: str
    db_status: str
    detection_source_mode: str
    storage_backend: str
    uptime_seconds: float
