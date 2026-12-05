from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    String, DateTime, Numeric, ForeignKey,
    Identity, CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.config.database import Base
from src.models.turno import Turno


class Prestacion(Base):

    __tablename__ = "prestaciones"

    __table_args__ = (
        CheckConstraint("importe_cobrado >= 0"),
    )

    id_prestacion: Mapped[int] = mapped_column(
        Identity(), primary_key=True
    )

    id_turno: Mapped[int] = mapped_column(
        ForeignKey("turnos.id_turno"),
        nullable=False,
        unique=True
    )

    fecha_realizacion: Mapped[datetime] = mapped_column(
        DateTime, nullable=False
    )

    importe_cobrado: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False
    )

    observacion_administrativa: Mapped[str | None] = mapped_column(
        String(255)
    )

    turno: Mapped[Turno] = relationship()
