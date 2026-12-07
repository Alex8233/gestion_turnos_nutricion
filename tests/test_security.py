from datetime import datetime, timedelta, timezone

import jwt
import pytest

from src.config.security import (
    hash_password,
    verify_password,
    create_access_token,
    decode_access_token,
    SECRET_KEY,
    ALGORITHM
)


def test_hash_password(password_prueba):

    resultado = hash_password(password_prueba)

    assert isinstance(resultado, str)
    assert resultado != password_prueba


def test_hash_password_diferentes(password_prueba):

    hash_1 = hash_password(password_prueba)
    hash_2 = hash_password(password_prueba)

    assert hash_1 != hash_2


def test_verify_password_correcta(password_prueba):

    resultado = hash_password(password_prueba)

    assert verify_password(
        password_prueba,
        resultado
    ) is True


def test_verify_password_incorrecta(password_prueba):

    resultado = hash_password(password_prueba)

    assert verify_password(
        "ClaveIncorrecta",
        resultado
    ) is False


def test_create_access_token(usuario_id):

    token = create_access_token(usuario_id)

    assert isinstance(token, str)
    assert len(token.split(".")) == 3


def test_decode_access_token_valido(usuario_id):

    token = create_access_token(usuario_id)

    assert decode_access_token(token) == usuario_id


def test_decode_access_token_invalido():

    assert decode_access_token(
        "token-invalido"
    ) is None


def test_decode_access_token_vencido():

    ahora = datetime.now(timezone.utc)

    payload = {
        "sub": "1",
        "iat": ahora - timedelta(hours=2),
        "exp": ahora - timedelta(hours=1)
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    assert decode_access_token(token) is None


@pytest.mark.parametrize("usuario_id", [0, -1, -10])
def test_decode_access_token_id_invalido(usuario_id):

    token = create_access_token(usuario_id)

    assert decode_access_token(token) is None


def test_decode_access_token_id_no_numerico():

    ahora = datetime.now(timezone.utc)

    payload = {
        "sub": "abc",
        "iat": ahora,
        "exp": ahora + timedelta(minutes=30)
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    assert decode_access_token(token) is None


def test_decode_access_token_sin_sub():

    ahora = datetime.now(timezone.utc)

    payload = {
        "iat": ahora,
        "exp": ahora + timedelta(minutes=30)
    }

    token = jwt.encode(
        payload,
        SECRET_KEY,
        algorithm=ALGORITHM
    )

    assert decode_access_token(token) is None


def test_decode_access_token_firma_incorrecta(usuario_id):

    ahora = datetime.now(timezone.utc)

    payload = {
        "sub": str(usuario_id),
        "iat": ahora,
        "exp": ahora + timedelta(minutes=30)
    }

    token = jwt.encode(
        payload,
        "otra-clave-de-testing-incorrecta-123456",
        algorithm=ALGORITHM
    )

    assert decode_access_token(token) is None