"""Packet ORM model - stores metadata only, never raw payloads."""
import datetime as dt

from sqlalchemy import Column, DateTime, Index, Integer, String

from app.database import Base


class Packet(Base):
    __tablename__ = "packets"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=dt.datetime.utcnow, nullable=False, index=True)

    src_ip = Column(String(64), index=True, nullable=False)
    dst_ip = Column(String(64), index=True, nullable=False)
    protocol = Column(String(16), index=True, nullable=False)  # TCP / UDP / HTTP / DNS / ICMP / ARP

    src_port = Column(Integer, nullable=True)
    dst_port = Column(Integer, nullable=True)

    size = Column(Integer, nullable=False, default=0)
    ttl = Column(Integer, nullable=True)
    tcp_flags = Column(String(16), nullable=True)

    __table_args__ = (
        Index("ix_packets_src_dst", "src_ip", "dst_ip"),
        Index("ix_packets_protocol_timestamp", "protocol", "timestamp"),
    )

    def __repr__(self) -> str:
        return f"<Packet {self.protocol} {self.src_ip}:{self.src_port} -> {self.dst_ip}:{self.dst_port}>"
