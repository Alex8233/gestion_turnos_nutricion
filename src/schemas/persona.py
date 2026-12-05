from datetime import date, datetime

from pydantic import BaseModel, ConfigDict, Field, EmailStr


class PersonaBase(BaseModel):

    nombre: str = Field(min_length=1, max_length=100)

    apellido: str = Field(min_length=1, max_length=100)

    dni: str = Field(pattern=r"^[0-9]{8}$")

    fecha_nacimiento: date | None = None

    telefono: str | None = Field(
        default=None, max_length=30
    )

    email: EmailStr | None = None


class PersonaCreate(PersonaBase):
    pass


class PersonaUpdate(BaseModel):

    nombre: str | None = Field(
        default=None, min_length=1, max_length=100
    )

    apellido: str | None = Field(
        default=None, min_length=1, max_length=100
    )

    dni: str | None = Field(
        default=None, pattern=r"^[0-9]{8}$"
    )

    fecha_nacimiento: date | None = None

    telefono: str | None = Field(
        default=None, max_length=30
    )

    email: EmailStr | None = None


class PersonaResponse(PersonaBase):

    id_persona: int

    is_active: bool

    deleted_at: datetime | None = None

    model_config = ConfigDict(from_attributes=True)
