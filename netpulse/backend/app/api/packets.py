"""Packet listing and search endpoints."""
import datetime as dt
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.middleware.auth_middleware import get_current_user
from app.models.user import User
from app.schemas.packet import PacketOut, PacketSearchParams, PacketSearchResult
from app.services.packet_service import recent_packets, search_packets

router = APIRouter(prefix="/api", tags=["Packets"])


@router.get("/packets", response_model=list[PacketOut])
async def get_packets(
    limit: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return recent_packets(db, limit=limit)


@router.get("/packets/search", response_model=PacketSearchResult)
async def search_packets_endpoint(
    src_ip: Optional[str] = None,
    dst_ip: Optional[str] = None,
    protocol: Optional[str] = None,
    src_port: Optional[int] = None,
    dst_port: Optional[int] = None,
    min_size: Optional[int] = None,
    max_size: Optional[int] = None,
    start_time: Optional[dt.datetime] = None,
    end_time: Optional[dt.datetime] = None,
    sort_by: str = "timestamp",
    sort_order: str = "desc",
    page: int = Query(1, ge=1),
    page_size: int = Query(50, ge=1, le=500),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    params = PacketSearchParams(
        src_ip=src_ip, dst_ip=dst_ip, protocol=protocol,
        src_port=src_port, dst_port=dst_port,
        min_size=min_size, max_size=max_size,
        start_time=start_time, end_time=end_time,
        sort_by=sort_by, sort_order=sort_order,
        page=page, page_size=page_size,
    )
    total, items = search_packets(db, params)
    return PacketSearchResult(total=total, page=page, page_size=page_size, items=items)
