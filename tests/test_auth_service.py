from unittest.mock import MagicMock

import pytest

from src.services.auth_service import AuthService
from src.services.exceptions import AuthenticationError

from src.schemas.auth import LoginRequest

from src.config.security import (
    create_access_token,
    decode_access_token
)


@pytest.fixture
def auth_service(db_mock):

    service = AuthService(db_mock)

    service.repository = MagicMock()

    return service


def test_authenticate_correcto(
    auth_service,
    usuario_mock,
    password_prueba
):

    auth_service.repository.get_by_email.return_value = usuario_mock

    data = LoginRequest(
        email="testing@example.com",
        password=password_prueba
    )

    resultado = auth_service.authenticate(data)

    assert resultado == usuario_mock

    auth_service.repository.get_by_email.assert_called_once_with(
        "testing@example.com"
    )


def test_authenticate_email_mayusculas(
    auth_service,
    usuario_mock,
    password_prueba
):

    auth_service.repository.get_by_email.return_value = usuario_mock

    data = LoginRequest(
        email="TESTING@example.com",
        password=password_prueba
    )

    resultado = auth_service.authenticate(data)

    assert resultado == usuario_mock

    auth_service.repository.get_by_email.assert_called_once_with(
        "testing@example.com"
    )


def test_authenticate_usuario_inexistente(
    auth_service,
    password_prueba
):

    auth_service.repository.get_by_email.return_value = None

    data = LoginRequest(
        email="inexistente@example.com",
        password=password_prueba
    )

    with pytest.raises(AuthenticationError):
        auth_service.authenticate(data)


def test_authenticate_password_incorrecta(
    auth_service,
    usuario_mock
):

    auth_service.repository.get_by_email.return_value = usuario_mock

    data = LoginRequest(
        email="testing@example.com",
        password="ClaveIncorrecta123"
    )

    with pytest.raises(AuthenticationError):
        auth_service.authenticate(data)


def test_authenticate_usuario_inactivo(
    auth_service,
    usuario_mock,
    password_prueba
):

    usuario_mock.is_active = False

    auth_service.repository.get_by_email.return_value = usuario_mock

    data = LoginRequest(
        email="testing@example.com",
        password=password_prueba
    )

    with pytest.raises(AuthenticationError):
        auth_service.authenticate(data)


def test_login_correcto(
    auth_service,
    usuario_mock,
    password_prueba
):

    auth_service.repository.get_by_email.return_value = usuario_mock

    data = LoginRequest(
        email="testing@example.com",
        password=password_prueba
    )

    resultado = auth_service.login(data)

    assert resultado.access_token
    assert resultado.token_type == "bearer"

    assert decode_access_token(
        resultado.access_token
    ) == usuario_mock.id_user


def test_login_incorrecto(
    auth_service,
    usuario_mock
):

    auth_service.repository.get_by_email.return_value = usuario_mock

    data = LoginRequest(
        email="testing@example.com",
        password="ClaveIncorrecta123"
    )

    with pytest.raises(AuthenticationError):
        auth_service.login(data)


def test_get_current_user_correcto(
    auth_service,
    usuario_mock
):

    token = create_access_token(usuario_mock.id_user)

    auth_service.repository.get_by_id.return_value = usuario_mock

    resultado = auth_service.get_current_user(token)

    assert resultado == usuario_mock

    auth_service.repository.get_by_id.assert_called_once_with(
        usuario_mock.id_user
    )


def test_get_current_user_token_invalido(
    auth_service
):

    with pytest.raises(AuthenticationError):
        auth_service.get_current_user("token-invalido")

    auth_service.repository.get_by_id.assert_not_called()


def test_get_current_user_inexistente(
    auth_service
):

    token = create_access_token(999)

    auth_service.repository.get_by_id.return_value = None

    with pytest.raises(AuthenticationError):
        auth_service.get_current_user(token)