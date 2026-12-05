from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from src.schemas.persona import PersonaResponse


class PacienteBase(BaseModel):

    id_persona: int = Field(gt=0)


class PacienteCreate(PacienteBase):
    pass


class PacienteResponse(PacienteBase):

    id_paciente: int

    is_active: bool

    deleted_at: datetime | None = None

    persona: PersonaResponse

    model_config = ConfigDict(from_attributes=True)
