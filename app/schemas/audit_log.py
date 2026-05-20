from datetime import datetime
from typing import Any

from pydantic import BaseModel, ConfigDict

class AuditLogResponse(BaseModel):

    id: int
    exception_id: int | None = None
    channel_id: int
    status_id: int
    result_id: int | None = None
    timestamp: datetime
    file_name: str
    file_hash: str
    sender: str
    recipient: str
    reason: str | None = None

    model_config = ConfigDict(from_attributes=True)

class AuditLogListResponse(BaseModel):

    items: list[AuditLogResponse]
    total: int

    model_config = ConfigDict(from_attributes=True)

class AuditLogAdminResponse(BaseModel):

    id: int
    file_name: str
    file_hash: str
    sender: str
    recipient: str
    channel: str | None
    status: str
    result: str | None
    reason: str | None
    exception_id: int | None
    timestamp: datetime

class AuditLogAdminListResponse(BaseModel):

    items: list[AuditLogAdminResponse]
    page: int
    page_size: int
    total: int

class AuditLogReportSummary(BaseModel):

    decision_reason: str
    sensitive_fragments: list[Any] | None = None
    rule_results: list[Any] | None = None
    ml_result: dict[str, Any] | None = None
    created_at: datetime

class AuditLogDetailResponse(BaseModel):

    id: int
    file_name: str
    file_hash: str
    sender: str
    recipient: str
    channel: str | None
    status: str
    result: str | None
    reason: str | None
    exception_id: int | None
    timestamp: datetime
    report: AuditLogReportSummary | None = None
