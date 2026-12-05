import os

from dotenv import load_dotenv
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, DeclarativeBase

# Carga las variables del archivo .env
load_dotenv()

# Obtiene la cadena de conexión
DATABASE_URL = os.getenv("DATABASE_URL")

# Comprueba que exista la variable de entorno
if not DATABASE_URL:
    raise RuntimeError("DATABASE_URL no está configurada")

# Crea el motor de conexión con PostgreSQL
engine = create_engine(
    DATABASE_URL,
    pool_pre_ping=True,
    connect_args={"sslmode": "require"}
)