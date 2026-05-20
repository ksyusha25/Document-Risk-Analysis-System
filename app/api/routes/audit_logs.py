from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.audit_log import AuditLogListResponse, AuditLogResponse
from app.services.audit_service import AuditService

router = APIRouter(prefix="/audit-logs", tags=["audit-logs"])

@router.get("", response_model=AuditLogListResponse)
def list_audit_logs(
    db: Annotated[Session, Depends(get_db)],
    offset: int = 0,
    limit: int = 100,
) -> AuditLogListResponse:
    service = AuditService()
    items, total = service.list_audit_logs(db, offset=offset, limit=limit)
    return AuditLogListResponse(items=items, total=total)

@router.get("/{audit_log_id}", response_model=AuditLogResponse)
def get_audit_log(
    audit_log_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> AuditLogResponse:
    service = AuditService()
    audit_log = service.get_audit_log(db, audit_log_id)
    if audit_log is None:
        raise HTTPException(status_code=404, detail="Запись журнала аудита не найдена")
    return AuditLogResponse.model_validate(audit_log)
