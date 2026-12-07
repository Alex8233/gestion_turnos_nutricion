from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from src.config.database import get_db
from src.config.dependencies import (
    get_current_user,
    require_admin
)

from src.models.user import User

from src.schemas.paciente import (
    PacienteCreate,
    PacienteResponse
)

from src.services.paciente_service import PacienteService


router = APIRouter(
    prefix="/pacientes",
    tags=["Pacientes"]
)


@router.get(
    "",
    response_model=list[PacienteResponse]
)
def listar_pacientes(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return PacienteService(
        db, current_user
    ).get_all(skip, limit)


@router.get(
    "/{id_paciente}",
    response_model=PacienteResponse
)
def obtener_paciente(
    id_paciente: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
):
    return PacienteService(
        db, current_user
    ).get_by_id(id_paciente)


@router.post(
    "",
    response_model=PacienteResponse,
    status_code=status.HTTP_201_CREATED
)
def crear_paciente(
    data: PacienteCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    return PacienteService(
        db, current_user
    ).create(data)


@router.delete(
    "/{id_paciente}",
    response_model=PacienteResponse
)
def eliminar_paciente(
    id_paciente: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    return PacienteService(
        db, current_user
    ).delete(id_paciente)


@router.patch(
    "/{id_paciente}/restore",
    response_model=PacienteResponse
)
def restaurar_paciente(
    id_paciente: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(require_admin)
):
    return PacienteService(
        db, current_user
    ).restore(id_paciente)