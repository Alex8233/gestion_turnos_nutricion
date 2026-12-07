from unittest.mock import MagicMock

import pytest

from sqlalchemy.exc import IntegrityError

from src.services.especialidad_service import EspecialidadService

from src.schemas.especialidad import (
    EspecialidadCreate,
    EspecialidadUpdate
)

from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError
)


@pytest.fixture
def especialidad_mock():

    especialidad = MagicMock()

    especialidad.id_especialidad = 1
    especialidad.nombre = "Nutricion clinica"
    especialidad.descripcion = "Atencion nutricional"
    especialidad.is_active = True

    return especialidad


@pytest.fixture
def datos_especialidad():

    return EspecialidadCreate(
        nombre="Nutricion clinica",
        descripcion="Atencion nutricional"
    )


@pytest.fixture
def especialidad_service(db_mock, especialidad_mock):

    service = EspecialidadService(db_mock)

    service.repository = MagicMock()

    service.repository.get_by_id.return_value = especialidad_mock
    service.repository.get_by_nombre.return_value = None

    service.repository.create.return_value = especialidad_mock
    service.repository.update.return_value = especialidad_mock

    return service


def test_get_all(
    especialidad_service,
    especialidad_mock
):

    especialidad_service.repository.get_all.return_value = [
        especialidad_mock
    ]

    assert especialidad_service.get_all() == [especialidad_mock]

    especialidad_service.repository.get_all.assert_called_once_with(
        0, 100
    )


def test_get_by_id(
    especialidad_service,
    especialidad_mock
):

    assert especialidad_service.get_by_id(1) == especialidad_mock


def test_get_by_id_inexistente(especialidad_service):

    especialidad_service.repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        especialidad_service.get_by_id(999)


def test_create_correcto(
    especialidad_service,
    datos_especialidad,
    especialidad_mock,
    db_mock
):

    resultado = especialidad_service.create(datos_especialidad)

    assert resultado == especialidad_mock

    especialidad_service.repository.create.assert_called_once_with(
        datos_especialidad.model_dump()
    )

    db_mock.commit.assert_called_once()
    db_mock.refresh.assert_called_once_with(especialidad_mock)


def test_create_nombre_duplicado(
    especialidad_service,
    datos_especialidad,
    especialidad_mock,
    db_mock
):

    especialidad_service.repository.get_by_nombre.return_value = especialidad_mock

    with pytest.raises(ConflictError):
        especialidad_service.create(datos_especialidad)

    especialidad_service.repository.create.assert_not_called()

    db_mock.rollback.assert_called_once()


def test_create_error_integridad(
    especialidad_service,
    datos_especialidad,
    db_mock
):

    especialidad_service.repository.create.side_effect = IntegrityError(
        "INSERT", {}, Exception("Error")
    )

    with pytest.raises(ConflictError):
        especialidad_service.create(datos_especialidad)

    db_mock.rollback.assert_called_once()


def test_create_error_inesperado(
    especialidad_service,
    datos_especialidad,
    db_mock
):

    especialidad_service.repository.create.side_effect = RuntimeError(
        "Error inesperado"
    )

    with pytest.raises(RuntimeError):
        especialidad_service.create(datos_especialidad)

    db_mock.rollback.assert_called_once()


def test_update_correcto(
    especialidad_service,
    especialidad_mock,
    db_mock
):

    data = EspecialidadUpdate(
        nombre="Nutricion deportiva"
    )

    resultado = especialidad_service.update(1, data)

    assert resultado == especialidad_mock

    especialidad_service.repository.update.assert_called_once_with(
        especialidad_mock,
        {"nombre": "Nutricion deportiva"}
    )

    db_mock.commit.assert_called_once()


def test_update_descripcion(
    especialidad_service,
    especialidad_mock
):

    data = EspecialidadUpdate(
        descripcion="Nueva descripcion"
    )

    especialidad_service.update(1, data)

    especialidad_service.repository.update.assert_called_once_with(
        especialidad_mock,
        {"descripcion": "Nueva descripcion"}
    )

    especialidad_service.repository.get_by_nombre.assert_not_called()


def test_update_nombre_nulo(
    especialidad_service,
    db_mock
):

    data = EspecialidadUpdate(nombre=None)

    with pytest.raises(ValidationError):
        especialidad_service.update(1, data)

    db_mock.rollback.assert_called_once()


def test_update_mismo_nombre(
    especialidad_service,
    especialidad_mock
):

    especialidad_service.repository.get_by_nombre.return_value = especialidad_mock

    data = EspecialidadUpdate(
        nombre="Nutricion clinica"
    )

    assert especialidad_service.update(1, data) == especialidad_mock


def test_update_nombre_duplicado(
    especialidad_service,
    db_mock
):

    otra_especialidad = MagicMock()
    otra_especialidad.id_especialidad = 2

    especialidad_service.repository.get_by_nombre.return_value = otra_especialidad

    data = EspecialidadUpdate(
        nombre="Nutricion deportiva"
    )

    with pytest.raises(ConflictError):
        especialidad_service.update(1, data)

    db_mock.rollback.assert_called_once()


def test_update_inexistente(
    especialidad_service,
    db_mock
):

    especialidad_service.repository.get_by_id.return_value = None

    data = EspecialidadUpdate(
        nombre="Nutricion deportiva"
    )

    with pytest.raises(NotFoundError):
        especialidad_service.update(999, data)

    db_mock.rollback.assert_called_once()


def test_update_error_integridad(
    especialidad_service,
    db_mock
):

    especialidad_service.repository.update.side_effect = IntegrityError(
        "UPDATE", {}, Exception("Error")
    )

    data = EspecialidadUpdate(
        nombre="Nutricion deportiva"
    )

    with pytest.raises(ConflictError):
        especialidad_service.update(1, data)

    db_mock.rollback.assert_called_once()


def test_delete_correcto(
    especialidad_service,
    especialidad_mock,
    db_mock
):

    db_mock.scalar.return_value = None

    resultado = especialidad_service.delete(1)

    assert resultado == especialidad_mock

    especialidad_service.repository.soft_delete.assert_called_once_with(
        especialidad_mock
    )

    db_mock.commit.assert_called_once()


def test_delete_con_profesionales_activos(
    especialidad_service,
    db_mock
):

    db_mock.scalar.return_value = 1

    with pytest.raises(ConflictError):
        especialidad_service.delete(1)

    especialidad_service.repository.soft_delete.assert_not_called()

    db_mock.rollback.assert_called_once()


def test_delete_inexistente(
    especialidad_service,
    db_mock
):

    especialidad_service.repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        especialidad_service.delete(999)

    db_mock.rollback.assert_called_once()


def test_restore_correcto(
    especialidad_service,
    especialidad_mock,
    db_mock
):

    especialidad_mock.is_active = False

    resultado = especialidad_service.restore(1)

    assert resultado == especialidad_mock

    especialidad_service.repository.get_by_id.assert_called_once_with(
        1, include_inactive=True
    )

    especialidad_service.repository.restore.assert_called_once_with(
        especialidad_mock
    )

    db_mock.commit.assert_called_once()


def test_restore_inexistente(
    especialidad_service,
    db_mock
):

    especialidad_service.repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        especialidad_service.restore(999)

    db_mock.rollback.assert_called_once()


def test_restore_especialidad_activa(
    especialidad_service,
    db_mock
):

    with pytest.raises(ConflictError):
        especialidad_service.restore(1)

    especialidad_service.repository.restore.assert_not_called()

    db_mock.rollback.assert_called_once()