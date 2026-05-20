from datetime import datetime

from pydantic import BaseModel

class AuditLogRecord(BaseModel):
    id: int
    file_name: str
    file_hash: str
    sender: str
    recipient: str
    channel_id: int
    status: str | None
    result: str | None
    reason: str | None
    exception_id: int | None
    timestamp: datetime
    report_id: int | None = None
