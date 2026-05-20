from pydantic import BaseModel, Field

class SensitiveFragment(BaseModel):

    text: str
    category: str | None = None
    source: str
    start_position: int | None = None
    end_position: int | None = None
    reason: str | None = None

class MLAnalysisDiagnostics(BaseModel):

    model: str
    inference_status: str
    raw_response: str | None = None
    error_message: str | None = None
    prompt_eval_count: int | None = None
    eval_count: int | None = None
    total_duration_ms: int | None = None
    request_duration_ms: int | None = None

class MLAnalysisResult(BaseModel):

    sensitive_data_found: bool
    fragments: list[SensitiveFragment] = Field(default_factory=list)
    diagnostics: MLAnalysisDiagnostics
