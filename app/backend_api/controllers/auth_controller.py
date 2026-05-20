from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.backend_api.dependencies.auth import get_current_user, get_db
from app.backend_api.dto.auth import CurrentUserResponse, LoginRequest, TokenResponse
from app.models.user import User
from app.user_management.services.auth_service import AuthService

class AuthController:

    def __init__(self, auth_service: AuthService | None = None) -> None:
        self._auth_service = auth_service or AuthService()
        self._router = APIRouter(prefix="/auth", tags=["auth"])
        self._setup_routes()

    def get_router(self) -> APIRouter:
        return self._router

    def _setup_routes(self) -> None:
        self._router.add_api_route(
            "/login",
            self.login,
            methods=["POST"],
            response_model=TokenResponse,
        )
        self._router.add_api_route(
            "/me",
            self.get_me,
            methods=["GET"],
            response_model=CurrentUserResponse,
        )

    def login(
        self,
        data: LoginRequest,
        db: Annotated[Session, Depends(get_db)],
    ) -> TokenResponse:
        user = self._auth_service.authenticate(db, data.login, data.password)
        if user is None:
            raise HTTPException(status_code=401, detail="Неверный логин или пароль")
        access_token = self._auth_service.create_access_token(user)
        return TokenResponse(access_token=access_token, token_type="bearer")

    def get_me(
        self,
        current_user: Annotated[User, Depends(get_current_user)],
    ) -> CurrentUserResponse:
        return CurrentUserResponse(
            id=current_user.id,
            login=current_user.login,
            role=current_user.role.name,
            is_active=current_user.is_active,
        )
