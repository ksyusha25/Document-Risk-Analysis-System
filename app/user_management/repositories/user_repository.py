from __future__ import annotations

from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.models.role import Role
from app.models.user import User

class UserRepository:

    def get_by_id(self, db: Session, user_id: int) -> User | None:
        return db.execute(select(User).where(User.id == user_id)).scalar_one_or_none()

    def get_by_login(self, db: Session, login: str) -> User | None:
        return db.execute(select(User).where(User.login == login)).scalar_one_or_none()

    def list(self, db: Session, offset: int = 0, limit: int = 100) -> list[User]:
        return list(db.execute(select(User).offset(offset).limit(limit)).scalars().all())

    def count(self, db: Session) -> int:
        return db.execute(select(func.count(User.id))).scalar_one()

    def get_role_by_name(self, db: Session, role_name: str) -> Role | None:
        return db.execute(select(Role).where(Role.name == role_name)).scalar_one_or_none()

    def create(self, db: Session, user: User) -> User:
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def update(self, db: Session, user: User) -> User:
        db.add(user)
        db.commit()
        db.refresh(user)
        return user

    def delete(self, db: Session, user: User) -> None:
        db.delete(user)
        db.commit()
