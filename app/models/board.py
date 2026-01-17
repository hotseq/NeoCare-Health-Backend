from sqlalchemy import Column, Integer, String, ForeignKey
from app.db.session import Base

class Board(Base):
    __tablename__ = "boards"

    id = Column(Integer, primary_key=True)
    title = Column(String, nullable=False)
    owner_id = Column(Integer, ForeignKey("users.id"))
