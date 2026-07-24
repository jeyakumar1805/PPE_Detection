"""JWT creation and verification. Kept isolated from route logic so the
token scheme (algorithm, claims, expiry) can change without touching routes."""

from datetime import datetime, timedelta, timezone
from typing import Optional

from jose import JWTError, jwt

from app.config.settings import get_settings


def create_access_token(subject: str, role: str, expires_minutes: Optional[int] = None) -> tuple[str, int]:
    settings = get_settings()
    expire_minutes = expires_minutes or settings.JWT_EXPIRE_MINUTES
    expire_at = datetime.now(timezone.utc) + timedelta(minutes=expire_minutes)

    payload = {"sub": subject, "role": role, "exp": expire_at}
    token = jwt.encode(payload, settings.JWT_SECRET_KEY, algorithm=settings.JWT_ALGORITHM)
    return token, expire_minutes * 60


def decode_access_token(token: str) -> dict:
    settings = get_settings()
    try:
        return jwt.decode(token, settings.JWT_SECRET_KEY, algorithms=[settings.JWT_ALGORITHM])
    except JWTError as exc:
        raise ValueError("Invalid or expired token") from exc
