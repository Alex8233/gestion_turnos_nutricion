# Bitácora de prompts — NutriGestión

## 1. Objetivo

Documentar el uso de inteligencia artificial durante la planificación, desarrollo, testing, corrección de errores y despliegue del sistema NutriGestión.

Los prompts presentados son reconstrucciones representativas de las solicitudes realizadas durante el desarrollo.

## 2. Registro de prompts

### Prompt 01 — Planificación del proyecto

**Solicitud:** Planificar el desarrollo de un sistema de gestión de turnos y atención nutricional utilizando una arquitectura modular en capas.

**Resultado:** Definición de tecnologías, estructura de carpetas y etapas de desarrollo.

### Prompt 02 — Diseño de base de datos

**Solicitud:** Adaptar la base de datos del trabajo integrador anterior a PostgreSQL y Supabase.

**Resultado:** Implementación de tablas, relaciones, claves primarias, claves foráneas y restricciones.

### Prompt 03 — Modelos SQLAlchemy

**Solicitud:** Crear los modelos correspondientes a las entidades de la base de datos.

**Resultado:** Implementación de modelos ORM y relaciones entre entidades.

### Prompt 04 — Schemas Pydantic

**Solicitud:** Crear esquemas para validar los datos de entrada y salida de la API.

**Resultado:** Implementación de validaciones, campos obligatorios y restricciones de tipos.

### Prompt 05 — Repositorios

**Solicitud:** Implementar una capa de acceso a datos reutilizable.

**Resultado:** Creación de repositorios, consultas específicas, paginación, borrado lógico y restauración.

### Prompt 06 — Servicios y reglas de negocio

**Solicitud:** Implementar los servicios respetando las reglas de negocio del sistema.

**Resultado:** Validación de registros duplicados, relaciones, permisos, transacciones y manejo de excepciones.

### Prompt 07 — API REST

**Solicitud:** Crear los endpoints de FastAPI para las entidades del sistema.

**Resultado:** Implementación de routers, solicitudes HTTP y documentación Swagger.

### Prompt 08 — Autenticación

**Solicitud:** Implementar un sistema de inicio de sesión seguro mediante JWT.

**Resultado:** Hashing de contraseñas con Argon2, generación de tokens y validación de usuarios.

### Prompt 09 — Roles y permisos

**Solicitud:** Diferenciar los permisos de administrador y profesional.

**Resultado:** Restricción de acceso a pacientes, turnos, prestaciones, pagos e informes según el usuario autenticado.

### Prompt 10 — Gestión de turnos

**Solicitud:** Implementar reservas, reprogramaciones, cancelaciones y control de horarios.

**Resultado:** Validación de superposición de turnos, fechas, estados y disponibilidad profesional.

### Prompt 11 — Prestaciones y pagos

**Solicitud:** Implementar el módulo financiero del sistema.

**Resultado:** Registro de prestaciones, pagos parciales y totales, cálculo de saldos y control de importes.

### Prompt 12 — Informes

**Solicitud:** Generar informes estadísticos y financieros respetando los permisos de cada usuario.

**Resultado:** Consultas de turnos por estado, profesional y modalidad, ingresos y prestaciones con saldo pendiente.

### Prompt 13 — Frontend

**Solicitud:** Crear una interfaz web utilizando HTML, CSS y JavaScript.

**Resultado:** Implementación del login, panel principal, navegación y módulos administrativos.

### Prompt 14 — Corrección de permisos

**Solicitud:** Corregir los problemas de visualización de registros y funcionalidades según el rol del usuario.

**Resultado:** Revisión de la autenticación, identificación del usuario actual y verificación de los permisos.

### Prompt 15 — Integración con Gemini

**Solicitud:** Incorporar un asistente de inteligencia artificial para consultar información administrativa, estadística y financiera.

**Resultado:** Implementación de Gemini mediante Function Calling y herramientas de solo lectura.

### Prompt 16 — Corrección del modelo Gemini

**Problema:** El modelo gemini-2.5-flash-lite devolvía un error HTTP 404.

**Solicitud:** Identificar el problema y configurar un modelo disponible.

**Resultado:** Actualización a gemini-3.5-flash-lite y verificación de la conexión.

### Prompt 17 — Seguridad del asistente IA

**Solicitud:** Restringir el acceso del asistente a la información autorizada.

**Resultado:** Aplicación de permisos mediante ReporteService, herramientas autorizadas y restricciones sobre modificaciones de datos.

