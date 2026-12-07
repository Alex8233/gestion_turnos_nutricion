from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from src.config.database import get_db
from src.config.dependencies import get_current_user
from src.models.user import User

from src.schemas.prestacion import (
    PrestacionCreate,
    PrestacionResponse
)

from src.services.prestacion_service import PrestacionService


router = APIRouter(
    prefix="/prestaciones",
    tags=["Prestaciones"]
)


@router.get(
    "",
    response_model=list[PrestacionResponse]
)
def listar_prestaciones(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return PrestacionService(db, current_user).get_all(
        skip,
        limit
    )


@router.get(
    "/{id_prestacion}",
    response_model=PrestacionResponse
)
def obtener_prestacion(
    id_prestacion: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return PrestacionService(db, current_user).get_by_id(
        id_prestacion
    )


@router.post(
    "",
    response_model=PrestacionResponse,
    status_code=status.HTTP_201_CREATED
)
def crear_prestacion(
    data: PrestacionCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return PrestacionService(db, current_user).create(data)