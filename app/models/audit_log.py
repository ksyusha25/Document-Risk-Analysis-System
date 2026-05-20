from __future__ import annotations

from datetime import datetime

from sqlalchemy import DateTime, ForeignKey, String, Text, func
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.models.analyze_result import AnalyzeResult
from app.models.analyze_status import AnalyzeStatus
from app.models.channel import Channel
from app.models.exception import ExceptionRule

class AuditLog(Base):
    __tablename__ = "audit_logs"

    id: Mapped[int] = mapped_column(primary_key=True)
    exception_id: Mapped[int | None] = mapped_column(
        ForeignKey("exceptions.id"),
        nullable=True,
    )
    channel_id: Mapped[int] = mapped_column(ForeignKey("channels.id"), nullable=False)
    status_id: Mapped[int] = mapped_column(
        ForeignKey("analyze_statuses.id"),
        nullable=False,
    )
    result_id: Mapped[int | None] = mapped_column(
        ForeignKey("analyze_results.id"),
        nullable=True,
    )
    timestamp: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=func.now(),
    )
    file_name: Mapped[str] = mapped_column(String(255), nullable=False)
    file_hash: Mapped[str] = mapped_column(String(255), nullable=False)
    sender: Mapped[str] = mapped_column(String(255), nullable=False)
    recipient: Mapped[str] = mapped_column(String(255), nullable=False)
    reason: Mapped[str | None] = mapped_column(Text, nullable=True)

    exception: Mapped[ExceptionRule | None] = relationship()
    channel: Mapped[Channel] = relationship()
    status: Mapped[AnalyzeStatus] = relationship()
    result: Mapped[AnalyzeResult | None] = relationship()
