from datetime import date, datetime
from decimal import Decimal

import pytest

from sqlalchemy.dialects import postgresql

from src.repository.reporte_repository import ReporteRepository


@pytest.fixture
def repository(db_mock):

    return ReporteRepository(db_mock)


@pytest.fixture
def desde():

    return date(2026, 1, 1)


@pytest.fixture
def hasta():

    return date(2026, 12, 31)


def obtener_consulta(db_mock):

    stmt = db_mock.execute.call_args.args[0]

    compilada = stmt.compile(
        dialect=postgresql.dialect()
    )

    return str(compilada).upper(), compilada.params


# =====================================
# TURNOS POR ESTADO
# =====================================


@pytest.mark.parametrize(
    "id_profesional",
    [None, 1]
)
def test_turnos_por_estado(
    repository,
    db_mock,
    desde,
    hasta,
    id_profesional
):

    filas = [
        {"estado": "Realizado", "cantidad": 36}
    ]

    db_mock.execute.return_value.mappings.return_value.all.return_value = filas

    resultado = repository.turnos_por_estado(
        desde, hasta, id_profesional
    )

    assert resultado == filas

    sql, parametros = obtener_consulta(db_mock)

    assert "COUNT(" in sql
    assert "GROUP BY" in sql
    assert "IS_ACTIVE IS TRUE" in sql

    assert desde in parametros.values()
    assert hasta in parametros.values()

    if id_profesional is not None:

        assert id_profesional in parametros.values()

    else:

        assert not any(
            clave.startswith("id_profesional")
            for clave in parametros
        )


# =====================================
# TURNOS POR PROFESIONAL
# =====================================


@pytest.mark.parametrize(
    "id_profesional",
    [None, 1]
)
def test_turnos_por_profesional(
    repository,
    db_mock,
    desde,
    hasta,
    id_profesional
):

    filas = [
        {
            "id_profesional": 1,
            "nombre": "Juan",
            "apellido": "Perez",
            "cantidad": 20
        }
    ]

    db_mock.execute.return_value.mappings.return_value.all.return_value = filas

    resultado = repository.turnos_por_profesional(
        desde, hasta, id_profesional
    )

    assert resultado == filas

    sql, parametros = obtener_consulta(db_mock)

    assert "JOIN" in sql
    assert "PERSONA" in sql
    assert "PROFESIONAL" in sql
    assert "COUNT(" in sql
    assert "GROUP BY" in sql

    if id_profesional is not None:

        assert id_profesional in parametros.values()


# =====================================
# TURNOS POR MODALIDAD
# =====================================


@pytest.mark.parametrize(
    "id_profesional",
    [None, 1]
)
def test_turnos_por_modalidad(
    repository,
    db_mock,
    desde,
    hasta,
    id_profesional
):

    filas = [
        {"modalidad": "Virtual", "cantidad": 30}
    ]

    db_mock.execute.return_value.mappings.return_value.all.return_value = filas

    resultado = repository.turnos_por_modalidad(
        desde, hasta, id_profesional
    )

    assert resultado == filas

    sql, parametros = obtener_consulta(db_mock)

    assert "JOIN" in sql
    assert "MODALIDAD" in sql
    assert "COUNT(" in sql
    assert "GROUP BY" in sql

    if id_profesional is not None:

        assert id_profesional in parametros.values()


# =====================================
# INGRESOS POR PERIODO
# =====================================


@pytest.mark.parametrize(
    "id_profesional",
    [None, 1]
)
def test_ingresos_por_periodo(
    repository,
    db_mock,
    desde,
    hasta,
    id_profesional
):

    fila = {
        "total_ingresos": Decimal("396800.00"),
        "cantidad_pagos": 15
    }

    db_mock.execute.return_value.mappings.return_value.one.return_value = fila

    resultado = repository.ingresos_por_periodo(
        desde, hasta, id_profesional
    )

    assert resultado == fila

    sql, parametros = obtener_consulta(db_mock)

    assert "SUM(" in sql
    assert "COUNT(" in sql
    assert "COALESCE(" in sql
    assert "JOIN" in sql

    assert datetime(
        2026, 1, 1, 0, 0
    ) in parametros.values()

    assert datetime(
        2027, 1, 1, 0, 0
    ) in parametros.values()

    if id_profesional is not None:

        assert id_profesional in parametros.values()


# =====================================
# PRESTACIONES CON SALDO
# =====================================


@pytest.mark.parametrize(
    "id_profesional",
    [None, 1]
)
def test_prestaciones_con_saldo(
    repository,
    db_mock,
    id_profesional
):

    filas = [
        {
            "id_prestacion": 1,
            "id_turno": 1,
            "importe_cobrado": Decimal("15000.00"),
            "total_pagado": Decimal("6000.00"),
            "saldo": Decimal("9000.00")
        }
    ]

    db_mock.execute.return_value.mappings.return_value.all.return_value = filas

    resultado = repository.prestaciones_con_saldo(
        id_profesional
    )

    assert resultado == filas

    sql, parametros = obtener_consulta(db_mock)

    assert "LEFT OUTER JOIN" in sql
    assert "GROUP BY" in sql
    assert "HAVING" in sql
    assert "SUM(" in sql
    assert "COALESCE(" in sql

    if id_profesional is not None:

        assert id_profesional in parametros.values()