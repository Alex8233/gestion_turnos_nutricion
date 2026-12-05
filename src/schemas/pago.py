from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict, Field


class PagoBase(BaseModel):

    id_prestacion: int = Field(gt=0)

    fecha_pago: datetime

    importe: Decimal = Field(
        gt=0, max_digits=10, decimal_places=2
    )

    medio_pago: str = Field(
        min_length=1, max_length=30
    )


class PagoCreate(PagoBase):
    pass


class PagoResponse(PagoBase):

    id_pago: int

    model_config = ConfigDict(from_attributes=True)
