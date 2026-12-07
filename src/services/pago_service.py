from datetime import datetime, timezone, timedelta
from decimal import Decimal

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from src.models.pago import Pago
from src.models.prestacion import Prestacion
from src.models.user import User

from src.repository.pago_repository import PagoRepository
from src.repository.profesional_repository import ProfesionalRepository

from src.schemas.pago import PagoCreate

from src.services.base_service import BaseService
from src.services.prestacion_service import PrestacionService

from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError,
    PermissionDeniedError
)


class PagoService(BaseService):

    def __init__(
        self,
        db: Session,
        current_user: User | None = None
    ):
        super().__init__(db)

        self.repository = PagoRepository(db)
        self.profesionales = ProfesionalRepository(db)
        self.prestaciones = PrestacionService(db, current_user)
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

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[Pago]:

        autorizado = self._profesional_autorizado()

        if autorizado is None:
            return self.repository.get_all(skip, limit)

        return self.repository.get_by_profesional(
            autorizado,
            skip,
            limit
        )

    def get_by_id(self, id_pago: int) -> Pago:

        self._profesional_autorizado()

        pago = self.repository.get_by_id(id_pago)

        if pago is None:
            raise NotFoundError(
                "Pago no encontrado"
            )

        self.prestaciones.get_by_id(
            pago.id_prestacion
        )

        return pago

    def get_by_prestacion(
        self,
        id_prestacion: int
    ) -> list[Pago]:

        self.prestaciones.get_by_id(
            id_prestacion
        )

        return self.repository.get_by_prestacion(
            id_prestacion
        )

    def get_saldo(
        self,
        id_prestacion: int
    ) -> Decimal:

        prestacion = self.prestaciones.get_by_id(
            id_prestacion
        )

        total_pagado = self.repository.get_total_pagado(
            id_prestacion
        )

        return prestacion.importe_cobrado - total_pagado

    def create(self, data: PagoCreate) -> Pago:

        self._profesional_autorizado()

        try:

            stmt = select(Prestacion).where(
                Prestacion.id_prestacion == data.id_prestacion
            ).with_for_update()

            prestacion = self.db.scalar(stmt)

            if prestacion is None:
                raise NotFoundError(
                    "Prestacion no encontrada"
                )

            self.prestaciones.get_by_id(
                data.id_prestacion
            )

            zona = timezone(timedelta(hours=-3))

            ahora = datetime.now(zona).replace(
                tzinfo=None
            )

            fecha = data.fecha_pago

            if fecha.tzinfo is not None:
                fecha = fecha.astimezone(zona).replace(
                    tzinfo=None
                )

            if fecha > ahora:
                raise ValidationError(
                    "La fecha de pago no puede ser futura"
                )

            total_pagado = self.repository.get_total_pagado(
                data.id_prestacion
            )

            saldo = (
                prestacion.importe_cobrado - total_pagado
            )

            if data.importe > saldo:
                raise ConflictError(
                    f"El pago supera el saldo pendiente: {saldo}"
                )

            datos = data.model_dump()
            datos["fecha_pago"] = fecha

            pago = self.repository.create(datos)

            self.commit()
            self.db.refresh(pago)

            return pago

        except IntegrityError as error:
            self.db.rollback()
            raise ConflictError(
                "No se pudo registrar el pago"
            ) from error

        except Exception:
            self.db.rollback()
            raise