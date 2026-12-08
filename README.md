# NutriGestión

## Sistema de Gestión de Turnos y Atención Nutricional

NutriGestión es una aplicación web desarrollada para facilitar la gestión administrativa, estadística y financiera de consultorios nutricionales.

El sistema permite centralizar la información de pacientes, profesionales, turnos, prestaciones y pagos, incorporando un asistente de inteligencia artificial para consultar información del sistema.

## Aplicación desplegada

- Aplicación: https://nutrigestion.onrender.com/login
- Documentación Swagger: https://nutrigestion.onrender.com/docs
- Health Check: https://nutrigestion.onrender.com/health

## Funcionalidades principales

- Registro y gestión de personas.
- Gestión de pacientes y profesionales.
- Administración de especialidades.
- Gestión de tipos de consulta.
- Asignación de pacientes a profesionales.
- Reserva, reprogramación y cancelación de turnos.
- Control de superposición de horarios.
- Registro de prestaciones.
- Registro de pagos parciales y totales.
- Cálculo de saldos pendientes.
- Informes estadísticos y financieros.
- Autenticación y autorización mediante roles.
- Asistente de inteligencia artificial.
- Borrado lógico y restauración de registros.

## Tecnologías utilizadas

| Tecnología             | Función                      |
| ---------------------- | ---------------------------- |
| Python                 | Lenguaje de programación     |
| FastAPI                | Desarrollo de API REST       |
| SQLAlchemy 2.0         | ORM                          |
| Pydantic v2            | Validación de datos          |
| PostgreSQL             | Base de datos relacional     |
| Supabase               | Alojamiento de base de datos |
| HTML, CSS y JavaScript | Frontend                     |
| JWT                    | Autenticación                |
| Argon2                 | Hashing de contraseñas       |
| Gemini                 | Inteligencia artificial      |
| Pytest                 | Testing automatizado         |
| Bandit                 | Análisis de seguridad        |
| Mypy                   | Análisis estático de tipos   |
| GitHub Actions         | Integración continua         |
| Docker                 | Contenedorización            |
| Render                 | Despliegue en la nube        |
| Mermaid                | Diagramas y documentación    |

## Arquitectura del sistema

El proyecto utiliza una arquitectura modular en capas.

```mermaid
flowchart TD
    A[Usuario] --> B[Frontend]
    B --> C[API REST - FastAPI]
    C --> D[Services]
    D --> E[Repositories]
    E --> F[SQLAlchemy]
    F --> G[(PostgreSQL - Supabase)]
    D --> H[Asistente IA]
    H --> I[Gemini API]
```

## Estructura del proyecto

```text
gestion-turnos-nutricion/
├── .github/
│   └── workflows/
├── docs/
├── scripts/
├── skills/
├── src/
│   ├── ai/
│   ├── config/
│   ├── models/
│   ├── repository/
│   ├── routers/
│   ├── schemas/
│   ├── services/
│   ├── ui/
│   └── api.py
├── tests/
├── .env.example
├── .gitignore
├── .dockerignore
├── AGENT.md
├── Dockerfile
├── docker-compose.yml
├── render.yaml
├── pytest.ini
├── requirements.txt
├── requirements-dev.txt
└── README.md
```

## Roles del sistema

### Administrador

- Administración general del sistema.
- Registro de pacientes y profesionales.
- Gestión de especialidades y asignaciones.
- Consulta general de turnos, prestaciones y pagos.
- Acceso a informes globales.
- Consultas administrativas mediante inteligencia artificial.

### Profesional

- Consulta de pacientes asignados.
- Gestión de sus propios turnos.
- Registro de prestaciones y pagos autorizados.
- Consulta de sus propios informes.
- Acceso restringido a información mediante el asistente IA.

## Instalación local

### Requisitos

- Python 3.15.
- Git.
- PostgreSQL o una base de datos configurada en Supabase.
- API Key de Gemini.
- Docker Desktop (opcional para ejecución local).

### Crear entorno virtual

```bash
python -m venv .venv
```

