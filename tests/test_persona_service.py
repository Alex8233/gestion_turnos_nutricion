from unittest.mock import MagicMock

import pytest

from sqlalchemy.exc import IntegrityError

from src.services.persona_service import PersonaService
from src.schemas.persona import PersonaCreate, PersonaUpdate

from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError
)


@pytest.fixture
def persona_mock():

    persona = MagicMock()

    persona.id_persona = 1
    persona.nombre = "Juan"
    persona.apellido = "Perez"
    persona.dni = "12345678"
    persona.is_active = True

    return persona


@pytest.fixture
def datos_persona():

    return PersonaCreate(
        nombre="Juan",
        apellido="Perez",
        dni="12345678"
    )


@pytest.fixture
def persona_service(db_mock, persona_mock):

    service = PersonaService(db_mock)

    service.repository = MagicMock()

    service.repository.get_by_id.return_value = persona_mock
    service.repository.get_by_dni.return_value = None
    service.repository.create.return_value = persona_mock
    service.repository.update.return_value = persona_mock
    service.repository.soft_delete.return_value = persona_mock
    service.repository.restore.return_value = persona_mock

    return service


def test_get_all(persona_service, persona_mock):

    persona_service.repository.get_all.return_value = [
        persona_mock
    ]

    assert persona_service.get_all() == [persona_mock]

    persona_service.repository.get_all.assert_called_once_with(
        0, 100
    )


def test_get_by_id(persona_service, persona_mock):

    assert persona_service.get_by_id(1) == persona_mock


def test_get_by_id_inexistente(persona_service):

    persona_service.repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        persona_service.get_by_id(999)


def test_create_correcto(
    persona_service,
    datos_persona,
    persona_mock,
    db_mock
):

    resultado = persona_service.create(datos_persona)

    assert resultado == persona_mock

    persona_service.repository.create.assert_called_once_with(
        datos_persona.model_dump()
    )

    db_mock.commit.assert_called_once()
    db_mock.refresh.assert_called_once_with(persona_mock)


def test_create_dni_duplicado(
    persona_service,
    datos_persona,
    persona_mock
):

    persona_service.repository.get_by_dni.return_value = persona_mock

    with pytest.raises(ConflictError):
        persona_service.create(datos_persona)

    persona_service.repository.create.assert_not_called()


def test_create_error_integridad(
    persona_service,
    datos_persona,
    db_mock
):

    persona_service.repository.create.side_effect = IntegrityError(
        "INSERT", {}, Exception("Error")
    )

    with pytest.raises(ConflictError):
        persona_service.create(datos_persona)

    db_mock.rollback.assert_called_once()


def test_update_correcto(
    persona_service,
    persona_mock,
    db_mock
):

    data = PersonaUpdate(nombre="Pedro")

    resultado = persona_service.update(1, data)

    assert resultado == persona_mock

    persona_service.repository.update.assert_called_once_with(
        persona_mock,
        {"nombre": "Pedro"}
    )

    db_mock.commit.assert_called_once()


@pytest.mark.parametrize(
    "campo",
    ["nombre", "apellido", "dni"]
)
def test_update_campo_nulo(persona_service, campo):

    data = PersonaUpdate(**{campo: None})

    with pytest.raises(ValidationError):
        persona_service.update(1, data)

    persona_service.repository.update.assert_not_called()


def test_update_dni_disponible(persona_service):

    data = PersonaUpdate(dni="87654321")

    persona_service.update(1, data)

    persona_service.repository.get_by_dni.assert_called_once_with(
        "87654321"
    )


def test_update_mismo_dni(
    persona_service,
    persona_mock
):

    persona_service.repository.get_by_dni.return_value = persona_mock

    data = PersonaUpdate(dni="12345678")

    assert persona_service.update(1, data) == persona_mock


def test_update_dni_duplicado(persona_service):

    otra_persona = MagicMock()
    otra_persona.id_persona = 2

    persona_service.repository.get_by_dni.return_value = otra_persona

    data = PersonaUpdate(dni="87654321")

    with pytest.raises(ConflictError):
        persona_service.update(1, data)


def test_update_error_integridad(
    persona_service,
    db_mock
):

    persona_service.repository.update.side_effect = IntegrityError(
        "UPDATE", {}, Exception("Error")
    )

    data = PersonaUpdate(nombre="Pedro")

    with pytest.raises(ConflictError):
        persona_service.update(1, data)

    db_mock.rollback.assert_called_once()


def test_delete_correcto(
    persona_service,
    persona_mock,
    db_mock
):

    resultado = persona_service.delete(1)

    assert resultado == persona_mock

    persona_service.repository.soft_delete.assert_called_once_with(
        persona_mock
    )

    db_mock.commit.assert_called_once()


def test_restore_correcto(
    persona_service,
    persona_mock,
    db_mock
):

    persona_mock.is_active = False

    resultado = persona_service.restore(1)

    assert resultado == persona_mock

    persona_service.repository.get_by_id.assert_called_once_with(
        1, include_inactive=True
    )

    persona_service.repository.restore.assert_called_once_with(
        persona_mock
    )

    db_mock.commit.assert_called_once()


def test_restore_inexistente(persona_service):

    persona_service.repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        persona_service.restore(999)


def test_restore_persona_activa(persona_service):

    with pytest.raises(ConflictError):
        persona_service.restore(1)

    persona_service.repository.restore.assert_not_called()