from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    String, Integer, Numeric, Boolean, DateTime,
    Identity, UniqueConstraint, CheckConstraint, text
)
from sqlalchemy.orm import Mapped, mapped_column

from src.config.database import Base


class TipoConsulta(Base):

    __tablename__ = "tipos_consulta"

    __table_args__ = (
        UniqueConstraint("nombre", "modalidad"),
        CheckConstraint("duracion_minutos > 0"),
        CheckConstraint("tarifa_actual >= 0"),
        CheckConstraint("modalidad IN ('Presencial', 'Virtual')"),
    )

    id_tipo_consulta: Mapped[int] = mapped_column(
        Identity(), primary_key=True
    )

    nombre: Mapped[str] = mapped_column(
        String(50), nullable=False
    )

    modalidad: Mapped[str] = mapped_column(
        String(20), nullable=False
    )

    duracion_minutos: Mapped[int] = mapped_column(
        Integer, nullable=False
    )

    tarifa_actual: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False
    )

    ubicacion_o_plataforma: Mapped[str] = mapped_column(
        String(100), nullable=False
    )

    is_active: Mapped[bool] = mapped_column(
        Boolean, nullable=False, server_default=text("true")
    )

    deleted_at: Mapped[datetime | None] = mapped_column(
        DateTime(timezone=True)
    )
