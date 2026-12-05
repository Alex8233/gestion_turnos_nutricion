from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class PrestacionBase(BaseModel):

    id_turno: int = Field(gt=0)

    fecha_realizacion: datetime

    importe_cobrado: Decimal = Field(
        ge=0, max_digits=10, decimal_places=2
    )

    observacion_administrativa: str | None = Field(
        default=None, max_length=255
    )


class PrestacionCreate(PrestacionBase):
    pass


class PrestacionResponse(PrestacionBase):

    id_prestacion: int

    model_config = ConfigDict(from_attributes=True)
