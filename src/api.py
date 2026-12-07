from pathlib import Path

from fastapi import FastAPI, Depends, HTTPException
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from src.routers.asistente_router import router as asistente_router
from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from src.config.database import get_db
from src.config.error_handlers import register_error_handlers

from src.routers.auth_router import router as auth_router
from src.routers.persona_router import router as persona_router
from src.routers.paciente_router import router as paciente_router
from src.routers.profesional_router import router as profesional_router
from src.routers.especialidad_router import router as especialidad_router
from src.routers.tipo_consulta_router import router as tipo_consulta_router
from src.routers.profesional_especialidad_router import (
    router as profesional_especialidad_router
)
from src.routers.profesional_paciente_router import (
    router as profesional_paciente_router
)
from src.routers.turno_router import router as turno_router
from src.routers.prestacion_router import router as prestacion_router
from src.routers.pago_router import router as pago_router
from src.routers.reportes_router import router as reportes_router


app = FastAPI(
    title="Sistema de Gestion de Turnos Nutricionales",
    description="Gestion de turnos y atencion nutricional asistido por IA",
    version="1.0.0"
)


register_error_handlers(app)


# Configuracion de la interfaz web

UI_DIR = Path(__file__).resolve().parent / "ui"

app.mount(
    "/static",
    StaticFiles(directory=UI_DIR),
    name="static"
)


# Registro de routers

app.include_router(auth_router)
app.include_router(persona_router)
app.include_router(paciente_router)
app.include_router(profesional_router)
app.include_router(especialidad_router)
app.include_router(tipo_consulta_router)
app.include_router(profesional_especialidad_router)
app.include_router(profesional_paciente_router)
app.include_router(turno_router)
app.include_router(prestacion_router)
app.include_router(pago_router)
app.include_router(reportes_router)
app.include_router(asistente_router)


@app.get("/")
def inicio():
    return {
        "mensaje": "API de gestion nutricional",
        "version": "1.0.0"
    }


# Rutas de la interfaz web

@app.get("/login", include_in_schema=False)
def pagina_login():
    return FileResponse(UI_DIR / "login.html")


@app.get("/dashboard", include_in_schema=False)
def pagina_dashboard():
    return FileResponse(UI_DIR / "index.html")


# Verificacion del estado del sistema

@app.get("/health")
def health_check(db: Session = Depends(get_db)):

    try:
        db.execute(text("SELECT 1"))

        return {
            "status": "ok",
            "database": "connected"
        }

    except SQLAlchemyError:
        raise HTTPException(
            status_code=503,
            detail="Base de datos no disponible"
        )