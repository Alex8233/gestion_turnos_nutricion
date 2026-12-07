from datetime import date

from sqlalchemy.orm import Session

from src.models.user import User

from src.repository.reporte_repository import ReporteRepository
from src.repository.profesional_repository import ProfesionalRepository

from src.services.base_service import BaseService
from src.services.exceptions import (
    ValidationError,
    PermissionDeniedError
)

from src.schemas.reporte import (
    TurnosPorEstado,
    TurnosPorProfesional,
    TurnosPorModalidad,
    IngresosPorPeriodo,
    PrestacionConSaldo
)


class ReporteService(BaseService):

    def __init__(
        self,
        db: Session,
        current_user: User | None = None
    ):
        super().__init__(db)

        self.repository = ReporteRepository(db)
        self.profesionales = ProfesionalRepository(db)
        self.current_user = current_user

    def _profesional_autorizado(self) -> int | None:

        usuario = self.current_user

        if usuario is None or not usuario.is_active:
            raise PermissionDeniedError(
                "Se requiere un usuario activo"
            )

        if usuario.role == "admin":
            return None

        if (
            usuario.role != "profesional"
            or usuario.id_profesional is None
        ):
            raise PermissionDeniedError(
                "Usuario sin profesional asociado"
            )

        profesional = self.profesionales.get_by_id(
            usuario.id_profesional
        )

        if profesional is None:
            raise PermissionDeniedError(
                "Profesional inexistente o inactivo"
            )

        return usuario.id_profesional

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

        autorizado = self._profesional_autorizado()

        self.validar_fechas(desde, hasta)

        resultado = self.repository.turnos_por_estado(
            desde,
            hasta,
            autorizado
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

        autorizado = self._profesional_autorizado()

        self.validar_fechas(desde, hasta)

        if autorizado is not None:

            if (
                id_profesional is not None
                and id_profesional != autorizado
            ):
                raise PermissionDeniedError(
                    "No tiene permiso para consultar informes de otro profesional"
                )

            id_profesional = autorizado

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

        autorizado = self._profesional_autorizado()

        self.validar_fechas(desde, hasta)

        resultado = self.repository.turnos_por_modalidad(
            desde,
            hasta,
            autorizado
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

        autorizado = self._profesional_autorizado()

        self.validar_fechas(desde, hasta)

        resultado = self.repository.ingresos_por_periodo(
            desde,
            hasta,
            autorizado
        )

        return IngresosPorPeriodo(**dict(resultado))

    def prestaciones_con_saldo(
        self
    ) -> list[PrestacionConSaldo]:

        autorizado = self._profesional_autorizado()

        resultado = self.repository.prestaciones_con_saldo(
            autorizado
        )

        return [
            PrestacionConSaldo(**dict(fila))
            for fila in resultado
        ]