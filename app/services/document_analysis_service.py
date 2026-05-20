import hashlib

from app.core.config import settings
from app.audit_service.dto import AuditRecordCreateRequest, AuditRecordUpdateRequest
from app.schemas.decision import AnalysisResult, DecisionReport, DecisionStatus
from app.analysis_orchestrator.dto import DocumentAnalysisRequest
from app.schemas.ml_analysis import MLAnalysisDiagnostics, MLAnalysisResult
from app.services.audit_service import AuditService
from app.services.decision_service import DecisionService
from app.services.document_parser_service import DocumentParserService
from app.services.document_processing_service import DocumentProcessingService
from app.services.ml_analysis_service import MLAnalysisService
from app.services.rule_based_analysis_service import RuleBasedDetectionService

class DocumentAnalysisService:

    def __init__(self) -> None:
        self._parser = DocumentParserService()
        self._processor = DocumentProcessingService()
        self._rule_service = RuleBasedDetectionService()
        self._ml_service = MLAnalysisService()
        self._decision_service = DecisionService()
        self._audit_service = AuditService()

    def analyze(self, request: DocumentAnalysisRequest) -> DecisionReport:
        db = request.db
        content = request.content
        file_name = request.file_name
        sender = request.sender
        recipient = request.recipient
        channel_id = request.channel_id

        file_hash = hashlib.sha256(content).hexdigest()
        audit_record = self._audit_service.create_record(
            AuditRecordCreateRequest(
                db=db,
                file_name=file_name,
                file_hash=file_hash,
                sender=sender,
                recipient=recipient,
                channel_id=channel_id,
                status="RECEIVED",
                result=None,
                reason=None,
                exception_id=None,
                metadata=request.metadata,
            )
        )
        audit_log_id = audit_record.id

        try:
            parsed_document = self._parser.parse(file_name, content)
        except ValueError:
            self._audit_service.update_record(audit_log_id, AuditRecordUpdateRequest(db=db, status="FAILED", reason="Ошибка парсинга документа"))
            raise

        self._audit_service.update_record(audit_log_id, AuditRecordUpdateRequest(db=db, status="PARSED"))

        try:
            processed = self._processor.process(parsed_document)
        except ValueError:
            self._audit_service.update_record(audit_log_id, AuditRecordUpdateRequest(db=db, status="FAILED", reason="Ошибка предобработки документа"))
            raise

        self._audit_service.update_record(audit_log_id, AuditRecordUpdateRequest(db=db, status="PROCESSED"))

        rule_results = self._rule_service.analyze(processed)

        try:
            ml_result = self._ml_service.analyze(processed)
        except Exception as exc:
            ml_result = MLAnalysisResult(
                sensitive_data_found=False,
                fragments=[],
                diagnostics=MLAnalysisDiagnostics(
                    model=settings.ML_MODEL_NAME,
                    inference_status="failed",
                    error_message=str(exc),
                ),
            )

        self._audit_service.update_record(audit_log_id, AuditRecordUpdateRequest(db=db, status="ANALYSED"))

        analysis_result = AnalysisResult(rule_results=rule_results, ml_result=ml_result)
        report = self._decision_service.decide(analysis_result)

        result_name = "ALLOWED" if report.decision == DecisionStatus.ALLOW else "BLOCKED"
        self._audit_service.update_record(
            audit_log_id,
            AuditRecordUpdateRequest(
                db=db,
                status="COMPLETED",
                result=result_name,
                reason=report.reason,
                report=report,
                metadata=request.metadata,
            ),
        )

        return report
