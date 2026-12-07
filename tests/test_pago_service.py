from datetime import datetime, timedelta, timezone
from decimal import Decimal
from unittest.mock import MagicMock

import pytest

from pydantic import ValidationError as PydanticValidationError
from sqlalchemy.exc import IntegrityError

from src.services.pago_service import PagoService
from src.schemas.pago import PagoCreate

from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError,
    PermissionDeniedError
)


@pytest.fixture
def prestacion_mock():

    prestacion = MagicMock()

    prestacion.id_prestacion = 1
    prestacion.importe_cobrado = Decimal("15000.00")

    return prestacion


@pytest.fixture
def pago_mock():

    pago = MagicMock()

    pago.id_pago = 1
    pago.id_prestacion = 1
    pago.importe = Decimal("5000.00")
    pago.medio_pago = "Transferencia"

    return pago


@pytest.fixture
def datos_pago():

    return PagoCreate(
        id_prestacion=1,
        fecha_pago=datetime(2020, 6, 15, 12, 0),
        importe=Decimal("5000.00"),
        medio_pago="Transferencia"
    )


@pytest.fixture
def pago_service(
    db_mock,
    usuario_mock,
    prestacion_mock,
    pago_mock
):

    service = PagoService(db_mock, usuario_mock)

    service.repository = MagicMock()
    service.profesionales = MagicMock()
    service.prestaciones = MagicMock()

    service.profesionales.get_by_id.return_value = MagicMock()

    service.prestaciones.get_by_id.return_value = prestacion_mock

    service.repository.get_by_id.return_value = pago_mock
    service.repository.create.return_value = pago_mock

    service.repository.get_total_pagado.return_value = Decimal(
        "6000.00"
    )

    db_mock.scalar.return_value = prestacion_mock

    return service


@pytest.fixture
def servicio_profesional(
    pago_service,
    usuario_mock
):

    usuario_mock.role = "profesional"
    usuario_mock.id_profesional = 1

    return pago_service


# SEGURIDAD Y PERMISOS


def test_usuario_no_autenticado(pago_service):

    pago_service.current_user = None

    with pytest.raises(PermissionDeniedError):
        pago_service.get_all()


def test_usuario_inactivo(pago_service, usuario_mock):

    usuario_mock.is_active = False

    with pytest.raises(PermissionDeniedError):
        pago_service.get_all()


def test_rol_invalido(pago_service, usuario_mock):

    usuario_mock.role = "invitado"

    with pytest.raises(PermissionDeniedError):
        pago_service.get_all()


def test_usuario_sin_profesional(
    pago_service,
    usuario_mock
):

    usuario_mock.role = "profesional"
    usuario_mock.id_profesional = None

    with pytest.raises(PermissionDeniedError):
        pago_service.get_all()


def test_profesional_inactivo(servicio_profesional):

    servicio_profesional.profesionales.get_by_id.return_value = None

    with pytest.raises(PermissionDeniedError):
        servicio_profesional.get_all()


# CONSULTAS


def test_get_all_admin(pago_service, pago_mock):

    pago_service.repository.get_all.return_value = [
        pago_mock
    ]

    assert pago_service.get_all() == [pago_mock]

    pago_service.repository.get_all.assert_called_once_with(
        0, 100
    )


def test_get_all_profesional(
    servicio_profesional,
    pago_mock
):

    servicio_profesional.repository.get_by_profesional.return_value = [
        pago_mock
    ]

    assert servicio_profesional.get_all() == [pago_mock]

    servicio_profesional.repository.get_by_profesional.assert_called_once_with(
        1, 0, 100
    )

    servicio_profesional.repository.get_all.assert_not_called()


def test_get_by_id(pago_service, pago_mock):

    assert pago_service.get_by_id(1) == pago_mock

    pago_service.prestaciones.get_by_id.assert_called_once_with(
        1
    )


def test_get_by_id_inexistente(pago_service):

    pago_service.repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        pago_service.get_by_id(999)


def test_get_by_id_sin_permiso(servicio_profesional):

    servicio_profesional.prestaciones.get_by_id.side_effect = (
        PermissionDeniedError("Sin permiso")
    )

    with pytest.raises(PermissionDeniedError):
        servicio_profesional.get_by_id(1)


def test_get_by_prestacion(
    pago_service,
    pago_mock
):

    pago_service.repository.get_by_prestacion.return_value = [
        pago_mock
    ]

    assert pago_service.get_by_prestacion(1) == [pago_mock]

    pago_service.prestaciones.get_by_id.assert_called_once_with(
        1
    )

    pago_service.repository.get_by_prestacion.assert_called_once_with(
        1
    )


def test_get_by_prestacion_sin_permiso(
    servicio_profesional
):

    servicio_profesional.prestaciones.get_by_id.side_effect = (
        PermissionDeniedError("Sin permiso")
    )

    with pytest.raises(PermissionDeniedError):
        servicio_profesional.get_by_prestacion(1)

    servicio_profesional.repository.get_by_prestacion.assert_not_called()


# CALCULO DE SALDOS


