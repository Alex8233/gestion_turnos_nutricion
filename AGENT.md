# AGENT.md — NutriGestión

## 1. Contexto del proyecto

NutriGestión es un sistema web de gestión de turnos y atención nutricional que permite administrar pacientes, profesionales, especialidades, turnos, prestaciones, pagos e informes.

Incorpora un asistente de inteligencia artificial para realizar consultas administrativas, estadísticas y financieras.

## 2. Tecnologías utilizadas

- Python 3.15.
- FastAPI.
- SQLAlchemy 2.0.
- Pydantic v2.
- PostgreSQL.
- Supabase.
- HTML, CSS y JavaScript.
- JWT.
- Argon2.
- Gemini y Function Calling.
- Pytest y Pytest-cov.
- Bandit.
- Mypy.
- GitHub Actions.
- Docker y Docker Compose.
- Render.
- Mermaid.

## 3. Arquitectura del proyecto

Respetar la arquitectura modular en capas:

- src/config: configuración, seguridad y dependencias.
- src/models: modelos de SQLAlchemy.
- src/schemas: validación mediante Pydantic.
- src/repository: acceso a datos.
- src/services: lógica y reglas de negocio.
- src/routers: endpoints de FastAPI.
- src/ui: interfaz de usuario.
- src/ai: integración con inteligencia artificial.
- tests: pruebas automatizadas.
- scripts: scripts SQL y utilidades.
- docs: documentación técnica.
- skills: instrucciones reutilizables para agentes.

## 4. Reglas de desarrollo

- Respetar la separación de responsabilidades.
- Utilizar anotaciones de tipos.
- Mantener el código simple, modular y legible.
- Evitar duplicación de código.
- Utilizar nombres descriptivos.
- No modificar funcionalidades existentes sin justificación.
- Solicitar aprobación antes de realizar cambios estructurales.
- Revisar las dependencias antes de incorporar nuevas librerías.
- Mantener actualizados los archivos de dependencias.
- Utilizar Decimal para importes monetarios.
- Centralizar las reglas de negocio en los servicios.
- Centralizar las consultas SQL en los repositorios.
- Validar los datos mediante Pydantic.
- Respetar los estándares de estilo PEP 8.
- Utilizar snake_case para funciones y variables.
- Utilizar PascalCase para nombres de clases.
- Utilizar MAYUSCULAS para constantes.
- Mantener una indentación de cuatro espacios.
- Organizar las importaciones por grupos.

## 5. Base de datos

- Utilizar PostgreSQL como motor de base de datos.
- Utilizar SQLAlchemy para el acceso a datos.
- Respetar claves primarias, foráneas y restricciones.
- Implementar borrado lógico y restauración cuando corresponda.
- Utilizar commit y rollback para administrar transacciones.
- No eliminar físicamente registros sin autorización.
- No ejecutar modificaciones destructivas sin aprobación.
- Documentar los cambios estructurales mediante scripts SQL.

## 6. Reglas de negocio

- No permitir DNI duplicados.
- No permitir matrículas profesionales duplicadas.
- No permitir correos electrónicos duplicados.
- Verificar la existencia de las entidades relacionadas.
- Evitar superposición de turnos de un mismo profesional.
- No permitir reservas en fechas u horarios pasados.
- Respetar las transiciones de estado de los turnos.
- Registrar prestaciones únicamente para turnos realizados.
- No permitir más de una prestación por turno.
- No permitir pagos superiores al saldo pendiente.
- Respetar las asignaciones entre profesionales y pacientes.

Consultar docs/REGLAS_NEGOCIO.md antes de modificar estas funcionalidades.

## 7. Autenticación y autorización

- Utilizar JWT para autenticar usuarios.
- Almacenar contraseñas mediante hashing Argon2.
- Verificar que los usuarios estén activos.
- Respetar los roles administrador y profesional.
- Aplicar los controles de autorización en el backend.
- Impedir que un profesional acceda a registros no autorizados.
- No confiar únicamente en las restricciones de la interfaz.

## 8. Seguridad

