from typing import Any

from pydantic import BaseModel, Field

class ParsedDocument(BaseModel):
    text: str
    file_name: str
    file_extension: str
    warnings: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] | None = None
