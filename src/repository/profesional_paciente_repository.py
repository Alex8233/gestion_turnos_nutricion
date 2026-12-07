from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.profesional_paciente import ProfesionalPaciente
from src.repository.base_repository import BaseRepository


class ProfesionalPacienteRepository(
    BaseRepository[ProfesionalPaciente]
):

    def __init__(self, db: Session):
        super().__init__(db, ProfesionalPaciente)

    def existe_asignacion(
        self,
        id_profesional: int,
        id_paciente: int
    ) -> bool:

        stmt = select(ProfesionalPaciente).where(
            ProfesionalPaciente.id_profesional == id_profesional,
            ProfesionalPaciente.id_paciente == id_paciente
        )

        return self.db.scalars(stmt).first() is not None

    def get_by_profesional(
        self,
        id_profesional: int
    ) -> list[ProfesionalPaciente]:

        stmt = select(ProfesionalPaciente).where(
            ProfesionalPaciente.id_profesional == id_profesional
        )

        return list(self.db.scalars(stmt).all())

    def get_by_paciente(
        self,
        id_paciente: int
    ) -> list[ProfesionalPaciente]:

        stmt = select(ProfesionalPaciente).where(
            ProfesionalPaciente.id_paciente == id_paciente
        )

        return list(self.db.scalars(stmt).all())