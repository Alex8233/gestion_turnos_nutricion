from datetime import date

from pydantic import BaseModel, ConfigDict, Field


class ProfesionalEspecialidadBase(BaseModel):

    id_profesional: int = Field(gt=0)

    id_especialidad: int = Field(gt=0)

    fecha_acreditacion: date


class ProfesionalEspecialidadCreate(
    ProfesionalEspecialidadBase
):
    pass


class ProfesionalEspecialidadResponse(
    ProfesionalEspecialidadBase
):

    model_config = ConfigDict(from_attributes=True)
