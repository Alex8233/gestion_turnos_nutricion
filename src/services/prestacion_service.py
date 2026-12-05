from datetime import datetime, timezone, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from src.models.prestacion import Prestacion
from src.models.turno import Turno

from src.repository.prestacion_repository import PrestacionRepository

from src.schemas.prestacion import PrestacionCreate

from src.services.base_service import BaseService
from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError
)


class PrestacionService(BaseService):

    def __init__(self, db: Session):
        super().__init__(db)
        self.repository = PrestacionRepository(db)

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[Prestacion]:

        return self.repository.get_all(skip, limit)

    def get_by_id(
        self,
        id_prestacion: int
    ) -> Prestacion:

        prestacion = self.repository.get_by_id(
            id_prestacion
        )

        if prestacion is None:
            raise NotFoundError(
                "Prestacion no encontrada"
            )

        return prestacion

    def create(
        self,
        data: PrestacionCreate
    ) -> Prestacion:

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