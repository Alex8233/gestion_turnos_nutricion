from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.especialidad import Especialidad
from src.repository.base_repository import SoftDeleteRepository


class EspecialidadRepository(
    SoftDeleteRepository[Especialidad]
):

    def __init__(self, db: Session):
        super().__init__(db, Especialidad)

    def get_by_nombre(
        self,
        nombre: str
    ) -> Especialidad | None:

        stmt = select(Especialidad).where(
            Especialidad.nombre == nombre
        )

        return self.db.scalars(stmt).first()
