from datetime import datetime, timezone, timedelta

from google.genai import types

from src.ai.client import (
    get_gemini_client,
    get_gemini_model
)

from src.ai.tools import HERRAMIENTAS
from src.ai.executor import ToolExecutor
from src.services.exceptions import ValidationError


class GeminiAssistant:

    def __init__(self, executor: ToolExecutor):

        self.client = get_gemini_client()
        self.model = get_gemini_model()
        self.executor = executor

    def responder(self, pregunta: str) -> str:

        fecha_actual = datetime.now(
            timezone(timedelta(hours=-3))
        ).date().isoformat()

        instrucciones = f"""
        Eres el asistente de NutriGestion.

        La fecha actual es {fecha_actual}.
        El rol del usuario es {self.executor.rol}.

        Tu funcion es responder consultas administrativas,
        estadisticas y financieras del sistema.

        Reglas generales:

        - Responde siempre en español.
        - Utiliza las herramientas para obtener datos reales.
        - No inventes cantidades ni importes.
        - No solicites datos personales de pacientes.
        - No realices diagnosticos ni recomendaciones clinicas.
        - No puedes crear, modificar ni eliminar registros.
        - Los importes se expresan en pesos argentinos.
        - Si no puedes responder, indicalo claramente.
        - Si falta un periodo necesario, solicita aclaracion.

        Reglas de permisos:

        - Si el rol es admin, puede consultar datos generales.
        - Si el rol es profesional, solamente puede consultar
          sus propios datos.
        - Si un profesional solicita datos de otros profesionales
          o datos generales, informa que no tiene permisos.
        - No presentes resultados individuales como generales.
        - Aclara siempre el alcance de los datos consultados.
        - No intentes eludir los permisos del backend.
        """

        configuracion = types.GenerateContentConfig(
            system_instruction=instrucciones,
            tools=[HERRAMIENTAS],
            automatic_function_calling=(
                types.AutomaticFunctionCallingConfig(
                    disable=True
                )
            )
        )

        historial = [
            types.Content(
                role="user",
                parts=[
                    types.Part.from_text(text=pregunta)
                ]
            )
        ]

        for _ in range(5):

            respuesta = self.client.models.generate_content(
                model=self.model,
                contents=historial,
                config=configuracion
            )

            if not respuesta.candidates:
                raise ValidationError(
                    "Gemini no genero una respuesta"
                )

            contenido = respuesta.candidates[0].content

            if contenido is None:
                raise ValidationError(
                    "Respuesta de IA sin contenido"
                )

            historial.append(contenido)

            llamadas = respuesta.function_calls or []

            if not llamadas:

                if respuesta.text:
                    return respuesta.text

                raise ValidationError(
                    "No se pudo generar una respuesta"
                )

            resultados = []

            for llamada in llamadas:

                nombre = llamada.name

                if not nombre:
                    raise ValidationError(
                        "Herramienta sin nombre"
                    )

                argumentos = dict(llamada.args or {})

                resultado = self.executor.ejecutar(
                    nombre,
                    argumentos
                )

                resultados.append(
                    types.Part.from_function_response(
                        name=nombre,
                        response=resultado
                    )
                )

            historial.append(
                types.Content(
                    role="user",
                    parts=resultados
                )
            )

        raise ValidationError(
            "Se alcanzo el limite de consultas del asistente"
        )