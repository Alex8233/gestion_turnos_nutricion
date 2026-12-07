from unittest.mock import MagicMock

import pytest

from sqlalchemy.exc import IntegrityError

from src.services.user_service import UserService

from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError
)

from src.schemas.user import UserCreate
from src.config.security import verify_password


@pytest.fixture
def user_service(db_mock):

    service = UserService(db_mock)

    service.repository = MagicMock()
    service.profesionales = MagicMock()

    service.repository.get_by_email.return_value = None

    return service


def test_get_all(user_service, usuario_mock):

    user_service.repository.get_all.return_value = [
        usuario_mock
    ]

    resultado = user_service.get_all()

    assert len(resultado) == 1
    assert resultado[0] == usuario_mock

    user_service.repository.get_all.assert_called_once_with(
        0, 100
    )


def test_get_all_paginacion(user_service):

    user_service.repository.get_all.return_value = []

    resultado = user_service.get_all(
        skip=10,
        limit=20
    )

    assert resultado == []

    user_service.repository.get_all.assert_called_once_with(
        10, 20
    )


def test_get_by_id_correcto(
    user_service,
    usuario_mock
):

    user_service.repository.get_by_id.return_value = usuario_mock

    resultado = user_service.get_by_id(1)

    assert resultado == usuario_mock


def test_get_by_id_inexistente(user_service):

    user_service.repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        user_service.get_by_id(999)


def test_create_admin(
    user_service,
    usuario_mock,
    password_prueba,
    db_mock
):

    user_service.repository.create.return_value = usuario_mock

    data = UserCreate(
        email="admin@example.com",
        password=password_prueba,
        role="admin"
    )

    resultado = user_service.create(data)

    assert resultado == usuario_mock

    datos = user_service.repository.create.call_args.args[0]

    assert datos["email"] == "admin@example.com"
    assert datos["role"] == "admin"
    assert datos["id_profesional"] is None

    assert datos["password_hash"] != password_prueba

    assert verify_password(
        password_prueba,
        datos["password_hash"]
    )

    db_mock.commit.assert_called_once()
    db_mock.refresh.assert_called_once_with(usuario_mock)


def test_create_profesional(
    user_service,
    usuario_mock,
    password_prueba,
    db_mock
):

    usuario_mock.role = "profesional"
    usuario_mock.id_profesional = 1

    user_service.profesionales.get_by_id.return_value = MagicMock()

    user_service.repository.create.return_value = usuario_mock

    data = UserCreate(
        email="profesional@example.com",
        password=password_prueba,
        role="profesional",
        id_profesional=1
    )

    resultado = user_service.create(data)

    assert resultado.role == "profesional"
    assert resultado.id_profesional == 1

    datos = user_service.repository.create.call_args.args[0]

    assert datos["role"] == "profesional"
    assert datos["id_profesional"] == 1

    user_service.profesionales.get_by_id.assert_called_once_with(1)

    db_mock.commit.assert_called_once()


def test_create_email_duplicado(
    user_service,
    usuario_mock,
    password_prueba,
    db_mock
):

    user_service.repository.get_by_email.return_value = usuario_mock

    data = UserCreate(
        email="testing@example.com",
        password=password_prueba,
        role="admin"
    )

    with pytest.raises(ConflictError):
        user_service.create(data)

    user_service.repository.create.assert_not_called()

    db_mock.rollback.assert_called_once()


def test_create_profesional_sin_id(
    user_service,
    password_prueba
):

    data = UserCreate(
        email="profesional@example.com",
        password=password_prueba,
        role="profesional"
    )

    with pytest.raises(ValidationError):
        user_service.create(data)

    user_service.repository.create.assert_not_called()


def test_create_profesional_inexistente(
    user_service,
    password_prueba
):

    user_service.profesionales.get_by_id.return_value = None

    data = UserCreate(
        email="profesional@example.com",
        password=password_prueba,
        role="profesional",
        id_profesional=999
    )

    with pytest.raises(NotFoundError):
        user_service.create(data)

    user_service.repository.create.assert_not_called()


def test_create_admin_con_profesional(
    user_service,
    password_prueba
):

    data = UserCreate(
        email="admin@example.com",
        password=password_prueba,
        role="admin",
        id_profesional=1
    )

    with pytest.raises(ValidationError):
        user_service.create(data)

    user_service.repository.create.assert_not_called()


def test_create_normaliza_email(
    user_service,
    usuario_mock,
    password_prueba
):

    user_service.repository.create.return_value = usuario_mock

    data = UserCreate(
        email="ADMIN@example.com",
        password=password_prueba,
        role="admin"
    )

    user_service.create(data)

    user_service.repository.get_by_email.assert_called_once_with(
        "admin@example.com"
    )

    datos = user_service.repository.create.call_args.args[0]

    assert datos["email"] == "admin@example.com"


def test_create_error_integridad(
    user_service,
    password_prueba,
    db_mock
):

    user_service.repository.create.side_effect = IntegrityError(
        "INSERT",
        {},
        Exception("Registro duplicado")
    )

    data = UserCreate(
        email="admin@example.com",
        password=password_prueba,
        role="admin"
    )

    with pytest.raises(ConflictError):
        user_service.create(data)

    db_mock.rollback.assert_called_once()


def test_create_error_inesperado(
    user_service,
    password_prueba,
    db_mock
):

    user_service.repository.create.side_effect = RuntimeError(
        "Error inesperado"
    )

    data = UserCreate(
        email="admin@example.com",
        password=password_prueba,
        role="admin"
    )

    with pytest.raises(RuntimeError):
        user_service.create(data)

    db_mock.rollback.assert_called_once()