from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.paciente import Paciente
from src.models.profesional_paciente import ProfesionalPaciente
from src.repository.base_repository import SoftDeleteRepository


class PacienteRepository(SoftDeleteRepository[Paciente]):

    def __init__(self, db: Session):
        super().__init__(db, Paciente)

    def get_by_persona(
        self,
        id_persona: int
    ) -> Paciente | None:

        stmt = select(Paciente).where(
            Paciente.id_persona == id_persona
        )

        return self.db.scalars(stmt).first()

    def get_by_profesional(
        self,
        id_profesional: int,
        skip: int = 0,
        limit: int = 100
    ) -> list[Paciente]:

        stmt = (
            select(Paciente)
            .join(
                ProfesionalPaciente,
                Paciente.id_paciente ==
                ProfesionalPaciente.id_paciente
            )
            .where(
                ProfesionalPaciente.id_profesional ==
                id_profesional,
                Paciente.is_active.is_(True)
            )
            .order_by(Paciente.id_paciente)
            .offset(skip)
            .limit(limit)
        )

        return list(self.db.scalars(stmt).all())