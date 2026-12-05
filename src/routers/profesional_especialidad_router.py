from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from src.config.database import get_db
from src.config.dependencies import get_current_user

from src.schemas.profesional_especialidad import (
    ProfesionalEspecialidadCreate,
    ProfesionalEspecialidadResponse
)

from src.services.profesional_especialidad_service import (
    ProfesionalEspecialidadService
)


router = APIRouter(
    prefix="/profesional-especialidades",
    tags=["Profesional especialidades"],
    dependencies=[Depends(get_current_user)]
)


@router.get(
    "",
    response_model=list[ProfesionalEspecialidadResponse]
)
def listar_asignaciones(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    return ProfesionalEspecialidadService(db).get_all(
        skip,
        limit
    )


@router.get(
    "/profesional/{id_profesional}",
    response_model=list[ProfesionalEspecialidadResponse]
)
def especialidades_por_profesional(
    id_profesional: int,
    db: Session = Depends(get_db)
):
    return ProfesionalEspecialidadService(
        db
    ).get_by_profesional(id_profesional)


@router.post(
    "",
    response_model=ProfesionalEspecialidadResponse,
    status_code=status.HTTP_201_CREATED
)
def asignar_especialidad(
    data: ProfesionalEspecialidadCreate,
    db: Session = Depends(get_db)
):
    return ProfesionalEspecialidadService(db).create(data)