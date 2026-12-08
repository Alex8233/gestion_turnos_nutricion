---
name: backend-development
description: Desarrollar y modificar funcionalidades del backend de NutriGestión utilizando FastAPI, SQLAlchemy y Pydantic, respetando la arquitectura en capas.
---

# Desarrollo del backend

## Procedimiento

1. Revisar AGENT.md y docs/REGLAS_NEGOCIO.md.
2. Analizar los modelos y servicios existentes.
3. Identificar las capas que deben modificarse.
4. Planificar la implementación.
5. Implementar los cambios.
6. Incorporar pruebas automatizadas.
7. Actualizar la documentación.

## Reglas

- Utilizar anotaciones de tipos.
- Validar entradas mediante Pydantic.
- Centralizar las consultas en los repositorios.
- Centralizar las reglas de negocio en los servicios.
- Mantener los routers simples.
- Respetar los permisos de cada usuario.
- Utilizar Decimal para importes monetarios.
- Implementar commit y rollback cuando corresponda.
- Reutilizar las excepciones existentes.

## Verificación

Ejecutar:

```bash
python -m pytest
python -m mypy src
python -m bandit -r src
```

Informar los archivos modificados, las pruebas realizadas y los problemas pendientes.
