from datetime import date, datetime
from decimal import Decimal
from unittest.mock import MagicMock

import pytest

from sqlalchemy.dialects import postgresql

from src.models.persona import Persona
from src.models.pago import Pago

from src.repository.base_repository import (
    BaseRepository,
    SoftDeleteRepository
)

from src.repository.persona_repository import PersonaRepository
from src.repository.paciente_repository import PacienteRepository
from src.repository.profesional_repository import ProfesionalRepository
from src.repository.especialidad_repository import EspecialidadRepository
from src.repository.tipo_consulta_repository import TipoConsultaRepository

from src.repository.profesional_especialidad_repository import (
    ProfesionalEspecialidadRepository
)

from src.repository.profesional_paciente_repository import (
    ProfesionalPacienteRepository
)

from src.repository.turno_repository import TurnoRepository
from src.repository.prestacion_repository import PrestacionRepository
from src.repository.pago_repository import PagoRepository
from src.repository.user_repository import UserRepository


# =====================================
# FUNCIONES AUXILIARES
# =====================================


def obtener_sql(db_mock, metodo="scalars"):

    llamada = getattr(db_mock, metodo)

    stmt = llamada.call_args.args[0]

    compilada = stmt.compile(
        dialect=postgresql.dialect()
    )

    return str(compilada).upper(), compilada.params


@pytest.fixture
def persona_mock():

    persona = MagicMock(spec=Persona)

    persona.id_persona = 1
    persona.nombre = "Juan"
    persona.apellido = "Perez"
    persona.dni = "12345678"
    persona.is_active = True
    persona.deleted_at = None

    return persona


@pytest.fixture
def repository(db_mock):

    return PersonaRepository(db_mock)


# =====================================
# BASE REPOSITORY
# =====================================


def test_get_all_activos(
    repository,
    db_mock,
    persona_mock
):

    db_mock.scalars.return_value.all.return_value = [
        persona_mock
    ]

    resultado = repository.get_all()

    assert resultado == [persona_mock]

    sql, parametros = obtener_sql(db_mock)

    assert "IS_ACTIVE IS TRUE" in sql
    assert "ORDER BY" in sql
    assert "LIMIT" in sql
    assert "OFFSET" in sql


def test_get_all_incluye_inactivos(
    repository,
    db_mock,
    persona_mock
):

    db_mock.scalars.return_value.all.return_value = [
        persona_mock
    ]

    resultado = repository.get_all(
        include_inactive=True
    )

    assert resultado == [persona_mock]

    sql, parametros = obtener_sql(db_mock)

    assert "IS_ACTIVE IS TRUE" not in sql


def test_get_all_paginacion(
    repository,
    db_mock
):

    db_mock.scalars.return_value.all.return_value = []

    assert repository.get_all(
        skip=10,
        limit=20
    ) == []

    sql, parametros = obtener_sql(db_mock)

    assert 10 in parametros.values()
    assert 20 in parametros.values()


def test_get_all_modelo_sin_borrado_logico(db_mock):

    repository = BaseRepository(db_mock, Pago)

    db_mock.scalars.return_value.all.return_value = []

    assert repository.get_all() == []

    sql, parametros = obtener_sql(db_mock)

    assert "IS_ACTIVE IS TRUE" not in sql


def test_get_by_id_activo(
    repository,
    db_mock,
    persona_mock
):

    db_mock.get.return_value = persona_mock

    assert repository.get_by_id(1) == persona_mock

    db_mock.get.assert_called_once_with(
        Persona, 1
    )


def test_get_by_id_inexistente(
    repository,
    db_mock
):

    db_mock.get.return_value = None

    assert repository.get_by_id(999) is None


def test_get_by_id_inactivo(
    repository,
    db_mock,
    persona_mock
):

    persona_mock.is_active = False

    db_mock.get.return_value = persona_mock

    assert repository.get_by_id(1) is None


def test_get_by_id_incluye_inactivo(
    repository,
    db_mock,
    persona_mock
):

    persona_mock.is_active = False

    db_mock.get.return_value = persona_mock

    assert repository.get_by_id(
        1,
        include_inactive=True
    ) == persona_mock


def test_get_by_id_sin_borrado_logico(db_mock):

    repository = PagoRepository(db_mock)

    pago = MagicMock(spec=Pago)

    db_mock.get.return_value = pago

    assert repository.get_by_id(1) == pago


def test_create(repository, db_mock):

    datos = {
        "nombre": "Juan",
        "apellido": "Perez",
        "dni": "12345678"
    }

    resultado = repository.create(datos)

    assert isinstance(resultado, Persona)

    assert resultado.nombre == "Juan"
    assert resultado.apellido == "Perez"
    assert resultado.dni == "12345678"

    db_mock.add.assert_called_once_with(resultado)
    db_mock.flush.assert_called_once()
    db_mock.refresh.assert_called_once_with(resultado)

    db_mock.commit.assert_not_called()


