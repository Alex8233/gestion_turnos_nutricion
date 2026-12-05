from datetime import date

from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from src.models.profesional_especialidad import ProfesionalEspecialidad

from src.repository.profesional_especialidad_repository import ProfesionalEspecialidadRepository
from src.repository.profesional_repository import ProfesionalRepository
from src.repository.especialidad_repository import EspecialidadRepository

from src.schemas.profesional_especialidad import ProfesionalEspecialidadCreate

from src.services.base_service import BaseService
from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError
)


class ProfesionalEspecialidadService(BaseService):

    def __init__(self, db: Session):
        super().__init__(db)

        self.repository = ProfesionalEspecialidadRepository(db)
        self.profesionales = ProfesionalRepository(db)
        self.especialidades = EspecialidadRepository(db)

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[ProfesionalEspecialidad]:

        return self.repository.get_all(skip, limit)

    def get_by_profesional(
        self,
        id_profesional: int
    ) -> list[ProfesionalEspecialidad]:

        if self.profesionales.get_by_id(id_profesional) is None:
            raise NotFoundError(
                "Profesional no encontrado"
            )

        return self.repository.get_by_profesional(
            id_profesional
        )

    def create(
        self,
        data: ProfesionalEspecialidadCreate
    ) -> ProfesionalEspecialidad:

        if self.profesionales.get_by_id(data.id_profesional) is None:
            raise NotFoundError(
                "Profesional inexistente o inactivo"
            )

        if self.especialidades.get_by_id(data.id_especialidad) is None:
            raise NotFoundError(
                "Especialidad inexistente o inactiva"
            )

        if data.fecha_acreditacion > date.today():
            raise ValidationError(
                "La fecha de acreditacion no puede ser futura"
            )

        existente = self.repository.get_by_id(
            (
                data.id_profesional,
                data.id_especialidad
            )
        )

        if existente is not None:
            raise ConflictError(
                "El profesional ya posee esa especialidad"
            )

        try:
            relacion = self.repository.create(
                data.model_dump()
            )

            self.commit()
            self.db.refresh(relacion)

            return relacion

        except IntegrityError as error:
            self.db.rollback()
            raise ConflictError(
                "No se pudo asignar la especialidad"
            ) from error