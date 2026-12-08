---
name: security-review
description: Revisar la seguridad, autenticación JWT, autorización, credenciales y calidad del código de NutriGestión mediante Bandit y Mypy.
---

# Revisión de seguridad

## Procedimiento

1. Revisar AGENT.md.
2. Analizar los mecanismos de autenticación.
3. Verificar las restricciones de acceso.
4. Revisar el manejo de credenciales.
5. Ejecutar Bandit.
6. Ejecutar Mypy.
7. Analizar y corregir los problemas.
8. Ejecutar las pruebas de regresión.

## Controles de seguridad

- Almacenar contraseñas mediante Argon2.
- Validar la firma y expiración de JWT.
- Verificar usuarios activos.
- Aplicar permisos en el backend.
- Restringir el acceso a registros de otros profesionales.
- Evitar credenciales escritas directamente en el código.
- Mantener .env fuera de GitHub.
- Evitar consultas SQL arbitrarias.
- No registrar información sensible en logs.
- Documentar los falsos positivos de Bandit.

## Comandos

```bash
python -m bandit -r src
python -m mypy src
python -m pytest
```

## Resultado esperado

Informar los problemas encontrados, su gravedad, los cambios propuestos y los resultados de las verificaciones.

No desactivar controles de seguridad sin justificación técnica.
