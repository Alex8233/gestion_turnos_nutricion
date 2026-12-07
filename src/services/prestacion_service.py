from datetime import datetime, timezone, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from src.models.prestacion import Prestacion
from src.models.turno import Turno
from src.models.user import User

from src.repository.prestacion_repository import PrestacionRepository
from src.repository.profesional_repository import ProfesionalRepository

from src.schemas.prestacion import PrestacionCreate

from src.services.base_service import BaseService
from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError,
    PermissionDeniedError
)


class PrestacionService(BaseService):

    def __init__(
        self,
        db: Session,
        current_user: User | None = None
    ):
        super().__init__(db)

        self.repository = PrestacionRepository(db)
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

    def _validar_propietario(
        self,
        id_profesional: int
    ) -> None:

        autorizado = self._profesional_autorizado()

        if (
            autorizado is not None
            and autorizado != id_profesional
        ):
            raise PermissionDeniedError(
                "No tiene permiso sobre esta prestacion"
            )

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[Prestacion]:

        autorizado = self._profesional_autorizado()

        if autorizado is None:
            return self.repository.get_all(skip, limit)

        return self.repository.get_by_profesional(
            autorizado,
            skip,
            limit
        )

    def get_by_id(
        self,
        id_prestacion: int
    ) -> Prestacion:

        self._profesional_autorizado()

        prestacion = self.repository.get_by_id(
            id_prestacion
        )

        if prestacion is None:
            raise NotFoundError(
                "Prestacion no encontrada"
            )

        turno = self.db.get(
            Turno,
            prestacion.id_turno
        )

        if turno is None:
            raise NotFoundError(
                "Turno no encontrado"
            )

        self._validar_propietario(
            turno.id_profesional
        )

        return prestacion

    def create(
        self,
        data: PrestacionCreate
    ) -> Prestacion:

        self._profesional_autorizado()

        try:

            stmt = select(Turno).where(
                Turno.id_turno == data.id_turno,
                Turno.is_active.is_(True)
            ).with_for_update()

            turno = self.db.scalar(stmt)

            if turno is None:
                raise NotFoundError(
                    "Turno inexistente o inactivo"
                )

            self._validar_propietario(
                turno.id_profesional
            )

            if turno.estado != "Realizado":
                raise ValidationError(
                    "El turno debe estar realizado"
                )

            existente = self.repository.get_by_turno(
                data.id_turno
            )

            if existente is not None:
                raise ConflictError(
                    "El turno ya tiene una prestacion"
                )

            zona = timezone(timedelta(hours=-3))

            ahora = datetime.now(zona).replace(
                tzinfo=None
            )

            fecha = data.fecha_realizacion

            if fecha.tzinfo is not None:
                fecha = fecha.astimezone(zona).replace(
                    tzinfo=None
                )

            inicio_turno = datetime.combine(
                turno.fecha,
                turno.hora
            )

            if fecha > ahora:
                raise ValidationError(
                    "La fecha no puede ser futura"
                )

            if fecha < inicio_turno:
                raise ValidationError(
                    "La fecha es anterior al turno"
                )

            datos = data.model_dump()
            datos["fecha_realizacion"] = fecha

            prestacion = self.repository.create(datos)

            self.commit()
            self.db.refresh(prestacion)

            return prestacion

        except IntegrityError as error:
            self.db.rollback()
            raise ConflictError(
                "No se pudo registrar la prestacion"
            ) from error

        except Exception:
            self.db.rollback()
            raise