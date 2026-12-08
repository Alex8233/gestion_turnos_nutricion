---
name: automated-testing
description: Crear, ejecutar y revisar pruebas automatizadas de servicios, repositorios, seguridad, endpoints e inteligencia artificial mediante Pytest.
---

# Testing automatizado

## Procedimiento

1. Revisar el código que se desea probar.
2. Revisar las fixtures existentes en tests/conftest.py.
3. Identificar casos exitosos y casos de error.
4. Crear pruebas unitarias.
5. Utilizar mocks para dependencias externas.
6. Ejecutar las pruebas.
7. Analizar los errores y la cobertura.
8. Corregir los problemas identificados.

## Casos prioritarios

- Validación de datos.
- Autenticación y autorización.
- Permisos de administrador y profesional.
- Registros inexistentes.
- Registros duplicados.
- Superposición de turnos.
- Transiciones de estado.
- Prestaciones y pagos.
- Commit y rollback.
- Manejo de excepciones.
- Herramientas autorizadas de Gemini.

## Restricciones

- No utilizar la base de datos real.
- No consumir consultas reales de Gemini.
- No utilizar credenciales privadas.
- No modificar las reglas de negocio únicamente para aprobar una prueba.
- No ocultar pruebas fallidas.

## Verificación

```bash
python -m pytest --cov=src --cov-report=term-missing --cov-fail-under=80
```

Informar la cantidad de pruebas aprobadas, fallidas y el porcentaje real de cobertura.
