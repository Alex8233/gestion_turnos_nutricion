from datetime import datetime

from sqlalchemy import ForeignKey, DateTime, text
from sqlalchemy.orm import Mapped, mapped_column

from src.config.database import Base


class ProfesionalPaciente(Base):

    __tablename__ = "profesional_paciente"

    id_profesional: Mapped[int] = mapped_column(
        ForeignKey("profesionales.id_profesional"),
        primary_key=True
    )

    id_paciente: Mapped[int] = mapped_column(
        ForeignKey("pacientes.id_paciente"),
        primary_key=True
    )

    fecha_asignacion: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        nullable=False,
        server_default=text("now()")
    )