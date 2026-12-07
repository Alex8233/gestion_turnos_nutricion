from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from src.config.database import get_db
from src.config.dependencies import (
    require_admin,
    get_current_user
)

from src.schemas.tipo_consulta import (
    TipoConsultaCreate,
    TipoConsultaUpdate,
    TipoConsultaResponse
)

from src.services.tipo_consulta_service import TipoConsultaService


router = APIRouter(
    prefix="/tipos-consulta",
    tags=["Tipos de consulta"]
)


@router.get(
    "",
    response_model=list[TipoConsultaResponse],
    dependencies=[Depends(get_current_user)]
)
def listar_tipos_consulta(
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=100),
    db: Session = Depends(get_db)
):
    return TipoConsultaService(db).get_all(skip, limit)


@router.get(
    "/{id_tipo_consulta}",
    response_model=TipoConsultaResponse,
    dependencies=[Depends(get_current_user)]
)
def obtener_tipo_consulta(
    id_tipo_consulta: int,
    db: Session = Depends(get_db)
):
    return TipoConsultaService(db).get_by_id(
        id_tipo_consulta
    )


@router.post(
    "",
    response_model=TipoConsultaResponse,
    status_code=status.HTTP_201_CREATED,
    dependencies=[Depends(require_admin)]
)
def crear_tipo_consulta(
    data: TipoConsultaCreate,
    db: Session = Depends(get_db)
):
    return TipoConsultaService(db).create(data)


@router.patch(
    "/{id_tipo_consulta}",
    response_model=TipoConsultaResponse,
    dependencies=[Depends(require_admin)]
)
def actualizar_tipo_consulta(
    id_tipo_consulta: int,
    data: TipoConsultaUpdate,
    db: Session = Depends(get_db)
):
    return TipoConsultaService(db).update(
        id_tipo_consulta,
        data
    )


@router.delete(
    "/{id_tipo_consulta}",
    response_model=TipoConsultaResponse,
    dependencies=[Depends(require_admin)]
)
def eliminar_tipo_consulta(
    id_tipo_consulta: int,
    db: Session = Depends(get_db)
):
    return TipoConsultaService(db).delete(
        id_tipo_consulta
    )


@router.patch(
    "/{id_tipo_consulta}/restore",
    response_model=TipoConsultaResponse,
    dependencies=[Depends(require_admin)]
)
def restaurar_tipo_consulta(
    id_tipo_consulta: int,
    db: Session = Depends(get_db)
):
    return TipoConsultaService(db).restore(
        id_tipo_consulta
    )