Activar el entorno virtual desde Git Bash en Windows:

```bash
source .venv/Scripts/activate
```

### Instalar dependencias

```bash
python -m pip install -r requirements.txt
```

### Configurar variables de entorno

Crear un archivo .env utilizando .env.example como referencia.

```dotenv
DATABASE_URL=
SECRET_KEY=
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
GEMINI_API_KEY=
GEMINI_MODEL=gemini-3.5-flash-lite
```

Las credenciales deben configurarse de forma privada.

La base de datos debe contar con el esquema y las migraciones correspondientes disponibles en scripts/.

### Ejecutar la aplicación

```bash
python -m uvicorn src.api:app --reload
```

Acceder desde:

http://127.0.0.1:8000/login

## Ejecución mediante Docker

Construir e iniciar el contenedor:

```bash
docker compose up -d --build
```

Consultar el estado:

```bash
docker compose ps
```

Consultar los logs:

```bash
docker compose logs -f
```

Detener la aplicación:

```bash
docker compose down
```

## Inteligencia artificial

NutriGestión incorpora un asistente basado en Gemini mediante Function Calling.

El asistente permite consultar:

- Cantidad de turnos por estado.
- Cantidad de turnos por modalidad.
- Ingresos durante un período.
- Saldos pendientes de prestaciones.

Las consultas respetan los permisos del usuario autenticado.

El asistente no está autorizado para crear, modificar o eliminar registros ni realizar diagnósticos o recomendaciones clínicas.

## Seguridad

- Autenticación mediante JWT.
- Hashing de contraseñas mediante Argon2.
- Control de acceso basado en roles.
- Validación de datos mediante Pydantic.
- Restricción de acceso a registros de otros profesionales.
- Manejo centralizado de excepciones.
- Variables de entorno para credenciales.
- Borrado lógico de registros cuando corresponde.

## Testing automatizado

Instalar dependencias de desarrollo:

```bash
python -m pip install -r requirements-dev.txt
```

Ejecutar pruebas:

```bash
python -m pytest
```

Medir cobertura:

```bash
python -m pytest --cov=src --cov-report=term-missing --cov-fail-under=80
```

Análisis de seguridad:

```bash
python -m bandit -r src
```

Análisis estático de tipos:

```bash
python -m mypy src
```

## Integración continua

GitHub Actions automatiza los siguientes controles:

- Ejecución de pruebas automatizadas.
- Cobertura mínima del 80%.
- Análisis de seguridad mediante Bandit.
- Verificación de tipos mediante Mypy.

## Despliegue

La aplicación se encuentra desplegada en Render mediante Docker.

La base de datos PostgreSQL está alojada en Supabase y el asistente utiliza la API de Gemini.

## Documentación adicional

- [Arquitectura del sistema](docs/ARQUITECTURA.md)
- [Plan de base de datos](docs/PLAN_BASE_DATOS.md)
- [Plan de autenticación](docs/PLAN_LOGIN.md)
- [Reglas de negocio](docs/REGLAS_NEGOCIO.md)
- [Plan de integración IA](docs/PLAN_INTEGRACION_IA.md)
- [Despliegue en Render](docs/DESPLIEGUE_RENDER.md)
- [Bitácora de prompts](docs/BITACORA_PROMPTS.md)
- [Instrucciones del agente](AGENT.md)
- [Recuperación contextual](docs/RECUPERACION_CONTEXTUAL.md)
- [Plan de migraciones](docs/PLAN_MIGRACIONES.md)
- [Plan de hotfixes](docs/PLAN_HOTFIXES.md)
- [Diagrama Mermaid](docs/arquitectura.mmd)

## Metodología de desarrollo

El proyecto fue desarrollado de manera incremental, utilizando inteligencia artificial como herramienta de asistencia para la planificación, generación de código, revisión, documentación y testing.

Las implementaciones fueron revisadas y verificadas durante las distintas etapas del desarrollo.

## Autor

Alex Zalazar Duran

Proyecto integrador de desarrollo de software.
