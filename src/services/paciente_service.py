from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select

from src.models.paciente import Paciente
from src.models.turno import Turno

from src.repository.paciente_repository import PacienteRepository
from src.repository.persona_repository import PersonaRepository

from src.schemas.paciente import PacienteCreate

from src.services.base_service import BaseService
from src.services.exceptions import (
    NotFoundError,
    ConflictError
)


class PacienteService(BaseService):

    def __init__(self, db: Session):
        super().__init__(db)

        self.repository = PacienteRepository(db)
        self.persona_repository = PersonaRepository(db)

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[Paciente]:

        return self.repository.get_all(skip, limit)

    def get_by_id(
        self,
        id_paciente: int
    ) -> Paciente:

        paciente = self.repository.get_by_id(id_paciente)

        if paciente is None:
            raise NotFoundError("Paciente no encontrado")

        return paciente

    def create(
        self,
        data: PacienteCreate
    ) -> Paciente:

        persona = self.persona_repository.get_by_id(
            data.id_persona
        )

        if persona is None:
            raise NotFoundError("Persona no encontrada")

        existente = self.repository.get_by_persona(
            data.id_persona
        )

        if existente is not None:
            raise ConflictError(
                "La persona ya esta registrada como paciente"
            )

        try:
            paciente = self.repository.create(
                data.model_dump()
            )

            self.commit()
            self.db.refresh(paciente)

            return paciente

        except IntegrityError as error:
            self.db.rollback()

            raise ConflictError(
                "No se pudo crear el paciente"
            ) from error

        except Exception:
            self.db.rollback()
            raise

    def delete(
        self,
        id_paciente: int
    ) -> Paciente:

        try:
            paciente = self.get_by_id(id_paciente)

            stmt = select(Turno.id_turno).where(
                Turno.id_paciente == id_paciente,
                Turno.is_active.is_(True),
                Turno.estado == "Reservado"
            ).limit(1)

            turno = self.db.scalar(stmt)

            if turno is not None:
                raise ConflictError(
                    "El paciente tiene turnos reservados"
                )

            self.repository.soft_delete(paciente)

            self.commit()
            self.db.refresh(paciente)

            return paciente

        except Exception:
            self.db.rollback()
            raise

    def restore(
        self,
        id_paciente: int
    ) -> Paciente:

        try:
            paciente = self.repository.get_by_id(
                id_paciente,
                include_inactive=True
            )

            if paciente is None:
                raise NotFoundError(
                    "Paciente no encontrado"
                )

            if paciente.is_active:
                raise ConflictError(
                    "El paciente ya esta activo"
                )

            persona = self.persona_repository.get_by_id(
                paciente.id_persona
            )

            if persona is None:
                raise ConflictError(
                    "Primero debe restaurar la persona asociada"
                )

            self.repository.restore(paciente)

            self.commit()
            self.db.refresh(paciente)

            return paciente

        except Exception:
            self.db.rollback()
            raise