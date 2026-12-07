from datetime import date

from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.turno import Turno
from src.repository.base_repository import SoftDeleteRepository


class TurnoRepository(SoftDeleteRepository[Turno]):

    def __init__(self, db: Session):
        super().__init__(db, Turno)

    def get_by_paciente(
        self,
        id_paciente: int
    ) -> list[Turno]:

        stmt = select(Turno).where(
            Turno.id_paciente == id_paciente,
            Turno.is_active.is_(True)
        ).order_by(
            Turno.fecha,
            Turno.hora
        )

        return list(self.db.scalars(stmt).all())

    def get_by_profesional(
        self,
        id_profesional: int,
        skip: int = 0,
        limit: int = 100
    ) -> list[Turno]:

        stmt = select(Turno).where(
            Turno.id_profesional == id_profesional,
            Turno.is_active.is_(True)
        ).order_by(
            Turno.fecha,
            Turno.hora,
            Turno.id_turno
        ).offset(skip).limit(limit)

        return list(self.db.scalars(stmt).all())

    def get_by_estado(
        self,
        estado: str
    ) -> list[Turno]:

        stmt = select(Turno).where(
            Turno.estado == estado,
            Turno.is_active.is_(True)
        )

        return list(self.db.scalars(stmt).all())

    def get_reservados_por_fecha(
        self,
        id_profesional: int,
        fecha: date
    ) -> list[Turno]:

        stmt = select(Turno).where(
            Turno.id_profesional == id_profesional,
            Turno.fecha == fecha,
            Turno.estado == "Reservado",
            Turno.is_active.is_(True)
        ).order_by(Turno.hora)

        return list(self.db.scalars(stmt).all())