from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.prestacion import Prestacion
from src.models.turno import Turno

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

    def get_by_profesional(
        self,
        id_profesional: int,
        skip: int = 0,
        limit: int = 100
    ) -> list[Prestacion]:

        stmt = (
            select(Prestacion)
            .join(
                Turno,
                Prestacion.id_turno == Turno.id_turno
            )
            .where(
                Turno.id_profesional == id_profesional
            )
            .order_by(Prestacion.id_prestacion)
            .offset(skip)
            .limit(limit)
        )

        return list(self.db.scalars(stmt).all())