from datetime import datetime

from sqlalchemy import String, Boolean, DateTime, Identity, text
from sqlalchemy.orm import Mapped, mapped_column

from src.config.database import Base


class Especialidad(Base):

    __tablename__ = "especialidades"

    id_especialidad: Mapped[int] = mapped_column(
        Identity(), primary_key=True
    )

    nombre: Mapped[str] = mapped_column(
        String(100), nullable=False, unique=True
    )

    descripcion: Mapped[str | None] = mapped_column(
        String(255)
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("true")
    )

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )
