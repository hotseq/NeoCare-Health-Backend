from pydantic import BaseModel, Field, field_validator
from datetime import datetime, timezone
from typing import Optional


#Schema para la creación de tarjeta
class CardBase(BaseModel):
    #campos que el cliente debe completar
    #titulo tiene que ser obligatorio
    title: str = Field(..., max_length=80)

    #campos opcionales
    description: Optional[str] = None
    due_date : Optional[datetime] = None
    order: Optional[int] = 0 

    #validación de due_date (si existe)
    @field_validator('due_date')
    @classmethod
    def validate_due_date(cls, v):
        if v is not None:
        # Asegurarnos de que v tenga zona horaria
            now = datetime.now(timezone.utc)
            if v.tzinfo is None:
                v = v.replace(tzinfo=timezone.utc)
                # datetime actual en UTC    
            elif v < now:
                raise ValueError('La fecha límite no puede ser una fecha pasada.')
        return v
    
#Schema para la creación de tarjeta
class CardCreate(CardBase):
    pass


    
# 2. CARDUPDATE (ENTRADA: PATCH/PUT /cards/{id})
# Definición para actualizar: Todos los campos que se pueden cambiar son opcionales.
# -----------------------------------------------------
class CardUpdate(BaseModel):
    
    title: Optional[str] = Field(None, max_length=80)
    description: Optional[str] = None
    due_date: Optional[datetime] = None
    order: Optional[int] = None
    
    # Reutilizamos el validador
    @field_validator('due_date')
    @classmethod
    def validate_due_date(cls, v):
        if v is not None:
        # Asegurarnos de que v tenga zona horaria
            now = datetime.now(timezone.utc)
            if v.tzinfo is None:
                v = v.replace(tzinfo=timezone.utc)
                # datetime actual en UTC
            elif v < now:
                raise ValueError('La fecha límite no puede ser una fecha pasada.')
        return v
    
# 3. CARDREAD (SALIDA: GETs y Respuestas POST/PUT) filtrar
# Definición para la respuesta: Incluye IDs y los Timestamps.
# -----------------------------------------------------
class CardRead(CardBase):
    id: int
    user_id: int
    
    created_at: datetime
    updated_at: Optional[datetime] = None

    title: str
    description: str | None
    due_date: datetime | None
    status: str   
    
    class Config:
        # Configuración esencial para FastAPI y SQLAlchemy/ORMs.
        from_attributes = True


class CardMove(BaseModel):
    status: str
    order: int