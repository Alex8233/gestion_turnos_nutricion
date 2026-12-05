from datetime import datetime

from pydantic import BaseModel, ConfigDict, Field

from src.schemas.persona import PersonaResponse


class ProfesionalBase(BaseModel):

    id_persona: int = Field(gt=0)

    matricula: str = Field(
        min_length=1, max_length=30
    )


class ProfesionalCreate(ProfesionalBase):
    pass


class ProfesionalUpdate(BaseModel):

    matricula: str | None = Field(
        default=None, min_length=1, max_length=30
    )


class ProfesionalResponse(ProfesionalBase):

    id_profesional: int

    is_active: bool

    deleted_at: datetime | None = None

    persona: PersonaResponse

    model_config = ConfigDict(from_attributes=True)