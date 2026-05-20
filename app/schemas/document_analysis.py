from pydantic import BaseModel, Field

from app.schemas.ml_analysis import MLAnalysisResult, SensitiveFragment as SensitiveFragment
from app.document_processing.dto import ProcessedDocument as ProcessedDocument

class DocumentAnalysisResponse(BaseModel):

    audit_log_id: int
    result: str
    status: str
    reason: str | None = None
    report_id: int | None = None

class RuleAnalysisResult(BaseModel):

    rule_name: str
    category: str
    matched: bool
    match_reason: str | None = None
    fragments: list[SensitiveFragment] = Field(default_factory=list)

class FullAnalysisResult(BaseModel):

    rule_results: list[RuleAnalysisResult] = Field(default_factory=list)
    ml_result: MLAnalysisResult | None = None
    sensitive_fragments: list[SensitiveFragment] = Field(default_factory=list)

class AnalysisDecision(BaseModel):

    decision: str
    reason: str | None = None
