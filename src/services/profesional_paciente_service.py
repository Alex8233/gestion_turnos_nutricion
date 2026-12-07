from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from src.models.profesional_paciente import ProfesionalPaciente

from src.repository.profesional_paciente_repository import ProfesionalPacienteRepository
from src.repository.profesional_repository import ProfesionalRepository
from src.repository.paciente_repository import PacienteRepository

from src.schemas.profesional_paciente import ProfesionalPacienteCreate

from src.services.base_service import BaseService
from src.services.exceptions import (
    NotFoundError,
    ConflictError
)


class ProfesionalPacienteService(BaseService):

    def __init__(self, db: Session):
        super().__init__(db)

        self.repository = ProfesionalPacienteRepository(db)
        self.profesionales = ProfesionalRepository(db)
        self.pacientes = PacienteRepository(db)

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[ProfesionalPaciente]:

        return self.repository.get_all(skip, limit)

    def get_by_profesional(
        self,
        id_profesional: int
    ) -> list[ProfesionalPaciente]:

        profesional = self.profesionales.get_by_id(
            id_profesional
        )

        if profesional is None:
            raise NotFoundError(
                "Profesional inexistente o inactivo"
            )

        return self.repository.get_by_profesional(
            id_profesional
        )

    def create(
        self,
        data: ProfesionalPacienteCreate
    ) -> ProfesionalPaciente:

        profesional = self.profesionales.get_by_id(
            data.id_profesional
        )

        if profesional is None:
            raise NotFoundError(
                "Profesional inexistente o inactivo"
            )

        paciente = self.pacientes.get_by_id(
            data.id_paciente
        )

        if paciente is None:
            raise NotFoundError(
                "Paciente inexistente o inactivo"
            )

        if self.repository.existe_asignacion(
            data.id_profesional,
            data.id_paciente
        ):
            raise ConflictError(
                "El paciente ya esta asignado a este profesional"
            )

        try:
            asignacion = self.repository.create(
                data.model_dump()
            )

            self.commit()
            self.db.refresh(asignacion)

            return asignacion

        except IntegrityError as error:
            self.db.rollback()

            raise ConflictError(
                "No se pudo crear la asignacion"
            ) from error

        except Exception:
            self.db.rollback()
            raise