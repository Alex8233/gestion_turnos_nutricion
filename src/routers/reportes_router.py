from datetime import date

from fastapi import APIRouter, Depends, Query
from sqlalchemy.orm import Session

from src.config.database import get_db
from src.config.dependencies import get_current_user

from src.models.user import User

from src.services.reporte_service import ReporteService

from src.schemas.reporte import (
    TurnosPorEstado,
    TurnosPorProfesional,
    TurnosPorModalidad,
    IngresosPorPeriodo,
    PrestacionConSaldo
)


router = APIRouter(
    prefix="/reportes",
    tags=["Reportes"]
)


@router.get(
    "/turnos-por-estado",
    response_model=list[TurnosPorEstado]
)
def turnos_por_estado(
    desde: date,
    hasta: date,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return ReporteService(db, current_user).turnos_por_estado(
        desde, hasta
    )


@router.get(
    "/turnos-por-profesional",
    response_model=list[TurnosPorProfesional]
)
def turnos_por_profesional(
    desde: date,
    hasta: date,
    id_profesional: int | None = Query(None, gt=0),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return ReporteService(db, current_user).turnos_por_profesional(
        desde,
        hasta,
        id_profesional
    )


@router.get(
    "/turnos-por-modalidad",
    response_model=list[TurnosPorModalidad]
)
def turnos_por_modalidad(
    desde: date,
    hasta: date,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return ReporteService(db, current_user).turnos_por_modalidad(
        desde, hasta
    )


@router.get(
    "/ingresos",
    response_model=IngresosPorPeriodo
)
def ingresos_por_periodo(
    desde: date,
    hasta: date,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return ReporteService(db, current_user).ingresos_por_periodo(
        desde, hasta
    )


@router.get(
    "/prestaciones-con-saldo",
    response_model=list[PrestacionConSaldo]
)
def prestaciones_con_saldo(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return ReporteService(db, current_user).prestaciones_con_saldo()