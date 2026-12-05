from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.paciente import Paciente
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
