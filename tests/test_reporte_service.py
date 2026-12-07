from datetime import date
from decimal import Decimal
from unittest.mock import MagicMock

import pytest

from src.services.reporte_service import ReporteService

from src.services.exceptions import (
    ValidationError,
    PermissionDeniedError
)

from src.schemas.reporte import (
    TurnosPorEstado,
    TurnosPorProfesional,
    TurnosPorModalidad,
    IngresosPorPeriodo,
    PrestacionConSaldo
)


@pytest.fixture
def desde():
    return date(2026, 1, 1)


@pytest.fixture
def hasta():
    return date(2026, 12, 31)


@pytest.fixture
def reporte_service(db_mock, usuario_mock):

    service = ReporteService(db_mock, usuario_mock)

    service.repository = MagicMock()
    service.profesionales = MagicMock()

    service.profesionales.get_by_id.return_value = MagicMock()

    service.repository.turnos_por_estado.return_value = [
        {"estado": "Realizado", "cantidad": 36},
        {"estado": "Reservado", "cantidad": 10},
        {"estado": "Cancelado", "cantidad": 8},
        {"estado": "Ausente", "cantidad": 6}
    ]

    service.repository.turnos_por_profesional.return_value = [
        {
            "id_profesional": 1,
            "nombre": "Juan",
            "apellido": "Perez",
            "cantidad": 20
        }
    ]

    service.repository.turnos_por_modalidad.return_value = [
        {"modalidad": "Presencial", "cantidad": 30},
        {"modalidad": "Virtual", "cantidad": 30}
    ]

    service.repository.ingresos_por_periodo.return_value = {
        "total_ingresos": Decimal("396800.00"),
        "cantidad_pagos": 15
    }

    service.repository.prestaciones_con_saldo.return_value = [
        {
            "id_prestacion": 1,
            "id_turno": 1,
            "importe_cobrado": Decimal("15000.00"),
            "total_pagado": Decimal("6000.00"),
            "saldo": Decimal("9000.00")
        }
    ]

    return service


@pytest.fixture
def servicio_profesional(
    reporte_service,
    usuario_mock
):

    usuario_mock.role = "profesional"
    usuario_mock.id_profesional = 1

    return reporte_service


# =====================================
# SEGURIDAD Y PERMISOS
# =====================================


def test_usuario_no_autenticado(reporte_service):

    reporte_service.current_user = None

    with pytest.raises(PermissionDeniedError):
        reporte_service.prestaciones_con_saldo()


def test_usuario_inactivo(
    reporte_service,
    usuario_mock
):

    usuario_mock.is_active = False

    with pytest.raises(PermissionDeniedError):
        reporte_service.prestaciones_con_saldo()


def test_rol_invalido(
    reporte_service,
    usuario_mock
):

    usuario_mock.role = "invitado"

    with pytest.raises(PermissionDeniedError):
        reporte_service.prestaciones_con_saldo()


def test_usuario_sin_profesional(
    reporte_service,
    usuario_mock
):

    usuario_mock.role = "profesional"
    usuario_mock.id_profesional = None

    with pytest.raises(PermissionDeniedError):
        reporte_service.prestaciones_con_saldo()


def test_profesional_inactivo(
    servicio_profesional
):

    servicio_profesional.profesionales.get_by_id.return_value = None

    with pytest.raises(PermissionDeniedError):
        servicio_profesional.prestaciones_con_saldo()


# =====================================
# VALIDACION DE FECHAS
# =====================================


def test_fechas_validas(
    reporte_service,
    desde,
    hasta
):

    assert reporte_service.validar_fechas(
        desde, hasta
    ) is None


def test_fechas_iguales(
    reporte_service,
    desde
):

    assert reporte_service.validar_fechas(
        desde, desde
    ) is None


def test_fechas_invertidas(
    reporte_service,
    desde,
    hasta
):

    with pytest.raises(ValidationError):
        reporte_service.validar_fechas(
            hasta, desde
        )


def test_fecha_maxima(
    reporte_service,
    desde
):

    with pytest.raises(ValidationError):
        reporte_service.validar_fechas(
            desde, date.max
        )


