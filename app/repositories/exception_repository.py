from __future__ import annotations

from datetime import datetime, timezone

from sqlalchemy import func, or_, select
from sqlalchemy.orm import Session

from app.models.exception import ExceptionRule

class ExceptionRepository:
    def get_by_id(self, db: Session, exception_id: int) -> ExceptionRule | None:
        stmt = select(ExceptionRule).where(ExceptionRule.id == exception_id)
        return db.execute(stmt).scalar_one_or_none()

    def list(
        self,
        db: Session,
        offset: int = 0,
        limit: int = 100,
    ) -> list[ExceptionRule]:
        stmt = select(ExceptionRule).offset(offset).limit(limit)
        return list(db.execute(stmt).scalars().all())

    def count(self, db: Session) -> int:
        stmt = select(func.count(ExceptionRule.id))
        return db.execute(stmt).scalar_one()

    def find_applicable(
        self,
        db: Session,
        *,
        sender: str,
        recipient: str,
        channel_id: int,
    ) -> ExceptionRule | None:
        now = datetime.now(timezone.utc)
        stmt = (
            select(ExceptionRule)
            .where(ExceptionRule.is_active == True)
            .where(
                or_(ExceptionRule.expires_at == None, ExceptionRule.expires_at > now)
            )
            .where(
                or_(ExceptionRule.channel_id == None, ExceptionRule.channel_id == channel_id)
            )
            .where(ExceptionRule.value.in_([sender, recipient]))
            .limit(1)
        )
        return db.execute(stmt).scalar_one_or_none()

    def find_active_candidates(
        self,
        db: Session,
        *,
        channel_id: int | None,
    ) -> list[ExceptionRule]:
        now = datetime.now(timezone.utc)
        stmt = (
            select(ExceptionRule)
            .where(ExceptionRule.is_active == True)
            .where(or_(ExceptionRule.expires_at == None, ExceptionRule.expires_at > now))
            .where(or_(ExceptionRule.channel_id == None, ExceptionRule.channel_id == channel_id))
            .order_by(ExceptionRule.id.asc())
        )
        return list(db.execute(stmt).scalars().all())
    def create(self, db: Session, exception_item: ExceptionRule) -> ExceptionRule:
        db.add(exception_item)
        db.commit()
        db.refresh(exception_item)
        return exception_item

    def update(self, db: Session, exception_item: ExceptionRule) -> ExceptionRule:
        db.add(exception_item)
        db.commit()
        db.refresh(exception_item)
        return exception_item

    def delete(self, db: Session, exception_item: ExceptionRule) -> None:
        db.delete(exception_item)
        db.commit()
