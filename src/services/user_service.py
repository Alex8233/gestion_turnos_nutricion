from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from src.models.user import User

from src.repository.user_repository import UserRepository
from src.repository.profesional_repository import ProfesionalRepository

from src.schemas.user import UserCreate

from src.config.security import hash_password

from src.services.base_service import BaseService
from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError
)


class UserService(BaseService):

    def __init__(self, db: Session):
        super().__init__(db)

        self.repository = UserRepository(db)
        self.profesionales = ProfesionalRepository(db)

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[User]:

        return self.repository.get_all(skip, limit)

    def get_by_id(self, id_user: int) -> User:

        user = self.repository.get_by_id(id_user)

        if user is None:
            raise NotFoundError(
                "Usuario no encontrado"
            )

        return user

    def create(self, data: UserCreate) -> User:

        try:

            email = str(data.email).strip().lower()

            existente = self.repository.get_by_email(
                email
            )

            if existente is not None:
                raise ConflictError(
                    "El email ya esta registrado"
                )

            if data.role == "profesional":

                if data.id_profesional is None:
                    raise ValidationError(
                        "Debe indicar un profesional"
                    )

                profesional = self.profesionales.get_by_id(
                    data.id_profesional
                )

                if profesional is None:
                    raise NotFoundError(
                        "Profesional inexistente o inactivo"
                    )

            if (
                data.role == "admin"
                and data.id_profesional is not None
            ):
                raise ValidationError(
                    "El administrador no requiere un profesional asociado"
                )

            datos = {
                "email": email,
                "password_hash": hash_password(
                    data.password
                ),
                "role": data.role,
                "id_profesional": data.id_profesional
            }

            user = self.repository.create(datos)

            self.commit()
            self.db.refresh(user)

            return user

        except IntegrityError as error:
            self.db.rollback()
            raise ConflictError(
                "El usuario o profesional ya se encuentra registrado"
            ) from error

        except Exception:
            self.db.rollback()
            raise