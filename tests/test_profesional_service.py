from unittest.mock import MagicMock

import pytest

from sqlalchemy.exc import IntegrityError

from src.services.profesional_service import ProfesionalService

from src.schemas.profesional import (
    ProfesionalCreate,
    ProfesionalUpdate
)

from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError
)


@pytest.fixture
def profesional_mock():

    profesional = MagicMock()

    profesional.id_profesional = 1
    profesional.id_persona = 1
    profesional.matricula = "MN12345"
    profesional.is_active = True

    return profesional


@pytest.fixture
def datos_profesional():

    return ProfesionalCreate(
        id_persona=1,
        matricula="MN12345"
    )


@pytest.fixture
def profesional_service(db_mock, profesional_mock):

    service = ProfesionalService(db_mock)

    service.repository = MagicMock()
    service.persona_repository = MagicMock()

    service.repository.get_by_id.return_value = profesional_mock
    service.repository.get_by_persona.return_value = None
    service.repository.get_by_matricula.return_value = None

    service.repository.create.return_value = profesional_mock
    service.repository.update.return_value = profesional_mock

    service.persona_repository.get_by_id.return_value = MagicMock()

    return service


def test_get_all(profesional_service, profesional_mock):

    profesional_service.repository.get_all.return_value = [
        profesional_mock
    ]

    assert profesional_service.get_all() == [profesional_mock]

    profesional_service.repository.get_all.assert_called_once_with(
        0, 100
    )


def test_get_by_id(profesional_service, profesional_mock):

    assert profesional_service.get_by_id(1) == profesional_mock


def test_get_by_id_inexistente(profesional_service):

    profesional_service.repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        profesional_service.get_by_id(999)


def test_create_correcto(
    profesional_service,
    datos_profesional,
    profesional_mock,
    db_mock
):

    resultado = profesional_service.create(datos_profesional)

    assert resultado == profesional_mock

    profesional_service.repository.create.assert_called_once_with(
        datos_profesional.model_dump()
    )

    db_mock.commit.assert_called_once()
    db_mock.refresh.assert_called_once_with(profesional_mock)


def test_create_persona_inexistente(
    profesional_service,
    datos_profesional
):

    profesional_service.persona_repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        profesional_service.create(datos_profesional)


def test_create_persona_duplicada(
    profesional_service,
    datos_profesional,
    profesional_mock
):

    profesional_service.repository.get_by_persona.return_value = profesional_mock

    with pytest.raises(ConflictError):
        profesional_service.create(datos_profesional)

    profesional_service.repository.create.assert_not_called()


def test_create_matricula_duplicada(
    profesional_service,
    datos_profesional,
    profesional_mock
):

    profesional_service.repository.get_by_matricula.return_value = profesional_mock

    with pytest.raises(ConflictError):
        profesional_service.create(datos_profesional)

    profesional_service.repository.create.assert_not_called()


def test_create_error_integridad(
    profesional_service,
    datos_profesional,
    db_mock
):

    profesional_service.repository.create.side_effect = IntegrityError(
        "INSERT", {}, Exception("Error")
    )

    with pytest.raises(ConflictError):
        profesional_service.create(datos_profesional)

    db_mock.rollback.assert_called_once()


def test_update_correcto(
    profesional_service,
    profesional_mock,
    db_mock
):

    data = ProfesionalUpdate(matricula="MN54321")

    resultado = profesional_service.update(1, data)

    assert resultado == profesional_mock

    profesional_service.repository.update.assert_called_once_with(
        profesional_mock,
        {"matricula": "MN54321"}
    )

    db_mock.commit.assert_called_once()


def test_update_sin_cambios(
    profesional_service,
    profesional_mock
):

    data = ProfesionalUpdate()

    profesional_service.update(1, data)

    profesional_service.repository.update.assert_called_once_with(
        profesional_mock, {}
    )


def test_update_matricula_nula(profesional_service):

    data = ProfesionalUpdate(matricula=None)

    with pytest.raises(ValidationError):
        profesional_service.update(1, data)


def test_update_misma_matricula(
    profesional_service,
    profesional_mock
):

    profesional_service.repository.get_by_matricula.return_value = profesional_mock

    data = ProfesionalUpdate(matricula="MN12345")

    assert profesional_service.update(1, data) == profesional_mock


def test_update_matricula_duplicada(profesional_service):

    otro_profesional = MagicMock()
    otro_profesional.id_profesional = 2

    profesional_service.repository.get_by_matricula.return_value = otro_profesional

    data = ProfesionalUpdate(matricula="MN99999")

    with pytest.raises(ConflictError):
        profesional_service.update(1, data)


def test_update_error_integridad(
    profesional_service,
    db_mock
):

    profesional_service.repository.update.side_effect = IntegrityError(
        "UPDATE", {}, Exception("Error")
    )

    data = ProfesionalUpdate(matricula="MN54321")

    with pytest.raises(ConflictError):
        profesional_service.update(1, data)

    db_mock.rollback.assert_called_once()


def test_delete_correcto(
    profesional_service,
    profesional_mock,
    db_mock
):

    db_mock.scalar.return_value = None

    resultado = profesional_service.delete(1)

    assert resultado == profesional_mock

    profesional_service.repository.soft_delete.assert_called_once_with(
        profesional_mock
    )

    db_mock.commit.assert_called_once()


def test_delete_con_turnos_reservados(
    profesional_service,
    db_mock
):

    db_mock.scalar.return_value = 10

    with pytest.raises(ConflictError):
        profesional_service.delete(1)

    profesional_service.repository.soft_delete.assert_not_called()

    db_mock.rollback.assert_called_once()


def test_delete_inexistente(
    profesional_service,
    db_mock
):

    profesional_service.repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        profesional_service.delete(999)

    db_mock.rollback.assert_called_once()


def test_restore_correcto(
    profesional_service,
    profesional_mock,
    db_mock
):

    profesional_mock.is_active = False

    resultado = profesional_service.restore(1)

    assert resultado == profesional_mock

    profesional_service.repository.get_by_id.assert_called_once_with(
        1, include_inactive=True
    )

    profesional_service.repository.restore.assert_called_once_with(
        profesional_mock
    )

    db_mock.commit.assert_called_once()


def test_restore_inexistente(
    profesional_service,
    db_mock
):

    profesional_service.repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        profesional_service.restore(999)

    db_mock.rollback.assert_called_once()


def test_restore_profesional_activo(
    profesional_service,
    db_mock
):

    with pytest.raises(ConflictError):
        profesional_service.restore(1)

    db_mock.rollback.assert_called_once()


def test_restore_persona_inactiva(
    profesional_service,
    profesional_mock,
    db_mock
):

    profesional_mock.is_active = False

    profesional_service.persona_repository.get_by_id.return_value = None

    with pytest.raises(ConflictError):
        profesional_service.restore(1)

    profesional_service.repository.restore.assert_not_called()

    db_mock.rollback.assert_called_once()