from dotenv import load_dotenv
import os

load_dotenv()

# BASE DE DATOS
DATABASE_URL = os.getenv("DATABASE_URL",
                         "postgresql+psycopg2://postgres:Postgres123@localhost:5432/neocare")

# JWT Y SEGURIDAD
SECRET_KEY = os.getenv("SECRET_KEY")
ALGORITHM = os.getenv("ALGORITHM")
ACCESS_TOKEN_EXPIRE_MINUTES = int(os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", 30))
DEBUG = os.getenv("DEBUG") == "True"

if not DATABASE_URL:
    raise ValueError("No se encontró DATABASE_URL.")