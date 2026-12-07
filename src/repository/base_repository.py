from typing import TypeVar, Generic, Any
from datetime import datetime, timezone

from sqlalchemy import select, inspect
from sqlalchemy.orm import Session

from src.config.database import Base


ModelType = TypeVar("ModelType", bound=Base)


class BaseRepository(Generic[ModelType]):

    def __init__(
        self,
        db: Session,
        model: type[ModelType]
    ):
        self.db = db
        self.model = model

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100,
        include_inactive: bool = False
    ) -> list[ModelType]:

        stmt = select(self.model)

        is_active = getattr(
            self.model,
            "is_active",
            None
        )

        if (
            is_active is not None
            and not include_inactive
        ):
            stmt = stmt.where(
                is_active.is_(True)
            )

        stmt = stmt.order_by(
            *inspect(self.model).primary_key
        )

        stmt = stmt.offset(skip).limit(limit)

        return list(self.db.scalars(stmt).all())

    def get_by_id(
        self,
        record_id: Any,
        include_inactive: bool = False
    ) -> ModelType | None:

        obj = self.db.get(self.model, record_id)

        if obj is None:
            return None

        if (
            hasattr(obj, "is_active")
            and not include_inactive
            and not obj.is_active
        ):
            return None

        return obj

    def create(
        self,
        data: dict[str, Any]
    ) -> ModelType:

        obj = self.model(**data)

        self.db.add(obj)
        self.db.flush()
        self.db.refresh(obj)

        return obj

    def update(
        self,
        obj: ModelType,
        data: dict[str, Any]
    ) -> ModelType:

        for field, value in data.items():
            setattr(obj, field, value)

        self.db.flush()
        self.db.refresh(obj)

        return obj


class SoftDeleteRepository(
    BaseRepository[ModelType]
):

    def soft_delete(
        self,
        obj: ModelType
    ) -> ModelType:

        setattr(obj, "is_active", False)

        setattr(
            obj,
            "deleted_at",
            datetime.now(timezone.utc)
        )

        self.db.flush()

        return obj

    def restore(
        self,
        obj: ModelType
    ) -> ModelType:

        setattr(obj, "is_active", True)
        setattr(obj, "deleted_at", None)

        self.db.flush()

        return obj