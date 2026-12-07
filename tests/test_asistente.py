from datetime import date
from decimal import Decimal
from unittest.mock import MagicMock, patch

import pytest

from google.genai import types, errors
from fastapi import HTTPException
from pydantic import ValidationError as PydanticValidationError

from src.ai.client import (
    get_gemini_client,
    get_gemini_model
)

from src.ai.tools import HERRAMIENTAS
from src.ai.executor import ToolExecutor
from src.ai.assistant import GeminiAssistant

from src.services.asistente_service import AsistenteService

from src.schemas.asistente import (
    AsistenteRequest,
    AsistenteResponse
)

from src.schemas.reporte import (
    TurnosPorEstado,
    TurnosPorModalidad,
    IngresosPorPeriodo,
    PrestacionConSaldo
)

from src.services.exceptions import (
    ValidationError,
    PermissionDeniedError
)

from src.routers.asistente_router import consultar_asistente


# =====================================
# CONFIGURACION DE GEMINI
# =====================================


def test_gemini_sin_api_key(monkeypatch):

    monkeypatch.delenv(
        "GEMINI_API_KEY",
        raising=False
    )

    with pytest.raises(RuntimeError):
        get_gemini_client()


def test_gemini_cliente_configurado(monkeypatch):

    monkeypatch.setenv(
        "GEMINI_API_KEY",
        "clave-ficticia-testing"
    )

    with patch("src.ai.client.genai.Client") as cliente:

        resultado = get_gemini_client()

        cliente.assert_called_once_with(
            api_key="clave-ficticia-testing"
        )

        assert resultado == cliente.return_value


def test_modelo_predeterminado(monkeypatch):

    monkeypatch.delenv(
        "GEMINI_MODEL",
        raising=False
    )

    assert get_gemini_model() == "gemini-3.5-flash-lite"


def test_modelo_personalizado(monkeypatch):

    monkeypatch.setenv(
        "GEMINI_MODEL",
        "modelo-testing"
    )

    assert get_gemini_model() == "modelo-testing"


# =====================================
# HERRAMIENTAS AUTORIZADAS
# =====================================


def test_herramientas_disponibles():

    nombres = {
        herramienta.name
        for herramienta in HERRAMIENTAS.function_declarations
    }

    assert nombres == {
        "consultar_turnos_por_estado",
        "consultar_turnos_por_modalidad",
        "consultar_ingresos",
        "consultar_saldo_pendiente"
    }


def test_herramientas_requieren_fechas():

    for herramienta in HERRAMIENTAS.function_declarations:

        if herramienta.name != "consultar_saldo_pendiente":

            assert set(
                herramienta.parameters.required
            ) == {"desde", "hasta"}


# =====================================
# FIXTURES DEL EJECUTOR
# =====================================


@pytest.fixture
def argumentos():

    return {
        "desde": "2026-01-01",
        "hasta": "2026-12-31"
    }


@pytest.fixture
def executor(db_mock, usuario_mock):

    ejecutor = ToolExecutor(
        db_mock,
        usuario_mock
    )

    ejecutor.reportes = MagicMock()

    ejecutor.reportes.turnos_por_estado.return_value = [
        TurnosPorEstado(
            estado="Realizado",
            cantidad=36
        )
    ]

    ejecutor.reportes.turnos_por_modalidad.return_value = [
        TurnosPorModalidad(
            modalidad="Virtual",
            cantidad=30
        )
    ]

    ejecutor.reportes.ingresos_por_periodo.return_value = (
        IngresosPorPeriodo(
            total_ingresos=Decimal("396800.00"),
            cantidad_pagos=15
        )
    )

    ejecutor.reportes.prestaciones_con_saldo.return_value = [
        PrestacionConSaldo(
            id_prestacion=1,
            id_turno=1,
            importe_cobrado=Decimal("15000.00"),
            total_pagado=Decimal("6000.00"),
            saldo=Decimal("9000.00")
        ),
        PrestacionConSaldo(
            id_prestacion=2,
            id_turno=2,
            importe_cobrado=Decimal("10000.00"),
            total_pagado=Decimal("5000.00"),
            saldo=Decimal("5000.00")
        )
    ]

    return ejecutor


# =====================================
# VALIDACION DE FECHAS
# =====================================


def test_obtener_fechas(executor, argumentos):

    desde, hasta = executor.obtener_fechas(
        argumentos
    )

    assert desde == date(2026, 1, 1)
    assert hasta == date(2026, 12, 31)

    executor.reportes.validar_fechas.assert_called_once_with(
        desde,
        hasta
    )


