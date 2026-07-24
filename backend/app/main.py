"""
FastAPI application entrypoint.
Wires together: config, logging, MongoDB lifecycle, the active DetectionSource
(mock or yolo, per settings), the WebSocket live-feed pipeline background
task, static file serving for local violation screenshots, REST routers,
CORS, and global error handlers.
"""

import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles

from app.api.v1.router import api_v1_router
from app.api.v1.websockets.live_feed import router as websocket_router, run_detection_pipeline
from app.config.logging_config import configure_logging
from app.config.settings import get_settings
from app.core.error_handlers import register_error_handlers
from app.db.mongodb import close_mongo_connection, connect_to_mongo
from app.services.detection_source.factory import get_detection_source

logger = logging.getLogger(__name__)

_pipeline_task: asyncio.Task | None = None


@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    configure_logging(debug=settings.DEBUG)

    await connect_to_mongo()

    detection_source = get_detection_source()
    await detection_source.start()

    global _pipeline_task
    _pipeline_task = asyncio.create_task(run_detection_pipeline(detection_source))
    logger.info("Detection pipeline started (source=%s)", settings.DETECTION_SOURCE)

    yield

    if _pipeline_task:
        _pipeline_task.cancel()
    await detection_source.stop()
    await close_mongo_connection()


def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title=settings.APP_NAME,
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.CORS_ORIGINS,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    register_error_handlers(app)

    app.include_router(api_v1_router, prefix=settings.API_V1_PREFIX)
    app.include_router(websocket_router)

    # Serve locally-stored violation screenshots (mirrors LocalStorageService's
    # get_image_url() path scheme: /static/violations/{camera}/{date}/{id}.jpg)
    app.mount("/static/violations", StaticFiles(directory=settings.LOCAL_STORAGE_ROOT), name="violations")

    @app.get("/")
    async def root() -> dict:
        return {"service": settings.APP_NAME, "status": "running"}

    return app


app = create_app()
