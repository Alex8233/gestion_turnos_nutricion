from decimal import Decimal

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from src.models.pago import Pago
from src.models.prestacion import Prestacion
from src.models.turno import Turno

from src.repository.base_repository import BaseRepository


class PagoRepository(BaseRepository[Pago]):

    def __init__(self, db: Session):
        super().__init__(db, Pago)

    def get_by_prestacion(
        self,
        id_prestacion: int
    ) -> list[Pago]:

        stmt = select(Pago).where(
            Pago.id_prestacion == id_prestacion
        )

        return list(self.db.scalars(stmt).all())

    def get_total_pagado(
        self,
        id_prestacion: int
    ) -> Decimal:

        stmt = select(
            func.coalesce(func.sum(Pago.importe), 0)
        ).where(
            Pago.id_prestacion == id_prestacion
        )

        resultado = self.db.scalar(stmt)

        return Decimal(str(resultado or 0))

    def get_by_profesional(
        self,
        id_profesional: int,
        skip: int = 0,
        limit: int = 100
    ) -> list[Pago]:

        stmt = (
            select(Pago)
            .join(
                Prestacion,
                Pago.id_prestacion == Prestacion.id_prestacion
            )
            .join(
                Turno,
                Prestacion.id_turno == Turno.id_turno
            )
            .where(
                Turno.id_profesional == id_profesional
            )
            .order_by(Pago.id_pago)
            .offset(skip)
            .limit(limit)
        )

        return list(self.db.scalars(stmt).all())