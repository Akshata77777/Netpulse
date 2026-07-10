"""Pydantic schemas for packet metadata and search."""
import datetime as dt
from typing import Optional

from pydantic import BaseModel


class PacketOut(BaseModel):
    id: int
    timestamp: dt.datetime
    src_ip: str
    dst_ip: str
    protocol: str
    src_port: Optional[int] = None
    dst_port: Optional[int] = None
    size: int
    ttl: Optional[int] = None
    tcp_flags: Optional[str] = None

    class Config:
        from_attributes = True


class PacketSearchParams(BaseModel):
    src_ip: Optional[str] = None
    dst_ip: Optional[str] = None
    protocol: Optional[str] = None
    src_port: Optional[int] = None
    dst_port: Optional[int] = None
    min_size: Optional[int] = None
    max_size: Optional[int] = None
    start_time: Optional[dt.datetime] = None
    end_time: Optional[dt.datetime] = None
    sort_by: str = "timestamp"
    sort_order: str = "desc"
    page: int = 1
    page_size: int = 50


class PacketSearchResult(BaseModel):
    total: int
    page: int
    page_size: int
    items: list[PacketOut]
