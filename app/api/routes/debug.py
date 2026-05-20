import asyncio
from typing import Any

from fastapi import APIRouter, File, HTTPException, UploadFile
from pydantic import BaseModel, Field

from app.core.config import settings
from app.schemas.decision import AnalysisResult, DecisionReport
from app.schemas.document_analysis import ProcessedDocument, RuleAnalysisResult
from app.schemas.ml_analysis import MLAnalysisDiagnostics, MLAnalysisResult
from app.services.decision_service import DecisionService
from app.services.document_parser_service import DocumentParserService
from app.services.document_processing_service import DocumentProcessingService
from app.services.ml_analysis_service import MLAnalysisService
from app.services.rule_based_analysis_service import RuleBasedDetectionService

router = APIRouter(prefix="/debug", tags=["debug"])

class _ParseDebugResponse(BaseModel):
    file_name: str
    text: str
    text_length: int

@router.post("/parse", response_model=_ParseDebugResponse)
async def debug_parse_document(
    file: UploadFile = File(...),
) -> _ParseDebugResponse:
    content = await file.read()
    filename = file.filename or ""
    service = DocumentParserService()
    try:
        parsed_document = service.parse(filename, content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    return _ParseDebugResponse(
        file_name=filename,
        text=parsed_document.text,
        text_length=len(parsed_document.text),
    )

@router.post("/process", response_model=ProcessedDocument)
async def debug_process_document(
    file: UploadFile = File(...),
) -> ProcessedDocument:
    content = await file.read()
    filename = file.filename or ""
    parser = DocumentParserService()
    try:
        parsed_document = parser.parse(filename, content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    processor = DocumentProcessingService()
    try:
        return processor.process(parsed_document)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

@router.post("/rule-analysis", response_model=list[RuleAnalysisResult])
async def debug_rule_analysis(
    file: UploadFile = File(...),
) -> list[RuleAnalysisResult]:
    content = await file.read()
    filename = file.filename or ""
    parser = DocumentParserService()
    try:
        parsed_document = parser.parse(filename, content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    processor = DocumentProcessingService()
    try:
        processed = processor.process(parsed_document)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    service = RuleBasedDetectionService()
    return service.analyze(processed)

@router.post("/ml-analysis", response_model=MLAnalysisResult)
async def debug_ml_analysis(
    file: UploadFile = File(...),
) -> MLAnalysisResult:
    content = await file.read()
    filename = file.filename or ""
    parser = DocumentParserService()
    try:
        parsed_document = parser.parse(filename, content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    processor = DocumentProcessingService()
    try:
        processed = processor.process(parsed_document)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
    service = MLAnalysisService()
    return service.analyze(processed)

class _ParsingInfo(BaseModel):
    text_length: int
    warnings: list[str] = Field(default_factory=list)

class _ProcessingInfo(BaseModel):
    normalized_text_length: int
    compact_text_length: int
    lines_count: int
    warnings: list[str] = Field(default_factory=list)

class _AnalysisSection(BaseModel):
    rule_based: Any
    ml: Any

class _Summary(BaseModel):
    rule_based_detected: bool
    ml_detected: bool
    sensitive_data_found: bool
    decision: str

class _FullAnalysisDebugResponse(BaseModel):
    file_name: str
    parsing: _ParsingInfo
    processing: _ProcessingInfo
    analysis: _AnalysisSection
    summary: _Summary
    decision_report: DecisionReport

@router.post("/full-analysis", response_model=_FullAnalysisDebugResponse)
async def debug_full_analysis(
    file: UploadFile = File(...),
) -> _FullAnalysisDebugResponse:
    content = await file.read()
    filename = file.filename or ""

    parser = DocumentParserService()
    try:
        parsed_document = parser.parse(filename, content)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    processor = DocumentProcessingService()
    try:
        processed = processor.process(parsed_document)
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))

    rule_service = RuleBasedDetectionService()
    ml_service = MLAnalysisService()

    rule_raw, ml_raw = await asyncio.gather(
        asyncio.to_thread(rule_service.analyze, processed),
        asyncio.to_thread(ml_service.analyze, processed),
        return_exceptions=True,
    )

    if isinstance(rule_raw, Exception):
        rule_data: Any = {"error": str(rule_raw)}
        rule_detected = False
        rule_results: list[RuleAnalysisResult] = []
    else:
        rule_data = rule_raw
        rule_detected = any(r.matched and r.fragments for r in rule_raw)
        rule_results = rule_raw

    if isinstance(ml_raw, Exception):
        ml_data: Any = {"error": str(ml_raw)}
        ml_detected = False
        ml_result = MLAnalysisResult(
            sensitive_data_found=False,
            fragments=[],
            diagnostics=MLAnalysisDiagnostics(
                model=settings.ML_MODEL_NAME,
                inference_status="failed",
                error_message=str(ml_raw),
            ),
        )
    else:
        ml_data = ml_raw
        ml_detected = ml_raw.sensitive_data_found
        ml_result = ml_raw

    analysis_result = AnalysisResult(rule_results=rule_results, ml_result=ml_result)
    report = DecisionService().decide(analysis_result)

    return _FullAnalysisDebugResponse(
        file_name=filename,
        parsing=_ParsingInfo(text_length=len(parsed_document.text), warnings=parsed_document.warnings),
        processing=_ProcessingInfo(
            normalized_text_length=len(processed.normalized_text),
            compact_text_length=len(processed.compact_text),
            lines_count=len(processed.lines),
            warnings=processed.warnings,
        ),
        analysis=_AnalysisSection(rule_based=rule_data, ml=ml_data),
        summary=_Summary(
            rule_based_detected=rule_detected,
            ml_detected=ml_detected,
            sensitive_data_found=rule_detected or ml_detected,
            decision=report.decision.value,
        ),
        decision_report=report,
    )
