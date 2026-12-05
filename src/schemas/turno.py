from datetime import date, time, datetime
from typing import Literal

from pydantic import BaseModel, ConfigDict, Field


EstadoTurno = Literal[
    "Reservado",
    "Realizado",
    "Cancelado",
    "Ausente"
]


class TurnoBase(BaseModel):

    fecha: date

    hora: time

    id_paciente: int = Field(gt=0)

    id_profesional: int = Field(gt=0)

    id_tipo_consulta: int = Field(gt=0)


class TurnoCreate(TurnoBase):
    pass


class TurnoUpdate(BaseModel):

    fecha: date | None = None

    hora: time | None = None

    id_profesional: int | None = Field(
        default=None, gt=0
    )

    id_tipo_consulta: int | None = Field(
        default=None, gt=0
    )


class TurnoEstadoUpdate(BaseModel):

    estado: EstadoTurno


class TurnoResponse(TurnoBase):

    id_turno: int

    estado: EstadoTurno

    is_active: bool

    deleted_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
