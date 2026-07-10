"""Historical analytics endpoint (1h / 24h / 7d ranges)."""
from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session
from typing import Literal

from app.database import get_db
from app.middleware.auth_middleware import get_current_user
from app.models.user import User
from app.schemas.statistics import AnalyticsResponse
from app.services.statistics_service import get_analytics

router = APIRouter(prefix="/api", tags=["Analytics"])


@router.get("/analytics", response_model=AnalyticsResponse)
async def analytics_endpoint(
    range: Literal["1h", "24h", "7d"] = Query("1h"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return get_analytics(db, range)
