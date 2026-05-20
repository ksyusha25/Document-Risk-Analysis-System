from typing import Any

from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

class DocumentAnalysisRequest(BaseModel):
    db: Session
    content: bytes
    file_name: str = Field(min_length=1)
    sender: str = Field(min_length=1)
    recipient: str = Field(min_length=1)
    channel_id: int
    metadata: dict[str, Any] | None = None

    model_config = {"arbitrary_types_allowed": True}
