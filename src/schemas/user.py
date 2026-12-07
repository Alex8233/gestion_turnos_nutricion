from datetime import datetime
from typing import Literal

from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field
)


Role = Literal["admin", "profesional"]


class UserBase(BaseModel):

    email: EmailStr


class UserCreate(UserBase):

    password: str = Field(
        min_length=8,
        max_length=128
    )

    role: Role = "profesional"

    id_profesional: int | None = Field(
        default=None,
        gt=0
    )


class UserResponse(UserBase):

    id_user: int

    role: Role

    id_profesional: int | None = None

    is_active: bool

    created_at: datetime

    deleted_at: datetime | None = None

    model_config = ConfigDict(
        from_attributes=True
    )