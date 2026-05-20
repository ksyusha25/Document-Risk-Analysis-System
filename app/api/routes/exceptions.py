from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.schemas.exception import ExceptionListResponse, ExceptionResponse
from app.services.exception_service import ExceptionService

router = APIRouter(prefix="/exceptions", tags=["exceptions"])

@router.get("", response_model=ExceptionListResponse)
def list_exceptions(
    db: Annotated[Session, Depends(get_db)],
    offset: int = 0,
    limit: int = 100,
) -> ExceptionListResponse:
    service = ExceptionService()
    items, total = service.list_exceptions(db, offset=offset, limit=limit)
    return ExceptionListResponse(items=items, total=total)

@router.get("/{exception_id}", response_model=ExceptionResponse)
def get_exception(
    exception_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> ExceptionResponse:
    service = ExceptionService()
    exception_item = service.get_exception(db, exception_id)
    if exception_item is None:
        raise HTTPException(status_code=404, detail="Исключение не найдено")
    return ExceptionResponse.model_validate(exception_item)
