from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select

from src.models.turno import Turno
from src.models.profesional import Profesional

from src.repository.profesional_repository import ProfesionalRepository
from src.repository.persona_repository import PersonaRepository

from src.schemas.profesional import (
    ProfesionalCreate,
    ProfesionalUpdate
)

from src.services.base_service import BaseService

from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError
)


class ProfesionalService(BaseService):

    def __init__(self, db: Session):
        super().__init__(db)

        self.repository = ProfesionalRepository(db)
        self.persona_repository = PersonaRepository(db)

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[Profesional]:

        return self.repository.get_all(skip, limit)

    def get_by_id(
        self,
        id_profesional: int
    ) -> Profesional:

        profesional = self.repository.get_by_id(
            id_profesional
        )

        if profesional is None:
            raise NotFoundError(
                "Profesional no encontrado"
            )

        return profesional

    def create(
        self,
        data: ProfesionalCreate
    ) -> Profesional:

        persona = self.persona_repository.get_by_id(
            data.id_persona
        )

        if persona is None:
            raise NotFoundError(
                "La persona no existe o esta inactiva"
            )

        if self.repository.get_by_persona(data.id_persona):
            raise ConflictError(
                "La persona ya es profesional"
            )

        if self.repository.get_by_matricula(data.matricula):
            raise ConflictError(
                "La matricula ya esta registrada"
            )

        try:
            profesional = self.repository.create(
                data.model_dump()
            )

            self.commit()
            self.db.refresh(profesional)

            return profesional

        except IntegrityError as error:
            self.db.rollback()

            raise ConflictError(
                "No se pudo registrar el profesional"
            ) from error

    def update(
        self,
        id_profesional: int,
        data: ProfesionalUpdate
    ) -> Profesional:

        profesional = self.get_by_id(id_profesional)

        cambios = data.model_dump(exclude_unset=True)

        if "matricula" in cambios:

            if cambios["matricula"] is None:
                raise ValidationError(
                    "La matricula no puede ser nula"
                )

            existente = self.repository.get_by_matricula(
                cambios["matricula"]
            )

            if (
                existente is not None
                and existente.id_profesional != id_profesional
            ):
                raise ConflictError(
                    "La matricula ya esta registrada"
                )

        try:
            profesional = self.repository.update(
                profesional,
                cambios
            )

            self.commit()
            self.db.refresh(profesional)

            return profesional

        except IntegrityError as error:
            self.db.rollback()

            raise ConflictError(
                "No se pudo actualizar el profesional"
            ) from error

    def delete(
        self,
        id_profesional: int
    ) -> Profesional:

        try:
            profesional = self.get_by_id(id_profesional)

            stmt = select(Turno.id_turno).where(
                Turno.id_profesional == id_profesional,
                Turno.is_active.is_(True),
                Turno.estado == "Reservado"
            ).limit(1)

            turno = self.db.scalar(stmt)

            if turno is not None:
                raise ConflictError(
                    "El profesional tiene turnos reservados"
                )

            self.repository.soft_delete(profesional)

            self.commit()
            self.db.refresh(profesional)

            return profesional

        except Exception:
            self.db.rollback()
            raise

    def restore(
        self,
        id_profesional: int
    ) -> Profesional:

        try:
            profesional = self.repository.get_by_id(
                id_profesional,
                include_inactive=True
            )

            if profesional is None:
                raise NotFoundError(
                    "Profesional no encontrado"
                )

            if profesional.is_active:
                raise ConflictError(
                    "El profesional ya esta activo"
                )

            persona = self.persona_repository.get_by_id(
                profesional.id_persona
            )

            if persona is None:
                raise ConflictError(
                    "Primero debe restaurar la persona asociada"
                )

            self.repository.restore(profesional)

            self.commit()
            self.db.refresh(profesional)

            return profesional

        except Exception:
            self.db.rollback()
            raise