from sqlalchemy.orm import Session

from app.models.user import User
from app.user_management.dto.user import UserCreateRequest
from app.user_management.repositories.user_repository import UserRepository
from app.user_management.security.password_hasher import PasswordHasher

class UserService:

    def __init__(
        self,
        user_repository: UserRepository | None = None,
        password_hasher: PasswordHasher | None = None,
    ) -> None:
        self._user_repo = user_repository or UserRepository()
        self._password_hasher = password_hasher or PasswordHasher()

    def get_user(self, db: Session, user_id: int) -> User | None:
        return self._user_repo.get_by_id(db, user_id)

    def get_user_by_login(self, db: Session, login: str) -> User | None:
        return self._user_repo.get_by_login(db, login)

    def list_users(self, db: Session, page: int = 1, page_size: int = 20) -> list[User]:
        page_size = min(page_size, 100)
        offset = (page - 1) * page_size
        return self._user_repo.list(db, offset=offset, limit=page_size)

    def count_users(self, db: Session) -> int:
        return self._user_repo.count(db)

    def create_admin(self, db: Session, data: UserCreateRequest) -> User:
        password_hash = self._password_hasher.hash_password(data.password)
        user = User(
            login=data.login,
            password_hash=password_hash,
            role_id=data.role_id,
            is_active=True,
        )
        return self._user_repo.create(db, user)

    def update_role(self, db: Session, user: User, role_name: str) -> User:
        role = self._user_repo.get_role_by_name(db, role_name)
        if role is None:
            raise ValueError(f"Роль '{role_name}' не найдена")
        user.role_id = role.id
        return self._user_repo.update(db, user)

    def deactivate_user(self, db: Session, user: User) -> User:
        user.is_active = False
        return self._user_repo.update(db, user)
