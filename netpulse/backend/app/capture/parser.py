"""
Decodes raw Scapy packets into lightweight metadata dictionaries.
No payload data is ever extracted or stored - metadata only.
"""
import datetime as dt
from typing import Optional

from scapy.layers.inet import ICMP, IP, TCP, UDP
from scapy.layers.l2 import ARP
from scapy.layers.dns import DNS
from scapy.packet import Packet as ScapyPacket

HTTP_PORTS = {80, 8080, 8000, 443}


def _tcp_flags_to_str(flags) -> str:
    """Convert scapy TCP flags (FlagValue) into a compact human-readable string."""
    try:
        return str(flags)
    except Exception:
        return ""


def parse_packet(pkt: ScapyPacket) -> Optional[dict]:
    """
    Extract metadata (timestamp, IPs, ports, protocol, size, TTL, flags) from a packet.
    Returns None if the packet does not contain a supported protocol.
    """
    timestamp = dt.datetime.utcnow()
    size = len(pkt)

    # ARP has no IP layer
    if pkt.haslayer(ARP):
        arp = pkt[ARP]
        return {
            "timestamp": timestamp,
            "src_ip": arp.psrc,
            "dst_ip": arp.pdst,
            "protocol": "ARP",
            "src_port": None,
            "dst_port": None,
            "size": size,
            "ttl": None,
            "tcp_flags": None,
        }

    if not pkt.haslayer(IP):
        return None

    ip_layer = pkt[IP]
    src_ip = ip_layer.src
    dst_ip = ip_layer.dst
    ttl = ip_layer.ttl

    if pkt.haslayer(TCP):
        tcp = pkt[TCP]
        protocol = "TCP"
        if pkt.haslayer(DNS) or tcp.sport in HTTP_PORTS or tcp.dport in HTTP_PORTS:
            protocol = "HTTP" if (tcp.sport in HTTP_PORTS or tcp.dport in HTTP_PORTS) else "TCP"
        return {
            "timestamp": timestamp,
            "src_ip": src_ip,
            "dst_ip": dst_ip,
            "protocol": protocol,
            "src_port": int(tcp.sport),
            "dst_port": int(tcp.dport),
            "size": size,
            "ttl": ttl,
            "tcp_flags": _tcp_flags_to_str(tcp.flags),
        }

    if pkt.haslayer(UDP):
        udp = pkt[UDP]
        protocol = "DNS" if pkt.haslayer(DNS) or udp.sport == 53 or udp.dport == 53 else "UDP"
        return {
            "timestamp": timestamp,
            "src_ip": src_ip,
            "dst_ip": dst_ip,
            "protocol": protocol,
            "src_port": int(udp.sport),
            "dst_port": int(udp.dport),
            "size": size,
            "ttl": ttl,
            "tcp_flags": None,
        }

    if pkt.haslayer(ICMP):
        return {
            "timestamp": timestamp,
            "src_ip": src_ip,
            "dst_ip": dst_ip,
            "protocol": "ICMP",
            "src_port": None,
            "dst_port": None,
            "size": size,
            "ttl": ttl,
            "tcp_flags": None,
        }

    return {
        "timestamp": timestamp,
        "src_ip": src_ip,
        "dst_ip": dst_ip,
        "protocol": "OTHER",
        "src_port": None,
        "dst_port": None,
        "size": size,
        "ttl": ttl,
        "tcp_flags": None,
    }
