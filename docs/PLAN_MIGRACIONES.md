# Plan de migraciones de base de datos — NutriGestión

## 1. Objetivo

Documentar las modificaciones realizadas sobre la estructura de la base de datos PostgreSQL durante el desarrollo de NutriGestión, manteniendo la integridad de los datos existentes y el control de versiones.

## 2. Tecnologías utilizadas

- PostgreSQL.
- Supabase.
- SQLAlchemy 2.0.
- Psycopg 3.
- Git y GitHub.
- Scripts SQL versionados.

## 3. Estructura de scripts

| Archivo    | Responsabilidad                         |
| ---------- | --------------------------------------- |
| schema.sql | Creación de la estructura inicial       |
| seed.sql   | Incorporación de datos de prueba        |
| V001.sql   | Incorporación de roles y permisos       |
| V002.sql   | Asignación de pacientes a profesionales |

## 4. Migración V001 — Roles y permisos

### Objetivo

Diferenciar los usuarios administradores de los profesionales y establecer una relación entre las cuentas de usuario y los profesionales registrados.

### Modificaciones realizadas

- Incorporar la columna role en la tabla users.
- Incorporar la columna id_profesional.
- Establecer profesional como rol predeterminado.
- Incorporar una restricción CHECK para los roles permitidos.
- Incorporar una clave foránea hacia profesionales.
- Incorporar una restricción UNIQUE sobre id_profesional.
- Asignar el rol administrador al usuario de prueba correspondiente.

### Restricciones incorporadas

| Restricción          | Función                                                 |
| -------------------- | ------------------------------------------------------- |
| chk_users_role       | Permitir únicamente los roles admin y profesional       |
| fk_users_profesional | Garantizar la integridad referencial                    |
| uq_users_profesional | Evitar múltiples cuentas asociadas al mismo profesional |

### Archivos relacionados

- scripts/V001.sql
- src/models/user.py
- src/schemas/user.py
- src/services/user_service.py
- src/services/auth_service.py
- src/config/dependencies.py

### Resultado

El sistema permite diferenciar los permisos de administrador y profesional, restringiendo las operaciones según el usuario autenticado.

## 5. Migración V002 — Asignación de pacientes

### Objetivo

Establecer una relación entre profesionales y pacientes para controlar el acceso a la información.

### Modificaciones realizadas

- Crear la tabla profesional_paciente.
- Incorporar id_profesional.
- Incorporar id_paciente.
- Incorporar fecha_asignacion.
- Definir una clave primaria compuesta.
- Incorporar claves foráneas.
- Crear un índice sobre id_paciente.
- Habilitar Row Level Security.
- Recuperar asignaciones existentes a partir de turnos activos reservados o realizados.

### Estructura de la tabla

| Campo            | Tipo        | Restricción             |
| ---------------- | ----------- | ----------------------- |
| id_profesional   | INTEGER     | PK y FK                 |
| id_paciente      | INTEGER     | PK y FK                 |
| fecha_asignacion | TIMESTAMPTZ | NOT NULL, DEFAULT NOW() |

### Cardinalidad

La relación entre profesionales y pacientes es de muchos a muchos.

Un profesional puede tener varios pacientes asignados y un paciente puede estar asignado a diferentes profesionales.

### Migración de datos existentes

Se recuperan las combinaciones únicas de profesionales y pacientes desde la tabla turnos.

Se consideran únicamente:

- Turnos activos.
- Turnos reservados.
- Turnos realizados.

La instrucción ON CONFLICT DO NOTHING evita insertar asignaciones duplicadas.

### Archivos relacionados

- scripts/V002.sql
- src/repository/profesional_paciente_repository.py
- src/services/profesional_paciente_service.py
- src/routers/profesional_paciente_router.py
- src/services/paciente_service.py
- src/services/turno_service.py

### Resultado

El sistema permite administrar las asignaciones de pacientes y restringir el acceso de cada profesional a los registros autorizados.

## 6. Diagrama de las modificaciones

