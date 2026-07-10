"""WebSocket endpoint that streams live packets, stats, and alerts to the dashboard."""
from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from app.websocket.connection_manager import manager
from app.utils.logger import get_logger

logger = get_logger("netpulse.websocket")

router = APIRouter()


@router.websocket("/ws/live")
async def websocket_live(websocket: WebSocket):
    await manager.connect(websocket)
    try:
        while True:
            # Clients aren't required to send anything; we just keep the socket alive
            # and use it purely for server -> client push updates.
            data = await websocket.receive_text()
            if data == "ping":
                await websocket.send_text('{"type": "pong"}')
    except WebSocketDisconnect:
        manager.disconnect(websocket)
    except Exception as exc:  # noqa: BLE001
        logger.error(f"WebSocket error: {exc}")
        manager.disconnect(websocket)
