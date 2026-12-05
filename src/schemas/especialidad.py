from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class EspecialidadBase(BaseModel):

    nombre: str = Field(min_length=1, max_length=100)

    descripcion: str | None = Field(
        default=None, max_length=255
    )


class EspecialidadCreate(EspecialidadBase):
    pass


class EspecialidadUpdate(BaseModel):

    nombre: str | None = Field(
        default=None, min_length=1, max_length=100
    )

    descripcion: str | None = Field(
        default=None, max_length=255
    )


class EspecialidadResponse(EspecialidadBase):

    id_especialidad: int

    is_active: bool

    deleted_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
