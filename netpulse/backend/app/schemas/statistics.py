"""Pydantic schemas for traffic statistics and analytics."""
import datetime as dt
from typing import Optional

from pydantic import BaseModel


class StatisticsOut(BaseModel):
    id: int
    timestamp: dt.datetime
    tcp_count: int
    udp_count: int
    http_count: int
    dns_count: int
    icmp_count: int
    arp_count: int
    total_packets: int
    avg_packet_size: float
    largest_packet: int
    smallest_packet: int
    packets_per_second: float
    bytes_per_second: float
    active_connections: int
    top_src_ip: Optional[str] = None
    top_dst_ip: Optional[str] = None

    class Config:
        from_attributes = True


class TopIP(BaseModel):
    ip: str
    count: int


class ProtocolDistribution(BaseModel):
    protocol: str
    count: int


class AnalyticsResponse(BaseModel):
    range: str
    traffic_trend: list[dict]
    protocol_distribution: list[ProtocolDistribution]
    peak_traffic_time: Optional[dt.datetime] = None
    top_source_ips: list[TopIP]
    top_destination_ips: list[TopIP]


class DashboardResponse(BaseModel):
    total_packets: int
    packets_per_second: float
    active_connections: int
    total_bandwidth_bytes: float
    top_protocols: list[ProtocolDistribution]
    top_source_ips: list[TopIP]
    top_destination_ips: list[TopIP]
    latest_alerts: list[dict]
    recent_packets: list[dict]
