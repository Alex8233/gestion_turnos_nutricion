from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.profesional import Profesional
from src.repository.base_repository import SoftDeleteRepository


class ProfesionalRepository(
    SoftDeleteRepository[Profesional]
):

    def __init__(self, db: Session):
        super().__init__(db, Profesional)

    def get_by_matricula(
        self,
        matricula: str
    ) -> Profesional | None:

        stmt = select(Profesional).where(
            Profesional.matricula == matricula
        )

        return self.db.scalars(stmt).first()

    def get_by_persona(
        self,
        id_persona: int
    ) -> Profesional | None:

        stmt = select(Profesional).where(
            Profesional.id_persona == id_persona
        )

        return self.db.scalars(stmt).first()