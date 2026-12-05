from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from src.models.paciente import Paciente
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
        self.personas = PersonaRepository(db)

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[Paciente]:

        return self.repository.get_all(skip, limit)

    def get_by_id(self, id_paciente: int) -> Paciente:

        paciente = self.repository.get_by_id(id_paciente)

        if paciente is None:
            raise NotFoundError("Paciente no encontrado")

        return paciente

    def create(self, data: PacienteCreate) -> Paciente:

        persona = self.personas.get_by_id(data.id_persona)

        if persona is None:
            raise NotFoundError(
                "La persona no existe o esta inactiva"
            )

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
                "No se pudo registrar el paciente"
            ) from error