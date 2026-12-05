from sqlalchemy import select

from src.config.database import SessionLocal

from src.models import (
    Persona,
    Paciente,
    Profesional,
    Especialidad,
    TipoConsulta,
    ProfesionalEspecialidad,
    Turno,
    Prestacion,
    Pago,
    User
)

modelos = [
    Persona,
    Paciente,
    Profesional,
    Especialidad,
    TipoConsulta,
    ProfesionalEspecialidad,
    Turno,
    Prestacion,
    Pago,
    User
]

with SessionLocal() as db:

    for modelo in modelos:

        try:
            db.execute(select(modelo).limit(1))

            print(f"OK: {modelo.__tablename__}")

        except Exception as error:
            db.rollback()

            print(f"ERROR: {modelo.__tablename__}")
            print(error)
