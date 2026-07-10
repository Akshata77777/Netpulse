"""Business logic for traffic statistics, dashboard summaries, and historical analytics."""
import datetime as dt

from sqlalchemy import func
from sqlalchemy.orm import Session

from app.models.alert import Alert
from app.models.packet import Packet
from app.models.statistics import Statistics
from app.utils.helpers import bucket_size_for_range, safe_div, time_range_start


def compute_live_counters(db: Session, since: dt.datetime) -> dict:
    """Compute protocol counts and packet-size stats since a given timestamp."""
    rows = (
        db.query(Packet.protocol, func.count(Packet.id))
        .filter(Packet.timestamp >= since)
        .group_by(Packet.protocol)
        .all()
    )
    counts = {protocol: count for protocol, count in rows}

    size_stats = (
        db.query(
            func.avg(Packet.size),
            func.max(Packet.size),
            func.min(Packet.size),
            func.count(Packet.id),
        )
        .filter(Packet.timestamp >= since)
        .first()
    )
    avg_size, max_size, min_size, total = size_stats

    return {
        "tcp_count": counts.get("TCP", 0),
        "udp_count": counts.get("UDP", 0),
        "http_count": counts.get("HTTP", 0),
        "dns_count": counts.get("DNS", 0),
        "icmp_count": counts.get("ICMP", 0),
        "arp_count": counts.get("ARP", 0),
        "total_packets": total or 0,
        "avg_packet_size": float(avg_size or 0),
        "largest_packet": int(max_size or 0),
        "smallest_packet": int(min_size or 0),
    }


def top_ips(db: Session, column, since: dt.datetime, limit: int = 5) -> list[dict]:
    rows = (
        db.query(column, func.count(Packet.id).label("cnt"))
        .filter(Packet.timestamp >= since)
        .group_by(column)
        .order_by(func.count(Packet.id).desc())
        .limit(limit)
        .all()
    )
    return [{"ip": row[0], "count": row[1]} for row in rows]


def active_connections(db: Session, since: dt.datetime) -> int:
    return (
        db.query(Packet.src_ip, Packet.dst_ip)
        .filter(Packet.timestamp >= since)
        .distinct()
        .count()
    )


def build_dashboard_snapshot(db: Session, pps: float, bps: float) -> dict:
    since = dt.datetime.utcnow() - dt.timedelta(minutes=5)
    counters = compute_live_counters(db, since)

    top_protocols_rows = (
        db.query(Packet.protocol, func.count(Packet.id))
        .filter(Packet.timestamp >= since)
        .group_by(Packet.protocol)
        .order_by(func.count(Packet.id).desc())
        .limit(6)
        .all()
    )
    top_protocols = [{"protocol": p, "count": c} for p, c in top_protocols_rows]

    latest_alerts = (
        db.query(Alert).order_by(Alert.timestamp.desc()).limit(10).all()
    )
    recent = (
        db.query(Packet).order_by(Packet.timestamp.desc()).limit(20).all()
    )

    return {
        "total_packets": counters["total_packets"],
        "packets_per_second": pps,
        "active_connections": active_connections(db, since),
        "total_bandwidth_bytes": bps,
        "top_protocols": top_protocols,
        "top_source_ips": top_ips(db, Packet.src_ip, since),
        "top_destination_ips": top_ips(db, Packet.dst_ip, since),
        "latest_alerts": [
            {
                "id": a.id,
                "timestamp": a.timestamp.isoformat(),
                "alert_type": a.alert_type,
                "severity": a.severity,
                "message": a.message,
                "source_ip": a.source_ip,
            }
            for a in latest_alerts
        ],
        "recent_packets": [
            {
                "id": p.id,
                "timestamp": p.timestamp.isoformat(),
                "src_ip": p.src_ip,
                "dst_ip": p.dst_ip,
                "protocol": p.protocol,
                "src_port": p.src_port,
                "dst_port": p.dst_port,
                "size": p.size,
            }
            for p in recent
        ],
    }


