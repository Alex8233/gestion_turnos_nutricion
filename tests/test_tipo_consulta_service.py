from decimal import Decimal
from unittest.mock import MagicMock

import pytest

from sqlalchemy.exc import IntegrityError

from src.services.tipo_consulta_service import TipoConsultaService

from src.schemas.tipo_consulta import (
    TipoConsultaCreate,
    TipoConsultaUpdate
)

from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError
)


@pytest.fixture
def tipo_mock():

    tipo = MagicMock()

    tipo.id_tipo_consulta = 1
    tipo.nombre = "Primera consulta"
    tipo.modalidad = "Presencial"
    tipo.duracion_minutos = 60
    tipo.tarifa_actual = Decimal("15000.00")
    tipo.ubicacion_o_plataforma = "Consultorio"
    tipo.is_active = True

    return tipo


@pytest.fixture
def datos_tipo():

    return TipoConsultaCreate(
        nombre="Primera consulta",
        modalidad="Presencial",
        duracion_minutos=60,
        tarifa_actual=Decimal("15000.00"),
        ubicacion_o_plataforma="Consultorio"
    )


@pytest.fixture
def tipo_service(db_mock, tipo_mock):

    service = TipoConsultaService(db_mock)

    service.repository = MagicMock()

    service.repository.get_by_id.return_value = tipo_mock
    service.repository.get_by_nombre_modalidad.return_value = None
    service.repository.create.return_value = tipo_mock
    service.repository.update.return_value = tipo_mock

    return service


def test_get_all(tipo_service, tipo_mock):

    tipo_service.repository.get_all.return_value = [tipo_mock]

    assert tipo_service.get_all() == [tipo_mock]

    tipo_service.repository.get_all.assert_called_once_with(
        0, 100
    )


def test_get_by_id(tipo_service, tipo_mock):

    assert tipo_service.get_by_id(1) == tipo_mock


def test_get_by_id_inexistente(tipo_service):

    tipo_service.repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        tipo_service.get_by_id(999)


@pytest.mark.parametrize(
    "modalidad",
    ["Presencial", "Virtual"]
)
def test_create_correcto(
    tipo_service,
    datos_tipo,
    tipo_mock,
    db_mock,
    modalidad
):

    datos_tipo.modalidad = modalidad

    resultado = tipo_service.create(datos_tipo)

    assert resultado == tipo_mock

    tipo_service.repository.get_by_nombre_modalidad.assert_called_once_with(
        datos_tipo.nombre,
        modalidad
    )

    tipo_service.repository.create.assert_called_once_with(
        datos_tipo.model_dump()
    )

    db_mock.commit.assert_called_once()
    db_mock.refresh.assert_called_once_with(tipo_mock)


def test_create_duplicado(
    tipo_service,
    datos_tipo,
    tipo_mock,
    db_mock
):

    tipo_service.repository.get_by_nombre_modalidad.return_value = tipo_mock

    with pytest.raises(ConflictError):
        tipo_service.create(datos_tipo)

    tipo_service.repository.create.assert_not_called()

    db_mock.rollback.assert_called_once()


def test_create_error_integridad(
    tipo_service,
    datos_tipo,
    db_mock
):

    tipo_service.repository.create.side_effect = IntegrityError(
        "INSERT", {}, Exception("Error")
    )

    with pytest.raises(ConflictError):
        tipo_service.create(datos_tipo)

    db_mock.rollback.assert_called_once()


def test_create_error_inesperado(
    tipo_service,
    datos_tipo,
    db_mock
):

    tipo_service.repository.create.side_effect = RuntimeError(
        "Error inesperado"
    )

    with pytest.raises(RuntimeError):
        tipo_service.create(datos_tipo)

    db_mock.rollback.assert_called_once()


def test_update_tarifa(
    tipo_service,
    tipo_mock,
    db_mock
):

    data = TipoConsultaUpdate(
        tarifa_actual=Decimal("20000.00")
    )

    resultado = tipo_service.update(1, data)

    assert resultado == tipo_mock

    tipo_service.repository.update.assert_called_once_with(
        tipo_mock,
        {"tarifa_actual": Decimal("20000.00")}
    )

    db_mock.commit.assert_called_once()


