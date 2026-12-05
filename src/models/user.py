from datetime import datetime

from sqlalchemy import String, Boolean, DateTime, Identity, text
from sqlalchemy.orm import Mapped, mapped_column

from src.config.database import Base


class User(Base):

    __tablename__ = "users"

    id_user: Mapped[int] = mapped_column(
        Identity(), primary_key=True
    )

    email: Mapped[str] = mapped_column(
        String(150),
        nullable=False,
        unique=True
    )

    password_hash: Mapped[str] = mapped_column(
        String(255), nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("true")
    )

    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()")
    )

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )
