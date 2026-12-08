# Despliegue de NutriGestión en Render

## 1. Objetivo

Publicar el sistema de gestión de turnos y atención nutricional en un entorno accesible mediante Internet, sin depender de la ejecución local de la aplicación.

## 2. Tecnologías utilizadas

- Render: alojamiento de la aplicación.
- Docker: empaquetado de la aplicación y sus dependencias.
- GitHub: control de versiones.
- FastAPI: backend y API REST.
- Uvicorn: servidor ASGI.
- Supabase: base de datos PostgreSQL.
- Gemini: asistente de inteligencia artificial.

## 3. Configuración del servicio

| Parámetro        | Valor        |
| ---------------- | ------------ |
| Tipo de servicio | Web Service  |
| Nombre           | nutrigestion |
| Runtime          | Docker       |
| Rama             | main         |
| Región           | Oregon       |
| Plan             | Free         |
| Dockerfile       | Dockerfile   |
| Health Check     | /health      |
| Auto Deploy      | On Commit    |

## 4. Variables de entorno

Las variables se configuran directamente en Render.

| Variable                    | Descripción                       |
| --------------------------- | --------------------------------- |
| DATABASE_URL                | Conexión a PostgreSQL en Supabase |
| SECRET_KEY                  | Clave para la firma de tokens JWT |
| ALGORITHM                   | Algoritmo de autenticación HS256  |
| ACCESS_TOKEN_EXPIRE_MINUTES | Duración del token                |
| GEMINI_API_KEY              | Clave de acceso a Gemini          |
| GEMINI_MODEL                | Modelo de inteligencia artificial |

Las credenciales reales no deben almacenarse en GitHub.

## 5. Procedimiento de despliegue

1. Crear un Web Service en Render.
2. Vincular el repositorio de GitHub.
3. Seleccionar Docker como runtime.
4. Seleccionar la rama main.
5. Configurar las variables de entorno.
6. Configurar la ruta /health.
7. Iniciar el despliegue.
8. Revisar los logs del servidor.
9. Verificar el funcionamiento de la aplicación.

## 6. Arquitectura del despliegue

```mermaid
flowchart TD
    A[Desarrollador] --> B[GitHub]
    B --> C[GitHub Actions]
    B --> D[Render]
    C --> E[Pytest - Bandit - Mypy]
    D --> F[Contenedor Docker]
    F --> G[FastAPI y Uvicorn]
    H[Usuario] -->|HTTPS| G
    G --> I[Supabase PostgreSQL]
    G --> J[Gemini API]
```

## 7. Problemas encontrados y soluciones

### Error 503 en Health Check

Durante el primer despliegue, la aplicación iniciaba correctamente, pero la ruta /health devolvía el código HTTP 503.

Render no podía confirmar la disponibilidad de la aplicación y finalizaba el despliegue con el mensaje Timed Out.

### Solución implementada

Se modificó la cadena de conexión a Supabase utilizando Session Pooler, compatible con conexiones IPv4.

La cadena de conexión utiliza el controlador psycopg para SQLAlchemy.

Después de actualizar DATABASE_URL en Render y realizar un nuevo despliegue, se verificó el funcionamiento de la aplicación.

## 8. Verificación del sistema

Se verificó el acceso a la aplicación publicada y el funcionamiento general del sistema.

## 9. Limitaciones del plan gratuito

- Recursos de procesamiento limitados.
- Memoria RAM limitada.
- Suspensión del servicio por inactividad.
- Demora durante la reactivación del servidor.

## 10. Actualizaciones

Los cambios enviados a la rama main de GitHub generan automáticamente un nuevo despliegue en Render.

## 11. Acceso a la aplicación

- Aplicación: https://nutrigestion.onrender.com/login
- Documentación API: https://nutrigestion.onrender.com/docs
- Health Check: https://nutrigestion.onrender.com/health
