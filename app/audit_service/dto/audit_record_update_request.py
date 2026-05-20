from typing import Any

from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.schemas.decision import DecisionReport

class AuditRecordUpdateRequest(BaseModel):
    db: Session
    status: str | None = None
    result: str | None = None
    reason: str | None = None
    exception_id: int | None = None
    report: DecisionReport | None = None
    metadata: dict[str, Any] | None = None

    model_config = {"arbitrary_types_allowed": True}