@pytest.mark.parametrize(
    "datos",
    [
        {},
        {"desde": "2026-01-01"},
        {
            "desde": "fecha-invalida",
            "hasta": "2026-12-31"
        },
        {
            "desde": None,
            "hasta": "2026-12-31"
        }
    ]
)
def test_fechas_invalidas(executor, datos):

    with pytest.raises(ValidationError):
        executor.obtener_fechas(datos)


def test_fechas_invertidas(executor):

    executor.reportes.validar_fechas.side_effect = (
        ValidationError("Periodo invalido")
    )

    with pytest.raises(ValidationError):

        executor.obtener_fechas({
            "desde": "2026-12-31",
            "hasta": "2026-01-01"
        })


# =====================================
# EJECUCION DE HERRAMIENTAS
# =====================================


def test_consultar_turnos_por_estado(
    executor,
    argumentos
):

    resultado = executor.ejecutar(
        "consultar_turnos_por_estado",
        argumentos
    )

    assert resultado == {
        "desde": "2026-01-01",
        "hasta": "2026-12-31",
        "turnos": [
            {
                "estado": "Realizado",
                "cantidad": 36
            }
        ]
    }

    executor.reportes.turnos_por_estado.assert_called_once_with(
        date(2026, 1, 1),
        date(2026, 12, 31)
    )


def test_consultar_turnos_por_modalidad(
    executor,
    argumentos
):

    resultado = executor.ejecutar(
        "consultar_turnos_por_modalidad",
        argumentos
    )

    assert resultado["modalidades"] == [
        {
            "modalidad": "Virtual",
            "cantidad": 30
        }
    ]


def test_consultar_ingresos(
    executor,
    argumentos
):

    resultado = executor.ejecutar(
        "consultar_ingresos",
        argumentos
    )

    assert resultado["total_ingresos"] == "396800.00"
    assert resultado["cantidad_pagos"] == 15
    assert resultado["moneda"] == "ARS"


def test_consultar_saldo_pendiente(executor):

    resultado = executor.ejecutar(
        "consultar_saldo_pendiente",
        {}
    )

    assert resultado == {
        "cantidad_prestaciones": 2,
        "saldo_total": "14000.00",
        "moneda": "ARS"
    }


def test_consultar_saldo_sin_deuda(executor):

    executor.reportes.prestaciones_con_saldo.return_value = []

    resultado = executor.ejecutar(
        "consultar_saldo_pendiente",
        {}
    )

    assert resultado["cantidad_prestaciones"] == 0
    assert resultado["saldo_total"] == "0.00"


@pytest.mark.parametrize(
    "herramienta",
    [
        "eliminar_paciente",
        "crear_turno",
        "modificar_pago",
        "ejecutar_sql"
    ]
)
def test_herramienta_no_autorizada(
    executor,
    herramienta
):

    with pytest.raises(ValidationError):

        executor.ejecutar(
            herramienta,
            {}
        )


def test_ejecutor_respeta_permisos(
    executor,
    argumentos
):

    executor.reportes.ingresos_por_periodo.side_effect = (
        PermissionDeniedError("Sin permiso")
    )

    with pytest.raises(PermissionDeniedError):

        executor.ejecutar(
            "consultar_ingresos",
            argumentos
        )


def test_ejecutor_conserva_usuario(
    db_mock,
    usuario_mock
):

    usuario_mock.role = "profesional"
    usuario_mock.id_profesional = 1

    ejecutor = ToolExecutor(
        db_mock,
        usuario_mock
    )

    assert ejecutor.rol == "profesional"

    assert ejecutor.reportes.current_user is usuario_mock


# =====================================
# GEMINI ASSISTANT
# =====================================


@pytest.fixture
def assistant(executor):

    with patch(
        "src.ai.assistant.get_gemini_client"
    ) as cliente:

        with patch(
            "src.ai.assistant.get_gemini_model",
            return_value="modelo-testing"
        ):

            asistente = GeminiAssistant(
                executor
            )

            yield asistente, cliente.return_value


def respuesta_simulada(
    texto=None,
    llamadas=None
):

    respuesta = MagicMock()

    contenido = types.Content(
        role="model",
        parts=[
            types.Part.from_text(
                text=texto or "Procesando consulta"
            )
        ]
    )

    candidato = MagicMock()
    candidato.content = contenido

    respuesta.candidates = [candidato]
    respuesta.function_calls = llamadas or []
    respuesta.text = texto

    return respuesta


