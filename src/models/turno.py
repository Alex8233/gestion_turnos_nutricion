from datetime import date, time, datetime

from sqlalchemy import (
    String, Date, Time, DateTime, Boolean,
    ForeignKey, Identity, CheckConstraint, text
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.config.database import Base
from src.models.paciente import Paciente
from src.models.profesional import Profesional
from src.models.tipo_consulta import TipoConsulta


class Turno(Base):

    __tablename__ = "turnos"

    __table_args__ = (
        CheckConstraint(
            "estado IN ('Reservado', 'Realizado', 'Cancelado', 'Ausente')"
        ),
    )

    id_turno: Mapped[int] = mapped_column(
        Identity(), primary_key=True
    )

    fecha: Mapped[date] = mapped_column(
        Date, nullable=False
    )

    hora: Mapped[time] = mapped_column(
        Time, nullable=False
    )

    estado: Mapped[str] = mapped_column(
        String(20),
        nullable=False,
        server_default=text("'Reservado'")
    )

    id_paciente: Mapped[int] = mapped_column(
        ForeignKey("pacientes.id_paciente"),
        nullable=False
    )

    id_profesional: Mapped[int] = mapped_column(
        ForeignKey("profesionales.id_profesional"),
        nullable=False
    )

    id_tipo_consulta: Mapped[int] = mapped_column(
        ForeignKey("tipos_consulta.id_tipo_consulta"),
        nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("true")
    )

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )

    paciente: Mapped[Paciente] = relationship()

    profesional: Mapped[Profesional] = relationship()

    tipo_consulta: Mapped[TipoConsulta] = relationship()
