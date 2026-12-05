from sqlalchemy import select
from sqlalchemy.orm import Session

from src.models.user import User
from src.repository.base_repository import SoftDeleteRepository


class UserRepository(SoftDeleteRepository[User]):

    def __init__(self, db: Session):
        super().__init__(db, User)

    def get_by_email(
        self,
        email: str
    ) -> User | None:

        stmt = select(User).where(
            User.email == email
        )

        return self.db.scalars(stmt).first()