def test_respuesta_directa(assistant):

    asistente, cliente = assistant

    cliente.models.generate_content.return_value = (
        respuesta_simulada(
            texto="Indica el periodo que deseas consultar."
        )
    )

    resultado = asistente.responder(
        "Cuantos turnos tengo?"
    )

    assert resultado == (
        "Indica el periodo que deseas consultar."
    )

    cliente.models.generate_content.assert_called_once()


def test_function_calling(
    assistant,
    argumentos
):

    asistente, cliente = assistant

    llamada = MagicMock()

    llamada.name = "consultar_turnos_por_estado"
    llamada.args = argumentos

    cliente.models.generate_content.side_effect = [
        respuesta_simulada(
            llamadas=[llamada]
        ),
        respuesta_simulada(
            texto="Se realizaron 36 turnos."
        )
    ]

    resultado = asistente.responder(
        "Cuantos turnos realizados hubo en 2026?"
    )

    assert resultado == "Se realizaron 36 turnos."

    assert cliente.models.generate_content.call_count == 2

    asistente.executor.reportes.turnos_por_estado.assert_called_once_with(
        date(2026, 1, 1),
        date(2026, 12, 31)
    )

    historial = (
        cliente.models.generate_content.call_args.kwargs["contents"]
    )

    respuesta_herramienta = (
        historial[2].parts[0].function_response
    )

    assert respuesta_herramienta.name == (
        "consultar_turnos_por_estado"
    )

    assert respuesta_herramienta.response["turnos"][0]["cantidad"] == 36


def test_function_calling_sin_argumentos(
    assistant
):

    asistente, cliente = assistant

    llamada = MagicMock()

    llamada.name = "consultar_saldo_pendiente"
    llamada.args = None

    cliente.models.generate_content.side_effect = [
        respuesta_simulada(
            llamadas=[llamada]
        ),
        respuesta_simulada(
            texto="El saldo pendiente es de 14000 pesos."
        )
    ]

    resultado = asistente.responder(
        "Cual es el saldo pendiente?"
    )

    assert resultado == (
        "El saldo pendiente es de 14000 pesos."
    )


def test_respuesta_sin_candidatos(assistant):

    asistente, cliente = assistant

    respuesta = MagicMock()
    respuesta.candidates = []

    cliente.models.generate_content.return_value = respuesta

    with pytest.raises(ValidationError):
        asistente.responder("Consultar ingresos")


def test_respuesta_sin_contenido(assistant):

    asistente, cliente = assistant

    respuesta = respuesta_simulada()
    respuesta.candidates[0].content = None

    cliente.models.generate_content.return_value = respuesta

    with pytest.raises(ValidationError):
        asistente.responder("Consultar ingresos")


def test_respuesta_sin_texto(assistant):

    asistente, cliente = assistant

    cliente.models.generate_content.return_value = (
        respuesta_simulada()
    )

    with pytest.raises(ValidationError):
        asistente.responder("Consultar ingresos")


def test_herramienta_sin_nombre(assistant):

    asistente, cliente = assistant

    llamada = MagicMock()
    llamada.name = None

    cliente.models.generate_content.return_value = (
        respuesta_simulada(
            llamadas=[llamada]
        )
    )

    with pytest.raises(ValidationError):
        asistente.responder("Consultar ingresos")


def test_limite_de_consultas(assistant):

    asistente, cliente = assistant

    llamada = MagicMock()

    llamada.name = "consultar_saldo_pendiente"
    llamada.args = {}

    cliente.models.generate_content.return_value = (
        respuesta_simulada(
            llamadas=[llamada]
        )
    )

    with pytest.raises(
        ValidationError,
        match="limite"
    ):

        asistente.responder(
            "Consultar saldo pendiente"
        )

    assert cliente.models.generate_content.call_count == 5


def test_prompt_profesional(assistant):

    asistente, cliente = assistant

    asistente.executor.rol = "profesional"

    cliente.models.generate_content.return_value = (
        respuesta_simulada(
            texto="Solo puedes consultar tus propios datos."
        )
    )

    asistente.responder(
        "Mostrame los ingresos de todos"
    )

    configuracion = (
        cliente.models.generate_content.call_args.kwargs["config"]
    )

    assert "profesional" in configuracion.system_instruction

    assert "sus propios datos" in configuracion.system_instruction

    assert configuracion.automatic_function_calling.disable is True