### Prompt 18 — Testing automatizado

**Solicitud:** Crear pruebas automatizadas para los servicios, repositorios y endpoints.

**Resultado:** Implementación de pruebas mediante Pytest, fixtures, mocks y TestClient.

### Prompt 19 — Cobertura de código

**Solicitud:** Medir la cobertura de las pruebas automatizadas y alcanzar un mínimo del 80%.

**Resultado:** Incorporación de Pytest-cov y configuración del umbral mínimo de cobertura.

### Prompt 20 — Análisis de seguridad

**Solicitud:** Analizar el código fuente mediante Bandit.

**Problema:** Bandit identificó token_type="bearer" como una posible contraseña escrita directamente en el código.

**Resultado:** Identificación y documentación del falso positivo B106.

### Prompt 21 — Análisis estático de tipos

**Solicitud:** Ejecutar Mypy y corregir los errores encontrados.

**Problema:** Se detectaron ocho errores de tipado en tres archivos.

**Resultado:** Corrección de base_repository.py, security.py y executor.py, conservando las reglas de negocio.

### Prompt 22 — Integración continua

**Solicitud:** Configurar GitHub Actions para ejecutar automáticamente los controles de calidad.

**Resultado:** Creación del workflow ci.yml con Pytest, cobertura mínima, Bandit y Mypy.

### Prompt 23 — Dependencia faltante

**Problema:** GitHub Actions no podía ejecutar las pruebas debido a la ausencia de email-validator.

**Solicitud:** Identificar y corregir la dependencia faltante.

**Resultado:** Incorporación de email-validator en requirements.txt y nueva ejecución de GitHub Actions.

### Prompt 24 — Docker

**Solicitud:** Configurar Docker para ejecutar NutriGestión en un contenedor.

**Resultado:** Creación de Dockerfile, .dockerignore y docker-compose.yml.

### Prompt 25 — Despliegue en Render

**Solicitud:** Publicar NutriGestión en Internet mediante Render.

**Resultado:** Configuración del servicio web, integración con GitHub y variables de entorno.

### Prompt 26 — Error de conexión con Supabase

**Problema:** Render devolvía HTTP 503 en /health y finalizaba el despliegue por tiempo de espera.

**Solicitud:** Identificar y solucionar el problema de conexión.

**Resultado:** Configuración de la conexión mediante Session Pooler de Supabase y actualización de DATABASE_URL en Render.

Se verificó posteriormente el funcionamiento de la aplicación publicada.

### Prompt 27 — Documentación técnica

**Solicitud:** Documentar la arquitectura, instalación, funcionamiento y despliegue del sistema.

**Resultado:** Elaboración de README.md, ARQUITECTURA.md, DESPLIEGUE_RENDER.md y render.yaml.

### Prompt 28 — Instrucciones para agentes

**Solicitud:** Actualizar AGENT.md con las convenciones, restricciones y metodología del proyecto.

**Resultado:** Documentación de instrucciones generales para agentes de inteligencia artificial.

### Prompt 29 — Skills

**Solicitud:** Crear instrucciones reutilizables para las principales áreas del proyecto.

**Resultado:** Definición de seis skills:

- backend-development
- database-management
- automated-testing
- security-review
- ai-integration
- deployment

## 3. Metodología de utilización de inteligencia artificial

Durante el desarrollo se utilizó inteligencia artificial como herramienta de asistencia para:

- Planificar las etapas del proyecto.
- Generar propuestas de código.
- Comprender errores de programación.
- Revisar reglas de negocio.
- Crear pruebas automatizadas.
- Analizar problemas de seguridad.
- Configurar herramientas de despliegue.
- Elaborar documentación técnica.

Las propuestas fueron revisadas, incorporadas y verificadas de manera incremental.

## 4. Validación humana

El código generado mediante inteligencia artificial fue sometido a revisiones y pruebas durante el desarrollo.

Se realizaron verificaciones mediante:

- Swagger.
- Interfaz web.
- Pytest.
- Bandit.
- Mypy.
- GitHub Actions.
- Docker.
- Render.

## 5. Seguridad y privacidad

No incorporar contraseñas, tokens, claves de API ni cadenas de conexión reales a esta bitácora.

Utilizar datos ficticios durante el desarrollo y las pruebas.

## 6. Conclusión

La inteligencia artificial permitió asistir en la planificación, implementación, resolución de errores y documentación del proyecto.

