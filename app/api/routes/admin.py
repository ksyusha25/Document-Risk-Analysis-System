from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.api.deps import get_current_admin, get_current_super_admin, get_db
from app.models.user import User
from app.schemas.audit_log import AuditLogAdminListResponse, AuditLogDetailResponse
from app.schemas.exception import ExceptionCreate, ExceptionListResponse, ExceptionResponse, ExceptionUpdate
from app.schemas.user import UserCreate
from app.user_management.dto.user import UserListResponse, UserResponse
from app.services.audit_log_query_service import AuditLogQueryService
from app.services.exception_service import ExceptionService
from app.services.user_service import UserService
from app.core.security import PasswordService

router = APIRouter(prefix="/admin", tags=["admin"])

@router.get("/audit-logs", response_model=AuditLogAdminListResponse)
def list_audit_logs(
    db: Annotated[Session, Depends(get_db)],
    _admin: Annotated[User, Depends(get_current_admin)],
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
    status: str | None = Query(default=None),
    result: str | None = Query(default=None),
    sender: str | None = Query(default=None),
    recipient: str | None = Query(default=None),
    file_name: str | None = Query(default=None),
) -> AuditLogAdminListResponse:
    return AuditLogQueryService().list_audit_logs(
        db,
        page=page,
        page_size=page_size,
        status=status,
        result=result,
        sender=sender,
        recipient=recipient,
        file_name=file_name,
    )

@router.get("/audit-logs/{audit_log_id}", response_model=AuditLogDetailResponse)
def get_audit_log(
    audit_log_id: int,
    db: Annotated[Session, Depends(get_db)],
    _admin: Annotated[User, Depends(get_current_admin)],
) -> AuditLogDetailResponse:
    detail = AuditLogQueryService().get_audit_log(db, audit_log_id)
    if detail is None:
        raise HTTPException(status_code=404, detail="Запись журнала аудита не найдена")
    return detail

@router.get("/users", response_model=UserListResponse)
def list_users(
    db: Annotated[Session, Depends(get_db)],
    _super_admin: Annotated[User, Depends(get_current_super_admin)],
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> UserListResponse:
    page_size = min(page_size, 100)
    offset = (page - 1) * page_size
    users, total = UserService().list_users(db, offset=offset, limit=page_size)
    return UserListResponse(
        items=[UserResponse.model_validate(u) for u in users],
        total=total,
    )

@router.post("/users", response_model=UserResponse, status_code=201)
def create_user(
    data: UserCreate,
    db: Annotated[Session, Depends(get_db)],
    _super_admin: Annotated[User, Depends(get_current_super_admin)],
) -> UserResponse:
    password_hash = PasswordService().hash_password(data.password)
    user = UserService().create_user(db, data, password_hash)
    return UserResponse.model_validate(user)

@router.patch("/users/{user_id}/deactivate", response_model=UserResponse)
def deactivate_user(
    user_id: int,
    db: Annotated[Session, Depends(get_db)],
    _super_admin: Annotated[User, Depends(get_current_super_admin)],
) -> UserResponse:
    svc = UserService()
    user = svc.get_user(db, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    user = svc.deactivate_user(db, user)
    return UserResponse.model_validate(user)

@router.get("/exceptions", response_model=ExceptionListResponse)
def list_exceptions(
    db: Annotated[Session, Depends(get_db)],
    _admin: Annotated[User, Depends(get_current_admin)],
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, ge=1, le=100),
) -> ExceptionListResponse:
    page_size = min(page_size, 100)
    offset = (page - 1) * page_size
    items, total = ExceptionService().list_exceptions(db, offset=offset, limit=page_size)
    return ExceptionListResponse(
        items=[ExceptionResponse.model_validate(e) for e in items],
        total=total,
    )

@router.post("/exceptions", response_model=ExceptionResponse, status_code=201)
def create_exception(
    data: ExceptionCreate,
    db: Annotated[Session, Depends(get_db)],
    current_admin: Annotated[User, Depends(get_current_admin)],
) -> ExceptionResponse:
    exception = ExceptionService().create_exception(db, data, user_id=current_admin.id)
    return ExceptionResponse.model_validate(exception)

@router.patch("/exceptions/{exception_id}", response_model=ExceptionResponse)
def update_exception(
    exception_id: int,
    data: ExceptionUpdate,
    db: Annotated[Session, Depends(get_db)],
    _admin: Annotated[User, Depends(get_current_admin)],
) -> ExceptionResponse:
    svc = ExceptionService()
    item = svc.get_exception(db, exception_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Исключение не найдено")
    item = svc.update_exception(db, item, data)
    return ExceptionResponse.model_validate(item)

@router.patch("/exceptions/{exception_id}/deactivate", response_model=ExceptionResponse)
def deactivate_exception(
    exception_id: int,
    db: Annotated[Session, Depends(get_db)],
    _admin: Annotated[User, Depends(get_current_admin)],
) -> ExceptionResponse:
    svc = ExceptionService()
    item = svc.get_exception(db, exception_id)
    if item is None:
        raise HTTPException(status_code=404, detail="Исключение не найдено")
    item = svc.deactivate_exception(db, item)
    return ExceptionResponse.model_validate(item)
