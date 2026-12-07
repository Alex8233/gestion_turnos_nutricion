from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError
from sqlalchemy import select

from src.models.paciente import Paciente
from src.models.turno import Turno
from src.models.user import User

from src.repository.paciente_repository import PacienteRepository
from src.repository.persona_repository import PersonaRepository
from src.repository.profesional_repository import ProfesionalRepository
from src.repository.profesional_paciente_repository import ProfesionalPacienteRepository

from src.schemas.paciente import PacienteCreate

from src.services.base_service import BaseService
from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    PermissionDeniedError
)


class PacienteService(BaseService):

    def __init__(
        self,
        db: Session,
        current_user: User | None = None
    ):
        super().__init__(db)

        self.current_user = current_user
        self.repository = PacienteRepository(db)
        self.persona_repository = PersonaRepository(db)
        self.profesionales = ProfesionalRepository(db)
        self.asignaciones = ProfesionalPacienteRepository(db)

    def _profesional_autorizado(self) -> int | None:

        usuario = self.current_user

        if usuario is None or not usuario.is_active:
            raise PermissionDeniedError(
                "Se requiere un usuario activo"
            )

        if usuario.role == "admin":
            return None

        if (
            usuario.role != "profesional"
            or usuario.id_profesional is None
        ):
            raise PermissionDeniedError(
                "Usuario sin profesional asociado"
            )

        profesional = self.profesionales.get_by_id(
            usuario.id_profesional
        )

        if profesional is None:
            raise PermissionDeniedError(
                "Profesional inexistente o inactivo"
            )

        return usuario.id_profesional

    def _validar_admin(self) -> None:

        if self._profesional_autorizado() is not None:
            raise PermissionDeniedError(
                "Se requieren permisos de administrador"
            )

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[Paciente]:

        id_profesional = self._profesional_autorizado()

        if id_profesional is not None:
            return self.repository.get_by_profesional(
                id_profesional,
                skip,
                limit
            )

        return self.repository.get_all(skip, limit)

    def get_by_id(
        self,
        id_paciente: int
    ) -> Paciente:

        id_profesional = self._profesional_autorizado()

        if id_profesional is not None:
            if not self.asignaciones.existe_asignacion(
                id_profesional,
                id_paciente
            ):
                raise PermissionDeniedError(
                    "El paciente no esta asignado a este profesional"
                )

        paciente = self.repository.get_by_id(id_paciente)

        if paciente is None:
            raise NotFoundError("Paciente no encontrado")

        return paciente

    def create(
        self,
        data: PacienteCreate
    ) -> Paciente:

        self._validar_admin()

        persona = self.persona_repository.get_by_id(
            data.id_persona
        )

        if persona is None:
            raise NotFoundError("Persona no encontrada")

        existente = self.repository.get_by_persona(
            data.id_persona
        )

        if existente is not None:
            raise ConflictError(
                "La persona ya esta registrada como paciente"
            )

        try:
            paciente = self.repository.create(
                data.model_dump()
            )

            self.commit()
            self.db.refresh(paciente)

            return paciente

        except IntegrityError as error:
            self.db.rollback()

            raise ConflictError(
                "No se pudo crear el paciente"
            ) from error

        except Exception:
            self.db.rollback()
            raise

    def delete(
        self,
        id_paciente: int
    ) -> Paciente:

        self._validar_admin()

        try:
            paciente = self.get_by_id(id_paciente)

            stmt = select(Turno.id_turno).where(
                Turno.id_paciente == id_paciente,
                Turno.is_active.is_(True),
                Turno.estado == "Reservado"
            ).limit(1)

            turno = self.db.scalar(stmt)

            if turno is not None:
                raise ConflictError(
                    "El paciente tiene turnos reservados"
                )

            self.repository.soft_delete(paciente)

            self.commit()
            self.db.refresh(paciente)

            return paciente

        except Exception:
            self.db.rollback()
            raise

    def restore(
        self,
        id_paciente: int
    ) -> Paciente:

        self._validar_admin()

        try:
            paciente = self.repository.get_by_id(
                id_paciente,
                include_inactive=True
            )

            if paciente is None:
                raise NotFoundError(
                    "Paciente no encontrado"
                )

            if paciente.is_active:
                raise ConflictError(
                    "El paciente ya esta activo"
                )

            persona = self.persona_repository.get_by_id(
                paciente.id_persona
            )

            if persona is None:
                raise ConflictError(
                    "Primero debe restaurar la persona asociada"
                )

            self.repository.restore(paciente)

            self.commit()
            self.db.refresh(paciente)

            return paciente

        except Exception:
            self.db.rollback()
            raise