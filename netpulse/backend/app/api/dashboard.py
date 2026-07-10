"""Dashboard summary endpoint."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.alerts.engine import alert_engine
from app.database import get_db
from app.middleware.auth_middleware import get_current_user
from app.models.user import User
from app.schemas.statistics import DashboardResponse
from app.services.statistics_service import build_dashboard_snapshot

router = APIRouter(prefix="/api", tags=["Dashboard"])


@router.get("/dashboard", response_model=DashboardResponse)
async def get_dashboard(db: Session = Depends(get_db), current_user: User = Depends(get_current_user)):
    pps = alert_engine.current_pps()
    bps = alert_engine.current_bps()
    snapshot = build_dashboard_snapshot(db, pps, bps)
    return snapshot
