from datetime import datetime, timezone
from decimal import Decimal
from unittest.mock import patch

import pytest

from fastapi.testclient import TestClient
from sqlalchemy.exc import SQLAlchemyError

from src.api import app
from src.config.database import get_db
from src.config.dependencies import get_current_user

from src.services.exceptions import (
    BusinessError,
    AuthenticationError,
    PermissionDeniedError,
    NotFoundError,
    ConflictError,
    ValidationError
)


# =====================================
# FIXTURES
# =====================================


@pytest.fixture
def client(db_mock):

    app.dependency_overrides[get_db] = lambda: db_mock

    try:
        with TestClient(app) as cliente:
            yield cliente

    finally:
        app.dependency_overrides.clear()


@pytest.fixture
def client_admin(client, usuario_mock):

    usuario_mock.role = "admin"
    usuario_mock.created_at = datetime.now(timezone.utc)
    usuario_mock.deleted_at = None

    app.dependency_overrides[get_current_user] = (
        lambda: usuario_mock
    )

    return client


@pytest.fixture
def client_profesional(client, usuario_mock):

    usuario_mock.role = "profesional"
    usuario_mock.id_profesional = 1
    usuario_mock.created_at = datetime.now(timezone.utc)
    usuario_mock.deleted_at = None

    app.dependency_overrides[get_current_user] = (
        lambda: usuario_mock
    )

    return client


# =====================================
# API E INTERFAZ WEB
# =====================================


def test_inicio(client):

    respuesta = client.get("/")

    assert respuesta.status_code == 200
    assert respuesta.json()["version"] == "1.0.0"


@pytest.mark.parametrize(
    "ruta",
    [
        "/docs",
        "/redoc",
        "/openapi.json",
        "/login",
        "/dashboard"
    ]
)
def test_paginas_publicas(client, ruta):

    respuesta = client.get(ruta)

    assert respuesta.status_code == 200


def test_ruta_inexistente(client):

    respuesta = client.get("/ruta-inexistente")

    assert respuesta.status_code == 404


# =====================================
# HEALTH CHECK
# =====================================


def test_health_correcto(client, db_mock):

    respuesta = client.get("/health")

    assert respuesta.status_code == 200

    assert respuesta.json() == {
        "status": "ok",
        "database": "connected"
    }

    db_mock.execute.assert_called_once()


def test_health_base_no_disponible(client, db_mock):

    db_mock.execute.side_effect = SQLAlchemyError(
        "Error simulado"
    )

    respuesta = client.get("/health")

    assert respuesta.status_code == 503

    assert respuesta.json()["detail"] == (
        "Base de datos no disponible"
    )


# =====================================
# AUTENTICACION
# =====================================


def test_login_correcto(client):

    with patch(
        "src.routers.auth_router.AuthService"
    ) as service:

        service.return_value.login.return_value = {
            "access_token": "token-simulado",
            "token_type": "bearer"
        }

        respuesta = client.post(
            "/auth/login",
            json={
                "email": "testing@example.com",
                "password": "ClaveDePrueba123"
            }
        )

        assert respuesta.status_code == 200

        assert respuesta.json()["access_token"] == (
            "token-simulado"
        )

        service.return_value.login.assert_called_once()


def test_login_incorrecto(client):

    with patch(
        "src.routers.auth_router.AuthService"
    ) as service:

        service.return_value.login.side_effect = (
            AuthenticationError(
                "Credenciales incorrectas"
            )
        )

        respuesta = client.post(
            "/auth/login",
            json={
                "email": "testing@example.com",
                "password": "incorrecta"
            }
        )

        assert respuesta.status_code == 401
        assert respuesta.headers["WWW-Authenticate"] == "Bearer"


def test_login_email_invalido(client):

    respuesta = client.post(
        "/auth/login",
        json={
            "email": "email-invalido",
            "password": "ClaveDePrueba123"
        }
    )

    assert respuesta.status_code == 422


