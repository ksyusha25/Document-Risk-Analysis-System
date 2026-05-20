from passlib.context import CryptContext

class PasswordHasher:

    _ctx = CryptContext(schemes=["bcrypt"], deprecated="auto")

    def hash_password(self, password: str) -> str:
        return self._ctx.hash(password)

    def verify_password(self, password: str, password_hash: str) -> bool:
        return self._ctx.verify(password, password_hash)