@pytest.mark.parametrize(
    "metodo",
    [
        "turnos_por_estado",
        "turnos_por_profesional",
        "turnos_por_modalidad",
        "ingresos_por_periodo"
    ]
)
def test_reporte_periodo_invalido(
    reporte_service,
    desde,
    hasta,
    metodo
):

    with pytest.raises(ValidationError):

        getattr(reporte_service, metodo)(
            hasta, desde
        )

    getattr(
        reporte_service.repository,
        metodo
    ).assert_not_called()


# =====================================
# TURNOS POR ESTADO
# =====================================


def test_turnos_por_estado_admin(
    reporte_service,
    desde,
    hasta
):

    resultado = reporte_service.turnos_por_estado(
        desde, hasta
    )

    assert len(resultado) == 4

    assert all(
        isinstance(fila, TurnosPorEstado)
        for fila in resultado
    )

    cantidades = {
        fila.estado: fila.cantidad
        for fila in resultado
    }

    assert cantidades == {
        "Realizado": 36,
        "Reservado": 10,
        "Cancelado": 8,
        "Ausente": 6
    }

    assert sum(cantidades.values()) == 60

    reporte_service.repository.turnos_por_estado.assert_called_once_with(
        desde, hasta, None
    )


def test_turnos_por_estado_profesional(
    servicio_profesional,
    desde,
    hasta
):

    servicio_profesional.turnos_por_estado(
        desde, hasta
    )

    servicio_profesional.repository.turnos_por_estado.assert_called_once_with(
        desde, hasta, 1
    )


def test_turnos_por_estado_vacio(
    reporte_service,
    desde,
    hasta
):

    reporte_service.repository.turnos_por_estado.return_value = []

    assert reporte_service.turnos_por_estado(
        desde, hasta
    ) == []


# =====================================
# TURNOS POR PROFESIONAL
# =====================================


def test_turnos_por_profesional_admin(
    reporte_service,
    desde,
    hasta
):

    resultado = reporte_service.turnos_por_profesional(
        desde, hasta
    )

    assert len(resultado) == 1

    assert isinstance(
        resultado[0],
        TurnosPorProfesional
    )

    assert resultado[0].id_profesional == 1
    assert resultado[0].nombre == "Juan"
    assert resultado[0].apellido == "Perez"
    assert resultado[0].cantidad == 20

    reporte_service.repository.turnos_por_profesional.assert_called_once_with(
        desde, hasta, None
    )


def test_admin_filtra_profesional(
    reporte_service,
    desde,
    hasta
):

    reporte_service.turnos_por_profesional(
        desde, hasta, 1
    )

    reporte_service.repository.turnos_por_profesional.assert_called_once_with(
        desde, hasta, 1
    )


@pytest.mark.parametrize(
    "id_profesional",
    [None, 1]
)
def test_profesional_consulta_propio_reporte(
    servicio_profesional,
    desde,
    hasta,
    id_profesional
):

    servicio_profesional.turnos_por_profesional(
        desde, hasta, id_profesional
    )

    servicio_profesional.repository.turnos_por_profesional.assert_called_once_with(
        desde, hasta, 1
    )


def test_profesional_consulta_otro(
    servicio_profesional,
    desde,
    hasta
):

    with pytest.raises(PermissionDeniedError):

        servicio_profesional.turnos_por_profesional(
            desde, hasta, 2
        )

    servicio_profesional.repository.turnos_por_profesional.assert_not_called()


def test_turnos_por_profesional_vacio(
    reporte_service,
    desde,
    hasta
):

    reporte_service.repository.turnos_por_profesional.return_value = []

    assert reporte_service.turnos_por_profesional(
        desde, hasta
    ) == []


# =====================================
# TURNOS POR MODALIDAD
# =====================================


