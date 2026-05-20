from enum import Enum

from pydantic import BaseModel, Field

from app.schemas.document_analysis import RuleAnalysisResult
from app.schemas.ml_analysis import MLAnalysisResult

class DecisionStatus(str, Enum):

    ALLOW = "ALLOW"
    DENY = "DENY"

class AnalysisResult(BaseModel):

    rule_results: list[RuleAnalysisResult]
    ml_result: MLAnalysisResult

class ConsolidatedSensitiveFragment(BaseModel):

    text: str
    category: str | None = None
    source: str
    start_position: int | None = None
    end_position: int | None = None

class DecisionDiagnostics(BaseModel):

    total_rule_matches: int
    ml_fragments_count: int
    total_fragments: int
    ml_analysis_success: bool
    notes: list[str] = Field(default_factory=list)

class DecisionReport(BaseModel):

    decision: DecisionStatus
    reason: str
    rule_results: list[RuleAnalysisResult]
    ml_result: MLAnalysisResult
    sensitive_fragments: list[ConsolidatedSensitiveFragment]
    diagnostics: DecisionDiagnostics
