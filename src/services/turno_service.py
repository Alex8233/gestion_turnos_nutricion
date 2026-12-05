from datetime import datetime, timedelta

from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

from src.models.turno import Turno
from src.models.profesional import Profesional

from src.repository.turno_repository import TurnoRepository
from src.repository.paciente_repository import PacienteRepository
from src.repository.profesional_repository import ProfesionalRepository
from src.repository.tipo_consulta_repository import TipoConsultaRepository

from src.schemas.turno import (
    TurnoCreate,
    TurnoEstadoUpdate
)

from src.services.base_service import BaseService
from src.services.exceptions import (
    NotFoundError,
    ConflictError,
    ValidationError
)


class TurnoService(BaseService):

    def __init__(self, db: Session):
        super().__init__(db)

        self.repository = TurnoRepository(db)
        self.pacientes = PacienteRepository(db)
        self.profesionales = ProfesionalRepository(db)
        self.tipos_consulta = TipoConsultaRepository(db)

    def get_all(
        self,
        skip: int = 0,
        limit: int = 100
    ) -> list[Turno]:

        return self.repository.get_all(skip, limit)

    def get_by_id(self, id_turno: int) -> Turno:

        turno = self.repository.get_by_id(id_turno)

        if turno is None:
            raise NotFoundError(
                "Turno no encontrado"
            )

        return turno

    def create(self, data: TurnoCreate) -> Turno:

        try:

            paciente = self.pacientes.get_by_id(
                data.id_paciente
            )

            if paciente is None:
                raise NotFoundError(
                    "Paciente inexistente o inactivo"
                )

            stmt = select(Profesional).where(
                Profesional.id_profesional == data.id_profesional,
                Profesional.is_active.is_(True)
            ).with_for_update()

            profesional = self.db.scalar(stmt)

            if profesional is None:
                raise NotFoundError(
                    "Profesional inexistente o inactivo"
                )

            consulta = self.tipos_consulta.get_by_id(
                data.id_tipo_consulta
            )

            if consulta is None:
                raise NotFoundError(
                    "Tipo de consulta inexistente o inactivo"
                )

            inicio = datetime.combine(
                data.fecha,
                data.hora
            )

            ahora_argentina = (
                datetime.utcnow() - timedelta(hours=3)
            )

            if inicio <= ahora_argentina:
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
                data.id_profesional,
                data.fecha
            )

            for turno in reservados:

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

    def cambiar_estado(
        self,
        id_turno: int,
        data: TurnoEstadoUpdate
    ) -> Turno:

        try:

            stmt = select(Turno).where(
                Turno.id_turno == id_turno,
                Turno.is_active.is_(True)
            ).with_for_update()

            turno = self.db.scalar(stmt)

            if turno is None:
                raise NotFoundError(
                    "Turno no encontrado"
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

            ahora_argentina = (
                datetime.utcnow() - timedelta(hours=3)
            )

            if (
                data.estado in ("Realizado", "Ausente")
                and inicio > ahora_argentina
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