- No publicar el archivo .env.
- No almacenar credenciales en el código fuente.
- Utilizar variables de entorno.
- No exponer contraseñas, tokens ni claves de API.
- No utilizar datos reales de pacientes durante el desarrollo.
- No registrar información sensible en los logs.
- No desactivar controles de seguridad para resolver errores.
- Documentar los falsos positivos de Bandit.

## 9. Inteligencia artificial

El asistente utiliza Gemini mediante Function Calling.

Debe respetar las siguientes restricciones:

- Consultar únicamente herramientas autorizadas.
- Obtener información mediante los servicios existentes.
- Respetar los permisos del usuario autenticado.
- No inventar cantidades ni importes.
- No ejecutar consultas SQL arbitrarias.
- No crear, modificar ni eliminar registros.
- No solicitar datos personales de pacientes.
- No realizar diagnósticos ni recomendaciones clínicas.
- Responder en español.
- Solicitar aclaraciones cuando falte información necesaria.

## 10. Testing automatizado

Toda modificación debe acompañarse de pruebas cuando corresponda.

- Utilizar Pytest.
- Utilizar mocks para aislar dependencias externas.
- No ejecutar pruebas unitarias sobre la base de datos real.
- No consumir consultas reales de Gemini durante las pruebas unitarias.
- Comprobar casos exitosos y casos de error.
- Verificar permisos y restricciones.
- Mantener una cobertura mínima del 80%.

Comando de verificación:

```bash
python -m pytest --cov=src --cov-report=term-missing --cov-fail-under=80
```

## 11. Calidad del código

Ejecutar los siguientes controles antes de confirmar cambios:

```bash
python -m bandit -r src
python -m mypy src
```

No ignorar errores sin una justificación técnica.

## 12. Integración continua

GitHub Actions debe ejecutar automáticamente:

- Pytest.
- Verificación de cobertura mínima.
- Bandit.
- Mypy.

No considerar una modificación finalizada si los controles obligatorios fallan.

## 13. Docker y despliegue

- Mantener actualizado el Dockerfile.
- Excluir credenciales mediante .dockerignore.
- Ejecutar el contenedor sin privilegios de administrador.
- Utilizar el puerto asignado por Render.
- Mantener las credenciales fuera de la imagen Docker.
- Utilizar Session Pooler para la conexión a Supabase desde Render.
- Verificar la disponibilidad mediante /health.

## 14. Metodología de trabajo

1. Analizar el requerimiento.
2. Revisar el código existente.
3. Planificar la modificación.
4. Solicitar aprobación si implica cambios estructurales.
5. Implementar los cambios.
6. Ejecutar pruebas.
7. Verificar seguridad y tipado.
8. Actualizar la documentación.
9. Realizar commits descriptivos.
10. Verificar GitHub Actions y el despliegue cuando corresponda.

## 15. Convenciones de commits

- feat: nueva funcionalidad.
- fix: corrección de errores.
- test: incorporación o modificación de pruebas.
- docs: actualización de documentación.
- refactor: reorganización del código.
- ci: integración continua.
- chore: tareas de mantenimiento.

## 16. Documentación

Mantener actualizados los siguientes archivos:

- README.md.
- AGENT.md.
- docs/ARQUITECTURA.md.
- docs/REGLAS_NEGOCIO.md.
- docs/PLAN_BASE_DATOS.md.
- docs/PLAN_LOGIN.md.
- docs/PLAN_INTEGRACION_IA.md.
- docs/DESPLIEGUE_RENDER.md.
- docs/BITACORA_PROMPTS.md.

Utilizar Mermaid para representar diagramas de arquitectura y flujos del sistema.

## 17. Criterios de finalización

Una tarea se considera finalizada cuando:

- Cumple los requerimientos solicitados.
- Respeta las reglas de negocio.
- Mantiene la arquitectura existente.
- Supera las pruebas correspondientes.
- No introduce vulnerabilidades conocidas.
- Supera las comprobaciones de tipado.
- Cuenta con documentación actualizada.
- No expone información sensible.
