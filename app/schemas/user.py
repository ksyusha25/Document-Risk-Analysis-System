from pydantic import BaseModel, Field

class UserBase(BaseModel):

    login: str = Field(min_length=1)

class UserCreate(UserBase):

    password: str = Field(min_length=8)
    role_id: int

class UserUpdate(BaseModel):

    login: str | None = Field(default=None, min_length=1)
    password: str | None = None
    role_id: int | None = None
    is_active: bool | None = None
