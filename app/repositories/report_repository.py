from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.report import Report

class ReportRepository:
    def get_by_id(self, db: Session, report_id: int) -> Report | None:
        stmt = select(Report).where(Report.id == report_id)
        return db.execute(stmt).scalar_one_or_none()

    def get_by_audit_log_id(self, db: Session, audit_log_id: int) -> Report | None:
        stmt = select(Report).where(Report.audit_log_id == audit_log_id)
        return db.execute(stmt).scalar_one_or_none()

    def list(self, db: Session, offset: int = 0, limit: int = 100) -> list[Report]:
        stmt = select(Report).offset(offset).limit(limit)
        return list(db.execute(stmt).scalars().all())

    def count(self, db: Session) -> int:
        stmt = select(func.count(Report.id))
        return db.execute(stmt).scalar_one()

    def create(self, db: Session, report: Report) -> Report:
        db.add(report)
        db.commit()
        db.refresh(report)
        return report