# =====================================
# ASISTENTE SERVICE
# =====================================


def test_asistente_service_correcto(
    db_mock,
    usuario_mock
):

    service = AsistenteService(
        db_mock,
        usuario_mock
    )

    data = AsistenteRequest(
        pregunta="Cuantos turnos tengo?"
    )

    with patch(
        "src.services.asistente_service.ToolExecutor"
    ) as ejecutor:

        with patch(
            "src.services.asistente_service.GeminiAssistant"
        ) as asistente:

            asistente.return_value.responder.return_value = (
                "Tienes 36 turnos."
            )

            resultado = service.consultar(data)

            assert isinstance(
                resultado,
                AsistenteResponse
            )

            assert resultado.respuesta == "Tienes 36 turnos."

            ejecutor.assert_called_once_with(
                db_mock,
                usuario_mock
            )

            asistente.assert_called_once_with(
                ejecutor.return_value
            )

            asistente.return_value.responder.assert_called_once_with(
                data.pregunta
            )


def test_asistente_usuario_inactivo(
    db_mock,
    usuario_mock
):

    usuario_mock.is_active = False

    service = AsistenteService(
        db_mock,
        usuario_mock
    )

    data = AsistenteRequest(
        pregunta="Consultar ingresos"
    )

    with patch(
        "src.services.asistente_service.GeminiAssistant"
    ) as asistente:

        with pytest.raises(PermissionDeniedError):
            service.consultar(data)

        asistente.assert_not_called()


# =====================================
# VALIDACION DE ESQUEMAS
# =====================================


def test_pregunta_valida():

    data = AsistenteRequest(
        pregunta="Consultar ingresos"
    )

    assert data.pregunta == "Consultar ingresos"


def test_pregunta_elimina_espacios():

    data = AsistenteRequest(
        pregunta="  Consultar ingresos  "
    )

    assert data.pregunta == "Consultar ingresos"


@pytest.mark.parametrize(
    "pregunta",
    [
        "",
        " ",
        "ab",
        "a" * 1001
    ]
)
def test_pregunta_invalida(pregunta):

    with pytest.raises(PydanticValidationError):

        AsistenteRequest(
            pregunta=pregunta
        )


def test_campos_adicionales_no_permitidos():

    with pytest.raises(PydanticValidationError):

        AsistenteRequest(
            pregunta="Consultar ingresos",
            role="admin"
        )


# =====================================
# ROUTER DEL ASISTENTE
# =====================================


def test_router_respuesta_correcta(
    db_mock,
    usuario_mock
):

    data = AsistenteRequest(
        pregunta="Consultar ingresos"
    )

    with patch(
        "src.routers.asistente_router.AsistenteService"
    ) as service:

        service.return_value.consultar.return_value = (
            AsistenteResponse(
                respuesta="Respuesta de prueba"
            )
        )

        resultado = consultar_asistente(
            data,
            db_mock,
            usuario_mock
        )

        assert resultado.respuesta == "Respuesta de prueba"


@pytest.mark.parametrize(
    "codigo_gemini,codigo_http",
    [
        (429, 429),
        (500, 502)
    ]
)
def test_router_error_gemini(
    db_mock,
    usuario_mock,
    codigo_gemini,
    codigo_http
):

    data = AsistenteRequest(
        pregunta="Consultar ingresos"
    )

    error = errors.APIError(
        codigo_gemini,
        {
            "error": {
                "code": codigo_gemini,
                "message": "Error simulado",
                "status": "TEST_ERROR"
            }
        }
    )

    with patch(
        "src.routers.asistente_router.AsistenteService"
    ) as service:

        service.return_value.consultar.side_effect = error

        with pytest.raises(HTTPException) as excepcion:

            consultar_asistente(
                data,
                db_mock,
                usuario_mock
            )

        assert excepcion.value.status_code == codigo_http


def test_router_servicio_no_disponible(
    db_mock,
    usuario_mock
):

    data = AsistenteRequest(
        pregunta="Consultar ingresos"
    )

    with patch(
        "src.routers.asistente_router.AsistenteService"
    ) as service:

        service.return_value.consultar.side_effect = (
            RuntimeError("Servicio no disponible")
        )

        with pytest.raises(HTTPException) as excepcion:

            consultar_asistente(
                data,
                db_mock,
                usuario_mock
            )

        assert excepcion.value.status_code == 503