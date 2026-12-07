from datetime import date, time, datetime, timezone
from unittest.mock import MagicMock

import pytest

from sqlalchemy.exc import IntegrityError

from src.services.turno_service import TurnoService

from src.schemas.turno import (
    TurnoCreate,
    TurnoUpdate,
    TurnoEstadoUpdate
)

from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError,
    PermissionDeniedError
)


@pytest.fixture
def turno_mock():

    turno = MagicMock()

    turno.id_turno = 1
    turno.id_paciente = 1
    turno.id_profesional = 1
    turno.id_tipo_consulta = 1

    turno.fecha = date(2030, 6, 15)
    turno.hora = time(10, 0)

    turno.estado = "Reservado"
    turno.is_active = True

    turno.tipo_consulta.duracion_minutos = 60

    return turno


@pytest.fixture
def datos_turno():

    return TurnoCreate(
        fecha=date(2030, 6, 15),
        hora=time(10, 0),
        id_paciente=1,
        id_profesional=1,
        id_tipo_consulta=1
    )


@pytest.fixture
def turno_service(
    db_mock,
    usuario_mock,
    turno_mock,
    monkeypatch
):

    service = TurnoService(db_mock, usuario_mock)

    service.repository = MagicMock()
    service.pacientes = MagicMock()
    service.profesionales = MagicMock()
    service.tipos_consulta = MagicMock()
    service.asignaciones = MagicMock()

    service.repository.get_by_id.return_value = turno_mock
    service.repository.create.return_value = turno_mock
    service.repository.update.return_value = turno_mock

    service.repository.get_reservados_por_fecha.return_value = []

    service.pacientes.get_by_id.return_value = MagicMock()
    service.profesionales.get_by_id.return_value = MagicMock()

    consulta = MagicMock()
    consulta.duracion_minutos = 60

    service.tipos_consulta.get_by_id.return_value = consulta

    service.asignaciones.existe_asignacion.return_value = True

    db_mock.scalar.return_value = turno_mock

    monkeypatch.setattr(
        service,
        "_ahora_argentina",
        lambda: datetime(2030, 6, 14, 12, 0)
    )

    return service


@pytest.fixture
def turno_service_profesional(
    turno_service,
    usuario_mock
):

    usuario_mock.role = "profesional"
    usuario_mock.id_profesional = 1

    return turno_service


# =====================================
# SEGURIDAD Y PERMISOS
# =====================================


def test_usuario_no_autenticado(turno_service):

    turno_service.current_user = None

    with pytest.raises(PermissionDeniedError):
        turno_service.get_all()


def test_usuario_inactivo(
    turno_service,
    usuario_mock
):

    usuario_mock.is_active = False

    with pytest.raises(PermissionDeniedError):
        turno_service.get_all()


def test_rol_invalido(
    turno_service,
    usuario_mock
):

    usuario_mock.role = "invitado"

    with pytest.raises(PermissionDeniedError):
        turno_service.get_all()


def test_usuario_sin_profesional(
    turno_service,
    usuario_mock
):

    usuario_mock.role = "profesional"
    usuario_mock.id_profesional = None

    with pytest.raises(PermissionDeniedError):
        turno_service.get_all()


def test_profesional_inactivo(
    turno_service_profesional
):

    service = turno_service_profesional

    service.profesionales.get_by_id.return_value = None

    with pytest.raises(PermissionDeniedError):
        service.get_all()


# =====================================
# CONSULTAS
# =====================================


def test_get_all_admin(turno_service, turno_mock):

    turno_service.repository.get_all.return_value = [
        turno_mock
    ]

    assert turno_service.get_all() == [turno_mock]

    turno_service.repository.get_all.assert_called_once_with(
        0, 100
    )


def test_get_all_profesional(
    turno_service_profesional,
    turno_mock
):

    service = turno_service_profesional

    service.repository.get_by_profesional.return_value = [
        turno_mock
    ]

    assert service.get_all() == [turno_mock]

    service.repository.get_by_profesional.assert_called_once_with(
        1, 0, 100
    )

    service.repository.get_all.assert_not_called()


def test_get_by_id(turno_service, turno_mock):

    assert turno_service.get_by_id(1) == turno_mock


