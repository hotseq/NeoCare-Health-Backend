from datetime import date
from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.models.worklog import Worklog
from app.models.card import Card
from app.schemas.worklog import WorklogCreate, WorklogUpdate, WorklogOut


from app.routers.card import get_current_from_header as get_current_user #Dependencia de autenticacion de card.py NO TOCAR 
from app.models.user import User #No tocar 

# ****Nuevo router para que caulquier endpoint de aqui requiera token*****
router = APIRouter(
    prefix="/cards",
    tags=["Worklogs"],
    dependencies=[Depends(get_current_user)]
)

# Enpoint POST
@router.post("/{card_id}/worklogs", response_model=WorklogOut, status_code=status.HTTP_201_CREATED)
def create_worklog(
    card_id: int,
    data: WorklogCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user), # Define authentication 
):
    # 1️⃣ comprobar que la card existe
    card = db.query(Card).filter(Card.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")
    

    # 2️⃣ validar fecha (no futura)
    if data.date > date.today():
        raise HTTPException(status_code=400, detail="Date cannot be in the future")
    
    # 2.5️⃣ validar horas (mínimo 0.25)
    if data.hours < 0.25:
        raise HTTPException(status_code=400, detail="Hours must be at least 0.25")


    # 3️⃣ crear worklog
    worklog = Worklog(
        card_id=card_id,
        user_id=current_user.id,
        date=data.date,
        hours=data.hours,
        note=data.note,
    )

    db.add(worklog)
    db.commit()
    db.refresh(worklog)

    return worklog


# Enpoint GET
@router.get("/{card_id}/worklogs", response_model=list[WorklogOut]) #Diseño del REST 
def get_worklogs_by_card(
    card_id: int,
    db: Session = Depends(get_db),
):
    # 1️⃣ comprobar que la card existe
    card = db.query(Card).filter(Card.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    # 2️⃣ obtener worklogs
    worklogs = (
        db.query(Worklog)
        .filter(Worklog.card_id == card_id)
        .order_by(Worklog.date.asc(), Worklog.created_at.asc())
        .all()
    )

    return worklogs


# Endpoint DELETE 
@router.delete("/{card_id}/worklogs/{worklog_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_worklog(
    card_id: int,
    worklog_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 1️⃣ comprobar que la card existe
    card = db.query(Card).filter(Card.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    # 2️⃣ obtener el worklog concreto
    worklog = (
        db.query(Worklog)
        .filter(Worklog.id == worklog_id, Worklog.card_id == card_id)
        .first()
    )
    if not worklog:
        raise HTTPException(status_code=404, detail="Worklog not found")

    # 3️⃣ solo el autor puede borrar
    if worklog.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed to delete this worklog")

    db.delete(worklog)
    db.commit()
    return


# Endpoint PATCH 
@router.patch("/{card_id}/worklogs/{worklog_id}", response_model=WorklogOut)
def update_worklog(
    card_id: int,
    worklog_id: int,
    data: WorklogUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    # 1️⃣ comprobar que la card existe
    card = db.query(Card).filter(Card.id == card_id).first()
    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    # 2️⃣ obtener el worklog concreto
    worklog = (
        db.query(Worklog)
        .filter(Worklog.id == worklog_id, Worklog.card_id == card_id)
        .first()
    )
    if not worklog:
        raise HTTPException(status_code=404, detail="Worklog not found")

    # 3️⃣ solo el autor puede editar
    if worklog.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not allowed to edit this worklog")

    # 4️⃣ validaciones (si vienen)
    if data.date is not None and data.date > date.today():
        raise HTTPException(status_code=400, detail="Date cannot be in the future")
    
    if data.hours is not None and data.hours < 0.25:
        raise HTTPException(status_code=400, detail="Hours must be at least 0.25")


    # 5️⃣ aplicar cambios parciales
    if data.date is not None:
        worklog.date = data.date
    if data.hours is not None:
        worklog.hours = data.hours
    if data.note is not None:
        worklog.note = data.note

    db.commit()
    db.refresh(worklog)
    return worklog
