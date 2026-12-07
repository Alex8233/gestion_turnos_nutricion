from decimal import Decimal

from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from src.config.database import get_db
from src.config.dependencies import get_current_user

from src.models.user import User

from src.schemas.pago import (
    PagoCreate,
    PagoResponse
)

from src.services.pago_service import PagoService


router = APIRouter(
    prefix="/pagos",
    tags=["Pagos"]
)


@router.get(
    "",
    response_model=list[PagoResponse]
)
def listar_pagos(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return PagoService(db, current_user).get_all(
        skip, limit
    )


@router.get(
    "/{id_pago}",
    response_model=PagoResponse
)
def obtener_pago(
    id_pago: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return PagoService(db, current_user).get_by_id(
        id_pago
    )


@router.get(
    "/prestacion/{id_prestacion}",
    response_model=list[PagoResponse]
)
def pagos_por_prestacion(
    id_prestacion: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return PagoService(db, current_user).get_by_prestacion(
        id_prestacion
    )


@router.get(
    "/prestacion/{id_prestacion}/saldo"
)
def obtener_saldo(
    id_prestacion: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> dict[str, int | Decimal]:

    saldo = PagoService(db, current_user).get_saldo(
        id_prestacion
    )

    return {
        "id_prestacion": id_prestacion,
        "saldo": saldo
    }


@router.post(
    "",
    response_model=PagoResponse,
    status_code=status.HTTP_201_CREATED
)
def registrar_pago(
    data: PagoCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return PagoService(db, current_user).create(data)