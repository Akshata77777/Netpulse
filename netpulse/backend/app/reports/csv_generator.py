"""Generates CSV traffic reports for download."""
import csv
import io
import datetime as dt

from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.models.packet import Packet
from app.utils.helpers import time_range_start


def generate_csv_report(db: Session, range_key: str = "24h") -> str:
    since = time_range_start(range_key)
    output = io.StringIO()
    writer = csv.writer(output)

    writer.writerow(["NetPulse Traffic Report"])
    writer.writerow(["Generated At", dt.datetime.utcnow().isoformat()])
    writer.writerow(["Range", range_key])
    writer.writerow([])

    writer.writerow(["-- Packets --"])
    writer.writerow(["Timestamp", "Src IP", "Dst IP", "Protocol", "Src Port", "Dst Port", "Size", "TTL", "TCP Flags"])
    packets = (
        db.query(Packet)
        .filter(Packet.timestamp >= since)
        .order_by(Packet.timestamp.desc())
        .limit(5000)
        .all()
    )
    for p in packets:
        writer.writerow([
            p.timestamp.isoformat(), p.src_ip, p.dst_ip, p.protocol,
            p.src_port, p.dst_port, p.size, p.ttl, p.tcp_flags,
        ])

    writer.writerow([])
    writer.writerow(["-- Alerts --"])
    writer.writerow(["Timestamp", "Type", "Severity", "Message", "Source IP"])
    alerts = (
        db.query(Alert)
        .filter(Alert.timestamp >= since)
        .order_by(Alert.timestamp.desc())
        .limit(1000)
        .all()
    )
    for a in alerts:
        writer.writerow([a.timestamp.isoformat(), a.alert_type, a.severity, a.message, a.source_ip])

    return output.getvalue()
