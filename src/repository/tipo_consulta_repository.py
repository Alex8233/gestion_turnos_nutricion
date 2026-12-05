from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.tipo_consulta import TipoConsulta
from src.repository.base_repository import SoftDeleteRepository


class TipoConsultaRepository(
    SoftDeleteRepository[TipoConsulta]
):

    def __init__(self, db: Session):
        super().__init__(db, TipoConsulta)

    def get_by_modalidad(
        self,
        modalidad: str
    ) -> list[TipoConsulta]:

        stmt = select(TipoConsulta).where(
            TipoConsulta.modalidad == modalidad,
            TipoConsulta.is_active.is_(True)
        )

        return list(self.db.scalars(stmt).all())

    def get_by_nombre_modalidad(
        self,
        nombre: str,
        modalidad: str
    ) -> TipoConsulta | None:

        stmt = select(TipoConsulta).where(
            TipoConsulta.nombre == nombre,
            TipoConsulta.modalidad == modalidad
        )

        return self.db.scalars(stmt).first()
