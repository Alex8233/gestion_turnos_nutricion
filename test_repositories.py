from src.config.database import SessionLocal

from src.repository import (
    PersonaRepository,
    PacienteRepository,
    ProfesionalRepository,
    EspecialidadRepository,
    TipoConsultaRepository,
    ProfesionalEspecialidadRepository,
    TurnoRepository,
    PrestacionRepository,
    PagoRepository,
    UserRepository
)


with SessionLocal() as db:

    repositories = [
        PersonaRepository(db),
        PacienteRepository(db),
        ProfesionalRepository(db),
        EspecialidadRepository(db),
        TipoConsultaRepository(db),
        ProfesionalEspecialidadRepository(db),
        TurnoRepository(db),
        PrestacionRepository(db),
        PagoRepository(db),
        UserRepository(db)
    ]

    for repo in repositories:

        registros = repo.get_all()

        print(
            f"{repo.model.__tablename__}: "
            f"{len(registros)} registros"
        )

    print("\nPruebas especificas")

    turnos = TurnoRepository(db)

    print(
        "Turnos realizados:",
        len(turnos.get_by_estado("Realizado"))
    )

    print(
        "Turnos reservados:",
        len(turnos.get_by_estado("Reservado"))
    )

    pagos = PagoRepository(db)

    print(
        "Total pagado prestacion 1:",
        pagos.get_total_pagado(1)
    )