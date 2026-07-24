"""
FastAPI dependency for extracting and validating the current user from a
Bearer token. Import get_current_user as a route dependency to protect
any endpoint. Role-based checks (require_role) are ready for future RBAC
expansion — currently everyone is role="operator".
"""

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from app.services.auth_service.jwt_handler import decode_access_token

_bearer_scheme = HTTPBearer()


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer_scheme),
) -> dict:
    try:
        payload = decode_access_token(credentials.credentials)
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired authentication token",
        ) from exc

    return {"user_id": payload["sub"], "role": payload.get("role", "operator")}


def require_role(*allowed_roles: str):
    """Dependency factory for future RBAC: Depends(require_role('admin'))."""

    async def _checker(current_user: dict = Depends(get_current_user)) -> dict:
        if current_user["role"] not in allowed_roles:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="You do not have permission to perform this action",
            )
        return current_user

    return _checker
