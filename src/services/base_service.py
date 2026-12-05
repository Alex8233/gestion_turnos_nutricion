from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from src.services.exceptions import ConflictError


class BaseService:

    def __init__(self, db: Session):
        self.db = db

    def commit(self) -> None:

        try:
            self.db.commit()

        except IntegrityError as error:

            self.db.rollback()

            raise ConflictError(
                "La operacion incumple una restriccion "
                "de la base de datos"
            ) from error

        except Exception:

            self.db.rollback()
            raise