def test_update_duracion(tipo_service, tipo_mock):

    data = TipoConsultaUpdate(
        duracion_minutos=45
    )

    tipo_service.update(1, data)

    tipo_service.repository.update.assert_called_once_with(
        tipo_mock,
        {"duracion_minutos": 45}
    )


def test_update_nombre_modalidad(
    tipo_service,
    tipo_mock
):

    data = TipoConsultaUpdate(
        nombre="Consulta de seguimiento",
        modalidad="Virtual"
    )

    tipo_service.update(1, data)

    tipo_service.repository.get_by_nombre_modalidad.assert_called_once_with(
        "Consulta de seguimiento",
        "Virtual"
    )


@pytest.mark.parametrize(
    "campo",
    [
        "nombre",
        "modalidad",
        "duracion_minutos",
        "tarifa_actual",
        "ubicacion_o_plataforma"
    ]
)
def test_update_campo_nulo(
    tipo_service,
    campo,
    db_mock
):

    data = TipoConsultaUpdate(**{campo: None})

    with pytest.raises(ValidationError):
        tipo_service.update(1, data)

    tipo_service.repository.update.assert_not_called()

    db_mock.rollback.assert_called_once()


def test_update_mismo_tipo(
    tipo_service,
    tipo_mock
):

    tipo_service.repository.get_by_nombre_modalidad.return_value = tipo_mock

    data = TipoConsultaUpdate(
        nombre="Primera consulta"
    )

    assert tipo_service.update(1, data) == tipo_mock


def test_update_duplicado(tipo_service):

    otro_tipo = MagicMock()
    otro_tipo.id_tipo_consulta = 2

    tipo_service.repository.get_by_nombre_modalidad.return_value = otro_tipo

    data = TipoConsultaUpdate(
        nombre="Seguimiento"
    )

    with pytest.raises(ConflictError):
        tipo_service.update(1, data)


def test_update_error_integridad(
    tipo_service,
    db_mock
):

    tipo_service.repository.update.side_effect = IntegrityError(
        "UPDATE", {}, Exception("Error")
    )

    data = TipoConsultaUpdate(
        duracion_minutos=30
    )

    with pytest.raises(ConflictError):
        tipo_service.update(1, data)

    db_mock.rollback.assert_called_once()


def test_update_inexistente(tipo_service, db_mock):

    tipo_service.repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        tipo_service.update(
            999,
            TipoConsultaUpdate(duracion_minutos=30)
        )

    db_mock.rollback.assert_called_once()


def test_delete_correcto(
    tipo_service,
    tipo_mock,
    db_mock
):

    db_mock.scalar.return_value = None

    assert tipo_service.delete(1) == tipo_mock

    tipo_service.repository.soft_delete.assert_called_once_with(
        tipo_mock
    )

    db_mock.commit.assert_called_once()


def test_delete_con_turnos_reservados(
    tipo_service,
    db_mock
):

    db_mock.scalar.return_value = 10

    with pytest.raises(ConflictError):
        tipo_service.delete(1)

    tipo_service.repository.soft_delete.assert_not_called()

    db_mock.rollback.assert_called_once()


def test_delete_inexistente(tipo_service, db_mock):

    tipo_service.repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        tipo_service.delete(999)

    db_mock.rollback.assert_called_once()


def test_restore_correcto(
    tipo_service,
    tipo_mock,
    db_mock
):

    tipo_mock.is_active = False

    assert tipo_service.restore(1) == tipo_mock

    tipo_service.repository.get_by_id.assert_called_once_with(
        1, include_inactive=True
    )

    tipo_service.repository.restore.assert_called_once_with(
        tipo_mock
    )

    db_mock.commit.assert_called_once()


def test_restore_inexistente(tipo_service, db_mock):

    tipo_service.repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        tipo_service.restore(999)

    db_mock.rollback.assert_called_once()


def test_restore_tipo_activo(tipo_service, db_mock):

    with pytest.raises(ConflictError):
        tipo_service.restore(1)

    tipo_service.repository.restore.assert_not_called()

    db_mock.rollback.assert_called_once()