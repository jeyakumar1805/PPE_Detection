"""
LocalStorageService — saves violation screenshots to the local filesystem
under STORAGE_ROOT/{camera_id}/{date}/{violation_id}.jpg

Key convention is deliberately identical to what a future S3/Azure key
would look like, so migrating later is a client swap, not a scheme redesign.
"""

import os
from pathlib import Path

import aiofiles

from app.services.storage_service.base import StorageServiceInterface


class LocalStorageService(StorageServiceInterface):
    def __init__(self, root_path: str):
        self._root = Path(root_path).resolve()
        self._root.mkdir(parents=True, exist_ok=True)

    def _build_path(self, camera_id: str, violation_id: str, date_str: str) -> Path:
        return self._root / camera_id / date_str / f"{violation_id}.jpg"

    async def save_image(self, image_bytes: bytes, camera_id: str, violation_id: str, date_str: str) -> str:
        target_path = self._build_path(camera_id, violation_id, date_str)
        target_path.parent.mkdir(parents=True, exist_ok=True)

        async with aiofiles.open(target_path, "wb") as f:
            await f.write(image_bytes)

        # Store a root-relative reference, not an absolute filesystem path,
        # so this remains portable across machines/containers.
        return str(target_path.relative_to(self._root))

    async def get_image_url(self, stored_reference: str) -> str:
        # In local mode this maps to a static file route the FastAPI app exposes.
        # (Wired up in main.py via StaticFiles mount — see Phase 2.)
        return f"/static/violations/{stored_reference}"

    async def delete_image(self, stored_reference: str) -> bool:
        full_path = self._root / stored_reference
        if full_path.exists():
            os.remove(full_path)
            return True
        return False
