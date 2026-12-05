from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


class TipoConsultaBase(BaseModel):

    nombre: str = Field(min_length=1, max_length=50)

    modalidad: Literal["Presencial", "Virtual"]

    duracion_minutos: int = Field(gt=0)

    tarifa_actual: Decimal = Field(
        ge=0, max_digits=10, decimal_places=2
    )

    ubicacion_o_plataforma: str = Field(
        min_length=1, max_length=100
    )


class TipoConsultaCreate(TipoConsultaBase):
    pass


class TipoConsultaUpdate(BaseModel):

    nombre: str | None = Field(
        default=None, min_length=1, max_length=50
    )

    modalidad: Literal["Presencial", "Virtual"] | None = None

    duracion_minutos: int | None = Field(
        default=None, gt=0
    )

    tarifa_actual: Decimal | None = Field(
        default=None, ge=0,
        max_digits=10, decimal_places=2
    )

    ubicacion_o_plataforma: str | None = Field(
        default=None, min_length=1, max_length=100
    )


class TipoConsultaResponse(TipoConsultaBase):

    id_tipo_consulta: int

    is_active: bool

    deleted_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
