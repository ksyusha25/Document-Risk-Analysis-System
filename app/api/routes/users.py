from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.api.deps import get_db
from app.user_management.dto.user import UserListResponse, UserResponse
from app.user_management.services.user_service import UserService

router = APIRouter(prefix="/users", tags=["users"])

@router.get("", response_model=UserListResponse)
def list_users(
    db: Annotated[Session, Depends(get_db)],
    page: int = 1,
    page_size: int = 100,
) -> UserListResponse:
    service = UserService()
    users = service.list_users(db, page=page, page_size=min(page_size, 100))
    total = service.count_users(db)
    return UserListResponse(items=[UserResponse.model_validate(u) for u in users], total=total)

@router.get("/{user_id}", response_model=UserResponse)
def get_user(
    user_id: int,
    db: Annotated[Session, Depends(get_db)],
) -> UserResponse:
    user = UserService().get_user(db, user_id)
    if user is None:
        raise HTTPException(status_code=404, detail="Пользователь не найден")
    return UserResponse.model_validate(user)
