from sqlalchemy.orm import Session

from src.models.user import User

from src.repository.user_repository import UserRepository

from src.schemas.auth import LoginRequest, Token

from src.config.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token
)

from src.services.base_service import BaseService
from src.services.exceptions import AuthenticationError


DUMMY_HASH = hash_password(
    "usuario-inexistente-verificacion"
)


class AuthService(BaseService):

    def __init__(self, db: Session):
        super().__init__(db)
        self.repository = UserRepository(db)

    def authenticate(
        self,
        data: LoginRequest
    ) -> User:

        email = str(data.email).strip().lower()

        user = self.repository.get_by_email(email)

        if user is None:

            verify_password(
                data.password,
                DUMMY_HASH
            )

            raise AuthenticationError(
                "Credenciales incorrectas"
            )

        password_valida = verify_password(
            data.password,
            user.password_hash
        )

        if not password_valida or not user.is_active:

            raise AuthenticationError(
                "Credenciales incorrectas"
            )

        return user

    def login(self, data: LoginRequest) -> Token:

        user = self.authenticate(data)

        token = create_access_token(
            user.id_user
        )

        return Token(
            access_token=token,
            token_type="bearer"
        )

    def get_current_user(self, token: str) -> User:

        user_id = decode_access_token(token)

        if user_id is None:
            raise AuthenticationError(
                "Token invalido o expirado"
            )

        user = self.repository.get_by_id(user_id)

        if user is None:
            raise AuthenticationError(
                "Usuario inexistente o inactivo"
            )

        return user