from pydantic import BaseModel, Field

from app.schemas.decision import (
    ConsolidatedSensitiveFragment,
    DecisionDiagnostics,
    DecisionReport,
    DecisionStatus,
)
from app.schemas.document_analysis import RuleAnalysisResult
from app.schemas.ml_analysis import SensitiveFragment

class MLAnalysisDiagnosticsPublic(BaseModel):

    model: str
    inference_status: str
    error_message: str | None = None
    prompt_eval_count: int | None = None
    eval_count: int | None = None
    total_duration_ms: int | None = None
    request_duration_ms: int | None = None

class MLAnalysisResultPublic(BaseModel):

    sensitive_data_found: bool
    fragments: list[SensitiveFragment] = Field(default_factory=list)
    diagnostics: MLAnalysisDiagnosticsPublic

class DecisionReportPublic(BaseModel):

    decision: DecisionStatus
    reason: str
    rule_results: list[RuleAnalysisResult]
    ml_result: MLAnalysisResultPublic
    sensitive_fragments: list[ConsolidatedSensitiveFragment]
    diagnostics: DecisionDiagnostics

def to_public_report(report: DecisionReport) -> DecisionReportPublic:
    src = report.ml_result.diagnostics
    public_diag = MLAnalysisDiagnosticsPublic(
        model=src.model,
        inference_status=src.inference_status,
        error_message=src.error_message,
        prompt_eval_count=src.prompt_eval_count,
        eval_count=src.eval_count,
        total_duration_ms=src.total_duration_ms,
        request_duration_ms=src.request_duration_ms,
    )
    public_ml = MLAnalysisResultPublic(
        sensitive_data_found=report.ml_result.sensitive_data_found,
        fragments=report.ml_result.fragments,
        diagnostics=public_diag,
    )
    return DecisionReportPublic(
        decision=report.decision,
        reason=report.reason,
        rule_results=report.rule_results,
        ml_result=public_ml,
        sensitive_fragments=report.sensitive_fragments,
        diagnostics=report.diagnostics,
    )
