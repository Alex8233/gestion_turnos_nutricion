from datetime import date
from decimal import Decimal
from typing import Any

from sqlalchemy.orm import Session

from src.models.user import User
from src.services.reporte_service import ReporteService
from src.services.exceptions import ValidationError


class ToolExecutor:

    def __init__(
        self,
        db: Session,
        current_user: User
    ):
        self.reportes = ReporteService(
            db,
            current_user
        )
        self.rol = current_user.role

    def obtener_fechas(
        self,
        argumentos: dict[str, Any]
    ) -> tuple[date, date]:

        try:
            desde = date.fromisoformat(
                argumentos["desde"]
            )

            hasta = date.fromisoformat(
                argumentos["hasta"]
            )

        except (KeyError, ValueError, TypeError) as error:

            raise ValidationError(
                "Las fechas deben tener formato YYYY-MM-DD"
            ) from error

        self.reportes.validar_fechas(
            desde,
            hasta
        )

        return desde, hasta

    def ejecutar(
        self,
        nombre: str,
        argumentos: dict[str, Any]
    ) -> dict[str, Any]:

        if nombre == "consultar_turnos_por_estado":

            desde, hasta = self.obtener_fechas(
                argumentos
            )

            resultado_estados = self.reportes.turnos_por_estado(
                desde,
                hasta
            )

            return {
                "desde": desde.isoformat(),
                "hasta": hasta.isoformat(),
                "turnos": [
                    fila.model_dump(mode="json")
                    for fila in resultado_estados
                ]
            }

        if nombre == "consultar_turnos_por_modalidad":

            desde, hasta = self.obtener_fechas(
                argumentos
            )

            resultado_modalidades = (
                self.reportes.turnos_por_modalidad(
                    desde,
                    hasta
                )
            )

            return {
                "desde": desde.isoformat(),
                "hasta": hasta.isoformat(),
                "modalidades": [
                    fila.model_dump(mode="json")
                    for fila in resultado_modalidades
                ]
            }

        if nombre == "consultar_ingresos":

            desde, hasta = self.obtener_fechas(
                argumentos
            )

            resultado_ingresos = (
                self.reportes.ingresos_por_periodo(
                    desde,
                    hasta
                )
            )

            return {
                "desde": desde.isoformat(),
                "hasta": hasta.isoformat(),
                "moneda": "ARS",
                **resultado_ingresos.model_dump(mode="json")
            }

        if nombre == "consultar_saldo_pendiente":

            resultado_saldos = (
                self.reportes.prestaciones_con_saldo()
            )

            saldo_total = sum(
                (fila.saldo for fila in resultado_saldos),
                Decimal("0.00")
            )

            return {
                "cantidad_prestaciones": len(resultado_saldos),
                "saldo_total": str(saldo_total),
                "moneda": "ARS"
            }

        raise ValidationError(
            "Herramienta no autorizada"
        )