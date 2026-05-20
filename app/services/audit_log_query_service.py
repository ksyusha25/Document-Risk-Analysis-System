from sqlalchemy.orm import Session

from app.models.audit_log import AuditLog
from app.repositories.audit_log_repository import AuditLogRepository
from app.repositories.report_repository import ReportRepository
from app.schemas.audit_log import (
    AuditLogAdminListResponse,
    AuditLogAdminResponse,
    AuditLogDetailResponse,
    AuditLogReportSummary,
)

_MAX_PAGE_SIZE = 100

class AuditLogQueryService:

    def __init__(self) -> None:
        self._repo = AuditLogRepository()
        self._report_repo = ReportRepository()

    def list_audit_logs(
        self,
        db: Session,
        *,
        page: int = 1,
        page_size: int = 20,
        status: str | None = None,
        result: str | None = None,
        sender: str | None = None,
        recipient: str | None = None,
        file_name: str | None = None,
    ) -> AuditLogAdminListResponse:
        page_size = min(page_size, _MAX_PAGE_SIZE)
        offset = (page - 1) * page_size

        logs, total = self._repo.list_with_filters(
            db,
            status=status,
            result=result,
            sender=sender,
            recipient=recipient,
            file_name=file_name,
            offset=offset,
            limit=page_size,
        )

        items = [self._to_list_item(log) for log in logs]
        return AuditLogAdminListResponse(
            items=items,
            page=page,
            page_size=page_size,
            total=total,
        )

    def get_audit_log(self, db: Session, audit_log_id: int) -> AuditLogDetailResponse | None:
        log = self._repo.get_detail_by_id(db, audit_log_id)
        if log is None:
            return None

        report = self._report_repo.get_by_audit_log_id(db, audit_log_id)
        report_summary: AuditLogReportSummary | None = None
        if report is not None:
            report_summary = AuditLogReportSummary(
                decision_reason=report.decision_reason,
                sensitive_fragments=report.sensitive_fragments,
                rule_results=report.rule_results,
                ml_result=report.ml_result,
                created_at=report.created_at,
            )

        return AuditLogDetailResponse(
            id=log.id,
            file_name=log.file_name,
            file_hash=log.file_hash,
            sender=log.sender,
            recipient=log.recipient,
            channel=log.channel.name if log.channel else None,
            status=log.status.name,
            result=log.result.name if log.result else None,
            reason=log.reason,
            exception_id=log.exception_id,
            timestamp=log.timestamp,
            report=report_summary,
        )

    @staticmethod
    def _to_list_item(log: AuditLog) -> AuditLogAdminResponse:
        return AuditLogAdminResponse(
            id=log.id,
            file_name=log.file_name,
            file_hash=log.file_hash,
            sender=log.sender,
            recipient=log.recipient,
            channel=log.channel.name if log.channel else None,
            status=log.status.name,
            result=log.result.name if log.result else None,
            reason=log.reason,
            exception_id=log.exception_id,
            timestamp=log.timestamp,
        )
