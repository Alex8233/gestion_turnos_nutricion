from src.config.database import SessionLocal

from src.services.persona_service import PersonaService
from src.services.paciente_service import PacienteService
from src.services.profesional_service import ProfesionalService
from src.services.especialidad_service import EspecialidadService
from src.services.tipo_consulta_service import TipoConsultaService
from src.services.profesional_especialidad_service import ProfesionalEspecialidadService
from src.services.turno_service import TurnoService
from src.services.prestacion_service import PrestacionService
from src.services.pago_service import PagoService


def main():

    with SessionLocal() as db:

        servicios = {
            "Personas": PersonaService(db),
            "Pacientes": PacienteService(db),
            "Profesionales": ProfesionalService(db),
            "Especialidades": EspecialidadService(db),
            "Tipos de consulta": TipoConsultaService(db),
            "Profesional especialidad": ProfesionalEspecialidadService(db),
            "Turnos": TurnoService(db),
            "Prestaciones": PrestacionService(db),
            "Pagos": PagoService(db)
        }

        for nombre, servicio in servicios.items():

            registros = servicio.get_all()

            print(f"{nombre}: {len(registros)}")

        print("\nPruebas especificas")

        prestaciones = PrestacionService(db).get_all(
            limit=1
        )

        if prestaciones:

            id_prestacion = prestaciones[0].id_prestacion

            saldo = PagoService(db).get_saldo(
                id_prestacion
            )

            print(
                f"Saldo prestacion {id_prestacion}: ${saldo}"
            )

        else:
            print("No hay prestaciones registradas")


if __name__ == "__main__":
    main()