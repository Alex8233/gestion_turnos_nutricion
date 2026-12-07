from unittest.mock import MagicMock

import pytest

from sqlalchemy.exc import IntegrityError

from src.services.paciente_service import PacienteService
from src.schemas.paciente import PacienteCreate

from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    PermissionDeniedError
)


@pytest.fixture
def paciente_mock():

    paciente = MagicMock()

    paciente.id_paciente = 1
    paciente.id_persona = 1
    paciente.is_active = True

    return paciente


@pytest.fixture
def paciente_service(
    db_mock,
    usuario_mock,
    paciente_mock
):

    service = PacienteService(db_mock, usuario_mock)

    service.repository = MagicMock()
    service.persona_repository = MagicMock()
    service.profesionales = MagicMock()
    service.asignaciones = MagicMock()

    service.repository.get_by_id.return_value = paciente_mock
    service.repository.get_by_persona.return_value = None
    service.repository.create.return_value = paciente_mock

    service.persona_repository.get_by_id.return_value = MagicMock()
    service.profesionales.get_by_id.return_value = MagicMock()
    service.asignaciones.existe_asignacion.return_value = True

    return service


@pytest.fixture
def paciente_service_profesional(
    paciente_service,
    usuario_mock
):

    usuario_mock.role = "profesional"
    usuario_mock.id_profesional = 1

    return paciente_service


def test_usuario_no_autenticado(paciente_service):

    paciente_service.current_user = None

    with pytest.raises(PermissionDeniedError):
        paciente_service.get_all()


def test_usuario_inactivo(
    paciente_service,
    usuario_mock
):

    usuario_mock.is_active = False

    with pytest.raises(PermissionDeniedError):
        paciente_service.get_all()


def test_rol_invalido(
    paciente_service,
    usuario_mock
):

    usuario_mock.role = "invitado"

    with pytest.raises(PermissionDeniedError):
        paciente_service.get_all()


def test_usuario_sin_profesional(
    paciente_service,
    usuario_mock
):

    usuario_mock.role = "profesional"
    usuario_mock.id_profesional = None

    with pytest.raises(PermissionDeniedError):
        paciente_service.get_all()


def test_profesional_inexistente(
    paciente_service_profesional
):

    service = paciente_service_profesional

    service.profesionales.get_by_id.return_value = None

    with pytest.raises(PermissionDeniedError):
        service.get_all()


def test_get_all_admin(
    paciente_service,
    paciente_mock
):

    paciente_service.repository.get_all.return_value = [
        paciente_mock
    ]

    assert paciente_service.get_all() == [paciente_mock]

    paciente_service.repository.get_all.assert_called_once_with(
        0, 100
    )


def test_get_all_profesional(
    paciente_service_profesional,
    paciente_mock
):

    service = paciente_service_profesional

    service.repository.get_by_profesional.return_value = [
        paciente_mock
    ]

    assert service.get_all() == [paciente_mock]

    service.repository.get_by_profesional.assert_called_once_with(
        1, 0, 100
    )

    service.repository.get_all.assert_not_called()


def test_get_by_id_admin(
    paciente_service,
    paciente_mock
):

    assert paciente_service.get_by_id(1) == paciente_mock


def test_get_by_id_profesional_asignado(
    paciente_service_profesional,
    paciente_mock
):

    service = paciente_service_profesional

    assert service.get_by_id(1) == paciente_mock

    service.asignaciones.existe_asignacion.assert_called_once_with(
        1, 1
    )


def test_get_by_id_profesional_no_asignado(
    paciente_service_profesional
):

    service = paciente_service_profesional

    service.asignaciones.existe_asignacion.return_value = False

    with pytest.raises(PermissionDeniedError):
        service.get_by_id(1)

    service.repository.get_by_id.assert_not_called()


def test_get_by_id_inexistente(paciente_service):

    paciente_service.repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        paciente_service.get_by_id(999)


def test_create_correcto(
    paciente_service,
    paciente_mock,
    db_mock
):

    data = PacienteCreate(id_persona=1)

    resultado = paciente_service.create(data)

    assert resultado == paciente_mock

    paciente_service.repository.create.assert_called_once_with(
        {"id_persona": 1}
    )

    db_mock.commit.assert_called_once()
    db_mock.refresh.assert_called_once_with(paciente_mock)


