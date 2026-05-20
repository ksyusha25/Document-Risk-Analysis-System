from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

class UserCreateRequest(BaseModel):

    login: str = Field(min_length=1)
    password: str = Field(min_length=8)
    role_id: int

class UserUpdateRequest(BaseModel):

    login: str | None = Field(default=None, min_length=1)
    password: str | None = None
    role_id: int | None = None
    is_active: bool | None = None

class UserRoleUpdateRequest(BaseModel):

    role_name: str = Field(min_length=1)

class UserResponse(BaseModel):

    id: int
    login: str
    role_id: int
    is_active: bool
    created_at: datetime
    updated_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)

class UserListResponse(BaseModel):

    items: list[UserResponse]
    total: int

    model_config = ConfigDict(from_attributes=True)
