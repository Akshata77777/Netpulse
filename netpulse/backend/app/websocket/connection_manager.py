"""
Manages active WebSocket connections and broadcasts JSON messages to all
connected dashboard clients. Thread-safe enough for use from the sniffer
thread via `broadcast_threadsafe`, which schedules the coroutine on the
main asyncio event loop.
"""
import asyncio
import json
from typing import Optional

from fastapi import WebSocket

from app.utils.logger import get_logger

logger = get_logger("netpulse.websocket")


class ConnectionManager:
    def __init__(self):
        self._connections: list[WebSocket] = []
        self._loop: Optional[asyncio.AbstractEventLoop] = None

    def set_loop(self, loop: asyncio.AbstractEventLoop) -> None:
        """Store a reference to the running event loop for cross-thread broadcasting."""
        self._loop = loop

    async def connect(self, websocket: WebSocket) -> None:
        await websocket.accept()
        self._connections.append(websocket)
        logger.info(f"WebSocket client connected. Total clients: {len(self._connections)}")

    def disconnect(self, websocket: WebSocket) -> None:
        if websocket in self._connections:
            self._connections.remove(websocket)
        logger.info(f"WebSocket client disconnected. Total clients: {len(self._connections)}")

    async def broadcast(self, message: dict) -> None:
        payload = json.dumps(message, default=str)
        stale: list[WebSocket] = []
        for connection in self._connections:
            try:
                await connection.send_text(payload)
            except Exception:  # noqa: BLE001
                stale.append(connection)
        for connection in stale:
            self.disconnect(connection)

    def broadcast_threadsafe(self, message: dict) -> None:
        """Called from non-async contexts (e.g. the sniffer thread) to push a broadcast."""
        if self._loop is None:
            return
        asyncio.run_coroutine_threadsafe(self.broadcast(message), self._loop)


manager = ConnectionManager()
