# Plan de implementación de la base de datos

## Objetivo

Adaptar la base de datos de gestión de turnos y atención
nutricional de MySQL a PostgreSQL utilizando Supabase.

## Tecnologías

- PostgreSQL.
- Supabase.
- SQLAlchemy 2.0.
- Psycopg 3.

## Entidades

1. persona
2. pacientes
3. profesionales
4. especialidades
5. profesional_especialidad
6. tipos_consulta
7. turnos
8. prestaciones
9. pagos
10. users

## Plan de implementación

1. Revisar el script original de MySQL.
2. Adaptar los tipos de datos a PostgreSQL.
3. Mantener las claves primarias y foráneas.
4. Incorporar la tabla users.
5. Incorporar los campos de baja lógica.
6. Definir restricciones de integridad.
7. Crear el script schema.sql.
8. Ejecutar el script en Supabase.
9. Verificar las tablas y relaciones.
10. Crear los modelos mediante SQLAlchemy.
11. Incorporar datos ficticios de prueba.
12. Realizar pruebas de integración.

## Criterios de aceptación

- La conexión con Supabase funciona correctamente.
- Las tablas se crean sin errores.
- Las relaciones respetan el modelo original.
- Las restricciones de integridad funcionan.
- Se pueden realizar operaciones CRUD.
- Se pueden realizar bajas lógicas y restauraciones.
- Las credenciales no se almacenan en el repositorio.