def test_update(
    repository,
    db_mock,
    persona_mock
):

    datos = {
        "nombre": "Carlos",
        "apellido": "Lopez"
    }

    resultado = repository.update(
        persona_mock,
        datos
    )

    assert resultado == persona_mock
    assert resultado.nombre == "Carlos"
    assert resultado.apellido == "Lopez"

    db_mock.flush.assert_called_once()
    db_mock.refresh.assert_called_once_with(
        persona_mock
    )

    db_mock.commit.assert_not_called()


# =====================================
# BORRADO LOGICO
# =====================================


def test_soft_delete(
    repository,
    db_mock,
    persona_mock
):

    resultado = repository.soft_delete(
        persona_mock
    )

    assert resultado == persona_mock
    assert resultado.is_active is False

    assert isinstance(
        resultado.deleted_at,
        datetime
    )

    assert resultado.deleted_at.tzinfo is not None

    db_mock.flush.assert_called_once()

    db_mock.delete.assert_not_called()
    db_mock.commit.assert_not_called()


def test_restore(
    repository,
    db_mock,
    persona_mock
):

    persona_mock.is_active = False
    persona_mock.deleted_at = datetime.now()

    resultado = repository.restore(
        persona_mock
    )

    assert resultado == persona_mock
    assert resultado.is_active is True
    assert resultado.deleted_at is None

    db_mock.flush.assert_called_once()
    db_mock.commit.assert_not_called()


# =====================================
# BUSQUEDAS INDIVIDUALES
# =====================================


@pytest.mark.parametrize(
    "clase,metodo,argumentos,campo",
    [
        (
            PersonaRepository,
            "get_by_dni",
            ("12345678",),
            "DNI"
        ),
        (
            PacienteRepository,
            "get_by_persona",
            (1,),
            "ID_PERSONA"
        ),
        (
            ProfesionalRepository,
            "get_by_persona",
            (1,),
            "ID_PERSONA"
        ),
        (
            ProfesionalRepository,
            "get_by_matricula",
            ("MN12345",),
            "MATRICULA"
        ),
        (
            EspecialidadRepository,
            "get_by_nombre",
            ("Nutricion clinica",),
            "NOMBRE"
        ),
        (
            TipoConsultaRepository,
            "get_by_nombre_modalidad",
            ("Primera consulta", "Virtual"),
            "MODALIDAD"
        ),
        (
            PrestacionRepository,
            "get_by_turno",
            (1,),
            "ID_TURNO"
        ),
        (
            UserRepository,
            "get_by_email",
            ("testing@example.com",),
            "EMAIL"
        )
    ]
)
@pytest.mark.parametrize(
    "encontrado",
    [True, False]
)
def test_busquedas_individuales(
    db_mock,
    clase,
    metodo,
    argumentos,
    campo,
    encontrado
):

    repository = clase(db_mock)

    registro = MagicMock() if encontrado else None

    db_mock.scalars.return_value.first.return_value = (
        registro
    )

    resultado = getattr(
        repository,
        metodo
    )(*argumentos)

    assert resultado is registro

    sql, parametros = obtener_sql(db_mock)

    assert "WHERE" in sql
    assert campo in sql

    for argumento in argumentos:

        assert argumento in parametros.values()


# =====================================
# LISTADOS POR PROFESIONAL
# =====================================


@pytest.mark.parametrize(
    "clase",
    [
        PacienteRepository,
        TurnoRepository,
        PrestacionRepository,
        PagoRepository
    ]
)
def test_listados_por_profesional(
    db_mock,
    clase
):

    repository = clase(db_mock)

    registros = [MagicMock(), MagicMock()]

    db_mock.scalars.return_value.all.return_value = (
        registros
    )

    resultado = repository.get_by_profesional(
        7,
        skip=10,
        limit=20
    )

    assert resultado == registros

    sql, parametros = obtener_sql(db_mock)

    assert "ID_PROFESIONAL" in sql
    assert "ORDER BY" in sql
    assert "LIMIT" in sql
    assert "OFFSET" in sql

    assert 7 in parametros.values()
    assert 10 in parametros.values()
    assert 20 in parametros.values()

    if clase != TurnoRepository:

        assert "JOIN" in sql

    if clase in (
        PacienteRepository,
        TurnoRepository
    ):

        assert "IS_ACTIVE IS TRUE" in sql


# =====================================
# TIPOS DE CONSULTA
# =====================================


def test_tipo_consulta_por_modalidad(db_mock):

    repository = TipoConsultaRepository(db_mock)

    registros = [MagicMock()]

    db_mock.scalars.return_value.all.return_value = (
        registros
    )

    assert repository.get_by_modalidad(
        "Virtual"
    ) == registros

    sql, parametros = obtener_sql(db_mock)

    assert "MODALIDAD" in sql
    assert "IS_ACTIVE IS TRUE" in sql

    assert "Virtual" in parametros.values()


