from sqlalchemy import create_engine # type: ignore
from sqlalchemy.orm import sessionmaker, declarative_base # type: ignore
from app.core.config import DATABASE_URL

#print("DATABASE_URL:", DATABASE_URL)

engine = create_engine(DATABASE_URL, echo=True,connect_args={"options": "-c client_encoding=utf8"} )

SessionLocal = sessionmaker(
    autocommit=False,
    autoflush=False,
    bind=engine
)

Base = declarative_base()


# ✅ FUNCIÓN QUE FALTABA
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()

