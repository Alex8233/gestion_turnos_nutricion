from datetime import date, timedelta
from unittest.mock import MagicMock

import pytest

from sqlalchemy.exc import IntegrityError

from src.services.profesional_especialidad_service import (
    ProfesionalEspecialidadService
)

from src.services.profesional_paciente_service import (
    ProfesionalPacienteService
)

from src.schemas.profesional_especialidad import (
    ProfesionalEspecialidadCreate
)

from src.schemas.profesional_paciente import (
    ProfesionalPacienteCreate
)

from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError
)


# PROFESIONAL - ESPECIALIDAD


@pytest.fixture
def especialidad_service(db_mock):

    service = ProfesionalEspecialidadService(db_mock)

    service.repository = MagicMock()
    service.profesionales = MagicMock()
    service.especialidades = MagicMock()

    service.profesionales.get_by_id.return_value = MagicMock()
    service.especialidades.get_by_id.return_value = MagicMock()

    service.repository.get_by_id.return_value = None

    return service


@pytest.fixture
def datos_especialidad():

    return ProfesionalEspecialidadCreate(
        id_profesional=1,
        id_especialidad=2,
        fecha_acreditacion=date.today()
    )


def test_especialidad_get_all(especialidad_service):

    relacion = MagicMock()

    especialidad_service.repository.get_all.return_value = [
        relacion
    ]

    assert especialidad_service.get_all() == [relacion]

    especialidad_service.repository.get_all.assert_called_once_with(
        0, 100
    )


def test_especialidad_get_by_profesional(
    especialidad_service
):

    relacion = MagicMock()

    especialidad_service.repository.get_by_profesional.return_value = [
        relacion
    ]

    resultado = especialidad_service.get_by_profesional(1)

    assert resultado == [relacion]

    especialidad_service.repository.get_by_profesional.assert_called_once_with(
        1
    )


def test_especialidad_buscar_profesional_inexistente(
    especialidad_service
):

    especialidad_service.profesionales.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        especialidad_service.get_by_profesional(999)


def test_especialidad_create_correcto(
    especialidad_service,
    datos_especialidad,
    db_mock
):

    relacion = MagicMock()

    especialidad_service.repository.create.return_value = relacion

    resultado = especialidad_service.create(datos_especialidad)

    assert resultado == relacion

    especialidad_service.repository.get_by_id.assert_called_once_with(
        (1, 2)
    )

    especialidad_service.repository.create.assert_called_once_with(
        datos_especialidad.model_dump()
    )

    db_mock.commit.assert_called_once()
    db_mock.refresh.assert_called_once_with(relacion)


def test_especialidad_profesional_inexistente(
    especialidad_service,
    datos_especialidad
):

    especialidad_service.profesionales.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        especialidad_service.create(datos_especialidad)

    especialidad_service.repository.create.assert_not_called()


def test_especialidad_inexistente(
    especialidad_service,
    datos_especialidad
):

    especialidad_service.especialidades.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        especialidad_service.create(datos_especialidad)

    especialidad_service.repository.create.assert_not_called()


def test_especialidad_fecha_futura(
    especialidad_service,
    datos_especialidad
):

    datos_especialidad.fecha_acreditacion = (
        date.today() + timedelta(days=1)
    )

    with pytest.raises(ValidationError):
        especialidad_service.create(datos_especialidad)

    especialidad_service.repository.create.assert_not_called()


def test_especialidad_duplicada(
    especialidad_service,
    datos_especialidad
):

    especialidad_service.repository.get_by_id.return_value = MagicMock()

    with pytest.raises(ConflictError):
        especialidad_service.create(datos_especialidad)

    especialidad_service.repository.create.assert_not_called()


def test_especialidad_error_integridad(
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


# PROFESIONAL - PACIENTE


@pytest.fixture
def paciente_service(db_mock):

    service = ProfesionalPacienteService(db_mock)

    service.repository = MagicMock()
    service.profesionales = MagicMock()
    service.pacientes = MagicMock()

    service.profesionales.get_by_id.return_value = MagicMock()
    service.pacientes.get_by_id.return_value = MagicMock()

    service.repository.existe_asignacion.return_value = False

    return service


@pytest.fixture
def datos_paciente():

    return ProfesionalPacienteCreate(
        id_profesional=1,
        id_paciente=2
    )


def test_paciente_get_all(paciente_service):

    asignacion = MagicMock()

    paciente_service.repository.get_all.return_value = [
        asignacion
    ]

    assert paciente_service.get_all() == [asignacion]

    paciente_service.repository.get_all.assert_called_once_with(
        0, 100
    )


def test_paciente_get_by_profesional(
    paciente_service
):

    asignacion = MagicMock()

    paciente_service.repository.get_by_profesional.return_value = [
        asignacion
    ]

    resultado = paciente_service.get_by_profesional(1)

    assert resultado == [asignacion]

    paciente_service.repository.get_by_profesional.assert_called_once_with(
        1
    )


def test_paciente_buscar_profesional_inexistente(
    paciente_service
):

    paciente_service.profesionales.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        paciente_service.get_by_profesional(999)


def test_paciente_create_correcto(
    paciente_service,
    datos_paciente,
    db_mock
):

    asignacion = MagicMock()

    paciente_service.repository.create.return_value = asignacion

    resultado = paciente_service.create(datos_paciente)

    assert resultado == asignacion

    paciente_service.repository.existe_asignacion.assert_called_once_with(
        1, 2
    )

    paciente_service.repository.create.assert_called_once_with(
        datos_paciente.model_dump()
    )

    db_mock.commit.assert_called_once()
    db_mock.refresh.assert_called_once_with(asignacion)


def test_paciente_profesional_inexistente(
    paciente_service,
    datos_paciente
):

    paciente_service.profesionales.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        paciente_service.create(datos_paciente)

    paciente_service.repository.create.assert_not_called()


def test_paciente_inexistente(
    paciente_service,
    datos_paciente
):

    paciente_service.pacientes.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        paciente_service.create(datos_paciente)

    paciente_service.repository.create.assert_not_called()


def test_paciente_asignacion_duplicada(
    paciente_service,
    datos_paciente
):

    paciente_service.repository.existe_asignacion.return_value = True

    with pytest.raises(ConflictError):
        paciente_service.create(datos_paciente)

    paciente_service.repository.create.assert_not_called()


def test_paciente_error_integridad(
    paciente_service,
    datos_paciente,
    db_mock
):

    paciente_service.repository.create.side_effect = IntegrityError(
        "INSERT", {}, Exception("Error")
    )

    with pytest.raises(ConflictError):
        paciente_service.create(datos_paciente)

    db_mock.rollback.assert_called_once()


def test_paciente_error_inesperado(
    paciente_service,
    datos_paciente,
    db_mock
):

    paciente_service.repository.create.side_effect = RuntimeError(
        "Error inesperado"
    )

    with pytest.raises(RuntimeError):
        paciente_service.create(datos_paciente)

    db_mock.rollback.assert_called_once()