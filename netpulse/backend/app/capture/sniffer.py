"""
Background packet sniffer built on Scapy.

Runs in a dedicated daemon thread so it never blocks the FastAPI event loop.
Every captured packet is parsed into metadata and handed off to a callback,
which is responsible for persistence, alert evaluation, and WebSocket broadcast.
"""

import platform
import threading
from typing import Callable, Optional

from scapy.all import sniff

from app.capture.parser import parse_packet
from app.config import settings
from app.utils.logger import get_logger

logger = get_logger("netpulse.capture")

PacketCallback = Callable[[dict], None]


class PacketSniffer:
    """Wraps scapy.sniff in a controllable background thread."""

    def __init__(self, on_packet: PacketCallback, interface: Optional[str] = None):
        self._on_packet = on_packet
        self._interface = interface or settings.CAPTURE_INTERFACE
        self._thread: Optional[threading.Thread] = None
        self._stop_event = threading.Event()
        self._running = False

    def _process(self, pkt) -> None:
        try:
            metadata = parse_packet(pkt)
            if metadata:
                self._on_packet(metadata)
        except Exception as exc:
            logger.error(f"Error processing packet: {exc}")

    def _stop_filter(self, _pkt) -> bool:
        return self._stop_event.is_set()

    def _run(self) -> None:
        logger.info(f"Operating System : {platform.system()}")
        logger.info(f"Capture Interface: {self._interface}")
        logger.info(f"Capture Filter   : {settings.CAPTURE_FILTER!r}")

        try:
            kwargs = {
                "iface": None if self._interface.lower() == "any" else self._interface,
                "prn": self._process,
                "store": False,
                "stop_filter": self._stop_filter,
            }

            # Only pass filter if one is provided
            if settings.CAPTURE_FILTER and settings.CAPTURE_FILTER.strip():
                kwargs["filter"] = settings.CAPTURE_FILTER

            logger.info("Starting packet capture...")
            sniff(**kwargs)

        except PermissionError:
            logger.error(
                "Permission denied while starting packet capture. "
                "Run VS Code or the terminal as Administrator."
            )

        except OSError as exc:
            logger.error(f"Capture interface error: {exc}")

        except Exception as exc:
            logger.exception(f"Unexpected packet capture error: {exc}")

        finally:
            self._running = False
            logger.info("Packet capture stopped.")

    def start(self) -> None:
        if self._running:
            logger.warning("Packet sniffer already running.")
            return

        self._stop_event.clear()

        self._thread = threading.Thread(
            target=self._run,
            daemon=True,
            name="netpulse-sniffer",
        )

        self._running = True
        self._thread.start()

    def stop(self) -> None:
        if not self._running:
            return

        self._stop_event.set()

        if self._thread:
            self._thread.join(timeout=3)

        self._running = False

    @property
    def is_running(self) -> bool:
        return self._running