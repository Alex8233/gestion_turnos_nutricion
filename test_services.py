from src.config.database import SessionLocal

from src.services.persona_service import PersonaService
from src.services.paciente_service import PacienteService
from src.services.profesional_service import ProfesionalService
from src.services.especialidad_service import EspecialidadService
from src.services.tipo_consulta_service import TipoConsultaService
from src.services.profesional_especialidad_service import ProfesionalEspecialidadService
from src.services.turno_service import TurnoService


def main():

    with SessionLocal() as db:

        servicios = {
            "Personas": PersonaService(db),
            "Pacientes": PacienteService(db),
            "Profesionales": ProfesionalService(db),
            "Especialidades": EspecialidadService(db),
            "Tipos de consulta": TipoConsultaService(db),
            "Profesional especialidad": ProfesionalEspecialidadService(db),
            "Turnos": TurnoService(db)
        }

        for nombre, servicio in servicios.items():

            registros = servicio.get_all()

            print(f"{nombre}: {len(registros)}")


if __name__ == "__main__":
    main()