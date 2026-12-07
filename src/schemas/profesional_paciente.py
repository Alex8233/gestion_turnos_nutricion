from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field


class ProfesionalPacienteBase(BaseModel):

    id_profesional: int = Field(gt=0)
    id_paciente: int = Field(gt=0)


class ProfesionalPacienteCreate(ProfesionalPacienteBase):
    pass


class ProfesionalPacienteResponse(ProfesionalPacienteBase):

    fecha_asignacion: datetime

    model_config = ConfigDict(from_attributes=True)