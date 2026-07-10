"""
Declarative alert rule thresholds pulled from configuration.
Each rule function receives current in-memory traffic counters and
returns an alert dict (or None if the condition is not met).
"""
from typing import Optional

from app.config import settings


def check_bandwidth(bytes_per_second: float) -> Optional[dict]:
    if bytes_per_second > settings.ALERT_BANDWIDTH_BPS:
        return {
            "alert_type": "high_bandwidth",
            "severity": "high",
            "message": f"High bandwidth usage detected: {bytes_per_second / 1_000_000:.2f} MB/s",
        }
    return None


def check_packets_per_second(pps: float) -> Optional[dict]:
    if pps > settings.ALERT_PPS_THRESHOLD:
        return {
            "alert_type": "excessive_pps",
            "severity": "high",
            "message": f"Excessive packet rate detected: {pps:.0f} packets/sec",
        }
    return None


def check_dns_flood(dns_count_per_min: int) -> Optional[dict]:
    if dns_count_per_min > settings.ALERT_DNS_REQUESTS_PER_MIN:
        return {
            "alert_type": "dns_flood",
            "severity": "medium",
            "message": f"Too many DNS requests: {dns_count_per_min} requests/min",
        }
    return None


def check_large_packet(size: int, src_ip: str) -> Optional[dict]:
    if size > settings.ALERT_LARGE_PACKET_BYTES:
        return {
            "alert_type": "large_packet",
            "severity": "low",
            "message": f"Large packet detected ({size} bytes) from {src_ip}",
            "source_ip": src_ip,
        }
    return None


def check_icmp_flood(icmp_count_per_min: int) -> Optional[dict]:
    if icmp_count_per_min > settings.ALERT_ICMP_PER_MIN:
        return {
            "alert_type": "icmp_flood",
            "severity": "medium",
            "message": f"Excessive ICMP traffic detected: {icmp_count_per_min} packets/min",
        }
    return None


def check_connections_per_ip(ip: str, connection_count: int) -> Optional[dict]:
    if connection_count > settings.ALERT_CONNECTIONS_PER_IP:
        return {
            "alert_type": "too_many_connections",
            "severity": "critical",
            "message": f"IP {ip} opened {connection_count} connections (possible scan/DoS)",
            "source_ip": ip,
        }
    return None
