"""Business logic for storing and querying captured packet metadata."""
from sqlalchemy import asc, desc
from sqlalchemy.orm import Session

from app.models.packet import Packet
from app.schemas.packet import PacketSearchParams


def save_packet(db: Session, metadata: dict) -> Packet:
    packet = Packet(**metadata)
    db.add(packet)
    db.commit()
    db.refresh(packet)
    return packet


SORTABLE_FIELDS = {
    "timestamp": Packet.timestamp,
    "src_ip": Packet.src_ip,
    "dst_ip": Packet.dst_ip,
    "protocol": Packet.protocol,
    "size": Packet.size,
    "src_port": Packet.src_port,
    "dst_port": Packet.dst_port,
}


def search_packets(db: Session, params: PacketSearchParams) -> tuple[int, list[Packet]]:
    query = db.query(Packet)

    if params.src_ip:
        query = query.filter(Packet.src_ip.ilike(f"%{params.src_ip}%"))
    if params.dst_ip:
        query = query.filter(Packet.dst_ip.ilike(f"%{params.dst_ip}%"))
    if params.protocol:
        query = query.filter(Packet.protocol == params.protocol.upper())
    if params.src_port:
        query = query.filter(Packet.src_port == params.src_port)
    if params.dst_port:
        query = query.filter(Packet.dst_port == params.dst_port)
    if params.min_size is not None:
        query = query.filter(Packet.size >= params.min_size)
    if params.max_size is not None:
        query = query.filter(Packet.size <= params.max_size)
    if params.start_time:
        query = query.filter(Packet.timestamp >= params.start_time)
    if params.end_time:
        query = query.filter(Packet.timestamp <= params.end_time)

    total = query.count()

    sort_column = SORTABLE_FIELDS.get(params.sort_by, Packet.timestamp)
    order_fn = desc if params.sort_order.lower() == "desc" else asc
    query = query.order_by(order_fn(sort_column))

    offset = (params.page - 1) * params.page_size
    items = query.offset(offset).limit(params.page_size).all()

    return total, items


def recent_packets(db: Session, limit: int = 25) -> list[Packet]:
    return db.query(Packet).order_by(desc(Packet.timestamp)).limit(limit).all()
