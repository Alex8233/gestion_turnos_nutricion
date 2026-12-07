from datetime import datetime, timedelta, timezone

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from src.models.turno import Turno
from src.models.user import User
from src.services.exceptions import PermissionDeniedError
from src.models.profesional import Profesional

from src.repository.turno_repository import TurnoRepository
from src.repository.profesional_paciente_repository import ProfesionalPacienteRepository
from src.repository.paciente_repository import PacienteRepository
from src.repository.profesional_repository import ProfesionalRepository
from src.repository.tipo_consulta_repository import TipoConsultaRepository

from src.schemas.turno import (
    TurnoCreate,
    TurnoUpdate,
    TurnoEstadoUpdate
)

from src.services.base_service import BaseService
from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError
)


class TurnoService(BaseService):

    def __init__(
        self,
        db: Session,
        current_user: User | None = None
    ):
        super().__init__(db)
        self.current_user = current_user

        self.repository = TurnoRepository(db)
        self.pacientes = PacienteRepository(db)
        self.profesionales = ProfesionalRepository(db)
        self.tipos_consulta = TipoConsultaRepository(db)
        self.asignaciones = ProfesionalPacienteRepository(db)

    def _profesional_autorizado(self) -> int | None:

        usuario = self.current_user

        if usuario is None:
            raise PermissionDeniedError(
                "Se requiere un usuario autenticado"
            )

        if not usuario.is_active:
            raise PermissionDeniedError(
                "Usuario inactivo"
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

    def _validar_propietario(
        self,
        id_profesional: int
    ) -> None:

        autorizado = self._profesional_autorizado()

        if autorizado is not None and autorizado != id_profesional:
            raise PermissionDeniedError(
                "No tiene permisos sobre este turno"
            )

    def _validar_asignacion(
        self, id_profesional: int, id_paciente: int
    ) -> None:
        autorizado = self._profesional_autorizado()
        if autorizado is None:
            return
        if autorizado != id_profesional or not self.asignaciones.existe_asignacion(
            id_profesional, id_paciente
        ):
            raise PermissionDeniedError(
                "El paciente no esta asignado a este profesional"
            )

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[Turno]:

        id_profesional = self._profesional_autorizado()

        if id_profesional is not None:
            return self.repository.get_by_profesional(
                id_profesional, skip, limit
            )

        return self.repository.get_all(skip, limit)

    def get_by_id(self, id_turno: int) -> Turno:

        turno = self.repository.get_by_id(id_turno)

        if turno is None:
            raise NotFoundError("Turno no encontrado")

        self._validar_propietario(
            turno.id_profesional
        )

        return turno

    def _ahora_argentina(self) -> datetime:

        return datetime.now(
            timezone(timedelta(hours=-3))
        ).replace(tzinfo=None)

    def _obtener_turno_bloqueado(
        self,
        id_turno: int,
        include_inactive: bool = False
    ) -> Turno:

        stmt = select(Turno).where(
            Turno.id_turno == id_turno
        )

        if not include_inactive:
            stmt = stmt.where(
                Turno.is_active.is_(True)
            )

        turno = self.db.scalar(
            stmt.with_for_update()
        )

        if turno is None:
            raise NotFoundError("Turno no encontrado")

        self._validar_propietario(
            turno.id_profesional
        )

        return turno

    def _validar_disponibilidad(
        self,
        id_profesional,
        id_tipo_consulta,
        fecha,
        hora,
        excluir_turno=None
    ) -> None:

        stmt = select(Profesional).where(
            Profesional.id_profesional == id_profesional,
            Profesional.is_active.is_(True)
        ).with_for_update()

        profesional = self.db.scalar(stmt)

        if profesional is None:
            raise NotFoundError(
                "Profesional inexistente o inactivo"
            )

        consulta = self.tipos_consulta.get_by_id(
            id_tipo_consulta
        )

        if consulta is None:
            raise NotFoundError(
                "Tipo de consulta inexistente o inactivo"
            )

        if hora.tzinfo is not None:
            raise ValidationError(
                "La hora debe expresarse en horario local"
            )

        inicio = datetime.combine(fecha, hora)

        if inicio <= self._ahora_argentina():
            raise ValidationError(
                "No se pueden reservar turnos en el pasado"
            )

        fin = inicio + timedelta(
            minutes=consulta.duracion_minutos
        )

        if fin.date() != inicio.date():
            raise ValidationError(
                "El turno debe finalizar el mismo dia"
            )

        reservados = self.repository.get_reservados_por_fecha(
            id_profesional,
            fecha
        )

        for turno in reservados:

            if turno.id_turno == excluir_turno:
                continue

            inicio_existente = datetime.combine(
                turno.fecha,
                turno.hora
            )

            fin_existente = inicio_existente + timedelta(
                minutes=turno.tipo_consulta.duracion_minutos
            )

            if (
                inicio < fin_existente
                and fin > inicio_existente
            ):
                raise ConflictError(
                    "El profesional no tiene disponibilidad"
                )

    def create(self, data: TurnoCreate) -> Turno:

        try:

            self._validar_propietario(
                data.id_profesional
            )

            self._validar_asignacion(
                data.id_profesional, data.id_paciente
            )

            paciente = self.pacientes.get_by_id(
                data.id_paciente
            )

            if paciente is None:
                raise NotFoundError(
                    "Paciente inexistente o inactivo"
                )

            self._validar_disponibilidad(
                data.id_profesional,
                data.id_tipo_consulta,
                data.fecha,
                data.hora
            )

            datos = data.model_dump()
            datos["estado"] = "Reservado"

            turno = self.repository.create(datos)

            self.commit()
            self.db.refresh(turno)

            return turno

        except IntegrityError as error:
            self.db.rollback()
            raise ConflictError(
                "No se pudo reservar el turno"
            ) from error

        except Exception:
            self.db.rollback()
            raise

    def update(
        self,
        id_turno: int,
        data: TurnoUpdate
    ) -> Turno:

        try:

            turno = self._obtener_turno_bloqueado(
                id_turno
            )

            if turno.estado != "Reservado":
                raise ConflictError(
                    "Solo se pueden reprogramar turnos reservados"
                )

            paciente = self.pacientes.get_by_id(
                turno.id_paciente
            )

            if paciente is None:
                raise ConflictError(
                    "El paciente se encuentra inactivo"
                )

            cambios = data.model_dump(
                exclude_unset=True
            )

            for campo, valor in cambios.items():

                if valor is None:
                    raise ValidationError(
                        f"El campo {campo} no puede ser nulo"
                    )

            fecha = cambios.get(
                "fecha", turno.fecha
            )

            hora = cambios.get(
                "hora", turno.hora
            )

            id_profesional = cambios.get(
                "id_profesional",
                turno.id_profesional
            )

            self._validar_propietario(
                id_profesional
            )

            self._validar_asignacion(
                id_profesional, turno.id_paciente
            )

            id_tipo_consulta = cambios.get(
                "id_tipo_consulta",
                turno.id_tipo_consulta
            )

            self._validar_disponibilidad(
                id_profesional,
                id_tipo_consulta,
                fecha,
                hora,
                excluir_turno=id_turno
            )

            turno = self.repository.update(
                turno,
                cambios
            )

            self.commit()
            self.db.refresh(turno)

            return turno

        except IntegrityError as error:
            self.db.rollback()
            raise ConflictError(
                "No se pudo reprogramar el turno"
            ) from error

        except Exception:
            self.db.rollback()
            raise

    def cambiar_estado(
        self,
        id_turno: int,
        data: TurnoEstadoUpdate
    ) -> Turno:

        try:

            turno = self._obtener_turno_bloqueado(
                id_turno
            )

            if turno.estado != "Reservado":
                raise ConflictError(
                    "El turno ya posee un estado final"
                )

            if data.estado not in (
                "Realizado",
                "Cancelado",
                "Ausente"
            ):
                raise ValidationError(
                    "Cambio de estado no permitido"
                )

            inicio = datetime.combine(
                turno.fecha,
                turno.hora
            )

            if (
                data.estado in ("Realizado", "Ausente")
                and inicio > self._ahora_argentina()
            ):
                raise ValidationError(
                    "El turno todavia no ha comenzado"
                )

            turno = self.repository.update(
                turno,
                {"estado": data.estado}
            )

            self.commit()
            self.db.refresh(turno)

            return turno

        except Exception:
            self.db.rollback()
            raise

    def delete(self, id_turno: int) -> Turno:

        try:

            turno = self._obtener_turno_bloqueado(
                id_turno
            )

            if turno.estado not in (
                "Cancelado",
                "Ausente"
            ):
                raise ConflictError(
                    "Solo se pueden eliminar turnos cancelados o ausentes"
                )

            self.repository.soft_delete(turno)

            self.commit()
            self.db.refresh(turno)

            return turno

        except Exception:
            self.db.rollback()
            raise

    def restore(self, id_turno: int) -> Turno:

        try:

            turno = self._obtener_turno_bloqueado(
                id_turno,
                include_inactive=True
            )

            if turno.is_active:
                raise ConflictError(
                    "El turno ya esta activo"
                )

            if turno.estado not in (
                "Cancelado",
                "Ausente"
            ):
                raise ConflictError(
                    "No se puede restaurar un turno con este estado"
                )

            self.repository.restore(turno)

            self.commit()
            self.db.refresh(turno)

            return turno

        except Exception:
            self.db.rollback()
            raise
