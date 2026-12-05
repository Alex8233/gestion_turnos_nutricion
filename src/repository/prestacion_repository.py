from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.prestacion import Prestacion
from src.repository.base_repository import BaseRepository


class PrestacionRepository(BaseRepository[Prestacion]):

    def __init__(self, db: Session):
        super().__init__(db, Prestacion)

    def get_by_turno(
        self,
        id_turno: int
    ) -> Prestacion | None:

        stmt = select(Prestacion).where(
            Prestacion.id_turno == id_turno
        )

        return self.db.scalars(stmt).first()