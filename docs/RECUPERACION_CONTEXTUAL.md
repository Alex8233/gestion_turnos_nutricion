## 10. Evidencia de recuperación contextual

### Fuente consultada

docs/REGLAS_NEGOCIO.md

### Prompt utilizado

Utilizando exclusivamente las reglas documentadas en
docs/REGLAS_NEGOCIO.md, identificar las validaciones necesarias
para gestionar turnos, prestaciones y pagos.

Indicar qué reglas deben implementarse en los servicios y
cuáles deben comprobarse mediante pruebas automatizadas.

No inventar reglas adicionales.

### Resultado obtenido

| Módulo       | Regla recuperada                   | Servicio responsable |
| ------------ | ---------------------------------- | -------------------- |
| Turnos       | Paciente activo                    | TurnoService         |
| Turnos       | Profesional activo                 | TurnoService         |
| Turnos       | Evitar superposición de horarios   | TurnoService         |
| Turnos       | Impedir reservas en fechas pasadas | TurnoService         |
| Prestaciones | Turno realizado                    | PrestacionService    |
| Prestaciones | Una prestación por turno           | PrestacionService    |
| Prestaciones | Importe no negativo                | PrestacionService    |
| Pagos        | Importe positivo                   | PagoService          |
| Pagos        | No superar el saldo pendiente      | PagoService          |
| Pagos        | Prestación existente               | PagoService          |

### Ejemplo de validación

Datos de prueba:

- Importe de la prestación: $15000.
- Total pagado: $6000.
- Saldo pendiente: $9000.

Resultados esperados:

- Pago de $5000: aceptado.
- Pago de $9000: aceptado.
- Pago de $10000: rechazado.
- Pago de $0: rechazado.
- Pago negativo: rechazado.

### Pruebas relacionadas

- tests/test_turno_service.py
- tests/test_prestacion_service.py
- tests/test_pago_service.py

### Evaluación

La inteligencia artificial recuperó las reglas de negocio
del documento proporcionado y las relacionó con los
servicios y las pruebas automatizadas del proyecto.

La demostración utiliza recuperación contextual manual
de documentación Markdown.

Los resultados constituyen una propuesta de validación
que debe contrastarse con el código y las pruebas existentes.

No se incorporaron nuevas reglas de negocio ni se modificaron
los registros de la base de datos.
