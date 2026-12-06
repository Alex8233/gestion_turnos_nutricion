from datetime import date
from sqlalchemy.orm import Session

from src.repository.reporte_repository import ReporteRepository
from src.services.base_service import BaseService
from src.services.exceptions import ValidationError

from src.schemas.reporte import (
    TurnosPorEstado,
    TurnosPorProfesional,
    TurnosPorModalidad,
    IngresosPorPeriodo,
    PrestacionConSaldo
)


class ReporteService(BaseService):

    def __init__(self, db: Session):
        super().__init__(db)
        self.repository = ReporteRepository(db)

    def validar_fechas(
        self,
        desde: date,
        hasta: date
    ) -> None:

        if desde > hasta:
            raise ValidationError(
                "La fecha desde no puede ser posterior a hasta"
            )

        if hasta == date.max:
            raise ValidationError(
                "La fecha hasta supera el limite permitido"
            )

    def turnos_por_estado(
        self,
        desde: date,
        hasta: date
    ) -> list[TurnosPorEstado]:

        self.validar_fechas(desde, hasta)

        resultado = self.repository.turnos_por_estado(
            desde, hasta
        )

        return [
            TurnosPorEstado(**dict(fila))
            for fila in resultado
        ]

    def turnos_por_profesional(
        self,
        desde: date,
        hasta: date,
        id_profesional: int | None = None
    ) -> list[TurnosPorProfesional]:

        self.validar_fechas(desde, hasta)

        resultado = self.repository.turnos_por_profesional(
            desde,
            hasta,
            id_profesional
        )

        return [
            TurnosPorProfesional(**dict(fila))
            for fila in resultado
        ]

    def turnos_por_modalidad(
        self,
        desde: date,
        hasta: date
    ) -> list[TurnosPorModalidad]:

        self.validar_fechas(desde, hasta)

        resultado = self.repository.turnos_por_modalidad(
            desde, hasta
        )

        return [
            TurnosPorModalidad(**dict(fila))
            for fila in resultado
        ]

    def ingresos_por_periodo(
        self,
        desde: date,
        hasta: date
    ) -> IngresosPorPeriodo:

        self.validar_fechas(desde, hasta)

        resultado = self.repository.ingresos_por_periodo(
            desde, hasta
        )

        return IngresosPorPeriodo(**dict(resultado))

    def prestaciones_con_saldo(
        self
    ) -> list[PrestacionConSaldo]:

        resultado = self.repository.prestaciones_con_saldo()

        return [
            PrestacionConSaldo(**dict(fila))
            for fila in resultado
        ]