# =====================================
# ASIGNACIONES
# =====================================


def test_especialidades_por_profesional(db_mock):

    repository = ProfesionalEspecialidadRepository(
        db_mock
    )

    registros = [MagicMock()]

    db_mock.scalars.return_value.all.return_value = (
        registros
    )

    assert repository.get_by_profesional(
        7
    ) == registros

    sql, parametros = obtener_sql(db_mock)

    assert "ID_PROFESIONAL" in sql
    assert 7 in parametros.values()


@pytest.mark.parametrize(
    "existe",
    [True, False]
)
def test_existe_asignacion(db_mock, existe):

    repository = ProfesionalPacienteRepository(
        db_mock
    )

    db_mock.scalars.return_value.first.return_value = (
        MagicMock() if existe else None
    )

    assert repository.existe_asignacion(
        7, 15
    ) is existe

    sql, parametros = obtener_sql(db_mock)

    assert "ID_PROFESIONAL" in sql
    assert "ID_PACIENTE" in sql

    assert 7 in parametros.values()
    assert 15 in parametros.values()


@pytest.mark.parametrize(
    "metodo,campo",
    [
        ("get_by_profesional", "ID_PROFESIONAL"),
        ("get_by_paciente", "ID_PACIENTE")
    ]
)
def test_listar_asignaciones(
    db_mock,
    metodo,
    campo
):

    repository = ProfesionalPacienteRepository(
        db_mock
    )

    registros = [MagicMock()]

    db_mock.scalars.return_value.all.return_value = (
        registros
    )

    assert getattr(
        repository,
        metodo
    )(7) == registros

    sql, parametros = obtener_sql(db_mock)

    assert campo in sql
    assert 7 in parametros.values()


# =====================================
# TURNOS
# =====================================


def test_turnos_por_paciente(db_mock):

    repository = TurnoRepository(db_mock)

    registros = [MagicMock()]

    db_mock.scalars.return_value.all.return_value = (
        registros
    )

    assert repository.get_by_paciente(
        15
    ) == registros

    sql, parametros = obtener_sql(db_mock)

    assert "ID_PACIENTE" in sql
    assert "IS_ACTIVE IS TRUE" in sql
    assert "ORDER BY" in sql

    assert 15 in parametros.values()


@pytest.mark.parametrize(
    "estado",
    [
        "Reservado",
        "Realizado",
        "Cancelado",
        "Ausente"
    ]
)
def test_turnos_por_estado(db_mock, estado):

    repository = TurnoRepository(db_mock)

    registros = [MagicMock()]

    db_mock.scalars.return_value.all.return_value = (
        registros
    )

    assert repository.get_by_estado(
        estado
    ) == registros

    sql, parametros = obtener_sql(db_mock)

    assert "ESTADO" in sql
    assert "IS_ACTIVE IS TRUE" in sql

    assert estado in parametros.values()


def test_turnos_reservados_por_fecha(db_mock):

    repository = TurnoRepository(db_mock)

    fecha = date(2026, 12, 15)

    registros = [MagicMock()]

    db_mock.scalars.return_value.all.return_value = (
        registros
    )

    assert repository.get_reservados_por_fecha(
        7,
        fecha
    ) == registros

    sql, parametros = obtener_sql(db_mock)

    assert "ID_PROFESIONAL" in sql
    assert "FECHA" in sql
    assert "IS_ACTIVE IS TRUE" in sql
    assert "ORDER BY" in sql

    assert 7 in parametros.values()
    assert fecha in parametros.values()
    assert "Reservado" in parametros.values()


# =====================================
# PAGOS
# =====================================


def test_pagos_por_prestacion(db_mock):

    repository = PagoRepository(db_mock)

    registros = [MagicMock(), MagicMock()]

    db_mock.scalars.return_value.all.return_value = (
        registros
    )

    assert repository.get_by_prestacion(
        15
    ) == registros

    sql, parametros = obtener_sql(db_mock)

    assert "ID_PRESTACION" in sql

    assert 15 in parametros.values()


@pytest.mark.parametrize(
    "valor,saldo_esperado",
    [
        (Decimal("6000.00"), Decimal("6000.00")),
        (Decimal("15000.00"), Decimal("15000.00")),
        (0, Decimal("0")),
        (None, Decimal("0"))
    ]
)
def test_total_pagado(
    db_mock,
    valor,
    saldo_esperado
):

    repository = PagoRepository(db_mock)

    db_mock.scalar.return_value = valor

    resultado = repository.get_total_pagado(15)

    assert isinstance(resultado, Decimal)
    assert resultado == saldo_esperado

    sql, parametros = obtener_sql(
        db_mock,
        metodo="scalar"
    )

    assert "SUM(" in sql
    assert "COALESCE(" in sql

    assert 15 in parametros.values()