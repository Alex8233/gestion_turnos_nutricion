from sqlalchemy import text
from src.config.database import engine

try:
    with engine.connect() as connection:
        result = connection.execute(text("SELECT 1"))

        print("Conexión exitosa con Supabase")
        print("Resultado:", result.scalar())

except Exception as error:
    print("Error de conexión:", error)