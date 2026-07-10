"""Pydantic schemas for alerts."""
import datetime as dt
from typing import Optional

from pydantic import BaseModel


class AlertOut(BaseModel):
    id: int
    timestamp: dt.datetime
    alert_type: str
    severity: str
    message: str
    source_ip: Optional[str] = None

    class Config:
        from_attributes = True


class AlertCreate(BaseModel):
    alert_type: str
    severity: str = "medium"
    message: str
    source_ip: Optional[str] = None
