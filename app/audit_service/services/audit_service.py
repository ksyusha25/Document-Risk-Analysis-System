from sqlalchemy import select
from sqlalchemy.orm import Session

from app.audit_service.dto import AuditLogRecord, AuditRecordCreateRequest, AuditRecordUpdateRequest
from app.models.analyze_result import AnalyzeResult
from app.models.analyze_status import AnalyzeStatus
from app.models.audit_log import AuditLog
from app.models.report import Report
from app.repositories.audit_log_repository import AuditLogRepository
from app.repositories.report_repository import ReportRepository
from app.schemas.decision import DecisionReport, DecisionStatus

class AuditService:
    def __init__(
        self,
        audit_log_repository: AuditLogRepository | None = None,
        report_repository: ReportRepository | None = None,
    ) -> None:
        self._audit_repo = audit_log_repository or AuditLogRepository()
        self._report_repo = report_repository or ReportRepository()

    def create_record(self, request: AuditRecordCreateRequest) -> AuditLogRecord:
        db = request.db
        audit_log = AuditLog(
            file_name=request.file_name,
            file_hash=request.file_hash,
            sender=request.sender,
            recipient=request.recipient,
            channel_id=request.channel_id,
            status_id=self._get_status_id(db, request.status),
            result_id=self._get_result_id(db, request.result) if request.result else None,
            exception_id=request.exception_id,
            reason=request.reason,
        )
        created = self._audit_repo.create(db, audit_log)
        return self._to_record(db, created)

    def update_record(self, record_id: int, request: AuditRecordUpdateRequest) -> AuditLogRecord:
        db = request.db
        audit_log = self._audit_repo.get_by_id(db, record_id)
        if audit_log is None:
            raise ValueError(f"Запись аудита с id={record_id} не найдена")

        if request.status is not None:
            audit_log.status_id = self._get_status_id(db, request.status)
        if request.result is not None:
            audit_log.result_id = self._get_result_id(db, request.result)
        if request.reason is not None:
            audit_log.reason = request.reason
        if request.exception_id is not None:
            audit_log.exception_id = request.exception_id

        db.add(audit_log)
        db.commit()
        db.refresh(audit_log)

        if request.report is not None:
            self._save_report_only(db, record_id, request.report)

        return self._to_record(db, audit_log)

    def log_exception_bypass(self, db: Session, file_name: str, file_hash: str, sender: str, recipient: str, channel_id: int, exception_id: int) -> None:
        self.create_record(
            AuditRecordCreateRequest(
                db=db,
                file_name=file_name,
                file_hash=file_hash,
                sender=sender,
                recipient=recipient,
                channel_id=channel_id,
                status="COMPLETED",
                result="ALLOWED",
                reason="Документ разрешён по активному исключению",
                exception_id=exception_id,
            )
        )

    def get_audit_log(self, db: Session, audit_log_id: int) -> AuditLog | None:
        return self._audit_repo.get_by_id(db, audit_log_id)

    def list_audit_logs(self, db: Session, offset: int = 0, limit: int = 100) -> tuple[list[AuditLog], int]:
        return self._audit_repo.list(db, offset=offset, limit=limit), self._audit_repo.count(db)

    def _save_report_only(self, db: Session, audit_log_id: int, report: DecisionReport) -> Report:
        ml_dict = report.ml_result.model_dump()
        if isinstance(ml_dict.get("diagnostics"), dict):
            ml_dict["diagnostics"].pop("raw_response", None)
        return self._report_repo.create(
            db,
            Report(
                audit_log_id=audit_log_id,
                decision_reason=report.reason,
                rule_results=[r.model_dump() for r in report.rule_results],
                ml_result=ml_dict,
                sensitive_fragments=[f.model_dump() for f in report.sensitive_fragments],
            ),
        )

    def _to_record(self, db: Session, audit_log: AuditLog) -> AuditLogRecord:
        db.refresh(audit_log)
        return AuditLogRecord(
            id=audit_log.id,
            file_name=audit_log.file_name,
            file_hash=audit_log.file_hash,
            sender=audit_log.sender,
            recipient=audit_log.recipient,
            channel_id=audit_log.channel_id,
            status=audit_log.status.name if audit_log.status else None,
            result=audit_log.result.name if audit_log.result else None,
            reason=audit_log.reason,
            exception_id=audit_log.exception_id,
            timestamp=audit_log.timestamp,
            report_id=self._report_repo.get_by_audit_log_id(db, audit_log.id).id if self._report_repo.get_by_audit_log_id(db, audit_log.id) else None,
        )

    def _get_status_id(self, db: Session, name: str) -> int:
        return db.execute(select(AnalyzeStatus).where(AnalyzeStatus.name == name)).scalar_one().id

    def _get_result_id(self, db: Session, name: str) -> int:
        return db.execute(select(AnalyzeResult).where(AnalyzeResult.name == name)).scalar_one().id
