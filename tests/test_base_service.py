import pytest

from sqlalchemy.exc import IntegrityError

from src.services.base_service import BaseService
from src.services.exceptions import ConflictError


def test_commit_correcto(db_mock):

    service = BaseService(db_mock)

    service.commit()

    db_mock.commit.assert_called_once()
    db_mock.rollback.assert_not_called()


def test_commit_error_integridad(db_mock):

    service = BaseService(db_mock)

    db_mock.commit.side_effect = IntegrityError(
        "INSERT",
        {},
        Exception("Restriccion incumplida")
    )

    with pytest.raises(ConflictError):
        service.commit()

    db_mock.rollback.assert_called_once()


def test_commit_error_inesperado(db_mock):

    service = BaseService(db_mock)

    db_mock.commit.side_effect = RuntimeError(
        "Error inesperado"
    )

    with pytest.raises(RuntimeError):
        service.commit()

    db_mock.rollback.assert_called_once()