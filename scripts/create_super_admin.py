from __future__ import annotations

import argparse
import os
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from sqlalchemy import select

from app.db.seed import seed_reference_data
from app.db.session import SessionLocal
from app.models.role import Role
from app.models.user import User
from app.user_management.security.password_hasher import PasswordHasher

def _get_credentials(args: argparse.Namespace) -> tuple[str, str]:
    login = args.login or os.environ.get("SUPER_ADMIN_LOGIN", "").strip()
    password = args.password or os.environ.get("SUPER_ADMIN_PASSWORD", "").strip()

    if not login:
        print("Ошибка: укажите логин через --login или переменную окружения SUPER_ADMIN_LOGIN")
        sys.exit(1)
    if not password:
        print("Ошибка: укажите пароль через --password или переменную окружения SUPER_ADMIN_PASSWORD")
        sys.exit(1)
    if len(password) < 8:
        print("Ошибка: пароль должен содержать минимум 8 символов")
        sys.exit(1)

    return login, password

def main() -> None:
    parser = argparse.ArgumentParser(description="Создание первого SUPER_ADMIN")
    parser.add_argument("--login", default="", help="Логин администратора")
    parser.add_argument("--password", default="", help="Пароль администратора")
    args = parser.parse_args()

    login, password = _get_credentials(args)

    print("Проверка справочных данных...")
    seed_reference_data()

    db = SessionLocal()
    try:
        role = db.execute(select(Role).where(Role.name == "SUPER_ADMIN")).scalar_one_or_none()
        if role is None:
            print("Ошибка: роль SUPER_ADMIN не найдена в БД. Убедитесь, что миграции применены.")
            sys.exit(1)

        existing = db.execute(select(User).where(User.login == login)).scalar_one_or_none()
        if existing is not None:
            print(f"Пользователь '{login}' уже существует (id={existing.id}, роль={existing.role.name})")
            sys.exit(0)

        password_hash = PasswordHasher().hash_password(password)
        user = User(login=login, password_hash=password_hash, role_id=role.id, is_active=True)
        db.add(user)
        db.commit()
        db.refresh(user)
        print(f"SUPER_ADMIN создан: login='{login}', id={user.id}")
    except Exception as exc:
        db.rollback()
        print(f"Ошибка при создании пользователя: {exc}")
        sys.exit(1)
    finally:
        db.close()

if __name__ == "__main__":
    main()
