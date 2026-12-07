from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from src.models.tipo_consulta import TipoConsulta
from src.models.turno import Turno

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

        tipo = self.repository.get_by_id(id_tipo_consulta)

        if tipo is None:
            raise NotFoundError(
                "Tipo de consulta no encontrado"
            )

        return tipo

    def create(
        self,
        data: TipoConsultaCreate
    ) -> TipoConsulta:

        try:
            existente = self.repository.get_by_nombre_modalidad(
                data.nombre,
                data.modalidad
            )

            if existente is not None:
                raise ConflictError(
                    "El tipo de consulta ya existe"
                )

            tipo = self.repository.create(
                data.model_dump()
            )

            self.commit()
            self.db.refresh(tipo)

            return tipo

        except IntegrityError as error:
            self.db.rollback()
            raise ConflictError(
                "No se pudo crear el tipo de consulta"
            ) from error

        except Exception:
            self.db.rollback()
            raise

    def update(
        self,
        id_tipo_consulta: int,
        data: TipoConsultaUpdate
    ) -> TipoConsulta:

        try:
            tipo = self.get_by_id(id_tipo_consulta)

            cambios = data.model_dump(exclude_unset=True)

            for campo, valor in cambios.items():
                if valor is None:
                    raise ValidationError(
                        f"El campo {campo} no puede ser nulo"
                    )

            nombre = cambios.get("nombre", tipo.nombre)
            modalidad = cambios.get(
                "modalidad",
                tipo.modalidad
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

            tipo = self.repository.update(
                tipo,
                cambios
            )

            self.commit()
            self.db.refresh(tipo)

            return tipo

        except IntegrityError as error:
            self.db.rollback()
            raise ConflictError(
                "No se pudo actualizar el tipo de consulta"
            ) from error

        except Exception:
            self.db.rollback()
            raise

    def delete(
        self,
        id_tipo_consulta: int
    ) -> TipoConsulta:

        try:
            tipo = self.get_by_id(id_tipo_consulta)

            stmt = (
                select(Turno.id_turno)
                .where(
                    Turno.id_tipo_consulta == id_tipo_consulta,
                    Turno.is_active.is_(True),
                    Turno.estado == "Reservado"
                )
                .limit(1)
            )

            if self.db.scalar(stmt) is not None:
                raise ConflictError(
                    "El tipo de consulta tiene turnos reservados"
                )

            self.repository.soft_delete(tipo)

            self.commit()
            self.db.refresh(tipo)

            return tipo

        except Exception:
            self.db.rollback()
            raise

    def restore(
        self,
        id_tipo_consulta: int
    ) -> TipoConsulta:

        try:
            tipo = self.repository.get_by_id(
                id_tipo_consulta,
                include_inactive=True
            )

            if tipo is None:
                raise NotFoundError(
                    "Tipo de consulta no encontrado"
                )

            if tipo.is_active:
                raise ConflictError(
                    "El tipo de consulta ya esta activo"
                )

            self.repository.restore(tipo)

            self.commit()
            self.db.refresh(tipo)

            return tipo

        except Exception:
            self.db.rollback()
            raise