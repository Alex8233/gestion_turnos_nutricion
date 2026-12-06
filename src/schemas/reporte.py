from decimal import Decimal
from pydantic import BaseModel


class TurnosPorEstado(BaseModel):
    estado: str
    cantidad: int


class TurnosPorProfesional(BaseModel):
    id_profesional: int
    nombre: str
    apellido: str
    cantidad: int


class TurnosPorModalidad(BaseModel):
    modalidad: str
    cantidad: int


class IngresosPorPeriodo(BaseModel):
    total_ingresos: Decimal
    cantidad_pagos: int


class PrestacionConSaldo(BaseModel):
    id_prestacion: int
    id_turno: int
    importe_cobrado: Decimal
    total_pagado: Decimal
    saldo: Decimal