```mermaid
erDiagram
    USERS }o--o| PROFESIONALES : asociado
    PROFESIONALES ||--o{ PROFESIONAL_PACIENTE : asigna
    PACIENTES ||--o{ PROFESIONAL_PACIENTE : pertenece

    USERS {
        integer id_user PK
        varchar role
        integer id_profesional FK
    }

    PROFESIONALES {
        integer id_profesional PK
    }

    PACIENTES {
        integer id_paciente PK
    }

    PROFESIONAL_PACIENTE {
        integer id_profesional PK, FK
        integer id_paciente PK, FK
        timestamptz fecha_asignacion
    }
```

## 7. Procedimiento de ejecución

Para una base de datos nueva que todavía no contiene estas modificaciones:

1. Crear una copia de seguridad cuando existan datos.
2. Revisar el estado actual del esquema.
3. Ejecutar schema.sql si la estructura inicial no existe.
4. Comprobar qué migraciones ya están incorporadas.
5. Ejecutar V001.sql si sus modificaciones no existen.
6. Verificar las columnas y restricciones de users.
7. Ejecutar V002.sql si profesional_paciente no existe.
8. Verificar la tabla y las asignaciones recuperadas.
9. Actualizar los modelos y servicios de la aplicación.
10. Ejecutar las pruebas correspondientes.
11. Verificar el funcionamiento de los endpoints.

No ejecutar nuevamente migraciones que ya fueron aplicadas.

Utilizar seed.sql únicamente en entornos de prueba cuando corresponda.

## 8. Verificación de las migraciones

Consultar las columnas incorporadas a users:

```sql
SELECT column_name, data_type
FROM information_schema.columns
WHERE table_schema = 'public'
AND table_name = 'users'
AND column_name IN ('role', 'id_profesional');
```

Consultar las restricciones:

```sql
SELECT constraint_name, constraint_type
FROM information_schema.table_constraints
WHERE table_schema = 'public'
AND table_name = 'users';
```

Verificar la tabla de asignaciones:

```sql
SELECT COUNT(*) AS cantidad_asignaciones
FROM profesional_paciente;
```

Verificar las asignaciones duplicadas:

```sql
SELECT id_profesional, id_paciente, COUNT(*)
FROM profesional_paciente
GROUP BY id_profesional, id_paciente
HAVING COUNT(*) > 1;
```

La última consulta no debe devolver registros.

## 9. Seguridad e integridad

- Utilizar transacciones para las modificaciones estructurales.
- Verificar las claves primarias y foráneas.
- Mantener las restricciones de integridad.
- Evitar modificaciones destructivas.
- No almacenar credenciales en los scripts.
- Realizar copias de seguridad antes de cambios importantes.
- Aplicar los controles de autorización en el backend.

## 10. Plan de reversión

Ante un error durante una transacción, utilizar ROLLBACK antes de confirmar los cambios.

Si la migración ya fue confirmada, evaluar el impacto y preparar un script de reversión específico.

No eliminar columnas, tablas ni registros sin verificar previamente las dependencias y realizar una copia de seguridad.

## 11. Control de calidad

Después de aplicar una migración, ejecutar:

```bash
python -m pytest --cov=src --cov-report=term-missing --cov-fail-under=80
python -m bandit -r src
python -m mypy src
```

Verificar especialmente:

- Autenticación.
- Roles y permisos.
- Asignaciones de pacientes.
- Gestión de turnos.
- Integridad referencial.
- Acceso a registros autorizados.

## 12. Futuras migraciones

Las próximas modificaciones deberán registrarse mediante scripts numerados:

- V003.sql
- V004.sql
- V005.sql

Cada migración deberá contar con una descripción, un objetivo, instrucciones de ejecución, verificaciones y un procedimiento de reversión cuando corresponda.

## 13. Conclusión

Las migraciones permitieron ampliar progresivamente la base de datos original, incorporando autenticación, autorización y asignaciones entre profesionales y pacientes.

El versionado de los scripts SQL facilita la documentación, el mantenimiento y la reproducción de los cambios estructurales del sistema.
