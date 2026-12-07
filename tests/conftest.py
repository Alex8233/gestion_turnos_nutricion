import os

from unittest.mock import MagicMock

import pytest

from sqlalchemy.orm import Session
os.environ["DATABASE_URL"] = (
    "postgresql+psycopg://testing:testing@127.0.0.1:1/testing"
)
os.environ["DATABASE_URL"] = "postgresql+psycopg://testing:testing@127.0.0.1:1/testing"
os.environ["GEMINI_API_KEY"] = "clave-ficticia-testing"
os.environ["SECRET_KEY"] = "clave-exclusiva-para-testing-123456789"
os.environ["ALGORITHM"] = "HS256"
os.environ["ACCESS_TOKEN_EXPIRE_MINUTES"] = "30"


@pytest.fixture
def password_prueba():
    return "ClaveDePrueba123"


@pytest.fixture
def usuario_id():
    return 1


@pytest.fixture
def db_mock():
    return MagicMock(spec=Session)


@pytest.fixture
def usuario_mock(password_prueba):

    from src.models.user import User
    from src.config.security import hash_password

    usuario = MagicMock(spec=User)

    usuario.id_user = 1
    usuario.email = "testing@example.com"
    usuario.password_hash = hash_password(password_prueba)
    usuario.is_active = True
    usuario.role = "admin"
    usuario.id_profesional = None

    return usuario