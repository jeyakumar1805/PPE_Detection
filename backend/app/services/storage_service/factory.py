"""Factory + singleton accessor for the active StorageService."""

from functools import lru_cache

from app.config.settings import get_settings
from app.services.storage_service.base import StorageServiceInterface
from app.services.storage_service.local_storage import LocalStorageService


@lru_cache
def get_storage_service() -> StorageServiceInterface:
    settings = get_settings()

    if settings.STORAGE_BACKEND == "local":
        return LocalStorageService(root_path=settings.LOCAL_STORAGE_ROOT)

    raise ValueError(
        f"Unknown STORAGE_BACKEND config value: {settings.STORAGE_BACKEND!r}. "
        "Only 'local' is implemented at this stage; s3/azure/gridfs are future work."
    )
