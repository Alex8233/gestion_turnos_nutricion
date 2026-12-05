from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from src.models.tipo_consulta import TipoConsulta
from src.repository.tipo_consulta_repository import TipoConsultaRepository
from src.schemas.tipo_consulta import (
    TipoConsultaCreate,
    TipoConsultaUpdate
)
from src.services.base_service import BaseService
from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError
)


class TipoConsultaService(BaseService):

    def __init__(self, db: Session):
        super().__init__(db)
        self.repository = TipoConsultaRepository(db)

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[TipoConsulta]:

        return self.repository.get_all(skip, limit)

    def get_by_id(
        self,
        id_tipo_consulta: int
    ) -> TipoConsulta:

        consulta = self.repository.get_by_id(
            id_tipo_consulta
        )

        if consulta is None:
            raise NotFoundError(
                "Tipo de consulta no encontrado"
            )

        return consulta

    def create(
        self,
        data: TipoConsultaCreate
    ) -> TipoConsulta:

        existente = self.repository.get_by_nombre_modalidad(
            data.nombre,
            data.modalidad
        )

        if existente is not None:
            raise ConflictError(
                "El tipo de consulta ya existe"
            )

        try:
            consulta = self.repository.create(
                data.model_dump()
            )

            self.commit()
            self.db.refresh(consulta)

            return consulta

        except IntegrityError as error:
            self.db.rollback()
            raise ConflictError(
                "No se pudo crear el tipo de consulta"
            ) from error

    def update(
        self,
        id_tipo_consulta: int,
        data: TipoConsultaUpdate
    ) -> TipoConsulta:

        consulta = self.get_by_id(id_tipo_consulta)

        cambios = data.model_dump(exclude_unset=True)

        for campo, valor in cambios.items():

            if valor is None:
                raise ValidationError(
                    f"El campo {campo} no puede ser nulo"
                )

        nombre = cambios.get("nombre", consulta.nombre)

        modalidad = cambios.get(
            "modalidad",
            consulta.modalidad
        )

        existente = self.repository.get_by_nombre_modalidad(
            nombre,
            modalidad
        )

        if (
            existente is not None
            and existente.id_tipo_consulta != id_tipo_consulta
        ):
            raise ConflictError(
                "El tipo de consulta ya existe"
            )

        try:
            consulta = self.repository.update(
                consulta,
                cambios
            )

            self.commit()
            self.db.refresh(consulta)

            return consulta

        except IntegrityError as error:
            self.db.rollback()
            raise ConflictError(
                "No se pudo actualizar la consulta"
            ) from error