def test_login_sin_password(client):

    respuesta = client.post(
        "/auth/login",
        json={
            "email": "testing@example.com"
        }
    )

    assert respuesta.status_code == 422


def test_token_invalido(client):

    with patch(
        "src.config.dependencies.AuthService"
    ) as service:

        service.return_value.get_current_user.side_effect = (
            AuthenticationError("Token invalido")
        )

        respuesta = client.get(
            "/auth/me",
            headers={
                "Authorization": "Bearer token-invalido"
            }
        )

        assert respuesta.status_code == 401
        assert respuesta.headers["WWW-Authenticate"] == "Bearer"


def test_token_valido(client, usuario_mock):

    usuario_mock.created_at = datetime.now(timezone.utc)
    usuario_mock.deleted_at = None

    with patch(
        "src.config.dependencies.AuthService"
    ) as service:

        service.return_value.get_current_user.return_value = (
            usuario_mock
        )

        respuesta = client.get(
            "/auth/me",
            headers={
                "Authorization": "Bearer token-simulado"
            }
        )

        assert respuesta.status_code == 200

        service.return_value.get_current_user.assert_called_once_with(
            "token-simulado"
        )


def test_usuario_actual_admin(client_admin):

    respuesta = client_admin.get("/auth/me")

    assert respuesta.status_code == 200
    assert respuesta.json()["role"] == "admin"
    assert "password_hash" not in respuesta.json()


def test_usuario_actual_profesional(client_profesional):

    respuesta = client_profesional.get("/auth/me")

    assert respuesta.status_code == 200
    assert respuesta.json()["role"] == "profesional"
    assert respuesta.json()["id_profesional"] == 1
    assert "password_hash" not in respuesta.json()


# =====================================
# REGISTRO DE USUARIOS
# =====================================


def test_registro_admin(client_admin):

    with patch(
        "src.routers.auth_router.UserService"
    ) as service:

        service.return_value.create.return_value = {
            "id_user": 2,
            "email": "nuevo@example.com",
            "role": "admin",
            "id_profesional": None,
            "is_active": True,
            "created_at": datetime.now(timezone.utc),
            "deleted_at": None
        }

        respuesta = client_admin.post(
            "/auth/register",
            json={
                "email": "nuevo@example.com",
                "password": "ClaveSegura123",
                "role": "admin"
            }
        )

        assert respuesta.status_code == 201
        assert "password_hash" not in respuesta.json()


def test_registro_sin_permiso(client_profesional):

    respuesta = client_profesional.post(
        "/auth/register",
        json={
            "email": "nuevo@example.com",
            "password": "ClaveSegura123",
            "role": "admin"
        }
    )

    assert respuesta.status_code == 403


# =====================================
# ENDPOINTS PROTEGIDOS
# =====================================


@pytest.mark.parametrize(
    "ruta",
    [
        "/auth/me",
        "/personas",
        "/pacientes",
        "/profesionales",
        "/especialidades",
        "/tipos-consulta",
        "/profesional-especialidades",
        "/asignaciones",
        "/turnos",
        "/prestaciones",
        "/pagos",
        "/reportes/prestaciones-con-saldo"
    ]
)
def test_rutas_sin_autenticacion(client, ruta):

    respuesta = client.get(ruta)

    assert respuesta.status_code == 401


@pytest.mark.parametrize(
    "ruta",
    [
        "/personas",
        "/profesionales",
        "/especialidades",
        "/profesional-especialidades",
        "/asignaciones"
    ]
)
def test_rutas_exclusivas_admin(
    client_profesional,
    ruta
):

    respuesta = client_profesional.get(ruta)

    assert respuesta.status_code == 403


# =====================================
# LISTADOS
# =====================================


