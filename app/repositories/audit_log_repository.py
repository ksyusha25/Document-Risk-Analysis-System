from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session, contains_eager

from app.models.analyze_result import AnalyzeResult
from app.models.analyze_status import AnalyzeStatus
from app.models.audit_log import AuditLog
from app.models.channel import Channel

class AuditLogRepository:
    def get_by_id(self, db: Session, audit_log_id: int) -> AuditLog | None:
        stmt = select(AuditLog).where(AuditLog.id == audit_log_id)
        return db.execute(stmt).scalar_one_or_none()

    def list(
        self,
        db: Session,
        offset: int = 0,
        limit: int = 100,
    ) -> list[AuditLog]:
        stmt = select(AuditLog).offset(offset).limit(limit)
        return list(db.execute(stmt).scalars().all())

    def count(self, db: Session) -> int:
        stmt = select(func.count(AuditLog.id))
        return db.execute(stmt).scalar_one()

    def create(self, db: Session, audit_log: AuditLog) -> AuditLog:
        db.add(audit_log)
        db.commit()
        db.refresh(audit_log)
        return audit_log

    def list_with_filters(
        self,
        db: Session,
        *,
        status: str | None = None,
        result: str | None = None,
        sender: str | None = None,
        recipient: str | None = None,
        file_name: str | None = None,
        offset: int = 0,
        limit: int = 20,
    ) -> tuple[list[AuditLog], int]:
        wheres = []
        if sender:
            wheres.append(AuditLog.sender.ilike(f"%{sender}%"))
        if recipient:
            wheres.append(AuditLog.recipient.ilike(f"%{recipient}%"))
        if file_name:
            wheres.append(AuditLog.file_name.ilike(f"%{file_name}%"))
        if status:
            wheres.append(AnalyzeStatus.name == status)
        if result:
            wheres.append(AnalyzeResult.name == result)

        count_stmt = (
            select(func.count(AuditLog.id))
            .join(AnalyzeStatus, AuditLog.status_id == AnalyzeStatus.id)
            .outerjoin(AnalyzeResult, AuditLog.result_id == AnalyzeResult.id)
        )
        if wheres:
            count_stmt = count_stmt.where(*wheres)
        total = db.execute(count_stmt).scalar_one()

        stmt = (
            select(AuditLog)
            .join(AnalyzeStatus, AuditLog.status_id == AnalyzeStatus.id)
            .outerjoin(AnalyzeResult, AuditLog.result_id == AnalyzeResult.id)
            .outerjoin(Channel, AuditLog.channel_id == Channel.id)
            .options(
                contains_eager(AuditLog.status),
                contains_eager(AuditLog.result),
                contains_eager(AuditLog.channel),
            )
        )
        if wheres:
            stmt = stmt.where(*wheres)
        stmt = stmt.order_by(AuditLog.timestamp.desc()).offset(offset).limit(limit)

        items = list(db.execute(stmt).scalars().unique().all())
        return items, total

    def get_detail_by_id(self, db: Session, audit_log_id: int) -> AuditLog | None:
        stmt = (
            select(AuditLog)
            .outerjoin(AnalyzeStatus, AuditLog.status_id == AnalyzeStatus.id)
            .outerjoin(AnalyzeResult, AuditLog.result_id == AnalyzeResult.id)
            .outerjoin(Channel, AuditLog.channel_id == Channel.id)
            .options(
                contains_eager(AuditLog.status),
                contains_eager(AuditLog.result),
                contains_eager(AuditLog.channel),
            )
            .where(AuditLog.id == audit_log_id)
        )
        return db.execute(stmt).scalar_one_or_none()
