from datetime import date

from sqlalchemy import ForeignKey, Date
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.config.database import Base
from src.models.profesional import Profesional
from src.models.especialidad import Especialidad


class ProfesionalEspecialidad(Base):

    __tablename__ = "profesional_especialidad"

    id_profesional: Mapped[int] = mapped_column(
        ForeignKey("profesionales.id_profesional"),
        primary_key=True
    )

    id_especialidad: Mapped[int] = mapped_column(
        ForeignKey("especialidades.id_especialidad"),
        primary_key=True
    )

    fecha_acreditacion: Mapped[date] = mapped_column(
        Date, nullable=False
    )

    profesional: Mapped[Profesional] = relationship()

    especialidad: Mapped[Especialidad] = relationship()
