"""Live traffic statistics endpoint."""
import datetime as dt

from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.alerts.engine import alert_engine
from app.database import get_db
from app.middleware.auth_middleware import get_current_user
from app.models.packet import Packet
from app.models.user import User
from app.services.statistics_service import active_connections, compute_live_counters

router = APIRouter(prefix="/api", tags=["Statistics"])


@router.get("/statistics")
async def get_statistics(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    since = dt.datetime.utcnow() - dt.timedelta(minutes=5)
    counters = compute_live_counters(db, since)
    return {
        **counters,
        "packets_per_second": alert_engine.current_pps(),
        "bytes_per_second": alert_engine.current_bps(),
        "active_connections": active_connections(db, since),
    }
