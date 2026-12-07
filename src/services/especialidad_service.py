from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from src.models.especialidad import Especialidad
from src.models.profesional import Profesional
from src.models.profesional_especialidad import ProfesionalEspecialidad

from src.repository.especialidad_repository import EspecialidadRepository

from src.schemas.especialidad import (
    EspecialidadCreate,
    EspecialidadUpdate
)

from src.services.base_service import BaseService
from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError
)


class EspecialidadService(BaseService):

    def __init__(self, db: Session):
        super().__init__(db)
        self.repository = EspecialidadRepository(db)

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[Especialidad]:

        return self.repository.get_all(skip, limit)

    def get_by_id(
        self,
        id_especialidad: int
    ) -> Especialidad:

        especialidad = self.repository.get_by_id(
            id_especialidad
        )

        if especialidad is None:
            raise NotFoundError(
                "Especialidad no encontrada"
            )

        return especialidad

    def create(
        self,
        data: EspecialidadCreate
    ) -> Especialidad:

        try:
            existente = self.repository.get_by_nombre(
                data.nombre
            )

            if existente is not None:
                raise ConflictError(
                    "La especialidad ya existe"
                )

            especialidad = self.repository.create(
                data.model_dump()
            )

            self.commit()
            self.db.refresh(especialidad)

            return especialidad

        except IntegrityError as error:
            self.db.rollback()
            raise ConflictError(
                "No se pudo crear la especialidad"
            ) from error

        except Exception:
            self.db.rollback()
            raise

    def update(
        self,
        id_especialidad: int,
        data: EspecialidadUpdate
    ) -> Especialidad:

        try:
            especialidad = self.get_by_id(id_especialidad)

            cambios = data.model_dump(exclude_unset=True)

            if "nombre" in cambios:

                if cambios["nombre"] is None:
                    raise ValidationError(
                        "El nombre no puede ser nulo"
                    )

                existente = self.repository.get_by_nombre(
                    cambios["nombre"]
                )

                if (
                    existente is not None
                    and existente.id_especialidad != id_especialidad
                ):
                    raise ConflictError(
                        "El nombre ya existe"
                    )

            especialidad = self.repository.update(
                especialidad,
                cambios
            )

            self.commit()
            self.db.refresh(especialidad)

            return especialidad

        except IntegrityError as error:
            self.db.rollback()
            raise ConflictError(
                "No se pudo actualizar la especialidad"
            ) from error

        except Exception:
            self.db.rollback()
            raise

    def delete(
        self,
        id_especialidad: int
    ) -> Especialidad:

        try:
            especialidad = self.get_by_id(id_especialidad)

            stmt = (
                select(ProfesionalEspecialidad.id_profesional)
                .join(
                    Profesional,
                    Profesional.id_profesional ==
                    ProfesionalEspecialidad.id_profesional
                )
                .where(
                    ProfesionalEspecialidad.id_especialidad ==
                    id_especialidad,
                    Profesional.is_active.is_(True)
                )
                .limit(1)
            )

            if self.db.scalar(stmt) is not None:
                raise ConflictError(
                    "La especialidad tiene profesionales activos asociados"
                )

            self.repository.soft_delete(especialidad)

            self.commit()
            self.db.refresh(especialidad)

            return especialidad

        except Exception:
            self.db.rollback()
            raise

    def restore(
        self,
        id_especialidad: int
    ) -> Especialidad:

        try:
            especialidad = self.repository.get_by_id(
                id_especialidad,
                include_inactive=True
            )

            if especialidad is None:
                raise NotFoundError(
                    "Especialidad no encontrada"
                )

            if especialidad.is_active:
                raise ConflictError(
                    "La especialidad ya esta activa"
                )

            self.repository.restore(especialidad)

            self.commit()
            self.db.refresh(especialidad)

            return especialidad

        except Exception:
            self.db.rollback()
            raise