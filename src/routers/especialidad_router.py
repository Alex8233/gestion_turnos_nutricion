from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from src.config.database import get_db
from src.config.dependencies import get_current_user

from src.schemas.especialidad import (
    EspecialidadCreate,
    EspecialidadUpdate,
    EspecialidadResponse
)

from src.services.especialidad_service import EspecialidadService


router = APIRouter(
    prefix="/especialidades",
    tags=["Especialidades"],
    dependencies=[Depends(get_current_user)]
)


@router.get(
    "",
    response_model=list[EspecialidadResponse]
)
def listar_especialidades(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    return EspecialidadService(db).get_all(skip, limit)


@router.get(
    "/{id_especialidad}",
    response_model=EspecialidadResponse
)
def obtener_especialidad(
    id_especialidad: int,
    db: Session = Depends(get_db)
):
    return EspecialidadService(db).get_by_id(
        id_especialidad
    )


@router.post(
    "",
    response_model=EspecialidadResponse,
    status_code=status.HTTP_201_CREATED
)
def crear_especialidad(
    data: EspecialidadCreate,
    db: Session = Depends(get_db)
):
    return EspecialidadService(db).create(data)


@router.patch(
    "/{id_especialidad}",
    response_model=EspecialidadResponse
)
def actualizar_especialidad(
    id_especialidad: int,
    data: EspecialidadUpdate,
    db: Session = Depends(get_db)
):
    return EspecialidadService(db).update(
        id_especialidad,
        data
    )
@router.delete(
    "/{id_especialidad}",
    response_model=EspecialidadResponse
)
def eliminar_especialidad(
    id_especialidad: int,
    db: Session = Depends(get_db)
):
    return EspecialidadService(db).delete(id_especialidad)


@router.patch(
    "/{id_especialidad}/restore",
    response_model=EspecialidadResponse
)
def restaurar_especialidad(
    id_especialidad: int,
    db: Session = Depends(get_db)
):
    return EspecialidadService(db).restore(id_especialidad)