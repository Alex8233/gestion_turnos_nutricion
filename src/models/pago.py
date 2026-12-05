from datetime import datetime
from decimal import Decimal

from sqlalchemy import (
    String, DateTime, Numeric, ForeignKey,
    Identity, CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.config.database import Base
from src.models.prestacion import Prestacion


class Pago(Base):

    __tablename__ = "pagos"

    __table_args__ = (
        CheckConstraint("importe > 0"),
    )

    id_pago: Mapped[int] = mapped_column(
        Identity(), primary_key=True
    )

    id_prestacion: Mapped[int] = mapped_column(
        ForeignKey("prestaciones.id_prestacion"),
        nullable=False
    )

    fecha_pago: Mapped[datetime] = mapped_column(
        DateTime, nullable=False
    )

    importe: Mapped[Decimal] = mapped_column(
        Numeric(10, 2), nullable=False
    )

    medio_pago: Mapped[str] = mapped_column(
        String(30), nullable=False
    )

    prestacion: Mapped[Prestacion] = relationship()
