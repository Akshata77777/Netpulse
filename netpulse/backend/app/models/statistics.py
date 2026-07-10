"""Statistics ORM model - periodic snapshots used for historical analytics."""
import datetime as dt

from sqlalchemy import Column, DateTime, Float, Integer, String

from app.database import Base


class Statistics(Base):
    __tablename__ = "statistics"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=dt.datetime.utcnow, nullable=False, index=True)

    tcp_count = Column(Integer, default=0, nullable=False)
    udp_count = Column(Integer, default=0, nullable=False)
    http_count = Column(Integer, default=0, nullable=False)
    dns_count = Column(Integer, default=0, nullable=False)
    icmp_count = Column(Integer, default=0, nullable=False)
    arp_count = Column(Integer, default=0, nullable=False)

    total_packets = Column(Integer, default=0, nullable=False)
    avg_packet_size = Column(Float, default=0.0, nullable=False)
    largest_packet = Column(Integer, default=0, nullable=False)
    smallest_packet = Column(Integer, default=0, nullable=False)

    packets_per_second = Column(Float, default=0.0, nullable=False)
    bytes_per_second = Column(Float, default=0.0, nullable=False)
    active_connections = Column(Integer, default=0, nullable=False)

    top_src_ip = Column(String(64), nullable=True)
    top_dst_ip = Column(String(64), nullable=True)

    def __repr__(self) -> str:
        return f"<Statistics {self.timestamp} total={self.total_packets}>"
