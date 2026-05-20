from datetime import datetime, timedelta, timezone
from typing import Any

from jose import jwt

from app.core.config import settings
from app.user_management.dto.auth import TokenPayload

_ALGORITHM = "HS256"

class JwtService:

    def create_token(
        self,
        user_id: int,
        role: str,
        expires_delta: timedelta | None = None,
    ) -> str:
        expire = datetime.now(timezone.utc) + (
            expires_delta or timedelta(minutes=settings.ACCESS_TOKEN_EXPIRE_MINUTES)
        )
        payload: dict[str, Any] = {
            "sub": str(user_id),
            "role": role,
            "exp": expire,
        }
        return jwt.encode(payload, settings.SECRET_KEY, algorithm=_ALGORITHM)

    def decode_token(self, token: str) -> TokenPayload:
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[_ALGORITHM])
        return TokenPayload(sub=payload["sub"], role=payload["role"])
