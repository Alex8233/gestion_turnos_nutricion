# Plan de integración de inteligencia artificial

## Objetivo

Implementar un asistente administrativo que permita
consultar información del sistema mediante lenguaje natural.

## Tecnología

- OpenAI Responses API.
- Function Calling.
- FastAPI.
- Pydantic v2.
- SQLAlchemy 2.0.

## Funciones autorizadas

- Consultar turnos por estado.
- Consultar turnos por profesional.
- Consultar turnos por modalidad.
- Consultar ingresos por periodo.
- Consultar cantidad y total de saldos pendientes.

## Reglas de seguridad

- El usuario debe estar autenticado.
- La IA no puede ejecutar SQL arbitrario.
- La IA no puede modificar ni eliminar registros.
- No se enviaran datos personales ni clinicos.
- Las funciones deben validar sus parametros.
- Las credenciales se almacenaran en variables de entorno.
- Se utilizaran datos ficticios durante el desarrollo.
- Antes del despliegue se restringira el acceso por rol.

## Pruebas

- Preguntas administrativas validas.
- Solicitudes de funciones no autorizadas.
- Rangos de fechas invalidos.
- Solicitudes sin autenticacion.
- Fallos de conexion con el proveedor de IA.
- Pruebas unitarias mediante mocks.

## Criterios de aceptacion

- El asistente selecciona funciones autorizadas.
- Las respuestas se basan en resultados de la base de datos.
- El asistente no modifica registros.
- Los errores se gestionan correctamente.
