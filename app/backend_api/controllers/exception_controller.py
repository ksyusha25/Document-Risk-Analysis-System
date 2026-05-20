from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.backend_api.dependencies.auth import get_db, require_admin
from app.backend_api.dto.exception import (
    ExceptionCreateRequest,
    ExceptionListResponse,
    ExceptionResponse,
    ExceptionUpdateRequest,
)
from app.models.user import User
from app.services.exception_service import ExceptionService

class ExceptionController:

    def __init__(self, exception_service: ExceptionService | None = None) -> None:
        self._exception_service = exception_service or ExceptionService()
        self._router = APIRouter(prefix="/admin/exceptions", tags=["exceptions"])
        self._setup_routes()

    def get_router(self) -> APIRouter:
        return self._router

    def _setup_routes(self) -> None:
        self._router.add_api_route(
            "",
            self.list_exceptions,
            methods=["GET"],
            response_model=ExceptionListResponse,
        )
        self._router.add_api_route(
            "",
            self.create_exception,
            methods=["POST"],
            response_model=ExceptionResponse,
            status_code=201,
        )
        self._router.add_api_route(
            "/{exception_id}",
            self.update_exception,
            methods=["PATCH"],
            response_model=ExceptionResponse,
        )
        self._router.add_api_route(
            "/{exception_id}/deactivate",
            self.deactivate_exception,
            methods=["PATCH"],
            response_model=ExceptionResponse,
        )

    def list_exceptions(
        self,
        db: Annotated[Session, Depends(get_db)],
        _admin: Annotated[User, Depends(require_admin)],
        page: int = Query(default=1, ge=1),
        page_size: int = Query(default=20, ge=1, le=100),
    ) -> ExceptionListResponse:
        page_size = min(page_size, 100)
        offset = (page - 1) * page_size
        items, total = self._exception_service.list_exceptions(db, offset=offset, limit=page_size)
        return ExceptionListResponse(
            items=[ExceptionResponse.model_validate(e) for e in items],
            total=total,
        )

    def create_exception(
        self,
        data: ExceptionCreateRequest,
        db: Annotated[Session, Depends(get_db)],
        current_admin: Annotated[User, Depends(require_admin)],
    ) -> ExceptionResponse:
        item = self._exception_service.create_exception(db, data, user_id=current_admin.id)
        return ExceptionResponse.model_validate(item)

    def update_exception(
        self,
        exception_id: int,
        data: ExceptionUpdateRequest,
        db: Annotated[Session, Depends(get_db)],
        _admin: Annotated[User, Depends(require_admin)],
    ) -> ExceptionResponse:
        item = self._exception_service.get_exception(db, exception_id)
        if item is None:
            raise HTTPException(status_code=404, detail="Исключение не найдено")
        item = self._exception_service.update_exception(db, item, data)
        return ExceptionResponse.model_validate(item)

    def deactivate_exception(
        self,
        exception_id: int,
        db: Annotated[Session, Depends(get_db)],
        _admin: Annotated[User, Depends(require_admin)],
    ) -> ExceptionResponse:
        item = self._exception_service.get_exception(db, exception_id)
        if item is None:
            raise HTTPException(status_code=404, detail="Исключение не найдено")
        item = self._exception_service.deactivate_exception(db, item)
        return ExceptionResponse.model_validate(item)
