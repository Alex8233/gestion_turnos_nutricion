# Plan de correcciones y redespliegue — NutriGestión

## 1. Objetivo

Establecer un procedimiento para identificar, corregir,
validar y desplegar errores detectados en producción,
minimizando el impacto sobre los usuarios y los datos.

## 2. Clasificación de incidentes

| Prioridad | Descripción                                 | Ejemplo                           |
| --------- | ------------------------------------------- | --------------------------------- |
| Crítica   | Sistema no disponible o riesgo de seguridad | Fallo de autenticación            |
| Alta      | Funcionalidad principal afectada            | Imposibilidad de registrar turnos |
| Media     | Funcionalidad secundaria afectada           | Error en informes                 |
| Baja      | Problemas visuales o menores                | Error de presentación             |

## 3. Procedimiento de corrección

1. Identificar el problema.
2. Revisar los logs de Render.
3. Reproducir el error en el entorno local.
4. Identificar la causa.
5. Crear una rama hotfix.
6. Implementar la corrección.
7. Incorporar una prueba de regresión.
8. Ejecutar los controles de calidad.
9. Integrar la corrección a main.
10. Verificar el nuevo despliegue.

## 4. Crear una rama de corrección

```bash
git checkout main
git pull origin main
git checkout -b hotfix/descripcion-del-error
```

## 5. Validar la corrección

```bash
python -m pytest --cov=src --cov-report=term-missing --cov-fail-under=80
python -m bandit -r src
python -m mypy src
```

No integrar cambios que incumplan los controles de calidad.

## 6. Registrar los cambios

```bash
git add src/ tests/
git commit -m "fix: descripcion de la correccion"
git push -u origin hotfix/descripcion-del-error
```

Crear un Pull Request hacia main y verificar GitHub Actions
antes de integrar los cambios.

## 7. Redespliegue

Una vez integrada la corrección en main, Render realizará
automáticamente un nuevo despliegue.

Si el despliegue automático no se inicia, utilizar la opción
Manual Deploy desde el panel de Render.

## 8. Verificación posterior

Comprobar:

- Estado Live en Render.
- Respuesta HTTP 200 en /health.
- Conexión con Supabase.
- Inicio de sesión.
- Funcionamiento del módulo corregido.
- Permisos de administrador y profesional.
- Ausencia de nuevos errores en los logs.

## 9. Plan de rollback

Si una corrección introduce un nuevo error:

1. Identificar el último despliegue estable.
2. Revertir el commit problemático mediante git revert.
3. Ejecutar nuevamente los controles de calidad.
4. Subir la reversión a GitHub.
5. Verificar el redespliegue en Render.

Si existen modificaciones en la base de datos, evaluar
una migración de reversión antes de modificar su estructura.

No eliminar datos ni restaurar copias de seguridad
sin evaluar previamente el impacto.

## 10. Caso real durante el desarrollo

### Incidente

El primer despliegue en Render devolvía HTTP 503
en el endpoint /health y finalizaba con Timed Out.

### Corrección

Se modificó la conexión a Supabase utilizando Session Pooler,
compatible con IPv4.

### Redespliegue

Se actualizó DATABASE_URL en Render y se inició
un nuevo despliegue.

### Resultado

Se verificó el acceso y funcionamiento de NutriGestión.

## 11. Documentación de incidentes

Registrar para cada incidente:

- Fecha.
- Descripción del problema.
- Prioridad.
- Causa identificada.
- Solución aplicada.
- Archivos modificados.
- Pruebas realizadas.
- Resultado del redespliegue.
