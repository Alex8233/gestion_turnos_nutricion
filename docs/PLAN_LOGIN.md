# Plan de implementación de autenticación

## Objetivo

Implementar un sistema seguro de registro e inicio de sesión.

## Tecnologías

- FastAPI.
- SQLAlchemy 2.0.
- Pydantic v2.
- JWT.
- pwdlib con Argon2.

## Plan de implementación

1. Crear la tabla users.
2. Crear el modelo User de SQLAlchemy.
3. Crear los schemas de Pydantic.
4. Implementar el repositorio de usuarios.
5. Implementar el hashing de contraseñas.
6. Implementar la generación de tokens JWT.
7. Implementar la validación de tokens.
8. Crear el servicio de autenticación.
9. Crear el endpoint de registro.
10. Crear el endpoint de login.
11. Proteger los endpoints privados.
12. Implementar la interfaz de inicio de sesión.
13. Realizar pruebas automatizadas.

## Criterios de aceptación

- Un usuario puede registrarse.
- No se permiten correos duplicados.
- Las contraseñas no se almacenan en texto plano.
- Un usuario puede iniciar sesión con credenciales válidas.
- Las credenciales incorrectas son rechazadas.
- Los usuarios inactivos no pueden iniciar sesión.
- Los endpoints privados requieren un token válido.
