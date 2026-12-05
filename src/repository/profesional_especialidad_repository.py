from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.profesional_especialidad import ProfesionalEspecialidad
from src.repository.base_repository import BaseRepository


class ProfesionalEspecialidadRepository(
    BaseRepository[ProfesionalEspecialidad]
):

    def __init__(self, db: Session):
        super().__init__(db, ProfesionalEspecialidad)

    def get_by_profesional(
        self,
        id_profesional: int
    ) -> list[ProfesionalEspecialidad]:

        stmt = select(
            ProfesionalEspecialidad
        ).where(
            ProfesionalEspecialidad.id_profesional
            == id_profesional
        )

        return list(self.db.scalars(stmt).all())
        