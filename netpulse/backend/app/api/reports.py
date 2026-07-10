"""Report export endpoints (PDF and CSV)."""
from typing import Literal

from fastapi import APIRouter, Depends, Query
from fastapi.responses import Response, StreamingResponse
from sqlalchemy.orm import Session
import io

from app.database import get_db
from app.middleware.auth_middleware import get_current_user
from app.models.user import User
from app.reports.csv_generator import generate_csv_report
from app.reports.pdf_generator import generate_pdf_report

router = APIRouter(prefix="/api/reports", tags=["Reports"])


@router.get("/pdf")
async def export_pdf(
    range: Literal["1h", "24h", "7d"] = Query("24h"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    pdf_bytes = generate_pdf_report(db, range)
    filename = f"netpulse_report_{range}.pdf"
    return Response(
        content=pdf_bytes,
        media_type="application/pdf",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


@router.get("/csv")
async def export_csv(
    range: Literal["1h", "24h", "7d"] = Query("24h"),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    csv_content = generate_csv_report(db, range)
    filename = f"netpulse_report_{range}.csv"
    return StreamingResponse(
        io.StringIO(csv_content),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
