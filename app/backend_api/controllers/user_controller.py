from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.orm import Session

from app.backend_api.dependencies.auth import get_db, require_super_admin
from app.backend_api.dto.user import (
    UserCreateRequest,
    UserListResponse,
    UserResponse,
    UserRoleUpdateRequest,
)
from app.models.user import User
from app.user_management.services.user_service import UserService

class UserController:

    def __init__(self, user_service: UserService | None = None) -> None:
        self._user_service = user_service or UserService()
        self._router = APIRouter(prefix="/admin/users", tags=["users"])
        self._setup_routes()

    def get_router(self) -> APIRouter:
        return self._router

    def _setup_routes(self) -> None:
        self._router.add_api_route(
            "",
            self.list_users,
            methods=["GET"],
            response_model=UserListResponse,
        )
        self._router.add_api_route(
            "",
            self.create_user,
            methods=["POST"],
            response_model=UserResponse,
            status_code=201,
        )
        self._router.add_api_route(
            "/{user_id}/role",
            self.update_user_role,
            methods=["PATCH"],
            response_model=UserResponse,
        )
        self._router.add_api_route(
            "/{user_id}/deactivate",
            self.deactivate_user,
            methods=["PATCH"],
            response_model=UserResponse,
        )

    def list_users(
        self,
        db: Annotated[Session, Depends(get_db)],
        _super_admin: Annotated[User, Depends(require_super_admin)],
        page: int = Query(default=1, ge=1),
        page_size: int = Query(default=20, ge=1, le=100),
    ) -> UserListResponse:
        users = self._user_service.list_users(db, page=page, page_size=page_size)
        total = self._user_service.count_users(db)
        return UserListResponse(
            items=[UserResponse.model_validate(u) for u in users],
            total=total,
        )

    def create_user(
        self,
        data: UserCreateRequest,
        db: Annotated[Session, Depends(get_db)],
        _super_admin: Annotated[User, Depends(require_super_admin)],
    ) -> UserResponse:
        user = self._user_service.create_admin(db, data)
        return UserResponse.model_validate(user)

    def update_user_role(
        self,
        user_id: int,
        data: UserRoleUpdateRequest,
        db: Annotated[Session, Depends(get_db)],
        _super_admin: Annotated[User, Depends(require_super_admin)],
    ) -> UserResponse:
        user = self._user_service.get_user(db, user_id)
        if user is None:
            raise HTTPException(status_code=404, detail="Пользователь не найден")
        try:
            user = self._user_service.update_role(db, user, data.role_name)
        except ValueError as exc:
            raise HTTPException(status_code=400, detail=str(exc))
        return UserResponse.model_validate(user)

    def deactivate_user(
        self,
        user_id: int,
        db: Annotated[Session, Depends(get_db)],
        _super_admin: Annotated[User, Depends(require_super_admin)],
    ) -> UserResponse:
        user = self._user_service.get_user(db, user_id)
        if user is None:
            raise HTTPException(status_code=404, detail="Пользователь не найден")
        user = self._user_service.deactivate_user(db, user)
        return UserResponse.model_validate(user)
