from sqlalchemy.orm import Session

from src.models.user import User

from src.ai.executor import ToolExecutor
from src.ai.assistant import GeminiAssistant

from src.schemas.asistente import (
    AsistenteRequest,
    AsistenteResponse
)

from src.services.base_service import BaseService
from src.services.exceptions import PermissionDeniedError


class AsistenteService(BaseService):

    def __init__(
        self,
        db: Session,
        current_user: User
    ):
        super().__init__(db)

        self.current_user = current_user

    def consultar(
        self,
        data: AsistenteRequest
    ) -> AsistenteResponse:

        if not self.current_user.is_active:

            raise PermissionDeniedError(
                "Se requiere un usuario activo"
            )

        executor = ToolExecutor(
            self.db,
            self.current_user
        )

        asistente = GeminiAssistant(executor)

        respuesta = asistente.responder(
            data.pregunta
        )

        return AsistenteResponse(
            respuesta=respuesta
        )