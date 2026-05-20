from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.report import ReportListResponse, ReportResponse
from app.services.report_service import ReportService

router = APIRouter(prefix="/reports", tags=["reports"])

@router.get("", response_model=ReportListResponse)
def list_reports(
    db: Annotated[Session, Depends(get_db)],
    offset: int = 0,
    limit: int = 100,
) -> ReportListResponse:
    service = ReportService()
    items, total = service.list_reports(db, offset=offset, limit=limit)
    return ReportListResponse(items=items, total=total)

@router.get("/{report_id}", response_model=ReportResponse)
def get_report(
    report_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> ReportResponse:
    service = ReportService()
    report = service.get_report(db, report_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Отчет не найден")
    return ReportResponse.model_validate(report)

@router.get("/by-audit-log/{audit_log_id}", response_model=ReportResponse)
def get_report_by_audit_log_id(
    audit_log_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> ReportResponse:
    service = ReportService()
    report = service.get_report_by_audit_log_id(db, audit_log_id)
    if report is None:
        raise HTTPException(status_code=404, detail="Отчет по записи аудита не найден")
    return ReportResponse.model_validate(report)
