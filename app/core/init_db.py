from app.db.session import engine, Base
from app.models.user import User
from app.models.board import Board
from app.models.list import List

def create_tables():
    Base.metadata.create_all(bind=engine)
    print("Tablas creadas correctamente")