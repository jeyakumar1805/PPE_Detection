"""GET/PUT /api/v1/settings — compliance rule thresholds and retention policy.
Stored as a single document keyed "compliance_rules" in the settings collection."""

from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase
from pydantic import BaseModel

from app.config.settings import get_settings as get_app_settings
from app.core.security import require_role
from app.db.mongodb import get_database

router = APIRouter(prefix="/settings", tags=["settings"])

_SETTINGS_KEY = "compliance_rules"


class ComplianceSettings(BaseModel):
    required_ppe: list[str]
    violation_confidence_threshold: float
    detection_retention_days: int


@router.get("", response_model=ComplianceSettings)
async def get_compliance_settings(
    current_user: dict = Depends(require_role("operator")),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> ComplianceSettings:
    doc = await db.settings.find_one({"key": _SETTINGS_KEY})
    if doc:
        return ComplianceSettings(**doc["value"])

    # Fall back to app-level defaults if not yet seeded in DB
    app_settings = get_app_settings()
    return ComplianceSettings(
        required_ppe=["Hard Hat", "Safety Vest"],
        violation_confidence_threshold=app_settings.DEFAULT_VIOLATION_CONFIDENCE_THRESHOLD,
        detection_retention_days=app_settings.DETECTION_RETENTION_DAYS,
    )


@router.put("", response_model=ComplianceSettings)
async def update_compliance_settings(
    payload: ComplianceSettings,
    current_user: dict = Depends(require_role("operator")),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> ComplianceSettings:
    await db.settings.update_one(
        {"key": _SETTINGS_KEY},
        {"$set": {"key": _SETTINGS_KEY, "value": payload.model_dump()}},
        upsert=True,
    )
    return payload
