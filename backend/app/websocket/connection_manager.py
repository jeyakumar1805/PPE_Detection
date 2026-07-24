"""
ConnectionManager — tracks active WebSocket clients and broadcasts
detection frames to all of them. One instance lives for the app's lifetime
(see app/main.py), fed by the active DetectionSource's stream_frames().
"""

import asyncio
import logging

from fastapi import WebSocket

logger = logging.getLogger(__name__)


class ConnectionManager:
    def __init__(self):
        self._active_connections: set[WebSocket] = set()
        self._lock = asyncio.Lock()

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self._active_connections.add(websocket)
        logger.info("WebSocket connected. Total clients: %d", len(self._active_connections))

    async def disconnect(self, websocket: WebSocket) -> None:
        async with self._lock:
            self._active_connections.discard(websocket)
        logger.info("WebSocket disconnected. Total clients: %d", len(self._active_connections))

    async def broadcast_json(self, payload: dict) -> None:
        stale: list[WebSocket] = []
        for connection in list(self._active_connections):
            try:
                await connection.send_json(payload)
            except Exception:
                stale.append(connection)

        for connection in stale:
            await self.disconnect(connection)


connection_manager = ConnectionManager()