@pytest.mark.parametrize(
    "ruta,servicio",
    [
        (
            "/personas",
            "persona_router.PersonaService"
        ),
        (
            "/pacientes",
            "paciente_router.PacienteService"
        ),
        (
            "/profesionales",
            "profesional_router.ProfesionalService"
        ),
        (
            "/especialidades",
            "especialidad_router.EspecialidadService"
        ),
        (
            "/tipos-consulta",
            "tipo_consulta_router.TipoConsultaService"
        ),
        (
            "/profesional-especialidades",
            "profesional_especialidad_router.ProfesionalEspecialidadService"
        ),
        (
            "/asignaciones",
            "profesional_paciente_router.ProfesionalPacienteService"
        ),
        (
            "/turnos",
            "turno_router.TurnoService"
        ),
        (
            "/prestaciones",
            "prestacion_router.PrestacionService"
        ),
        (
            "/pagos",
            "pago_router.PagoService"
        )
    ]
)
def test_listados(
    client_admin,
    ruta,
    servicio
):

    with patch(
        "src.routers." + servicio
    ) as service:

        service.return_value.get_all.return_value = []

        respuesta = client_admin.get(
            ruta,
            params={
                "skip": 10,
                "limit": 20
            }
        )

        assert respuesta.status_code == 200
        assert respuesta.json() == []

        service.return_value.get_all.assert_called_once_with(
            10, 20
        )


# =====================================
# PAGINACION Y VALIDACION
# =====================================


@pytest.mark.parametrize(
    "parametros",
    [
        {"skip": -1},
        {"limit": 0},
        {"limit": 101}
    ]
)
def test_paginacion_invalida(
    client_admin,
    parametros
):

    respuesta = client_admin.get(
        "/pacientes",
        params=parametros
    )

    assert respuesta.status_code == 422


@pytest.mark.parametrize(
    "ruta",
    [
        "/personas",
        "/pacientes",
        "/profesionales",
        "/especialidades",
        "/tipos-consulta",
        "/profesional-especialidades",
        "/asignaciones",
        "/turnos",
        "/prestaciones",
        "/pagos"
    ]
)
def test_creacion_datos_invalidos(
    client_admin,
    ruta
):

    respuesta = client_admin.post(
        ruta,
        json={}
    )

    assert respuesta.status_code == 422


# =====================================
# MANEJADORES DE ERRORES
# =====================================


@pytest.mark.parametrize(
    "error,codigo",
    [
        (BusinessError("Error general"), 400),
        (AuthenticationError("Sin autenticacion"), 401),
        (PermissionDeniedError("Sin permiso"), 403),
        (NotFoundError("No encontrado"), 404),
        (ConflictError("Registro duplicado"), 409),
        (ValidationError("Datos invalidos"), 422)
    ]
)
def test_manejadores_de_errores(
    client_admin,
    error,
    codigo
):

    with patch(
        "src.routers.persona_router.PersonaService"
    ) as service:

        service.return_value.get_by_id.side_effect = error

        respuesta = client_admin.get("/personas/1")

        assert respuesta.status_code == codigo

        assert respuesta.json()["detail"] == str(error)


# =====================================
# CRUD DE ESPECIALIDADES
# =====================================


@pytest.fixture
def especialidad():

    return {
        "id_especialidad": 1,
        "nombre": "Nutricion clinica",
        "descripcion": "Especialidad de prueba",
        "is_active": True,
        "deleted_at": None
    }


def test_crear_especialidad(
    client_admin,
    especialidad
):

    with patch(
        "src.routers.especialidad_router.EspecialidadService"
    ) as service:

        service.return_value.create.return_value = especialidad

        respuesta = client_admin.post(
            "/especialidades",
            json={
                "nombre": "Nutricion clinica",
                "descripcion": "Especialidad de prueba"
            }
        )

        assert respuesta.status_code == 201
        assert respuesta.json()["id_especialidad"] == 1


def test_obtener_especialidad(
    client_admin,
    especialidad
):

    with patch(
        "src.routers.especialidad_router.EspecialidadService"
    ) as service:

        service.return_value.get_by_id.return_value = especialidad

        respuesta = client_admin.get("/especialidades/1")

        assert respuesta.status_code == 200

        service.return_value.get_by_id.assert_called_once_with(1)


