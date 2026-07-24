"""
/ws/live — WebSocket endpoint clients connect to for real-time detection
frames. Clients only ever receive broadcast frames; the actual frame
production loop (reading from DetectionSource, running the rules engine,
persisting violations) runs once as a background task started in main.py's
lifespan handler (see run_detection_pipeline below), NOT per-connection.
"""

import logging

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.core.exceptions import AppException
from app.db.mongodb import get_database
from app.db.repositories.violation_repository import ViolationRepository
from app.models.detection import DetectionFrame
from app.models.violation import ViolationCreate
from app.services.detection_source.base import DetectionSourceInterface
from app.services.rules_engine.compliance_rules import ComplianceRulesEngine
from app.websocket.connection_manager import connection_manager

logger = logging.getLogger(__name__)

router = APIRouter()


@router.websocket("/ws/live")
async def websocket_live_feed(websocket: WebSocket) -> None:
    await connection_manager.connect(websocket)
    try:
        while True:
            # Clients don't send anything meaningful; this just keeps the
            # connection open and detects disconnects promptly.
            await websocket.receive_text()
    except WebSocketDisconnect:
        await connection_manager.disconnect(websocket)


async def run_detection_pipeline(detection_source: DetectionSourceInterface) -> None:
    """
    Long-running background task: pulls frames from the active DetectionSource,
    evaluates them against the rules engine, persists any violations, and
    broadcasts every raw frame to connected WebSocket clients.

    Started once in main.py's lifespan startup, stopped on shutdown.
    """
    rules_engine = ComplianceRulesEngine()

    async for raw_frame in detection_source.stream_frames():
        try:
            frame = DetectionFrame(**raw_frame)
        except Exception:
            logger.warning("Skipping malformed detection frame: %s", raw_frame)
            continue

        # Broadcast the raw frame immediately for live viewing.
        await connection_manager.broadcast_json(raw_frame)

        # Evaluate for violations and persist (screenshot saving hooked in
        # once the AI model provides actual frame images — currently
        # image_path stays None in mock mode).
        violation_candidates = rules_engine.evaluate(frame)
        if not violation_candidates:
            continue

        db = get_database()
        repo = ViolationRepository(db)
        for candidate in violation_candidates:
            try:
                await repo.create(ViolationCreate(**candidate))
            except Exception:
                logger.exception("Failed to persist violation candidate: %s", candidate)
