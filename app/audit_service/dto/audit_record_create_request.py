from typing import Any

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

class AuditRecordCreateRequest(BaseModel):
    db: Session
    file_name: str = Field(min_length=1)
    file_hash: str = Field(min_length=1)
    sender: str = Field(min_length=1)
    recipient: str = Field(min_length=1)
    channel_id: int
    status: str
    result: str | None = None
    reason: str | None = None
    exception_id: int | None = None
    metadata: dict[str, Any] | None = None

    model_config = {"arbitrary_types_allowed": True}