def snapshot_statistics(db: Session, pps: float, bps: float) -> Statistics:
    """Persist a point-in-time statistics snapshot for historical analytics."""
    since = dt.datetime.utcnow() - dt.timedelta(minutes=1)
    counters = compute_live_counters(db, since)
    top_src = top_ips(db, Packet.src_ip, since, limit=1)
    top_dst = top_ips(db, Packet.dst_ip, since, limit=1)

    stat = Statistics(
        tcp_count=counters["tcp_count"],
        udp_count=counters["udp_count"],
        http_count=counters["http_count"],
        dns_count=counters["dns_count"],
        icmp_count=counters["icmp_count"],
        arp_count=counters["arp_count"],
        total_packets=counters["total_packets"],
        avg_packet_size=counters["avg_packet_size"],
        largest_packet=counters["largest_packet"],
        smallest_packet=counters["smallest_packet"],
        packets_per_second=pps,
        bytes_per_second=bps,
        active_connections=active_connections(db, since),
        top_src_ip=top_src[0]["ip"] if top_src else None,
        top_dst_ip=top_dst[0]["ip"] if top_dst else None,
    )
    db.add(stat)
    db.commit()
    db.refresh(stat)
    return stat


def get_analytics(db: Session, range_key: str) -> dict:
    since = time_range_start(range_key)
    bucket = bucket_size_for_range(range_key)

    rows = (
        db.query(Statistics)
        .filter(Statistics.timestamp >= since)
        .order_by(Statistics.timestamp.asc())
        .all()
    )

    # Aggregate into fixed-size time buckets for a smooth trend line.
    trend: dict[dt.datetime, dict] = {}
    for row in rows:
        bucket_key = since + ((row.timestamp - since) // bucket) * bucket
        entry = trend.setdefault(bucket_key, {"packets": 0, "bytes": 0.0, "count": 0})
        entry["packets"] += row.total_packets
        entry["bytes"] += row.bytes_per_second
        entry["count"] += 1

    traffic_trend = [
        {
            "timestamp": ts.isoformat(),
            "packets": data["packets"],
            "avg_bytes_per_second": safe_div(data["bytes"], data["count"]),
        }
        for ts, data in sorted(trend.items())
    ]

    protocol_totals = {"TCP": 0, "UDP": 0, "HTTP": 0, "DNS": 0, "ICMP": 0, "ARP": 0}
    for row in rows:
        protocol_totals["TCP"] += row.tcp_count
        protocol_totals["UDP"] += row.udp_count
        protocol_totals["HTTP"] += row.http_count
        protocol_totals["DNS"] += row.dns_count
        protocol_totals["ICMP"] += row.icmp_count
        protocol_totals["ARP"] += row.arp_count

    protocol_distribution = [{"protocol": p, "count": c} for p, c in protocol_totals.items()]

    peak_row = max(rows, key=lambda r: r.total_packets, default=None)
    peak_time = peak_row.timestamp if peak_row else None

    top_src_counter: dict[str, int] = {}
    top_dst_counter: dict[str, int] = {}
    for row in rows:
        if row.top_src_ip:
            top_src_counter[row.top_src_ip] = top_src_counter.get(row.top_src_ip, 0) + 1
        if row.top_dst_ip:
            top_dst_counter[row.top_dst_ip] = top_dst_counter.get(row.top_dst_ip, 0) + 1

    top_source_ips = [
        {"ip": ip, "count": count}
        for ip, count in sorted(top_src_counter.items(), key=lambda x: x[1], reverse=True)[:5]
    ]
    top_destination_ips = [
        {"ip": ip, "count": count}
        for ip, count in sorted(top_dst_counter.items(), key=lambda x: x[1], reverse=True)[:5]
    ]

    return {
        "range": range_key,
        "traffic_trend": traffic_trend,
        "protocol_distribution": protocol_distribution,
        "peak_traffic_time": peak_time,
        "top_source_ips": top_source_ips,
        "top_destination_ips": top_destination_ips,
    }
