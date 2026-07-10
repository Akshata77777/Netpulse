"""
NetPulse - Network Packet Analyzer & Traffic Monitoring Platform
FastAPI application entrypoint.

Wires together the database, packet sniffer, alert engine, WebSocket
broadcaster, and REST API routers into a single running application.
"""
import asyncio
import datetime as dt

from fastapi import FastAPI
from fastapi.exceptions import RequestValidationError
from fastapi.middleware.cors import CORSMiddleware

from app.alerts.engine import alert_engine
from app.api import alerts, analytics, auth, dashboard, packets, reports, statistics
from app.capture.sniffer import PacketSniffer
from app.config import settings
from app.database import SessionLocal, init_db
from app.middleware.exception_handlers import generic_exception_handler, validation_exception_handler
from app.middleware.logging_middleware import LoggingMiddleware
from app.services.packet_service import save_packet
from app.services.statistics_service import snapshot_statistics
from app.utils.logger import get_logger
from app.websocket.connection_manager import manager
from app.websocket.live import router as websocket_router

logger = get_logger("netpulse.main")

app = FastAPI(
    title=settings.APP_NAME,
    description="Real-time network packet analyzer and traffic monitoring platform.",
    version="1.0.0",
)

# ---------------------------------------------------------------------------
# Middleware
# ---------------------------------------------------------------------------
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
app.add_middleware(LoggingMiddleware)

app.add_exception_handler(RequestValidationError, validation_exception_handler)
app.add_exception_handler(Exception, generic_exception_handler)

# ---------------------------------------------------------------------------
# Routers
# ---------------------------------------------------------------------------
app.include_router(auth.router)
app.include_router(dashboard.router)
app.include_router(packets.router)
app.include_router(statistics.router)
app.include_router(analytics.router)
app.include_router(alerts.router)
app.include_router(reports.router)
app.include_router(websocket_router)

_sniffer: PacketSniffer | None = None
_background_tasks: list[asyncio.Task] = []


def _handle_captured_packet(metadata: dict) -> None:
    """Runs on the sniffer thread: persist packet, evaluate alerts, broadcast."""
    db = SessionLocal()
    try:
        packet = save_packet(db, metadata)
        alert_engine.evaluate(metadata)
        manager.broadcast_threadsafe({
            "type": "packet",
            "data": {
                "id": packet.id,
                "timestamp": packet.timestamp.isoformat(),
                "src_ip": packet.src_ip,
                "dst_ip": packet.dst_ip,
                "protocol": packet.protocol,
                "src_port": packet.src_port,
                "dst_port": packet.dst_port,
                "size": packet.size,
                "ttl": packet.ttl,
                "tcp_flags": packet.tcp_flags,
            },
        })
    except Exception as exc:  # noqa: BLE001
        logger.error(f"Failed to handle captured packet: {exc}")
    finally:
        db.close()


def _handle_alert(alert: dict) -> None:
    """Runs on the sniffer thread: broadcast a newly generated alert."""
    manager.broadcast_threadsafe({"type": "alert", "data": alert})


async def _periodic_stats_broadcast():
    """Every second: broadcast live pps/bps counters to connected dashboards."""
    while True:
        await asyncio.sleep(1)
        try:
            manager_payload = {
                "type": "stats",
                "data": {
                    "packets_per_second": alert_engine.current_pps(),
                    "bytes_per_second": alert_engine.current_bps(),
                    "timestamp": dt.datetime.utcnow().isoformat(),
                },
            }
            await manager.broadcast(manager_payload)
        except Exception as exc:  # noqa: BLE001
            logger.error(f"Periodic stats broadcast failed: {exc}")


async def _periodic_snapshot():
    """Every 60 seconds: persist a statistics snapshot for historical analytics."""
    while True:
        await asyncio.sleep(60)
        db = SessionLocal()
        try:
            snapshot_statistics(db, alert_engine.current_pps(), alert_engine.current_bps())
        except Exception as exc:  # noqa: BLE001
            logger.error(f"Statistics snapshot failed: {exc}")
        finally:
            db.close()


@app.on_event("startup")
async def on_startup():
    global _sniffer
    logger.info(f"Starting {settings.APP_NAME} in {settings.APP_ENV} mode")

    init_db()

    loop = asyncio.get_running_loop()
    manager.set_loop(loop)

    if settings.CAPTURE_ENABLED:
        alert_engine._on_alert = _handle_alert  # wire alert broadcasting
        _sniffer = PacketSniffer(on_packet=_handle_captured_packet)
        _sniffer.start()
    else:
        logger.warning("Packet capture disabled via CAPTURE_ENABLED=false")

    _background_tasks.append(asyncio.create_task(_periodic_stats_broadcast()))
    _background_tasks.append(asyncio.create_task(_periodic_snapshot()))


@app.on_event("shutdown")
async def on_shutdown():
    logger.info("Shutting down NetPulse...")
    if _sniffer:
        _sniffer.stop()
    for task in _background_tasks:
        task.cancel()


@app.get("/api/health", tags=["Health"])
async def health_check():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "capture_running": _sniffer.is_running if _sniffer else False,
        "timestamp": dt.datetime.utcnow().isoformat(),
    }