@pytest.mark.parametrize(
    "total_pagado,saldo_esperado",
    [
        ("0.00", "15000.00"),
        ("6000.00", "9000.00"),
        ("15000.00", "0.00")
    ]
)
def test_get_saldo(
    pago_service,
    total_pagado,
    saldo_esperado
):

    pago_service.repository.get_total_pagado.return_value = Decimal(
        total_pagado
    )

    assert pago_service.get_saldo(1) == Decimal(
        saldo_esperado
    )


def test_get_saldo_prestacion_inexistente(pago_service):

    pago_service.prestaciones.get_by_id.side_effect = (
        NotFoundError("Prestacion no encontrada")
    )

    with pytest.raises(NotFoundError):
        pago_service.get_saldo(999)


def test_get_saldo_sin_permiso(servicio_profesional):

    servicio_profesional.prestaciones.get_by_id.side_effect = (
        PermissionDeniedError("Sin permiso")
    )

    with pytest.raises(PermissionDeniedError):
        servicio_profesional.get_saldo(1)

    servicio_profesional.repository.get_total_pagado.assert_not_called()


# CREACION DE PAGOS


def test_create_pago_parcial(
    pago_service,
    datos_pago,
    pago_mock,
    db_mock
):

    resultado = pago_service.create(datos_pago)

    assert resultado == pago_mock

    pago_service.repository.create.assert_called_once_with(
        datos_pago.model_dump()
    )

    db_mock.commit.assert_called_once()
    db_mock.refresh.assert_called_once_with(pago_mock)


def test_create_pago_total(
    pago_service,
    datos_pago,
    pago_mock
):

    datos_pago.importe = Decimal("9000.00")

    assert pago_service.create(datos_pago) == pago_mock

    datos = pago_service.repository.create.call_args.args[0]

    assert datos["importe"] == Decimal("9000.00")


def test_create_pago_superior_saldo(
    pago_service,
    datos_pago,
    db_mock
):

    datos_pago.importe = Decimal("10000.00")

    with pytest.raises(ConflictError):
        pago_service.create(datos_pago)

    pago_service.repository.create.assert_not_called()

    db_mock.rollback.assert_called_once()


def test_create_prestacion_sin_deuda(
    pago_service,
    datos_pago
):

    pago_service.repository.get_total_pagado.return_value = Decimal(
        "15000.00"
    )

    with pytest.raises(ConflictError):
        pago_service.create(datos_pago)

    pago_service.repository.create.assert_not_called()


def test_create_prestacion_inexistente(
    pago_service,
    datos_pago,
    db_mock
):

    db_mock.scalar.return_value = None

    with pytest.raises(NotFoundError):
        pago_service.create(datos_pago)


def test_create_profesional_autorizado(
    servicio_profesional,
    datos_pago,
    pago_mock
):

    assert servicio_profesional.create(datos_pago) == pago_mock


def test_create_sin_permiso(
    servicio_profesional,
    datos_pago
):

    servicio_profesional.prestaciones.get_by_id.side_effect = (
        PermissionDeniedError("Sin permiso")
    )

    with pytest.raises(PermissionDeniedError):
        servicio_profesional.create(datos_pago)

    servicio_profesional.repository.create.assert_not_called()


def test_create_fecha_futura(
    pago_service,
    datos_pago
):

    datos_pago.fecha_pago = (
        datetime.now(timezone.utc) + timedelta(days=1)
    )

    with pytest.raises(ValidationError):
        pago_service.create(datos_pago)


def test_create_fecha_con_zona_horaria(
    pago_service,
    datos_pago
):

    datos_pago.fecha_pago = datetime(
        2020, 6, 15, 15, 0,
        tzinfo=timezone.utc
    )

    pago_service.create(datos_pago)

    datos = pago_service.repository.create.call_args.args[0]

    assert datos["fecha_pago"] == datetime(
        2020, 6, 15, 12, 0
    )


@pytest.mark.parametrize(
    "importe",
    ["0.00", "-100.00"]
)
def test_importe_invalido(importe):

    with pytest.raises(PydanticValidationError):

        PagoCreate(
            id_prestacion=1,
            fecha_pago=datetime(2020, 6, 15, 12, 0),
            importe=Decimal(importe),
            medio_pago="Efectivo"
        )


def test_medio_pago_vacio():

    with pytest.raises(PydanticValidationError):

        PagoCreate(
            id_prestacion=1,
            fecha_pago=datetime(2020, 6, 15, 12, 0),
            importe=Decimal("5000.00"),
            medio_pago=""
        )


def test_create_error_integridad(
    pago_service,
    datos_pago,
    db_mock
):

    pago_service.repository.create.side_effect = IntegrityError(
        "INSERT", {}, Exception("Error")
    )

    with pytest.raises(ConflictError):
        pago_service.create(datos_pago)

    db_mock.rollback.assert_called_once()


def test_create_error_inesperado(
    pago_service,
    datos_pago,
    db_mock
):

    pago_service.repository.create.side_effect = RuntimeError(
        "Error inesperado"
    )

    with pytest.raises(RuntimeError):
        pago_service.create(datos_pago)

    db_mock.rollback.assert_called_once()