def test_get_by_id_inexistente(turno_service):

    turno_service.repository.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        turno_service.get_by_id(999)


def test_get_by_id_otro_profesional(
    turno_service_profesional,
    turno_mock
):

    turno_mock.id_profesional = 2

    with pytest.raises(PermissionDeniedError):
        turno_service_profesional.get_by_id(1)


# =====================================
# CREACION DE TURNOS
# =====================================


def test_create_correcto(
    turno_service,
    datos_turno,
    turno_mock,
    db_mock
):

    resultado = turno_service.create(datos_turno)

    assert resultado == turno_mock

    datos = datos_turno.model_dump()
    datos["estado"] = "Reservado"

    turno_service.repository.create.assert_called_once_with(
        datos
    )

    db_mock.commit.assert_called_once()
    db_mock.refresh.assert_called_once_with(turno_mock)


def test_create_profesional_autorizado(
    turno_service_profesional,
    datos_turno,
    turno_mock
):

    service = turno_service_profesional

    assert service.create(datos_turno) == turno_mock

    service.asignaciones.existe_asignacion.assert_called_once_with(
        1, 1
    )


def test_create_otro_profesional(
    turno_service_profesional,
    datos_turno
):

    datos_turno.id_profesional = 2

    with pytest.raises(PermissionDeniedError):
        turno_service_profesional.create(datos_turno)

    turno_service_profesional.repository.create.assert_not_called()


def test_create_paciente_no_asignado(
    turno_service_profesional,
    datos_turno
):

    service = turno_service_profesional

    service.asignaciones.existe_asignacion.return_value = False

    with pytest.raises(PermissionDeniedError):
        service.create(datos_turno)

    service.repository.create.assert_not_called()


def test_create_paciente_inexistente(
    turno_service,
    datos_turno
):

    turno_service.pacientes.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        turno_service.create(datos_turno)


def test_create_profesional_inexistente(
    turno_service,
    datos_turno,
    db_mock
):

    db_mock.scalar.return_value = None

    with pytest.raises(NotFoundError):
        turno_service.create(datos_turno)


def test_create_tipo_inexistente(
    turno_service,
    datos_turno
):

    turno_service.tipos_consulta.get_by_id.return_value = None

    with pytest.raises(NotFoundError):
        turno_service.create(datos_turno)


def test_create_fecha_pasada(
    turno_service,
    datos_turno
):

    datos_turno.fecha = date(2030, 6, 13)

    with pytest.raises(ValidationError):
        turno_service.create(datos_turno)


def test_create_hora_pasada(
    turno_service,
    datos_turno
):

    datos_turno.fecha = date(2030, 6, 14)
    datos_turno.hora = time(10, 0)

    with pytest.raises(ValidationError):
        turno_service.create(datos_turno)


def test_create_hora_actual(
    turno_service,
    datos_turno
):

    datos_turno.fecha = date(2030, 6, 14)
    datos_turno.hora = time(12, 0)

    with pytest.raises(ValidationError):
        turno_service.create(datos_turno)


def test_create_hora_con_zona_horaria(
    turno_service,
    datos_turno
):

    datos_turno.hora = time(
        10, 0, tzinfo=timezone.utc
    )

    with pytest.raises(ValidationError):
        turno_service.create(datos_turno)


def test_create_finaliza_otro_dia(
    turno_service,
    datos_turno
):

    datos_turno.hora = time(23, 30)

    with pytest.raises(ValidationError):
        turno_service.create(datos_turno)


# =====================================
# SUPERPOSICION DE HORARIOS
# =====================================


@pytest.mark.parametrize(
    "hora",
    [
        time(9, 30),
        time(10, 0),
        time(10, 30)
    ]
)
def test_create_superposicion(
    turno_service,
    datos_turno,
    turno_mock,
    hora
):

    turno_service.repository.get_reservados_por_fecha.return_value = [
        turno_mock
    ]

    datos_turno.hora = hora

    with pytest.raises(ConflictError):
        turno_service.create(datos_turno)

    turno_service.repository.create.assert_not_called()


