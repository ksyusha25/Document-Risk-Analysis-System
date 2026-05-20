from pydantic import BaseModel, Field

class ProcessingStageResult(BaseModel):
    text: str
    warnings: list[str] = Field(default_factory=list)