def test_actualizar_especialidad(
    client_admin,
    especialidad
):

    especialidad["nombre"] = "Nutricion deportiva"

    with patch(
        "src.routers.especialidad_router.EspecialidadService"
    ) as service:

        service.return_value.update.return_value = especialidad

        respuesta = client_admin.patch(
            "/especialidades/1",
            json={
                "nombre": "Nutricion deportiva"
            }
        )

        assert respuesta.status_code == 200

        assert respuesta.json()["nombre"] == (
            "Nutricion deportiva"
        )


def test_eliminar_especialidad(
    client_admin,
    especialidad
):

    especialidad["is_active"] = False
    especialidad["deleted_at"] = datetime.now(timezone.utc)

    with patch(
        "src.routers.especialidad_router.EspecialidadService"
    ) as service:

        service.return_value.delete.return_value = especialidad

        respuesta = client_admin.delete(
            "/especialidades/1"
        )

        assert respuesta.status_code == 200
        assert respuesta.json()["is_active"] is False

        service.return_value.delete.assert_called_once_with(1)


def test_restaurar_especialidad(
    client_admin,
    especialidad
):

    with patch(
        "src.routers.especialidad_router.EspecialidadService"
    ) as service:

        service.return_value.restore.return_value = especialidad

        respuesta = client_admin.patch(
            "/especialidades/1/restore"
        )

        assert respuesta.status_code == 200
        assert respuesta.json()["is_active"] is True

        service.return_value.restore.assert_called_once_with(1)


# =====================================
# TURNOS
# =====================================


@pytest.fixture
def turno():

    return {
        "id_turno": 1,
        "fecha": "2030-06-15",
        "hora": "10:00:00",
        "estado": "Reservado",
        "id_paciente": 1,
        "id_profesional": 1,
        "id_tipo_consulta": 1,
        "is_active": True,
        "deleted_at": None
    }


def test_crear_turno(client_admin, turno):

    with patch(
        "src.routers.turno_router.TurnoService"
    ) as service:

        service.return_value.create.return_value = turno

        respuesta = client_admin.post(
            "/turnos",
            json={
                "fecha": "2030-06-15",
                "hora": "10:00:00",
                "id_paciente": 1,
                "id_profesional": 1,
                "id_tipo_consulta": 1
            }
        )

        assert respuesta.status_code == 201
        assert respuesta.json()["estado"] == "Reservado"


def test_turno_no_autorizado(client_profesional):

    with patch(
        "src.routers.turno_router.TurnoService"
    ) as service:

        service.return_value.get_by_id.side_effect = (
            PermissionDeniedError("Turno no autorizado")
        )

        respuesta = client_profesional.get("/turnos/2")

        assert respuesta.status_code == 403


def test_estado_turno_invalido(client_admin):

    respuesta = client_admin.patch(
        "/turnos/1/estado",
        json={"estado": "Desconocido"}
    )

    assert respuesta.status_code == 422


def test_cancelar_turno(client_admin, turno):

    turno["estado"] = "Cancelado"

    with patch(
        "src.routers.turno_router.TurnoService"
    ) as service:

        service.return_value.cambiar_estado.return_value = turno

        respuesta = client_admin.patch(
            "/turnos/1/estado",
            json={"estado": "Cancelado"}
        )

        assert respuesta.status_code == 200
        assert respuesta.json()["estado"] == "Cancelado"


# =====================================
# PAGOS
# =====================================


def test_pagos_por_prestacion(client_admin):

    with patch(
        "src.routers.pago_router.PagoService"
    ) as service:

        service.return_value.get_by_prestacion.return_value = []

        respuesta = client_admin.get(
            "/pagos/prestacion/1"
        )

        assert respuesta.status_code == 200
        assert respuesta.json() == []

        service.return_value.get_by_prestacion.assert_called_once_with(1)


