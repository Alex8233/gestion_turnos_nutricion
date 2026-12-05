from datetime import date, datetime

from sqlalchemy import String, Date, Boolean, DateTime, Identity, text
from sqlalchemy.orm import Mapped, mapped_column

from src.config.database import Base


class Persona(Base):

    __tablename__ = "persona"

    id_persona: Mapped[int] = mapped_column(
        Identity(), primary_key=True
    )

    nombre: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    apellido: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    dni: Mapped[str] = mapped_column(
        String(8), nullable=False, unique=True
    )

    fecha_nacimiento: Mapped[date | None] = mapped_column(Date)

    telefono: Mapped[str | None] = mapped_column(String(30))

    email: Mapped[str | None] = mapped_column(String(150))

    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("true")
    )

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

