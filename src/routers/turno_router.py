from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from src.config.database import get_db
from src.config.dependencies import get_current_user

from src.models.user import User

from src.schemas.turno import (
    TurnoCreate,
    TurnoUpdate,
    TurnoResponse,
    TurnoEstadoUpdate
)

from src.services.turno_service import TurnoService


router = APIRouter(
    prefix="/turnos",
    tags=["Turnos"]
)


@router.get(
    "",
    response_model=list[TurnoResponse]
)
def listar_turnos(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return TurnoService(
        db, current_user
    ).get_all(skip, limit)


@router.get(
    "/{id_turno}",
    response_model=TurnoResponse
)
def obtener_turno(
    id_turno: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return TurnoService(
        db, current_user
    ).get_by_id(id_turno)


@router.post(
    "",
    response_model=TurnoResponse,
    status_code=status.HTTP_201_CREATED
)
def crear_turno(
    data: TurnoCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return TurnoService(
        db, current_user
    ).create(data)


@router.patch(
    "/{id_turno}",
    response_model=TurnoResponse
)
def reprogramar_turno(
    id_turno: int,
    data: TurnoUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return TurnoService(
        db, current_user
    ).update(id_turno, data)


@router.patch(
    "/{id_turno}/estado",
    response_model=TurnoResponse
)
def cambiar_estado(
    id_turno: int,
    data: TurnoEstadoUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return TurnoService(
        db, current_user
    ).cambiar_estado(id_turno, data)


@router.delete(
    "/{id_turno}",
    response_model=TurnoResponse
)
def eliminar_turno(
    id_turno: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return TurnoService(
        db, current_user
    ).delete(id_turno)


@router.patch(
    "/{id_turno}/restore",
    response_model=TurnoResponse
)
def restaurar_turno(
    id_turno: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):

    return TurnoService(
        db, current_user
    ).restore(id_turno)