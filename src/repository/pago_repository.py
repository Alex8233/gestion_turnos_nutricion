from decimal import Decimal

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from src.models.pago import Pago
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