def test_consultar_saldo(client_admin):

    with patch(
        "src.routers.pago_router.PagoService"
    ) as service:

        service.return_value.get_saldo.return_value = Decimal(
            "9000.00"
        )

        respuesta = client_admin.get(
            "/pagos/prestacion/1/saldo"
        )

        assert respuesta.status_code == 200
        assert respuesta.json()["id_prestacion"] == 1

        assert Decimal(
            str(respuesta.json()["saldo"])
        ) == Decimal("9000.00")


# =====================================
# REPORTES
# =====================================


@pytest.mark.parametrize(
    "ruta,metodo,resultado",
    [
        (
            "/reportes/turnos-por-estado",
            "turnos_por_estado",
            [{"estado": "Realizado", "cantidad": 36}]
        ),
        (
            "/reportes/turnos-por-profesional",
            "turnos_por_profesional",
            []
        ),
        (
            "/reportes/turnos-por-modalidad",
            "turnos_por_modalidad",
            [{"modalidad": "Virtual", "cantidad": 30}]
        ),
        (
            "/reportes/ingresos",
            "ingresos_por_periodo",
            {
                "total_ingresos": "396800.00",
                "cantidad_pagos": 15
            }
        ),
        (
            "/reportes/prestaciones-con-saldo",
            "prestaciones_con_saldo",
            []
        )
    ]
)
def test_reportes(
    client_admin,
    ruta,
    metodo,
    resultado
):

    with patch(
        "src.routers.reportes_router.ReporteService"
    ) as service:

        getattr(
            service.return_value,
            metodo
        ).return_value = resultado

        respuesta = client_admin.get(
            ruta,
            params={
                "desde": "2026-01-01",
                "hasta": "2026-12-31"
            }
        )

        assert respuesta.status_code == 200

        getattr(
            service.return_value,
            metodo
        ).assert_called_once()


def test_reporte_fecha_invalida(client_admin):

    respuesta = client_admin.get(
        "/reportes/ingresos",
        params={
            "desde": "fecha-invalida",
            "hasta": "2026-12-31"
        }
    )

    assert respuesta.status_code == 422


def test_reporte_otro_profesional(
    client_profesional
):

    respuesta = client_profesional.get(
        "/reportes/turnos-por-profesional",
        params={
            "desde": "2026-01-01",
            "hasta": "2026-12-31",
            "id_profesional": 2
        }
    )

    assert respuesta.status_code == 403


# =====================================
# ASISTENTE IA
# =====================================


def test_asistente_correcto(client_admin):

    with patch(
        "src.routers.asistente_router.AsistenteService"
    ) as service:

        service.return_value.consultar.return_value = {
            "respuesta": "Se realizaron 36 turnos."
        }

        respuesta = client_admin.post(
            "/asistente/consultar",
            json={
                "pregunta": "Cuantos turnos se realizaron?"
            }
        )

        assert respuesta.status_code == 200

        assert respuesta.json()["respuesta"] == (
            "Se realizaron 36 turnos."
        )


def test_asistente_sin_autenticacion(client):

    respuesta = client.post(
        "/asistente/consultar",
        json={
            "pregunta": "Consultar ingresos"
        }
    )

    assert respuesta.status_code == 401


def test_asistente_pregunta_invalida(client_admin):

    respuesta = client_admin.post(
        "/asistente/consultar",
        json={
            "pregunta": ""
        }
    )

    assert respuesta.status_code == 422


def test_asistente_no_disponible(client_admin):

    with patch(
        "src.routers.asistente_router.AsistenteService"
    ) as service:

        service.return_value.consultar.side_effect = (
            RuntimeError("Servicio no disponible")
        )

        respuesta = client_admin.post(
            "/asistente/consultar",
            json={
                "pregunta": "Consultar ingresos"
            }
        )

        assert respuesta.status_code == 503