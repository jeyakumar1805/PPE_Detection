"""
StorageServiceInterface — the swappable boundary for violation screenshot
storage. Current implementation is local filesystem; future implementations
(S3, Azure Blob, GridFS) plug in here with zero changes to callers.
"""

from abc import ABC, abstractmethod


class StorageServiceInterface(ABC):
    @abstractmethod
    async def save_image(self, image_bytes: bytes, camera_id: str, violation_id: str, date_str: str) -> str:
        """
        Persist an image and return a reference (path or URL) to store in MongoDB.
        Callers never need to know if that reference is a local path or a cloud URL.
        """
        raise NotImplementedError

    @abstractmethod
    async def get_image_url(self, stored_reference: str) -> str:
        """Resolve a stored reference into something the frontend can fetch/display."""
        raise NotImplementedError

    @abstractmethod
    async def delete_image(self, stored_reference: str) -> bool:
        """Delete an image (used by retention-policy cleanup jobs)."""
        raise NotImplementedError
