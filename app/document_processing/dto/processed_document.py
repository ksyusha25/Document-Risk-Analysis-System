from pydantic import BaseModel, Field

class ProcessedDocument(BaseModel):
    normalized_text: str
    compact_text: str
    lines: list[str]
    warnings: list[str] = Field(default_factory=list)
