from typing import Annotated

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.backend_api.dependencies.auth import get_db, get_current_user
from app.backend_api.dto.document_analysis import DocumentAnalyzeResponse
from app.analysis_orchestrator.dto import DocumentAnalysisRequest
from app.services.document_analysis_request_handler import DocumentAnalysisRequestHandler

class DocumentAnalysisController:

    def __init__(
        self,
        request_handler: DocumentAnalysisRequestHandler | None = None,
    ) -> None:
        self._request_handler = request_handler or DocumentAnalysisRequestHandler()
        self._router = APIRouter(prefix="/documents", tags=["documents"])
        self._setup_routes()

    def get_router(self) -> APIRouter:
        return self._router

    def _setup_routes(self) -> None:
        self._router.add_api_route(
            "/analyze",
            self.analyze_document,
            methods=["POST"],
            response_model=DocumentAnalyzeResponse,
            dependencies=[Depends(get_current_user)],
        )

    async def analyze_document(
        self,
        db: Annotated[Session, Depends(get_db)],
        file: UploadFile = File(...),
        file_name: str = Form(...),
        sender: str = Form(...),
        recipient: str = Form(...),
        channel_id: int = Form(...),
    ) -> DocumentAnalyzeResponse:
        if not file_name.strip():
            raise HTTPException(status_code=400, detail="Поле file_name не должно быть пустым")
        if not sender.strip():
            raise HTTPException(status_code=400, detail="Поле sender не должно быть пустым")
        if not recipient.strip():
            raise HTTPException(status_code=400, detail="Поле recipient не должно быть пустым")

        content = await file.read()
        actual_filename = file.filename or file_name

        request = DocumentAnalysisRequest(
            db=db,
            content=content,
            file_name=actual_filename,
            sender=sender,
            recipient=recipient,
            channel_id=channel_id,
            metadata=None,
        )

        try:
            return self._request_handler.handle(request)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))
