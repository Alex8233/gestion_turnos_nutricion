from datetime import datetime

from sqlalchemy import String, ForeignKey, Boolean, DateTime, Identity, text
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.config.database import Base
from src.models.persona import Persona


class Profesional(Base):

    __tablename__ = "profesionales"

    id_profesional: Mapped[int] = mapped_column(
        Identity(), primary_key=True
    )

    id_persona: Mapped[int] = mapped_column(
        ForeignKey("persona.id_persona"),
        nullable=False,
        unique=True
    )

    matricula: Mapped[str] = mapped_column(
        String(30),
        nullable=False,
        unique=True
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("true")
    )

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    persona: Mapped[Persona] = relationship()
