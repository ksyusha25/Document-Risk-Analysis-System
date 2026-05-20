from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict

class ReportResponse(BaseModel):

    id: int
    audit_log_id: int
    decision_reason: str
    rule_results: dict[str, Any] | list[Any] | None = None
    ml_result: dict[str, Any] | list[Any] | None = None
    sensitive_fragments: dict[str, Any] | list[Any] | None = None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class ReportListResponse(BaseModel):

    items: list[ReportResponse]
    total: int

    model_config = ConfigDict(from_attributes=True)
