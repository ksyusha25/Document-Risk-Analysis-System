from sqlalchemy.orm import Session

from app.models.report import Report
from app.repositories.report_repository import ReportRepository

class ReportService:
    def __init__(self, report_repository: ReportRepository | None = None) -> None:
        self.report_repository = report_repository or ReportRepository()

    def get_report(self, db: Session, report_id: int) -> Report | None:
        return self.report_repository.get_by_id(db, report_id)

    def get_report_by_audit_log_id(
        self,
        db: Session,
        audit_log_id: int,
    ) -> Report | None:
        return self.report_repository.get_by_audit_log_id(db, audit_log_id)

    def list_reports(
        self,
        db: Session,
        offset: int = 0,
        limit: int = 100,
    ) -> tuple[list[Report], int]:
        items = self.report_repository.list(db, offset=offset, limit=limit)
        total = self.report_repository.count(db)
        return items, total

    def create_report(self, db: Session, report: Report) -> Report:
        return self.report_repository.create(db, report)
