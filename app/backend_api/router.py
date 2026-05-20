from fastapi import APIRouter

from app.backend_api.controllers.audit_controller import AuditController
from app.backend_api.controllers.auth_controller import AuthController
from app.backend_api.controllers.document_analysis_controller import DocumentAnalysisController
from app.backend_api.controllers.exception_controller import ExceptionController
from app.backend_api.controllers.user_controller import UserController

backend_api_router = APIRouter()

backend_api_router.include_router(AuthController().get_router())
backend_api_router.include_router(DocumentAnalysisController().get_router())
backend_api_router.include_router(UserController().get_router())
backend_api_router.include_router(ExceptionController().get_router())
backend_api_router.include_router(AuditController().get_router())
