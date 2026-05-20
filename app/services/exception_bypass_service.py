import hashlib

from sqlalchemy.orm import Session

from app.audit_service.dto import AuditRecordCreateRequest
from app.analysis_orchestrator.dto import DocumentAnalysisRequest
from app.exception_management.dto import ExceptionCheckRequest
from app.backend_api.dto.document_analysis import DocumentAnalyzeResponse
from app.core.config import settings
from app.schemas.decision import DecisionDiagnostics, DecisionStatus
from app.schemas.public_report import MLAnalysisDiagnosticsPublic, MLAnalysisResultPublic
from app.services.audit_service import AuditService
from app.services.exception_service import ExceptionService

class ExceptionBypassService:
    def __init__(self, audit_service: AuditService | None = None) -> None:
        self._audit_service = audit_service or AuditService()

    def handle_if_applicable(self, request: DocumentAnalysisRequest) -> DocumentAnalyzeResponse | None:
        exception_service = ExceptionService(db=request.db)
        exception_rule = exception_service.find_matching_exception(
            ExceptionCheckRequest(
                sender=request.sender,
                recipient=request.recipient,
                channel_id=request.channel_id,
                file_hash=hashlib.sha256(request.content).hexdigest(),
                metadata=None,
            )
        )
        if exception_rule is None:
            return None
        return self.build_bypass_response(
            db=request.db,
            file_name=request.file_name,
            content=request.content,
            sender=request.sender,
            recipient=request.recipient,
            channel_id=request.channel_id,
            exception_id=exception_rule.id,
        )

    def build_bypass_response(
        self,
        db: Session,
        file_name: str,
        content: bytes,
        sender: str,
        recipient: str,
        channel_id: int,
        exception_id: int,
    ) -> DocumentAnalyzeResponse:
        self._audit_service.create_record(
            AuditRecordCreateRequest(
                db=db,
                file_name=file_name,
                file_hash=hashlib.sha256(content).hexdigest(),
                sender=sender,
                recipient=recipient,
                channel_id=channel_id,
                status="COMPLETED",
                result="ALLOWED",
                reason="Документ разрешён по активному исключению",
                exception_id=exception_id,
                metadata=None,
            )
        )
        return DocumentAnalyzeResponse(
            decision=DecisionStatus.ALLOW,
            reason="Документ разрешён по активному исключению",
            rule_results=[],
            ml_result=MLAnalysisResultPublic(
                sensitive_data_found=False,
                fragments=[],
                diagnostics=MLAnalysisDiagnosticsPublic(
                    model=settings.ML_MODEL_NAME,
                    inference_status="skipped",
                ),
            ),
            sensitive_fragments=[],
            diagnostics=DecisionDiagnostics(
                total_rule_matches=0,
                ml_fragments_count=0,
                total_fragments=0,
                ml_analysis_success=False,
                notes=["Анализ пропущен: применимое исключение найдено"],
            ),
        )