@pytest.mark.parametrize(
    "hora",
    [
        time(9, 0),
        time(11, 0)
    ]
)
def test_create_sin_superposicion(
    turno_service,
    datos_turno,
    turno_mock,
    hora
):

    turno_service.repository.get_reservados_por_fecha.return_value = [
        turno_mock
    ]

    datos_turno.hora = hora

    assert turno_service.create(datos_turno) == turno_mock


def test_create_error_integridad(
    turno_service,
    datos_turno,
    db_mock
):

    turno_service.repository.create.side_effect = IntegrityError(
        "INSERT", {}, Exception("Error")
    )

    with pytest.raises(ConflictError):
        turno_service.create(datos_turno)

    db_mock.rollback.assert_called_once()


def test_create_error_inesperado(
    turno_service,
    datos_turno,
    db_mock
):

    turno_service.repository.create.side_effect = RuntimeError(
        "Error inesperado"
    )

    with pytest.raises(RuntimeError):
        turno_service.create(datos_turno)

    db_mock.rollback.assert_called_once()


# =====================================
# REPROGRAMACION
# =====================================


def test_update_correcto(
    turno_service,
    turno_mock,
    db_mock
):

    data = TurnoUpdate(
        hora=time(12, 0)
    )

    resultado = turno_service.update(1, data)

    assert resultado == turno_mock

    turno_service.repository.update.assert_called_once_with(
        turno_mock,
        {"hora": time(12, 0)}
    )

    db_mock.commit.assert_called_once()


def test_update_mismo_horario(
    turno_service,
    turno_mock
):

    turno_service.repository.get_reservados_por_fecha.return_value = [
        turno_mock
    ]

    data = TurnoUpdate(
        hora=time(10, 0)
    )

    assert turno_service.update(1, data) == turno_mock


@pytest.mark.parametrize(
    "estado",
    ["Realizado", "Cancelado", "Ausente"]
)
def test_update_estado_final(
    turno_service,
    turno_mock,
    estado
):

    turno_mock.estado = estado

    data = TurnoUpdate(
        hora=time(12, 0)
    )

    with pytest.raises(ConflictError):
        turno_service.update(1, data)


def test_update_paciente_inactivo(
    turno_service
):

    turno_service.pacientes.get_by_id.return_value = None

    data = TurnoUpdate(
        hora=time(12, 0)
    )

    with pytest.raises(ConflictError):
        turno_service.update(1, data)


@pytest.mark.parametrize(
    "campo",
    [
        "fecha",
        "hora",
        "id_profesional",
        "id_tipo_consulta"
    ]
)
def test_update_campo_nulo(
    turno_service,
    campo
):

    data = TurnoUpdate(**{campo: None})

    with pytest.raises(ValidationError):
        turno_service.update(1, data)


def test_update_otro_profesional(
    turno_service_profesional
):

    data = TurnoUpdate(
        id_profesional=2
    )

    with pytest.raises(PermissionDeniedError):
        turno_service_profesional.update(1, data)


def test_update_inexistente(
    turno_service,
    db_mock
):

    db_mock.scalar.return_value = None

    data = TurnoUpdate(
        hora=time(12, 0)
    )

    with pytest.raises(NotFoundError):
        turno_service.update(999, data)


def test_update_error_integridad(
    turno_service,
    db_mock
):

    turno_service.repository.update.side_effect = IntegrityError(
        "UPDATE", {}, Exception("Error")
    )

    data = TurnoUpdate(
        hora=time(12, 0)
    )

    with pytest.raises(ConflictError):
        turno_service.update(1, data)

    db_mock.rollback.assert_called_once()


# =====================================
# CAMBIOS DE ESTADO
# =====================================


def test_cancelar_turno(
    turno_service,
    turno_mock,
    db_mock
):

    data = TurnoEstadoUpdate(
        estado="Cancelado"
    )

    assert turno_service.cambiar_estado(1, data) == turno_mock

    turno_service.repository.update.assert_called_once_with(
        turno_mock,
        {"estado": "Cancelado"}
    )

    db_mock.commit.assert_called_once()


