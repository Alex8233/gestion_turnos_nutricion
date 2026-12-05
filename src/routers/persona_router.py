from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from src.config.database import get_db
from src.config.dependencies import get_current_user

from src.schemas.persona import (
    PersonaCreate,
    PersonaUpdate,
    PersonaResponse
)

from src.services.persona_service import PersonaService


router = APIRouter(
    prefix="/personas",
    tags=["Personas"],
    dependencies=[Depends(get_current_user)]
)


@router.get(
    "",
    response_model=list[PersonaResponse]
)
def listar_personas(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):

    return PersonaService(db).get_all(skip, limit)


@router.get(
    "/{id_persona}",
    response_model=PersonaResponse
)
def obtener_persona(
    id_persona: int,
    db: Session = Depends(get_db)
):

    return PersonaService(db).get_by_id(id_persona)


@router.post(
    "",
    response_model=PersonaResponse,
    status_code=status.HTTP_201_CREATED
)
def crear_persona(
    data: PersonaCreate,
    db: Session = Depends(get_db)
):

    return PersonaService(db).create(data)


@router.patch(
    "/{id_persona}",
    response_model=PersonaResponse
)
def actualizar_persona(
    id_persona: int,
    data: PersonaUpdate,
    db: Session = Depends(get_db)
):

    return PersonaService(db).update(id_persona, data)


@router.delete(
    "/{id_persona}",
    response_model=PersonaResponse
)
def eliminar_persona(
    id_persona: int,
    db: Session = Depends(get_db)
):

    return PersonaService(db).delete(id_persona)


@router.patch(
    "/{id_persona}/restore",
    response_model=PersonaResponse
)
def restaurar_persona(
    id_persona: int,
    db: Session = Depends(get_db)
):

    return PersonaService(db).restore(id_persona)