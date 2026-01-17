from datetime import date as DateType, datetime, date
from typing import Optional
from pydantic import BaseModel, Field

class WorklogCreate(BaseModel):
    card_id : int
    date: date
    hours: float = Field(gt=0)
    note: Optional[str] = Field(default=None, max_length=200)

class WorklogUpdate(BaseModel):
    date: Optional[DateType] = None
    hours: Optional[float] = Field(default=None, gt=0)
    note: Optional[str] = Field(default=None, max_length=200)

class WorklogOut(BaseModel):
    id: int
    card_id: int
    user_id: int
    date: date
    hours: float
    note: Optional[str] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True
