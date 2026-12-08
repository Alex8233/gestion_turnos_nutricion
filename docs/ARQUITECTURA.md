# Arquitectura de NutriGestión

## 1. Introducción

NutriGestión es una aplicación web destinada a la gestión de turnos y atención nutricional.

El sistema utiliza una arquitectura modular en capas, que permite separar responsabilidades, facilitar el mantenimiento, mejorar la seguridad y realizar pruebas automatizadas.

## 2. Tecnologías utilizadas

| Tecnología             | Responsabilidad                      |
| ---------------------- | ------------------------------------ |
| Python                 | Lenguaje de programación             |
| FastAPI                | Backend y API REST                   |
| SQLAlchemy             | ORM y acceso a datos                 |
| Pydantic               | Validación y serialización           |
| PostgreSQL             | Base de datos relacional             |
| Supabase               | Alojamiento de la base de datos      |
| HTML, CSS y JavaScript | Interfaz de usuario                  |
| JWT                    | Autenticación                        |
| Argon2                 | Hashing de contraseñas               |
| Gemini                 | Asistente de inteligencia artificial |
| Pytest                 | Pruebas automatizadas                |
| Bandit                 | Análisis de seguridad                |
| Mypy                   | Análisis estático de tipos           |
| GitHub Actions         | Integración continua                 |
| Docker                 | Contenedorización                    |
| Render                 | Despliegue en la nube                |

## 3. Arquitectura en capas

### 3.1. Config

Contiene la configuración de la base de datos, seguridad, autenticación, dependencias y manejo de errores.

### 3.2. Models

Define las entidades de la base de datos mediante SQLAlchemy.

Representa las tablas, atributos, claves primarias, claves foráneas y relaciones.

### 3.3. Schemas

Define los esquemas de entrada y salida mediante Pydantic.

Permite validar los datos recibidos y controlar la información devuelta por la API.

### 3.4. Repository

Centraliza el acceso a la base de datos.

Implementa consultas, creación de registros, actualización, paginación, borrado lógico y restauración.

### 3.5. Services

Contiene las reglas de negocio del sistema.

Valida permisos, disponibilidad de turnos, asignaciones, estados, importes y saldos pendientes.

También administra las transacciones mediante commit y rollback.

### 3.6. Routers

Define los endpoints de la API REST.

Recibe las solicitudes HTTP, valida los datos mediante los schemas y delega las operaciones a los servicios.

### 3.7. UI

Contiene la interfaz de usuario desarrollada mediante HTML, CSS y JavaScript.

Permite interactuar con la API desde el navegador.

### 3.8. AI

Contiene la integración con Gemini mediante Function Calling.

Permite realizar consultas administrativas, estadísticas y financieras utilizando herramientas autorizadas.

El asistente no puede modificar ni eliminar registros.

## 4. Diagrama de arquitectura

```mermaid
flowchart TD
    U[Usuario] --> UI[Interfaz web]
    UI -->|HTTP y JSON| R[Routers FastAPI]
    R --> SC[Schemas Pydantic]
    R --> S[Services]
    S --> RE[Repositories]
    RE --> M[Models SQLAlchemy]
    M --> DB[(PostgreSQL - Supabase)]
    R --> C[Autenticacion y permisos JWT]
    S --> AI[Asistente IA]
    AI --> G[Gemini API]
    AI --> RS[ReporteService]
    RS --> RE
```

## 5. Flujo de una solicitud HTTP

Ejemplo: creación de un turno.

1. El usuario completa el formulario.
2. JavaScript envía una solicitud POST a la API.
3. El router recibe la solicitud.
4. Pydantic valida los datos.
5. Se verifica la autenticación del usuario.
6. TurnoService comprueba las reglas de negocio.
7. TurnoRepository registra el turno.
8. SQLAlchemy ejecuta las operaciones sobre PostgreSQL.
9. El servicio confirma la transacción.
10. FastAPI devuelve la respuesta.
11. La interfaz muestra el resultado.

```mermaid
sequenceDiagram
    actor Usuario
    participant UI as Interfaz web
    participant API as TurnoRouter
    participant S as TurnoService
    participant R as TurnoRepository
    participant DB as PostgreSQL

    Usuario->>UI: Completar formulario
    UI->>API: POST /turnos
    API->>API: Validar datos y autenticacion
    API->>S: Crear turno
    S->>S: Validar reglas de negocio
    S->>R: Registrar turno
    R->>DB: INSERT y flush
    DB-->>R: Registro generado
    R-->>S: Turno
    S->>DB: Commit
    S-->>API: Turno creado
    API-->>UI: HTTP 201
    UI-->>Usuario: Confirmacion
```

## 6. Módulos funcionales

- Autenticación y usuarios.
- Personas.
- Pacientes.
- Profesionales.
- Especialidades.
- Tipos de consulta.
- Asignaciones de pacientes y especialidades.
- Turnos.
- Prestaciones.
- Pagos.
- Reportes.
- Asistente de inteligencia artificial.

## 7. Seguridad

El sistema implementa:

- Autenticación mediante JWT.
- Hashing de contraseñas mediante Argon2.
- Control de acceso basado en roles.
- Validación de datos de entrada.
- Variables de entorno para las credenciales.
- Restricciones de acceso a los registros de otros profesionales.
- Manejo centralizado de excepciones.
- Borrado lógico y restauración cuando corresponde.
- Herramientas de inteligencia artificial de solo lectura.

## 8. Roles y permisos

### Administrador

Puede administrar los registros generales del sistema y consultar información estadística y financiera de todos los profesionales.

### Profesional

Puede acceder a sus pacientes asignados, turnos, prestaciones, pagos e informes autorizados.

Las restricciones se aplican en el backend y no únicamente en la interfaz de usuario.

## 9. Calidad del software

Se utilizan las siguientes herramientas:

- Pytest para pruebas automatizadas.
- Pytest-cov para medir la cobertura.
- Bandit para detectar posibles vulnerabilidades.
- Mypy para verificar el tipado estático.
- GitHub Actions para automatizar los controles.

El objetivo establecido es alcanzar una cobertura mínima del 80%.

## 10. Despliegue

La aplicación se ejecuta mediante Docker y se encuentra desplegada en Render.

La base de datos PostgreSQL se encuentra alojada en Supabase.

El asistente de inteligencia artificial utiliza la API de Gemini.

La aplicación puede actualizarse automáticamente mediante cambios enviados a GitHub.

## 11. Beneficios de la arquitectura

- Separación de responsabilidades.
- Facilidad de mantenimiento.
- Reutilización del código.
- Mayor facilidad para realizar pruebas.
- Control centralizado de las reglas de negocio.
- Independencia entre la interfaz y el acceso a datos.
- Posibilidad de incorporar nuevas funcionalidades.
