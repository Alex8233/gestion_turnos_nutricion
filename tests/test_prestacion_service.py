from datetime import date, time, datetime, timedelta, timezone
from decimal import Decimal
from unittest.mock import MagicMock

import pytest

from pydantic import ValidationError as PydanticValidationError
from sqlalchemy.exc import IntegrityError

from src.services.prestacion_service import PrestacionService
from src.schemas.prestacion import PrestacionCreate

from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError,
    PermissionDeniedError
)


@pytest.fixture
def turno_mock():

    turno = MagicMock()

    turno.id_turno = 1
    turno.id_profesional = 1
    turno.estado = "Realizado"
    turno.fecha = date(2020, 6, 15)
    turno.hora = time(10, 0)

    return turno


@pytest.fixture
def prestacion_mock():

    prestacion = MagicMock()

    prestacion.id_prestacion = 1
    prestacion.id_turno = 1
    prestacion.importe_cobrado = Decimal("15000.00")

    return prestacion


@pytest.fixture
def datos_prestacion():

    return PrestacionCreate(
        id_turno=1,
        fecha_realizacion=datetime(2020, 6, 15, 11, 0),
        importe_cobrado=Decimal("15000.00"),
        observacion_administrativa="Consulta realizada"
    )


@pytest.fixture
def prestacion_service(
    db_mock,
    usuario_mock,
    turno_mock,
    prestacion_mock
):

    service = PrestacionService(db_mock, usuario_mock)

    service.repository = MagicMock()
    service.profesionales = MagicMock()

    service.repository.get_by_id.return_value = prestacion_mock
    service.repository.get_by_turno.return_value = None
    service.repository.create.return_value = prestacion_mock

    service.profesionales.get_by_id.return_value = MagicMock()

    db_mock.scalar.return_value = turno_mock
    db_mock.get.return_value = turno_mock

    return service


@pytest.fixture
def servicio_profesional(
    prestacion_service,
    usuario_mock
):

    usuario_mock.role = "profesional"
    usuario_mock.id_profesional = 1

    return prestacion_service


# SEGURIDAD Y PERMISOS


def test_usuario_no_autenticado(prestacion_service):

    prestacion_service.current_user = None

    with pytest.raises(PermissionDeniedError):
        prestacion_service.get_all()


def test_usuario_inactivo(prestacion_service, usuario_mock):

    usuario_mock.is_active = False

    with pytest.raises(PermissionDeniedError):
        prestacion_service.get_all()


def test_rol_invalido(prestacion_service, usuario_mock):

    usuario_mock.role = "invitado"

    with pytest.raises(PermissionDeniedError):
        prestacion_service.get_all()


def test_usuario_sin_profesional(
    prestacion_service,
    usuario_mock
):

    usuario_mock.role = "profesional"
    usuario_mock.id_profesional = None

    with pytest.raises(PermissionDeniedError):
        prestacion_service.get_all()


def test_profesional_inactivo(servicio_profesional):

    servicio_profesional.profesionales.get_by_id.return_value = None

    with pytest.raises(PermissionDeniedError):
        servicio_profesional.get_all()


# CONSULTAS


def test_get_all_admin(
    prestacion_service,
    prestacion_mock
):

    prestacion_service.repository.get_all.return_value = [
        prestacion_mock
    ]

    assert prestacion_service.get_all() == [prestacion_mock]

    prestacion_service.repository.get_all.assert_called_once_with(
        0, 100
    )


def test_get_all_profesional(
    servicio_profesional,
    prestacion_mock
):

    servicio_profesional.repository.get_by_profesional.return_value = [
        prestacion_mock
    ]

    assert servicio_profesional.get_all() == [prestacion_mock]

    servicio_profesional.repository.get_by_profesional.assert_called_once_with(
        1, 0, 100
    )

    servicio_profesional.repository.get_all.assert_not_called()


def test_get_by_id(
    prestacion_service,
    prestacion_mock
):

    assert prestacion_service.get_by_id(1) == prestacion_mock


def test_get_by_id_inexistente(prestacion_service):

    prestacion_service.repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        prestacion_service.get_by_id(999)


def test_get_by_id_turno_inexistente(
    prestacion_service,
    db_mock
):

    db_mock.get.return_value = None

    with pytest.raises(NotFoundError):
        prestacion_service.get_by_id(1)