def test_create_sin_permiso(
    paciente_service_profesional
):

    data = PacienteCreate(id_persona=1)

    with pytest.raises(PermissionDeniedError):
        paciente_service_profesional.create(data)

    paciente_service_profesional.repository.create.assert_not_called()


def test_create_persona_inexistente(paciente_service):

    paciente_service.persona_repository.get_by_id.return_value = None

    data = PacienteCreate(id_persona=999)

    with pytest.raises(NotFoundError):
        paciente_service.create(data)


def test_create_paciente_duplicado(
    paciente_service,
    paciente_mock
):

    paciente_service.repository.get_by_persona.return_value = paciente_mock

    data = PacienteCreate(id_persona=1)

    with pytest.raises(ConflictError):
        paciente_service.create(data)

    paciente_service.repository.create.assert_not_called()


def test_create_error_integridad(
    paciente_service,
    db_mock
):

    paciente_service.repository.create.side_effect = IntegrityError(
        "INSERT", {}, Exception("Error")
    )

    data = PacienteCreate(id_persona=1)

    with pytest.raises(ConflictError):
        paciente_service.create(data)

    db_mock.rollback.assert_called_once()


def test_create_error_inesperado(
    paciente_service,
    db_mock
):

    paciente_service.repository.create.side_effect = RuntimeError(
        "Error inesperado"
    )

    data = PacienteCreate(id_persona=1)

    with pytest.raises(RuntimeError):
        paciente_service.create(data)

    db_mock.rollback.assert_called_once()


def test_delete_correcto(
    paciente_service,
    paciente_mock,
    db_mock
):

    db_mock.scalar.return_value = None

    resultado = paciente_service.delete(1)

    assert resultado == paciente_mock

    paciente_service.repository.soft_delete.assert_called_once_with(
        paciente_mock
    )

    db_mock.commit.assert_called_once()


def test_delete_con_turnos_reservados(
    paciente_service,
    db_mock
):

    db_mock.scalar.return_value = 10

    with pytest.raises(ConflictError):
        paciente_service.delete(1)

    paciente_service.repository.soft_delete.assert_not_called()

    db_mock.rollback.assert_called_once()


def test_delete_inexistente(
    paciente_service,
    db_mock
):

    paciente_service.repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        paciente_service.delete(999)

    db_mock.rollback.assert_called_once()


def test_delete_sin_permiso(
    paciente_service_profesional
):

    with pytest.raises(PermissionDeniedError):
        paciente_service_profesional.delete(1)

    paciente_service_profesional.repository.soft_delete.assert_not_called()


def test_restore_correcto(
    paciente_service,
    paciente_mock,
    db_mock
):

    paciente_mock.is_active = False

    resultado = paciente_service.restore(1)

    assert resultado == paciente_mock

    paciente_service.repository.get_by_id.assert_called_once_with(
        1, include_inactive=True
    )

    paciente_service.repository.restore.assert_called_once_with(
        paciente_mock
    )

    db_mock.commit.assert_called_once()


def test_restore_inexistente(
    paciente_service,
    db_mock
):

    paciente_service.repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        paciente_service.restore(999)

    db_mock.rollback.assert_called_once()


def test_restore_paciente_activo(
    paciente_service,
    db_mock
):

    with pytest.raises(ConflictError):
        paciente_service.restore(1)

    db_mock.rollback.assert_called_once()


def test_restore_persona_inactiva(
    paciente_service,
    paciente_mock,
    db_mock
):

    paciente_mock.is_active = False

    paciente_service.persona_repository.get_by_id.return_value = None

    with pytest.raises(ConflictError):
        paciente_service.restore(1)

    paciente_service.repository.restore.assert_not_called()

    db_mock.rollback.assert_called_once()


def test_restore_sin_permiso(
    paciente_service_profesional
):

    with pytest.raises(PermissionDeniedError):
        paciente_service_profesional.restore(1)

    paciente_service_profesional.repository.restore.assert_not_called()