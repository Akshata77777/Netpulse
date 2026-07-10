"""Generates PDF traffic reports for download using ReportLab."""
import datetime as dt
import io

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.models.packet import Packet
from app.utils.helpers import time_range_start


def generate_pdf_report(db: Session, range_key: str = "24h") -> bytes:
    since = time_range_start(range_key)
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter, title="NetPulse Traffic Report")
    styles = getSampleStyleSheet()
    elements = []

    elements.append(Paragraph("NetPulse Network Traffic Report", styles["Title"]))
    elements.append(Paragraph(f"Generated: {dt.datetime.utcnow().isoformat()} UTC", styles["Normal"]))
    elements.append(Paragraph(f"Capture range: {range_key}", styles["Normal"]))
    elements.append(Spacer(1, 0.3 * inch))

    # Protocol distribution
    protocol_rows = (
        db.query(Packet.protocol, func.count(Packet.id))
        .filter(Packet.timestamp >= since)
        .group_by(Packet.protocol)
        .all()
    )
    total_packets = sum(c for _, c in protocol_rows)

    elements.append(Paragraph("Protocol Distribution", styles["Heading2"]))
    table_data = [["Protocol", "Count"]] + [[proto, str(count)] for proto, count in protocol_rows]
    table = Table(table_data, colWidths=[3 * inch, 2 * inch])
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
    ]))
    elements.append(table)
    elements.append(Spacer(1, 0.3 * inch))

    # Packet size stats
    size_stats = (
        db.query(func.avg(Packet.size), func.max(Packet.size), func.min(Packet.size))
        .filter(Packet.timestamp >= since)
        .first()
    )
    avg_size, max_size, min_size = size_stats
    elements.append(Paragraph("Packet Statistics", styles["Heading2"]))
    stats_table = Table([
        ["Total Packets", str(total_packets)],
        ["Average Size (bytes)", f"{avg_size or 0:.2f}"],
        ["Largest Packet (bytes)", str(max_size or 0)],
        ["Smallest Packet (bytes)", str(min_size or 0)],
    ], colWidths=[3 * inch, 2 * inch])
    stats_table.setStyle(TableStyle([
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
    ]))
    elements.append(stats_table)
    elements.append(Spacer(1, 0.3 * inch))

    # Top IPs
    top_src = (
        db.query(Packet.src_ip, func.count(Packet.id).label("cnt"))
        .filter(Packet.timestamp >= since)
        .group_by(Packet.src_ip)
        .order_by(func.count(Packet.id).desc())
        .limit(10)
        .all()
    )
    elements.append(Paragraph("Top Source IPs", styles["Heading2"]))
    src_table = Table([["Source IP", "Packet Count"]] + [[ip, str(cnt)] for ip, cnt in top_src],
                       colWidths=[3 * inch, 2 * inch])
    src_table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
        ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
        ("FONTSIZE", (0, 0), (-1, -1), 9),
    ]))
    elements.append(src_table)
    elements.append(Spacer(1, 0.3 * inch))

    # Alert summary
    alerts = (
        db.query(Alert)
        .filter(Alert.timestamp >= since)
        .order_by(Alert.timestamp.desc())
        .limit(30)
        .all()
    )
    elements.append(Paragraph("Alert Summary", styles["Heading2"]))
    if alerts:
        alert_table_data = [["Time", "Type", "Severity", "Message"]]
        for a in alerts:
            alert_table_data.append([
                a.timestamp.strftime("%Y-%m-%d %H:%M"), a.alert_type, a.severity,
                Paragraph(a.message, styles["Normal"]),
            ])
        alert_table = Table(alert_table_data, colWidths=[1.3 * inch, 1.3 * inch, 0.9 * inch, 2.5 * inch])
        alert_table.setStyle(TableStyle([
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#1e293b")),
            ("TEXTCOLOR", (0, 0), (-1, 0), colors.white),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
            ("FONTSIZE", (0, 0), (-1, -1), 8),
            ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ]))
        elements.append(alert_table)
    else:
        elements.append(Paragraph("No alerts triggered in this range.", styles["Normal"]))

    doc.build(elements)
    buffer.seek(0)
    return buffer.read()
