---
name: database-management
description: Diseñar, revisar y modificar modelos, relaciones, consultas SQL y migraciones de PostgreSQL en NutriGestión.
---

# Gestión de base de datos

## Procedimiento

1. Revisar docs/PLAN_BASE_DATOS.md.
2. Revisar scripts/schema.sql y las migraciones existentes.
3. Analizar los modelos de SQLAlchemy.
4. Identificar las relaciones y restricciones afectadas.
5. Proponer los cambios necesarios.
6. Solicitar aprobación antes de realizar cambios estructurales.
7. Crear una migración SQL cuando corresponda.
8. Actualizar modelos, schemas y repositorios.
9. Ejecutar las pruebas correspondientes.

## Reglas

- Respetar la integridad referencial.
- Mantener claves primarias y foráneas.
- Evitar registros duplicados.
- Implementar borrado lógico cuando corresponda.
- Utilizar consultas parametrizadas.
- No ejecutar operaciones destructivas sin autorización.
- No modificar datos reales durante las pruebas.
- No exponer credenciales de Supabase.
- Utilizar Session Pooler para la conexión desde Render.

## Resultado esperado

Entregar los cambios SQL, los archivos afectados, las validaciones realizadas y las instrucciones de migración.
