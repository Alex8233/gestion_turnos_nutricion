from pathlib import Path

ruta = Path("src/services/turno_service.py")
codigo = ruta.read_text(encoding="utf-8")


def reemplazar(anterior, nuevo, cantidad=1):
    global codigo

    if codigo.count(anterior) != cantidad:
        raise RuntimeError(
            f"No se encontro la coincidencia esperada: {anterior}"
        )

    codigo = codigo.replace(anterior, nuevo)


reemplazar(
    "from src.models.turno import Turno",
    """from src.models.turno import Turno
from src.models.user import User
from src.services.exceptions import PermissionDeniedError"""
)

reemplazar(
    "def __init__(self, db: Session):",
    """def __init__(
        self,
        db: Session,
        current_user: User | None = None
    ):"""
)

reemplazar(
    "super().__init__(db)",
    """super().__init__(db)
        self.current_user = current_user"""
)

reemplazar(
    "    def get_all(",
    """    def _profesional_autorizado(self) -> int | None:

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

    def get_all("""
)

reemplazar(
    "return self.repository.get_all(skip, limit)",
    """id_profesional = self._profesional_autorizado()

        if id_profesional is not None:
            return self.repository.get_by_profesional(
                id_profesional, skip, limit
            )

        return self.repository.get_all(skip, limit)"""
)

reemplazar(
    '        return turno\n\n    def _ahora_argentina',
    """        self._validar_propietario(
            turno.id_profesional
        )

        return turno

    def _ahora_argentina"""
)

reemplazar(
    '        return turno\n\n    def _validar_disponibilidad',
    """        self._validar_propietario(
            turno.id_profesional
        )

        return turno

    def _validar_disponibilidad"""
)

reemplazar(
    """    def create(self, data: TurnoCreate) -> Turno:

        try:""",
    """    def create(self, data: TurnoCreate) -> Turno:

        try:

            self._validar_propietario(
                data.id_profesional
            )"""
)

reemplazar(
    """            id_tipo_consulta = cambios.get(""",
    """            self._validar_propietario(
                id_profesional
            )

            id_tipo_consulta = cambios.get("""
)

compile(codigo, str(ruta), "exec")

ruta.write_text(codigo, encoding="utf-8")

print("Permisos del servicio de turnos actualizados")