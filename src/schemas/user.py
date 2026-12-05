from datetime import datetime

from pydantic import (
    BaseModel, ConfigDict, EmailStr, Field
)


class UserBase(BaseModel):

    email: EmailStr


class UserCreate(UserBase):

    password: str = Field(
        min_length=8, max_length=128
    )


class UserResponse(UserBase):

    id_user: int

    is_active: bool

    created_at: datetime

    deleted_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
