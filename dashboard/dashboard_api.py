import os
from typing import Any

import requests

API_BASE_URL = os.environ.get("API_BASE_URL", "http://localhost:8000/api/v1")
API_TOKEN = os.environ.get("DASHBOARD_API_TOKEN")
DASHBOARD_USERNAME = os.environ.get("DASHBOARD_USERNAME", "operator")
DASHBOARD_PASSWORD = os.environ.get("DASHBOARD_PASSWORD", "operator123")
REQUEST_TIMEOUT = 15

_session: requests.Session | None = None
_auth_configured = False


def _ensure_auth() -> requests.Session:
    global _session, _auth_configured
    if _auth_configured and _session is not None:
        return _session

    session = requests.Session()
    if API_TOKEN:
        session.headers.update({"Authorization": f"Bearer {API_TOKEN}"})
    elif DASHBOARD_USERNAME and DASHBOARD_PASSWORD:
        auth_response = session.post(
            f"{API_BASE_URL}/auth/login",
            json={"username": DASHBOARD_USERNAME, "password": DASHBOARD_PASSWORD},
            timeout=REQUEST_TIMEOUT,
        )
        auth_response.raise_for_status()
        token = auth_response.json().get("access_token")
        if not token:
            raise RuntimeError("Dashboard authentication succeeded but returned no access_token")
        session.headers.update({"Authorization": f"Bearer {token}"})
    else:
        raise RuntimeError(
            "Dashboard authentication is not configured. Set DASHBOARD_API_TOKEN or DASHBOARD_USERNAME/DASHBOARD_PASSWORD."
        )

    _session = session
    _auth_configured = True
    return _session


def request(method: str, path: str, **kwargs: Any) -> requests.Response:
    session = _ensure_auth()
    return session.request(method, f"{API_BASE_URL}{path}", timeout=REQUEST_TIMEOUT, **kwargs)


def get(path: str, **kwargs: Any) -> requests.Response:
    return request("GET", path, **kwargs)


def post(path: str, **kwargs: Any) -> requests.Response:
    return request("POST", path, **kwargs)