La validación humana y las pruebas automatizadas fueron necesarias para comprobar el funcionamiento de las soluciones propuestas.

## 7. Casos de refinamiento de prompts

Los siguientes casos representan situaciones reales del desarrollo en las que fue necesario revisar, corregir o refinar las propuestas generadas por inteligencia artificial.

### Caso 1 — Roles y permisos de usuarios

**Prompt inicial:**

Implementar un sistema de autenticación mediante JWT que permita iniciar sesión como administrador o profesional.

**Problema detectado:**

Durante las pruebas, el usuario administrador no podía visualizar todos los pacientes, profesionales, turnos, prestaciones, pagos e informes.

**Intervención humana:**

Se identificaron las funcionalidades que no aparecían en la interfaz y se proporcionó el código de autenticación y del dashboard para su revisión.

**Prompt refinado:**

Revisar la autenticación, el rol del usuario actual y las restricciones de acceso del frontend y backend. El administrador debe acceder a todos los registros y el profesional únicamente a los registros autorizados.

**Corrección realizada:**

- Verificación del usuario autenticado mediante /auth/me.
- Revisión del rol asignado.
- Revisión de los permisos del administrador.
- Comprobación de las restricciones de los profesionales.

**Resultado:**

Se verificó el acceso correcto según el rol del usuario.

**Aprendizaje:**

No es suficiente implementar autenticación. También es necesario verificar la autorización y realizar pruebas con diferentes roles.

---

### Caso 2 — Corrección de errores de tipado mediante Mypy

**Prompt inicial:**

Analizar el código fuente con Mypy y corregir los errores de tipado.

**Problema detectado:**

Mypy identificó ocho errores distribuidos en tres archivos:

- base_repository.py
- security.py
- executor.py

**Intervención humana:**

Se ejecutó Mypy y se proporcionaron los mensajes de error y el contenido de los archivos afectados.

**Prompt refinado:**

Corregir los errores de tipado sin modificar las reglas de negocio, desactivar las comprobaciones de Mypy ni utilizar excepciones de tipado innecesarias.

**Corrección realizada:**

- Acceso dinámico al atributo is_active mediante getattr.
- Validación de SECRET_KEY antes de utilizarla como string.
- Separación de variables para los diferentes resultados del asistente IA.
- Corrección posterior de un problema de indentación en auth_service.py.

**Resultado:**

Los controles de calidad fueron aprobados posteriormente mediante GitHub Actions.

**Aprendizaje:**

Un programa puede funcionar correctamente durante su ejecución y presentar errores de tipado estático. La revisión humana y las herramientas de análisis permiten mejorar la calidad del código.

---

### Caso 3 — Corrección del despliegue en Render

**Prompt inicial:**

Configurar Docker y desplegar NutriGestión en Render utilizando Supabase como base de datos externa.

**Problema detectado:**

El primer despliegue no finalizaba correctamente.

Los logs mostraban:

- HTTP 503 Service Unavailable en /health.
- Timed Out.

**Intervención humana:**

Se revisaron los logs de Render y se proporcionaron los mensajes de error a la inteligencia artificial.

**Prompt refinado:**

Analizar los errores del Health Check y verificar la conexión entre Render y Supabase, sin desactivar los controles de disponibilidad ni modificar innecesariamente el código.

**Corrección realizada:**

- Revisión de la conexión a PostgreSQL.
- Selección de Session Pooler en Supabase.
- Actualización de DATABASE_URL en Render.
- Ejecución de un nuevo despliegue.
- Verificación del inicio de sesión y funcionamiento de la aplicación.

**Resultado:**

NutriGestión quedó disponible mediante una URL pública y se verificó su funcionamiento.

**Aprendizaje:**

Una aplicación que funciona localmente puede presentar problemas de conectividad en producción. Es necesario analizar los logs y considerar las características del entorno de despliegue.

## 8. Evaluación del enfoque Human-in-the-Loop

Los tres casos demuestran que la inteligencia artificial funciona como herramienta de asistencia y no como sustituto del desarrollador.

El proceso de trabajo consistió en:

1. Solicitar una propuesta.
2. Revisar el resultado.
3. Implementar la solución.
4. Ejecutar pruebas.
5. Identificar errores.
6. Proporcionar información adicional.
7. Refinar la propuesta.
8. Verificar nuevamente el funcionamiento.

La intervención humana permitió detectar errores, ajustar las soluciones y comprobar que las implementaciones respetaran los requerimientos del proyecto.
