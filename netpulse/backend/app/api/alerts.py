"""Alert listing endpoint."""
from typing import Optional

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from app.database import get_db
from app.middleware.auth_middleware import get_current_user
from app.models.user import User
from app.schemas.alert import AlertOut
from app.services.alert_service import list_alerts

router = APIRouter(prefix="/api", tags=["Alerts"])


@router.get("/alerts", response_model=list[AlertOut])
async def get_alerts(
    limit: int = Query(100, ge=1, le=1000),
    severity: Optional[str] = None,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return list_alerts(db, limit=limit, severity=severity)
