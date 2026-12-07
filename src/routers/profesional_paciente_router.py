from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from src.config.database import get_db
from src.config.dependencies import require_admin

from src.schemas.profesional_paciente import (
    ProfesionalPacienteCreate,
    ProfesionalPacienteResponse
)

from src.services.profesional_paciente_service import ProfesionalPacienteService


router = APIRouter(
    prefix="/asignaciones",
    tags=["Asignaciones"],
    dependencies=[Depends(require_admin)]
)


@router.get(
    "",
    response_model=list[ProfesionalPacienteResponse]
)
def listar_asignaciones(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    return ProfesionalPacienteService(db).get_all(
        skip, limit
    )


@router.get(
    "/profesional/{id_profesional}",
    response_model=list[ProfesionalPacienteResponse]
)
def obtener_asignaciones_profesional(
    id_profesional: int,
    db: Session = Depends(get_db)
):
    return ProfesionalPacienteService(db).get_by_profesional(
        id_profesional
    )


@router.post(
    "",
    response_model=ProfesionalPacienteResponse,
    status_code=status.HTTP_201_CREATED
)
def crear_asignacion(
    data: ProfesionalPacienteCreate,
    db: Session = Depends(get_db)
):
    return ProfesionalPacienteService(db).create(data)
    