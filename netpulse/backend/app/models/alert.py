"""Alert ORM model - stores generated traffic anomaly alerts."""
import datetime as dt

from sqlalchemy import Column, DateTime, Index, Integer, String

from app.database import Base


class Alert(Base):
    __tablename__ = "alerts"

    id = Column(Integer, primary_key=True, index=True)
    timestamp = Column(DateTime, default=dt.datetime.utcnow, nullable=False, index=True)

    alert_type = Column(String(64), nullable=False, index=True)
    severity = Column(String(16), nullable=False, default="medium")  # low / medium / high / critical
    message = Column(String(512), nullable=False)
    source_ip = Column(String(64), nullable=True, index=True)

    __table_args__ = (
        Index("ix_alerts_type_timestamp", "alert_type", "timestamp"),
    )

    def __repr__(self) -> str:
        return f"<Alert {self.alert_type} severity={self.severity}>"
