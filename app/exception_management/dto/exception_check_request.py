from typing import Any

from pydantic import BaseModel, Field

class ExceptionCheckRequest(BaseModel):

    sender: str = Field(min_length=1)
    recipient: str = Field(min_length=1)
    channel_id: int | None = None
    file_hash: str | None = None
    metadata: dict[str, Any] | None = None
