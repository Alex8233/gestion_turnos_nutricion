from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.persona import Persona
from src.repository.base_repository import SoftDeleteRepository


class PersonaRepository(SoftDeleteRepository[Persona]):

    def __init__(self, db: Session):
        super().__init__(db, Persona)

    def get_by_dni(self, dni: str) -> Persona | None:

        stmt = select(Persona).where(
            Persona.dni == dni
        )

        return self.db.scalars(stmt).first()