def test_get_by_id_otro_profesional(
    servicio_profesional,
    turno_mock
):

    turno_mock.id_profesional = 2

    with pytest.raises(PermissionDeniedError):
        servicio_profesional.get_by_id(1)


# CREACION


def test_create_correcto(
    prestacion_service,
    datos_prestacion,
    prestacion_mock,
    db_mock
):

    resultado = prestacion_service.create(datos_prestacion)

    assert resultado == prestacion_mock

    prestacion_service.repository.create.assert_called_once_with(
        datos_prestacion.model_dump()
    )

    db_mock.commit.assert_called_once()
    db_mock.refresh.assert_called_once_with(prestacion_mock)


def test_create_profesional_autorizado(
    servicio_profesional,
    datos_prestacion,
    prestacion_mock
):

    assert servicio_profesional.create(
        datos_prestacion
    ) == prestacion_mock


def test_create_otro_profesional(
    servicio_profesional,
    datos_prestacion,
    turno_mock
):

    turno_mock.id_profesional = 2

    with pytest.raises(PermissionDeniedError):
        servicio_profesional.create(datos_prestacion)

    servicio_profesional.repository.create.assert_not_called()


def test_create_turno_inexistente(
    prestacion_service,
    datos_prestacion,
    db_mock
):

    db_mock.scalar.return_value = None

    with pytest.raises(NotFoundError):
        prestacion_service.create(datos_prestacion)


@pytest.mark.parametrize(
    "estado",
    ["Reservado", "Cancelado", "Ausente"]
)
def test_create_turno_no_realizado(
    prestacion_service,
    datos_prestacion,
    turno_mock,
    estado
):

    turno_mock.estado = estado

    with pytest.raises(ValidationError):
        prestacion_service.create(datos_prestacion)

    prestacion_service.repository.create.assert_not_called()


def test_create_prestacion_duplicada(
    prestacion_service,
    datos_prestacion,
    prestacion_mock
):

    prestacion_service.repository.get_by_turno.return_value = prestacion_mock

    with pytest.raises(ConflictError):
        prestacion_service.create(datos_prestacion)

    prestacion_service.repository.create.assert_not_called()


def test_create_fecha_futura(
    prestacion_service,
    datos_prestacion
):

    datos_prestacion.fecha_realizacion = (
        datetime.now(timezone.utc) + timedelta(days=1)
    )

    with pytest.raises(ValidationError):
        prestacion_service.create(datos_prestacion)


def test_create_fecha_anterior_turno(
    prestacion_service,
    datos_prestacion
):

    datos_prestacion.fecha_realizacion = datetime(
        2020, 6, 15, 9, 0
    )

    with pytest.raises(ValidationError):
        prestacion_service.create(datos_prestacion)


def test_create_fecha_con_zona_horaria(
    prestacion_service,
    datos_prestacion
):

    datos_prestacion.fecha_realizacion = datetime(
        2020, 6, 15, 14, 0,
        tzinfo=timezone.utc
    )

    prestacion_service.create(datos_prestacion)

    datos = (
        prestacion_service.repository.create.call_args.args[0]
    )

    assert datos["fecha_realizacion"] == datetime(
        2020, 6, 15, 11, 0
    )


def test_create_importe_negativo():

    with pytest.raises(PydanticValidationError):

        PrestacionCreate(
            id_turno=1,
            fecha_realizacion=datetime(2020, 6, 15, 11, 0),
            importe_cobrado=Decimal("-100")
        )


def test_create_importe_cero(
    prestacion_service,
    datos_prestacion,
    prestacion_mock
):

    datos_prestacion.importe_cobrado = Decimal("0.00")

    assert prestacion_service.create(
        datos_prestacion
    ) == prestacion_mock


def test_create_error_integridad(
    prestacion_service,
    datos_prestacion,
    db_mock
):

    prestacion_service.repository.create.side_effect = IntegrityError(
        "INSERT", {}, Exception("Error")
    )

    with pytest.raises(ConflictError):
        prestacion_service.create(datos_prestacion)

    db_mock.rollback.assert_called_once()


def test_create_error_inesperado(
    prestacion_service,
    datos_prestacion,
    db_mock
):

    prestacion_service.repository.create.side_effect = RuntimeError(
        "Error inesperado"
    )

    with pytest.raises(RuntimeError):
        prestacion_service.create(datos_prestacion)

    db_mock.rollback.assert_called_once()