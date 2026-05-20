from jose import JWTError
from sqlalchemy.orm import Session

from app.models.user import User
from app.user_management.dto.auth import TokenPayload
from app.user_management.repositories.user_repository import UserRepository
from app.user_management.security.jwt_service import JwtService
from app.user_management.security.password_hasher import PasswordHasher

class AuthService:

    def __init__(
        self,
        user_repository: UserRepository | None = None,
        jwt_service: JwtService | None = None,
        password_hasher: PasswordHasher | None = None,
    ) -> None:
        self._user_repo = user_repository or UserRepository()
        self._jwt_service = jwt_service or JwtService()
        self._password_hasher = password_hasher or PasswordHasher()

    def authenticate(self, db: Session, login: str, password: str) -> User | None:
        user = self._user_repo.get_by_login(db, login)
        if user is None or not user.is_active:
            return None
        if not self._password_hasher.verify_password(password, user.password_hash):
            return None
        return user

    def create_access_token(self, user: User) -> str:
        return self._jwt_service.create_token(user_id=user.id, role=user.role.name)

    def validate_token(self, token: str) -> TokenPayload:
        return self._jwt_service.decode_token(token)

    def get_current_user(self, db: Session, token: str) -> User:
        payload = self.validate_token(token)
        user_id = int(payload.sub)
        user = self._user_repo.get_by_id(db, user_id)
        if user is None or not user.is_active:
            raise ValueError("Пользователь не найден или деактивирован")
        return user
