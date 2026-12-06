from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from src.models.persona import Persona
from src.repository.persona_repository import PersonaRepository
from src.schemas.persona import PersonaCreate, PersonaUpdate
from src.services.base_service import BaseService
from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError
)


class PersonaService(BaseService):

    def __init__(self, db: Session):
        super().__init__(db)
        self.repository = PersonaRepository(db)

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[Persona]:

        return self.repository.get_all(skip, limit)

    def get_by_id(self, id_persona: int) -> Persona:

        persona = self.repository.get_by_id(id_persona)

        if persona is None:
            raise NotFoundError("Persona no encontrada")

        return persona

    def create(self, data: PersonaCreate) -> Persona:

        existente = self.repository.get_by_dni(data.dni)

        if existente is not None:
            raise ConflictError("El DNI ya esta registrado")

        try:
            persona = self.repository.create(
                data.model_dump()
            )

            self.commit()
            self.db.refresh(persona)

            return persona

        except IntegrityError as error:
            self.db.rollback()
            raise ConflictError(
                "No se pudo registrar la persona"
            ) from error

    def update(
        self,
        id_persona: int,
        data: PersonaUpdate
    ) -> Persona:

        persona = self.get_by_id(id_persona)

        cambios = data.model_dump(exclude_unset=True)

        for campo in ("nombre", "apellido", "dni"):
            if campo in cambios and cambios[campo] is None:
                raise ValidationError(
                    f"El campo {campo} no puede ser nulo"
                )

        if "dni" in cambios:

            existente = self.repository.get_by_dni(
                cambios["dni"]
            )

            if (
                existente is not None
                and existente.id_persona != id_persona
            ):
                raise ConflictError("El DNI ya esta registrado")

        try:
            persona = self.repository.update(
                persona,
                cambios
            )

            self.commit()
            self.db.refresh(persona)

            return persona

        except IntegrityError as error:
            self.db.rollback()
            raise ConflictError(
                "No se pudo actualizar la persona"
            ) from error

    def delete(self, id_persona: int) -> Persona:

        persona = self.get_by_id(id_persona)

        persona = self.repository.soft_delete(persona)

        self.commit()
        self.db.refresh(persona)

        return persona

    def restore(self, id_persona: int) -> Persona:

        persona = self.repository.get_by_id(
            id_persona,
            include_inactive=True
        )

        if persona is None:
            raise NotFoundError("Persona no encontrada")

        if persona.is_active:
            raise ConflictError("La persona ya se encuentra activa")

        persona = self.repository.restore(persona)

        self.commit()
        self.db.refresh(persona)

        return persona