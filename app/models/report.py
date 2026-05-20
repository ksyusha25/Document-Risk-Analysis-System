from __future__ import annotations

from datetime import datetime
from typing import Any

from sqlalchemy import JSON, DateTime, ForeignKey, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.audit_log import AuditLog

class Report(Base):
    __tablename__ = "reports"

    id: Mapped[int] = mapped_column(primary_key=True)
    audit_log_id: Mapped[int] = mapped_column(
        ForeignKey("audit_logs.id"),
        unique=True,
        nullable=False,
    )
    decision_reason: Mapped[str] = mapped_column(Text, nullable=False)
    rule_results: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    ml_result: Mapped[dict[str, Any] | None] = mapped_column(JSON, nullable=True)
    sensitive_fragments: Mapped[list[dict[str, Any]] | None] = mapped_column(
        JSON,
        nullable=True,
    )
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )

    audit_log: Mapped[AuditLog] = relationship()