def test_turnos_por_modalidad_admin(
    reporte_service,
    desde,
    hasta
):

    resultado = reporte_service.turnos_por_modalidad(
        desde, hasta
    )

    assert len(resultado) == 2

    assert all(
        isinstance(fila, TurnosPorModalidad)
        for fila in resultado
    )

    cantidades = {
        fila.modalidad: fila.cantidad
        for fila in resultado
    }

    assert cantidades == {
        "Presencial": 30,
        "Virtual": 30
    }

    reporte_service.repository.turnos_por_modalidad.assert_called_once_with(
        desde, hasta, None
    )


def test_turnos_por_modalidad_profesional(
    servicio_profesional,
    desde,
    hasta
):

    servicio_profesional.turnos_por_modalidad(
        desde, hasta
    )

    servicio_profesional.repository.turnos_por_modalidad.assert_called_once_with(
        desde, hasta, 1
    )


def test_turnos_por_modalidad_vacio(
    reporte_service,
    desde,
    hasta
):

    reporte_service.repository.turnos_por_modalidad.return_value = []

    assert reporte_service.turnos_por_modalidad(
        desde, hasta
    ) == []


# =====================================
# INGRESOS POR PERIODO
# =====================================


def test_ingresos_admin(
    reporte_service,
    desde,
    hasta
):

    resultado = reporte_service.ingresos_por_periodo(
        desde, hasta
    )

    assert isinstance(
        resultado,
        IngresosPorPeriodo
    )

    assert resultado.total_ingresos == Decimal(
        "396800.00"
    )

    assert resultado.cantidad_pagos == 15

    reporte_service.repository.ingresos_por_periodo.assert_called_once_with(
        desde, hasta, None
    )


def test_ingresos_profesional(
    servicio_profesional,
    desde,
    hasta
):

    servicio_profesional.ingresos_por_periodo(
        desde, hasta
    )

    servicio_profesional.repository.ingresos_por_periodo.assert_called_once_with(
        desde, hasta, 1
    )


def test_ingresos_sin_pagos(
    reporte_service,
    desde,
    hasta
):

    reporte_service.repository.ingresos_por_periodo.return_value = {
        "total_ingresos": Decimal("0.00"),
        "cantidad_pagos": 0
    }

    resultado = reporte_service.ingresos_por_periodo(
        desde, hasta
    )

    assert resultado.total_ingresos == Decimal("0.00")
    assert resultado.cantidad_pagos == 0


# =====================================
# PRESTACIONES CON SALDO
# =====================================


def test_prestaciones_con_saldo_admin(
    reporte_service
):

    resultado = reporte_service.prestaciones_con_saldo()

    assert len(resultado) == 1

    prestacion = resultado[0]

    assert isinstance(
        prestacion,
        PrestacionConSaldo
    )

    assert prestacion.id_prestacion == 1
    assert prestacion.id_turno == 1

    assert prestacion.importe_cobrado == Decimal(
        "15000.00"
    )

    assert prestacion.total_pagado == Decimal(
        "6000.00"
    )

    assert prestacion.saldo == Decimal(
        "9000.00"
    )

    reporte_service.repository.prestaciones_con_saldo.assert_called_once_with(
        None
    )


def test_prestaciones_con_saldo_profesional(
    servicio_profesional
):

    servicio_profesional.prestaciones_con_saldo()

    servicio_profesional.repository.prestaciones_con_saldo.assert_called_once_with(
        1
    )


def test_prestaciones_sin_deuda(
    reporte_service
):

    reporte_service.repository.prestaciones_con_saldo.return_value = []

    assert reporte_service.prestaciones_con_saldo() == []


# =====================================
# INFORMES SIN MODIFICAR LA BASE
# =====================================


def test_reportes_no_modifican_base(
    reporte_service,
    db_mock,
    desde,
    hasta
):

    reporte_service.turnos_por_estado(desde, hasta)

    reporte_service.turnos_por_profesional(desde, hasta)

    reporte_service.turnos_por_modalidad(desde, hasta)

    reporte_service.ingresos_por_periodo(desde, hasta)

    reporte_service.prestaciones_con_saldo()

    db_mock.commit.assert_not_called()
    db_mock.add.assert_not_called()
    db_mock.delete.assert_not_called()