from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from google.genai import errors

from src.config.database import get_db
from src.config.dependencies import get_current_user

from src.models.user import User

from src.schemas.asistente import (
    AsistenteRequest,
    AsistenteResponse
)

from src.services.asistente_service import AsistenteService


router = APIRouter(
    prefix="/asistente",
    tags=["Asistente IA"]
)


@router.post(
    "/consultar",
    response_model=AsistenteResponse
)
def consultar_asistente(
    data: AsistenteRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user)
) -> AsistenteResponse:

    try:

        return AsistenteService(
            db,
            current_user
        ).consultar(data)

    except errors.APIError as error:

        if error.code == 429:

            raise HTTPException(
                status_code=429,
                detail="Limite de consultas de IA alcanzado"
            ) from error

        raise HTTPException(
            status_code=502,
            detail="Error de comunicacion con Gemini"
        ) from error

    except RuntimeError as error:

        raise HTTPException(
            status_code=503,
            detail="Servicio de IA no disponible"
        ) from error