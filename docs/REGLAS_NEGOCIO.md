# Reglas de negocio

## 1. Personas

- Cada persona debe tener un identificador único.
- El DNI no puede estar duplicado.
- Una persona puede estar registrada como paciente,
  profesional o ambos.
- Los datos personales comunes se almacenan en la tabla persona.

## 2. Pacientes

- Todo paciente debe estar asociado a una persona.
- Un paciente puede tener múltiples turnos.
- Los pacientes inactivos no pueden reservar nuevos turnos.
- La eliminación de pacientes debe realizarse mediante baja lógica.

## 3. Profesionales

- Todo profesional debe estar asociado a una persona.
- La matrícula profesional debe ser única.
- Un profesional puede tener múltiples especialidades.
- Un profesional inactivo no puede recibir nuevos turnos.

## 4. Especialidades

- Una especialidad puede pertenecer a múltiples profesionales.
- Un profesional puede tener múltiples especialidades.
- No se deben duplicar las asociaciones entre profesionales
  y especialidades.

## 5. Tipos de consulta

- Cada tipo de consulta debe tener una duración positiva.
- El precio de la consulta no puede ser negativo.
- La modalidad puede ser presencial o virtual.

## 6. Turnos

- Todo turno debe estar asociado a un paciente,
  un profesional y un tipo de consulta.
- Un profesional no puede tener turnos superpuestos.
- No se pueden reservar turnos en fechas pasadas.
- Los estados posibles son:
  - Reservado.
  - Realizado.
  - Cancelado.
  - Ausente.

## 7. Prestaciones

- Una prestación debe estar asociada a un turno realizado.
- Un turno puede generar como máximo una prestación.
- El importe cobrado no puede ser negativo.

## 8. Pagos

- Todo pago debe estar asociado a una prestación.
- Una prestación puede tener múltiples pagos.
- El importe de cada pago debe ser mayor a cero.
- La suma de los pagos no debe superar el importe
  de la prestación.
- El saldo pendiente se calcula restando los pagos
  al importe de la prestación.

## 9. Usuarios y autenticación

- Cada usuario debe tener un correo electrónico único.
- Las contraseñas deben almacenarse mediante hashing seguro.
- La autenticación debe realizarse mediante JWT.
- Los endpoints privados requieren autenticación.
- Los usuarios inactivos no pueden iniciar sesión.

## 10. Baja lógica

- Los registros sujetos a baja lógica deben utilizar
  is_active y deleted_at.
- La baja lógica no elimina físicamente los registros.
- Los registros dados de baja pueden restaurarse.
- Las consultas habituales deben excluir los registros inactivos.

## 11. Inteligencia artificial

- El asistente debe respetar las reglas de negocio.
- No debe inventar información sobre pacientes o turnos.
- Las consultas deben respetar los permisos del usuario.
- No debe modificar registros sin autorización.
- No se deben enviar datos clínicos identificables
  a proveedores externos de inteligencia artificial.
