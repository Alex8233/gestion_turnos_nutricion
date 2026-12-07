from datetime import date, datetime, time, timedelta
from decimal import Decimal

from sqlalchemy import select, func
from sqlalchemy.orm import Session

from src.models.turno import Turno
from src.models.persona import Persona
from src.models.profesional import Profesional
from src.models.tipo_consulta import TipoConsulta
from src.models.prestacion import Prestacion
from src.models.pago import Pago


class ReporteRepository:

    def __init__(self, db: Session):
        self.db = db

    def turnos_por_estado(
        self,
        desde: date,
        hasta: date,
        id_profesional: int | None = None
    ):

        stmt = (
            select(
                Turno.estado,
                func.count(Turno.id_turno).label("cantidad")
            )
            .where(
                Turno.is_active.is_(True),
                Turno.fecha >= desde,
                Turno.fecha <= hasta
            )
            .group_by(Turno.estado)
            .order_by(Turno.estado)
        )

        if id_profesional is not None:
            stmt = stmt.where(
                Turno.id_profesional == id_profesional
            )

        return self.db.execute(stmt).mappings().all()

    def turnos_por_profesional(
        self,
        desde: date,
        hasta: date,
        id_profesional: int | None = None
    ):

        stmt = (
            select(
                Profesional.id_profesional,
                Persona.nombre,
                Persona.apellido,
                func.count(Turno.id_turno).label("cantidad")
            )
            .select_from(Turno)
            .join(
                Profesional,
                Turno.id_profesional == Profesional.id_profesional
            )
            .join(
                Persona,
                Profesional.id_persona == Persona.id_persona
            )
            .where(
                Turno.is_active.is_(True),
                Turno.fecha >= desde,
                Turno.fecha <= hasta
            )
            .group_by(
                Profesional.id_profesional,
                Persona.nombre,
                Persona.apellido
            )
            .order_by(Persona.apellido)
        )

        if id_profesional is not None:
            stmt = stmt.where(
                Turno.id_profesional == id_profesional
            )

        return self.db.execute(stmt).mappings().all()

    def turnos_por_modalidad(
        self,
        desde: date,
        hasta: date,
        id_profesional: int | None = None
    ):

        stmt = (
            select(
                TipoConsulta.modalidad,
                func.count(Turno.id_turno).label("cantidad")
            )
            .select_from(Turno)
            .join(
                TipoConsulta,
                Turno.id_tipo_consulta == TipoConsulta.id_tipo_consulta
            )
            .where(
                Turno.is_active.is_(True),
                Turno.fecha >= desde,
                Turno.fecha <= hasta
            )
            .group_by(TipoConsulta.modalidad)
            .order_by(TipoConsulta.modalidad)
        )

        if id_profesional is not None:
            stmt = stmt.where(
                Turno.id_profesional == id_profesional
            )

        return self.db.execute(stmt).mappings().all()

    def ingresos_por_periodo(
        self,
        desde: date,
        hasta: date,
        id_profesional: int | None = None
    ):

        inicio = datetime.combine(desde, time.min)

        fin = datetime.combine(
            hasta + timedelta(days=1),
            time.min
        )

        stmt = (
            select(
                func.coalesce(
                    func.sum(Pago.importe),
                    Decimal("0.00")
                ).label("total_ingresos"),
                func.count(Pago.id_pago).label("cantidad_pagos")
            )
            .select_from(Pago)
            .join(
                Prestacion,
                Pago.id_prestacion == Prestacion.id_prestacion
            )
            .join(
                Turno,
                Prestacion.id_turno == Turno.id_turno
            )
            .where(
                Pago.fecha_pago >= inicio,
                Pago.fecha_pago < fin
            )
        )

        if id_profesional is not None:
            stmt = stmt.where(
                Turno.id_profesional == id_profesional
            )

        return self.db.execute(stmt).mappings().one()

    def prestaciones_con_saldo(
        self,
        id_profesional: int | None = None
    ):

        total_pagado = func.coalesce(
            func.sum(Pago.importe),
            Decimal("0.00")
        )

        saldo = Prestacion.importe_cobrado - total_pagado

        stmt = (
            select(
                Prestacion.id_prestacion,
                Prestacion.id_turno,
                Prestacion.importe_cobrado,
                total_pagado.label("total_pagado"),
                saldo.label("saldo")
            )
            .select_from(Prestacion)
            .join(
                Turno,
                Prestacion.id_turno == Turno.id_turno
            )
            .outerjoin(
                Pago,
                Prestacion.id_prestacion == Pago.id_prestacion
            )
            .group_by(
                Prestacion.id_prestacion,
                Prestacion.id_turno,
                Prestacion.importe_cobrado
            )
            .having(saldo > 0)
            .order_by(Prestacion.id_prestacion)
        )

        if id_profesional is not None:
            stmt = stmt.where(
                Turno.id_profesional == id_profesional
            )

        return self.db.execute(stmt).mappings().all()