@pytest.mark.parametrize(
    "estado",
    ["Realizado", "Ausente"]
)
def test_cambiar_estado_turno_pasado(
    turno_service,
    turno_mock,
    estado
):

    turno_mock.fecha = date(2030, 6, 13)

    data = TurnoEstadoUpdate(
        estado=estado
    )

    assert turno_service.cambiar_estado(1, data) == turno_mock

    turno_service.repository.update.assert_called_once_with(
        turno_mock,
        {"estado": estado}
    )


@pytest.mark.parametrize(
    "estado",
    ["Realizado", "Ausente"]
)
def test_cambiar_estado_antes_del_inicio(
    turno_service,
    estado
):

    data = TurnoEstadoUpdate(
        estado=estado
    )

    with pytest.raises(ValidationError):
        turno_service.cambiar_estado(1, data)


def test_cambiar_estado_a_reservado(
    turno_service
):

    data = TurnoEstadoUpdate(
        estado="Reservado"
    )

    with pytest.raises(ValidationError):
        turno_service.cambiar_estado(1, data)


@pytest.mark.parametrize(
    "estado",
    ["Realizado", "Cancelado", "Ausente"]
)
def test_cambiar_estado_final(
    turno_service,
    turno_mock,
    estado
):

    turno_mock.estado = estado

    data = TurnoEstadoUpdate(
        estado="Cancelado"
    )

    with pytest.raises(ConflictError):
        turno_service.cambiar_estado(1, data)


# =====================================
# BORRADO LOGICO
# =====================================


@pytest.mark.parametrize(
    "estado",
    ["Cancelado", "Ausente"]
)
def test_delete_correcto(
    turno_service,
    turno_mock,
    db_mock,
    estado
):

    turno_mock.estado = estado

    assert turno_service.delete(1) == turno_mock

    turno_service.repository.soft_delete.assert_called_once_with(
        turno_mock
    )

    db_mock.commit.assert_called_once()


@pytest.mark.parametrize(
    "estado",
    ["Reservado", "Realizado"]
)
def test_delete_estado_no_permitido(
    turno_service,
    turno_mock,
    db_mock,
    estado
):

    turno_mock.estado = estado

    with pytest.raises(ConflictError):
        turno_service.delete(1)

    turno_service.repository.soft_delete.assert_not_called()

    db_mock.rollback.assert_called_once()


def test_delete_inexistente(
    turno_service,
    db_mock
):

    db_mock.scalar.return_value = None

    with pytest.raises(NotFoundError):
        turno_service.delete(999)


def test_delete_otro_profesional(
    turno_service_profesional,
    turno_mock
):

    turno_mock.id_profesional = 2
    turno_mock.estado = "Cancelado"

    with pytest.raises(PermissionDeniedError):
        turno_service_profesional.delete(1)


# =====================================
# RESTAURACION
# =====================================


@pytest.mark.parametrize(
    "estado",
    ["Cancelado", "Ausente"]
)
def test_restore_correcto(
    turno_service,
    turno_mock,
    db_mock,
    estado
):

    turno_mock.is_active = False
    turno_mock.estado = estado

    assert turno_service.restore(1) == turno_mock

    turno_service.repository.restore.assert_called_once_with(
        turno_mock
    )

    db_mock.commit.assert_called_once()


def test_restore_turno_activo(
    turno_service
):

    with pytest.raises(ConflictError):
        turno_service.restore(1)

    turno_service.repository.restore.assert_not_called()


@pytest.mark.parametrize(
    "estado",
    ["Reservado", "Realizado"]
)
def test_restore_estado_no_permitido(
    turno_service,
    turno_mock,
    estado
):

    turno_mock.is_active = False
    turno_mock.estado = estado

    with pytest.raises(ConflictError):
        turno_service.restore(1)


def test_restore_inexistente(
    turno_service,
    db_mock
):

    db_mock.scalar.return_value = None

    with pytest.raises(NotFoundError):
        turno_service.restore(999)


def test_restore_otro_profesional(
    turno_service_profesional,
    turno_mock
):

    turno_mock.id_profesional = 2
    turno_mock.is_active = False
    turno_mock.estado = "Cancelado"

    with pytest.raises(PermissionDeniedError):
        turno_service_profesional.restore(1)