---
name: ai-integration
description: Desarrollar y revisar la integración del asistente de NutriGestión con Gemini mediante Function Calling, herramientas autorizadas y consultas de solo lectura.
---

# Integración de inteligencia artificial

## Archivos principales

- src/ai/client.py
- src/ai/tools.py
- src/ai/executor.py
- src/ai/assistant.py
- src/services/asistente_service.py
- src/routers/asistente_router.py

## Procedimiento

1. Revisar docs/PLAN_INTEGRACION_IA.md.
2. Analizar las herramientas disponibles.
3. Identificar la funcionalidad solicitada.
4. Implementar herramientas mediante los servicios existentes.
5. Validar los argumentos recibidos.
6. Respetar los permisos del usuario autenticado.
7. Controlar errores y límites de ejecución.
8. Crear pruebas mediante mocks.

## Herramientas autorizadas

- Consultar turnos por estado.
- Consultar turnos por modalidad.
- Consultar ingresos.
- Consultar saldos pendientes.

## Restricciones

- Responder en español.
- No inventar cantidades ni importes.
- No ejecutar SQL arbitrario.
- No modificar ni eliminar registros.
- No solicitar información personal de pacientes.
- No enviar información clínica a Gemini.
- No realizar diagnósticos ni recomendaciones clínicas.
- Respetar el alcance de cada usuario.
- No exponer la API Key.

## Verificación

```bash
python -m pytest tests/test_asistente.py
```

Informar los cambios realizados y las limitaciones de las pruebas simuladas.
