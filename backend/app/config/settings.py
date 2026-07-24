"""
Central application configuration.
All values are environment-driven so behavior changes across dev/staging/prod
without touching code. This is also where the AI integration switch lives:
DETECTION_SOURCE=mock | yolo controls which DetectionSource implementation
is wired up at startup (see services/detection_source/factory.py).
"""

from functools import lru_cache
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    # --- App ---
    APP_NAME: str = "PPE Safety Monitoring System"
    API_V1_PREFIX: str = "/api/v1"
    ENVIRONMENT: str = "development"
    DEBUG: bool = True

    # --- CORS ---
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:8501"]

    # --- MongoDB ---
    MONGO_URI: str = "mongodb://localhost:27017"
    MONGO_DB_NAME: str = "ppe_safety_db"

    # --- Auth / JWT ---
    JWT_SECRET_KEY: str = "CHANGE_ME_IN_PRODUCTION"
    JWT_ALGORITHM: str = "HS256"
    JWT_EXPIRE_MINUTES: int = 60 * 8  # 8 hours

    # --- Detection source switch: THE key integration seam ---
    # "mock"  -> uses MockDetectionSource (current stage)
    # "yolo"  -> uses YOLODetectionSource (teammate's model, future)
    DETECTION_SOURCE: str = "mock"
    MOCK_DETECTION_INTERVAL_SECONDS: float = 2.0

    # --- Storage ---
    STORAGE_BACKEND: str = "local"  # local | s3 | azure | gridfs (future)
    LOCAL_STORAGE_ROOT: str = "../storage/violations"

    # --- Compliance defaults (overridable via /settings API, seeded here) ---
    DEFAULT_VIOLATION_CONFIDENCE_THRESHOLD: float = 0.75
    DETECTION_RETENTION_DAYS: int = 30


@lru_cache
def get_settings() -> Settings:
    """Cached singleton settings accessor — import this everywhere, never instantiate Settings() directly."""
    return Settings()
