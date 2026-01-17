from sqlalchemy import Column, Integer, ForeignKey, VARCHAR, DateTime, Text, String
from sqlalchemy.sql import func
from app.db.session import Base
from sqlalchemy.orm import relationship


class Card(Base):
    __tablename__ = "cards"

    id = Column(Integer, primary_key=True)

    board_id = Column(Integer, ForeignKey("boards.id"), nullable=False)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False)

    title = Column(VARCHAR(80), nullable=False)
    description = Column(Text, nullable=True)
    due_date = Column(DateTime, nullable=True)

    status = Column(String, default="To Do", nullable=False)

    created_at = Column(DateTime, server_default=func.now())
    updated_at = Column(DateTime, onupdate=func.now())

    order = Column(Integer, nullable=False, default=0) 

    worklogs = relationship("Worklog", back_populates="card", cascade="all, delete-orphan")
