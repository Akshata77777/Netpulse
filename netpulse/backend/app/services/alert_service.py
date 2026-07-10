"""Business logic for retrieving persisted alerts."""
from sqlalchemy.orm import Session

from app.models.alert import Alert


def list_alerts(db: Session, limit: int = 100, severity: str | None = None) -> list[Alert]:
    query = db.query(Alert)
    if severity:
        query = query.filter(Alert.severity == severity)
    return query.order_by(Alert.timestamp.desc()).limit(limit).all()
