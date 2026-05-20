from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

class ExceptionBase(BaseModel):

    type_id: int
    channel_id: int | None = None
    value: str = Field(min_length=1)
    is_blocking: bool
    description: str | None = Field(default=None, min_length=1)
    expires_at: datetime | None = None

class ExceptionCreate(ExceptionBase):
    pass

class ExceptionUpdate(BaseModel):

    type_id: int | None = None
    channel_id: int | None = None
    value: str | None = Field(default=None, min_length=1)
    is_blocking: bool | None = None
    description: str | None = Field(default=None, min_length=1)
    is_active: bool | None = None
    expires_at: datetime | None = None

class ExceptionResponse(BaseModel):

    id: int
    user_id: int
    type_id: int
    channel_id: int | None = None
    value: str
    is_blocking: bool
    description: str | None = None
    is_active: bool
    created_at: datetime
    updated_at: datetime | None = None
    expires_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)

class ExceptionListResponse(BaseModel):

    items: list[ExceptionResponse]
    total: int

    model_config = ConfigDict(from_attributes=True)

class ExceptionMatchContext(BaseModel):

    sender: str
    recipient: str
    channel_id: int

class ExceptionMatchResult(BaseModel):

    matched: bool
    exception_id: int | None = None
    reason: str | None = None
