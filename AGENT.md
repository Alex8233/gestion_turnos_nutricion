# Sistema de Gestión de Turnos y Atención Nutricional

## Objetivo del proyecto

Desarrollar una aplicación web para gestionar pacientes,
profesionales, especialidades, turnos, prestaciones y pagos.

## Tecnologías

- Python
- FastAPI
- SQLAlchemy 2.0
- Pydantic v2
- PostgreSQL
- Supabase
- JWT
- Pytest
- Docker
- GitHub Actions

## Arquitectura

Utilizar una arquitectura modular en capas:

- Config: configuración general.
- Models: modelos de SQLAlchemy.
- Schemas: validación de datos con Pydantic.
- Repository: acceso a la base de datos.
- Services: lógica y reglas de negocio.
- Routers: endpoints de FastAPI.
- UI: interfaz de usuario.

## Reglas de desarrollo

- Respetar la separación de responsabilidades.
- Utilizar anotaciones de tipos.
- Mantener el código simple y legible.
- Documentar las funciones importantes.
- No almacenar credenciales en el código fuente.
- Utilizar variables de entorno.
- Implementar baja lógica y restauración.
- Validar los datos de entrada.
- Implementar manejo de errores.
- Alcanzar una cobertura de pruebas mínima del 80%.

## Metodología de trabajo

- Planificar antes de implementar.
- Solicitar aprobación antes de realizar cambios estructurales.
- Revisar el código generado por inteligencia artificial.
- Ejecutar pruebas antes de confirmar cambios.
- Documentar errores y correcciones.
- Realizar commits descriptivos.

## Seguridad

- No publicar el archivo .env.
- Almacenar contraseñas mediante hashing seguro.
- Proteger los endpoints privados mediante JWT.
- No utilizar datos reales de pacientes durante el desarrollo.
