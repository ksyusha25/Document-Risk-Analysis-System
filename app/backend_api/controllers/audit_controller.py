from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.backend_api.dependencies.auth import get_db, require_admin
from app.backend_api.dto.audit_log import AuditLogDetailResponse, AuditLogListResponse
from app.models.user import User
from app.services.audit_log_query_service import AuditLogQueryService

class AuditController:

    def __init__(self, audit_log_query_service: AuditLogQueryService | None = None) -> None:
        self._query_service = audit_log_query_service or AuditLogQueryService()
        self._router = APIRouter(prefix="/admin/audit-logs", tags=["audit-logs"])
        self._setup_routes()

    def get_router(self) -> APIRouter:
        return self._router

    def _setup_routes(self) -> None:
        self._router.add_api_route(
            "",
            self.list_audit_logs,
            methods=["GET"],
            response_model=AuditLogListResponse,
        )
        self._router.add_api_route(
            "/{audit_log_id}",
            self.get_audit_log,
            methods=["GET"],
            response_model=AuditLogDetailResponse,
        )

    def list_audit_logs(
        self,
        db: Annotated[Session, Depends(get_db)],
        _admin: Annotated[User, Depends(require_admin)],
        page: int = Query(default=1, ge=1),
        page_size: int = Query(default=20, ge=1, le=100),
        status: str | None = Query(default=None),
        result: str | None = Query(default=None),
        sender: str | None = Query(default=None),
        recipient: str | None = Query(default=None),
        file_name: str | None = Query(default=None),
    ) -> AuditLogListResponse:
        return self._query_service.list_audit_logs(
            db,
            page=page,
            page_size=page_size,
            status=status,
            result=result,
            sender=sender,
            recipient=recipient,
            file_name=file_name,
        )

    def get_audit_log(
        self,
        audit_log_id: int,
        db: Annotated[Session, Depends(get_db)],
        _admin: Annotated[User, Depends(require_admin)],
    ) -> AuditLogDetailResponse:
        detail = self._query_service.get_audit_log(db, audit_log_id)
        if detail is None:
            raise HTTPException(status_code=404, detail="Запись журнала аудита не найдена")
        return detail
