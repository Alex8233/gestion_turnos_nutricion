from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from src.config.database import get_db
from src.config.dependencies import get_current_user

from src.schemas.profesional import (
    ProfesionalCreate,
    ProfesionalUpdate,
    ProfesionalResponse
)

from src.services.profesional_service import ProfesionalService


router = APIRouter(
    prefix="/profesionales",
    tags=["Profesionales"],
    dependencies=[Depends(get_current_user)]
)


@router.get(
    "",
    response_model=list[ProfesionalResponse]
)
def listar_profesionales(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    return ProfesionalService(db).get_all(skip, limit)


@router.get(
    "/{id_profesional}",
    response_model=ProfesionalResponse
)
def obtener_profesional(
    id_profesional: int,
    db: Session = Depends(get_db)
):
    return ProfesionalService(db).get_by_id(
        id_profesional
    )


@router.post(
    "",
    response_model=ProfesionalResponse,
    status_code=status.HTTP_201_CREATED
)
def crear_profesional(
    data: ProfesionalCreate,
    db: Session = Depends(get_db)
):
    return ProfesionalService(db).create(data)


@router.patch(
    "/{id_profesional}",
    response_model=ProfesionalResponse
)
def actualizar_profesional(
    id_profesional: int,
    data: ProfesionalUpdate,
    db: Session = Depends(get_db)
):
    return ProfesionalService(db).update(
        id_profesional,
        data
    )
@router.delete(
    "/{id_profesional}",
    response_model=ProfesionalResponse
)
def eliminar_profesional(
    id_profesional: int,
    db: Session = Depends(get_db)
):
    return ProfesionalService(db).delete(id_profesional)


@router.patch(
    "/{id_profesional}/restore",
    response_model=ProfesionalResponse
)
def restaurar_profesional(
    id_profesional: int,
    db: Session = Depends(get_db)
):
    return ProfesionalService(db).restore(id_profesional)