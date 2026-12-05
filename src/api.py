from fastapi import FastAPI, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session
from sqlalchemy.exc import SQLAlchemyError

from src.config.database import get_db
from src.config.error_handlers import register_error_handlers
from src.routers.auth_router import router as auth_router


app = FastAPI(
    title="Sistema de Gestion de Turnos Nutricionales",
    description="Gestion de turnos y atencion nutricional asistido por IA",
    version="1.0.0"
)


register_error_handlers(app)

app.include_router(auth_router)


@app.get("/")
def inicio():
    return {
        "mensaje": "API de gestion nutricional",
        "version": "1.0.0"
    }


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