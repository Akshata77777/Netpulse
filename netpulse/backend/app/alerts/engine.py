"""
Real-time alert engine.

Maintains sliding-window in-memory counters that are updated on every
captured packet, evaluates the rule set, persists triggered alerts, and
hands them off to the WebSocket broadcaster for instant delivery.
"""
import datetime as dt
import threading
from collections import defaultdict, deque
from typing import Callable, Optional

from app.alerts import rules
from app.database import SessionLocal
from app.models.alert import Alert
from app.utils.logger import get_logger

logger = get_logger("netpulse.alerts")

AlertCallback = Callable[[dict], None]

# Cooldown window (seconds) to avoid spamming identical alerts repeatedly.
ALERT_COOLDOWN_SECONDS = 30


class AlertEngine:
    def __init__(self, on_alert: Optional[AlertCallback] = None):
        self._on_alert = on_alert
        self._lock = threading.Lock()

        self._packet_timestamps: deque = deque()          # for pps
        self._byte_timestamps: deque = deque()             # (timestamp, size) for bandwidth
        self._dns_timestamps: deque = deque()
        self._icmp_timestamps: deque = deque()
        self._connections_per_ip: dict[str, deque] = defaultdict(deque)

        self._last_alert_fired: dict[str, dt.datetime] = {}

    @staticmethod
    def _prune(dq: deque, window_seconds: int, now: dt.datetime) -> None:
        cutoff = now - dt.timedelta(seconds=window_seconds)
        while dq and dq[0] < cutoff:
            dq.popleft()

    def _cooldown_ok(self, key: str, now: dt.datetime) -> bool:
        last = self._last_alert_fired.get(key)
        if last and (now - last).total_seconds() < ALERT_COOLDOWN_SECONDS:
            return False
        self._last_alert_fired[key] = now
        return True

    def _persist_and_emit(self, alert: dict) -> None:
        db = SessionLocal()
        try:
            record = Alert(
                alert_type=alert["alert_type"],
                severity=alert.get("severity", "medium"),
                message=alert["message"],
                source_ip=alert.get("source_ip"),
            )
            db.add(record)
            db.commit()
            db.refresh(record)
            logger.warning(f"ALERT [{record.severity}] {record.alert_type}: {record.message}")
            if self._on_alert:
                self._on_alert(
                    {
                        "id": record.id,
                        "timestamp": record.timestamp.isoformat(),
                        "alert_type": record.alert_type,
                        "severity": record.severity,
                        "message": record.message,
                        "source_ip": record.source_ip,
                    }
                )
        except Exception as exc:  # noqa: BLE001
            db.rollback()
            logger.error(f"Failed to persist alert: {exc}")
        finally:
            db.close()

    def evaluate(self, packet: dict) -> None:
        """Update counters with a new packet and evaluate every alert rule."""
        now = packet["timestamp"]
        size = packet["size"]
        protocol = packet["protocol"]
        src_ip = packet["src_ip"]

        with self._lock:
            self._packet_timestamps.append(now)
            self._byte_timestamps.append((now, size))
            if protocol == "DNS":
                self._dns_timestamps.append(now)
            if protocol == "ICMP":
                self._icmp_timestamps.append(now)
            self._connections_per_ip[src_ip].append(now)

            self._prune(self._packet_timestamps, 1, now)
            self._prune(self._dns_timestamps, 60, now)
            self._prune(self._icmp_timestamps, 60, now)
            self._prune(self._connections_per_ip[src_ip], 60, now)
            while self._byte_timestamps and self._byte_timestamps[0][0] < now - dt.timedelta(seconds=1):
                self._byte_timestamps.popleft()

            pps = len(self._packet_timestamps)
            bps = sum(sz for _, sz in self._byte_timestamps)
            dns_per_min = len(self._dns_timestamps)
            icmp_per_min = len(self._icmp_timestamps)
            conn_count = len(self._connections_per_ip[src_ip])

        candidates = [
            ("pps", rules.check_packets_per_second(pps)),
            ("bandwidth", rules.check_bandwidth(bps)),
            ("dns", rules.check_dns_flood(dns_per_min)),
            ("icmp", rules.check_icmp_flood(icmp_per_min)),
            ("large_packet", rules.check_large_packet(size, src_ip)),
            (f"conn:{src_ip}", rules.check_connections_per_ip(src_ip, conn_count)),
        ]

        for key, alert in candidates:
            if alert and self._cooldown_ok(key, now):
                self._persist_and_emit(alert)

    def current_pps(self) -> float:
        with self._lock:
            return float(len(self._packet_timestamps))

    def current_bps(self) -> float:
        with self._lock:
            return float(sum(sz for _, sz in self._byte_timestamps))


# Module-level singleton, wired up with a broadcaster in main.py at startup.
alert_engine = AlertEngine()
