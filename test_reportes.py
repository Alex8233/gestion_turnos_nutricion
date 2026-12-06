from datetime import date

from src.config.database import SessionLocal
from src.repository.reporte_repository import ReporteRepository


with SessionLocal() as db:

    repository = ReporteRepository(db)

    desde = date(2020, 1, 1)
    hasta = date(2026, 12, 31)

    print("\nTURNOS POR ESTADO")

    for fila in repository.turnos_por_estado(desde, hasta):
        print(dict(fila))

    print("\nTURNOS POR PROFESIONAL")

    for fila in repository.turnos_por_profesional(desde, hasta):
        print(dict(fila))

    print("\nTURNOS POR MODALIDAD")

    for fila in repository.turnos_por_modalidad(desde, hasta):
        print(dict(fila))

    print("\nINGRESOS POR PERIODO")

    print(dict(
        repository.ingresos_por_periodo(desde, hasta)
    ))

    print("\nPRESTACIONES CON SALDO")

    for fila in repository.prestaciones_con_saldo():
        print(dict(fila))