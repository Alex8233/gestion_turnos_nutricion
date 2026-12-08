---
name: deployment
description: Configurar, verificar y solucionar problemas de Docker, GitHub Actions y despliegue de NutriGestión en Render.
---

# Despliegue de NutriGestión

## Archivos principales

- Dockerfile
- .dockerignore
- docker-compose.yml
- render.yaml
- requirements.txt
- requirements-dev.txt
- .github/workflows/ci.yml

## Procedimiento

1. Revisar docs/DESPLIEGUE_RENDER.md.
2. Verificar las dependencias.
3. Ejecutar Pytest, Bandit y Mypy.
4. Construir la imagen Docker.
5. Verificar el funcionamiento local.
6. Revisar las variables de entorno.
7. Realizar un commit descriptivo.
8. Verificar GitHub Actions.
9. Comprobar el despliegue en Render.
10. Verificar el Health Check.

## Comandos locales

```bash
docker compose up -d --build
docker compose ps
docker compose logs -f
```

## Verificación

```bash
curl http://127.0.0.1:8000/health
```

## Reglas

- No incorporar credenciales a la imagen Docker.
- No publicar el archivo .env.
- Ejecutar el contenedor sin privilegios de administrador.
- Utilizar el puerto asignado por Render.
- Mantener Supabase como base de datos externa.
- Utilizar Session Pooler desde Render.
- No desactivar el Health Check para ocultar errores.
- Revisar los logs antes de modificar configuraciones.

## Aplicación publicada

https://nutrigestion.onrender.com/login

## Resultado esperado

Confirmar el estado del despliegue, la conexión a PostgreSQL y el funcionamiento de la aplicación.

Informar cualquier error pendiente sin afirmar que el despliegue fue exitoso si no se verificó.
