from src.config.database import SessionLocal

from src.services.persona_service import PersonaService
from src.services.paciente_service import PacienteService
from src.services.profesional_service import ProfesionalService
from src.services.especialidad_service import EspecialidadService


def main():

    with SessionLocal() as db:

        personas = PersonaService(db)
        pacientes = PacienteService(db)
        profesionales = ProfesionalService(db)
        especialidades = EspecialidadService(db)

        print("Personas:", len(personas.get_all()))
        print("Pacientes:", len(pacientes.get_all()))
        print("Profesionales:", len(profesionales.get_all()))
        print("Especialidades:", len(especialidades.get_all()))


if __name__ == "__main__":
    main()