from pydantic import BaseModel, ConfigDict, Field

class Token(BaseModel):

    access_token: str
    token_type: str = "bearer"

    model_config = ConfigDict(from_attributes=True)

class TokenPayload(BaseModel):

    sub: str | None = None
    role: str | None = None

class LoginRequest(BaseModel):

    login: str = Field(min_length=1)
    password: str

class CurrentUserResponse(BaseModel):

    id: int
    login: str
    role: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
