from typing import List
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session
from mysite.database.db import get_db
from mysite.database.models import UserReport, ReportStatus
from mysite.database.schema import UserReportSchema, UserReportCreateSchema
from mysite.api.crud_helpers import get_or_404, create_item, delete_item

report_router = APIRouter(prefix="/report", tags=["UserReport"])


@report_router.post("/", response_model=UserReportSchema)
async def create_report(payload: UserReportCreateSchema, db: Session = Depends(get_db)):
    return create_item(db, UserReport, payload)


@report_router.get("/", response_model=List[UserReportSchema])
async def list_reports(db: Session = Depends(get_db)):
    return db.query(UserReport).order_by(UserReport.created_at.desc()).all()


@report_router.patch("/{report_id}/status", response_model=dict)
async def update_report_status(
    report_id: int,
    status: ReportStatus,
    db: Session = Depends(get_db),
):
    report = get_or_404(db, UserReport, report_id, "UserReport")
    report.status = status
    db.commit()
    return {"message": f"Status updated to {status.value}"}


@report_router.delete("/{report_id}", response_model=dict)
async def delete_report(report_id: int, db: Session = Depends(get_db)):
    return delete_item(db, UserReport, report_id, "UserReport")
