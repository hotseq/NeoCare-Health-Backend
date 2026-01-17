from sqlalchemy import Column, Integer, String, ForeignKey
from app.db.session import Base

class List(Base):
    __tablename__ = "lists"

    id = Column(Integer, primary_key=True)
    title = Column(String)
    board_id = Column(Integer, ForeignKey("boards.id"))
    