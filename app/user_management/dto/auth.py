from pydantic import BaseModel, ConfigDict, Field

class LoginRequest(BaseModel):

    login: str = Field(min_length=1)
    password: str

class TokenResponse(BaseModel):

    access_token: str
    token_type: str = "bearer"

    model_config = ConfigDict(from_attributes=True)

class TokenPayload(BaseModel):

    sub: str
    role: str

class CurrentUserResponse(BaseModel):

    id: int
    login: str
    role: str
    is_active: bool

    model_config = ConfigDict(from_attributes=True)
