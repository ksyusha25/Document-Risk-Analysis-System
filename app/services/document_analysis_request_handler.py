from app.analysis_orchestrator.dto import DocumentAnalysisRequest
from app.backend_api.dto.document_analysis import DocumentAnalyzeResponse
from app.schemas.public_report import to_public_report
from app.services.document_analysis_service import DocumentAnalysisService
from app.services.exception_bypass_service import ExceptionBypassService

class DocumentAnalysisRequestHandler:
    def __init__(
        self,
        document_analysis_service: DocumentAnalysisService | None = None,
        exception_bypass_service: ExceptionBypassService | None = None,
    ) -> None:
        self._document_analysis_service = document_analysis_service or DocumentAnalysisService()
        self._exception_bypass_service = exception_bypass_service or ExceptionBypassService()

    def handle(self, request: DocumentAnalysisRequest) -> DocumentAnalyzeResponse:
        bypass_response = self._exception_bypass_service.handle_if_applicable(request)
        if bypass_response is not None:
            return bypass_response

        report = self._document_analysis_service.analyze(request)
        return to_public_report(report)
