from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy import and_
from sqlalchemy.orm import Session

from app.models.card import Card
from app.models.user import User
from app.models.board import Board
from app.schemas.card import CardCreate, CardRead, CardUpdate, CardMove
from app.auth.jwt_handler import decode_token
from app.db.session import get_db


# =========================
# Seguridad
# =========================
security = HTTPBearer()

# =========================
# Router
# =========================
router = APIRouter(
    prefix="/cards",
    tags=["Cards"],
    dependencies=[Depends(security)]  # 👈 Swagger enviará Authorization
)

#print("CARD ROUTER usando decode_token")

# =========================
# Obtener usuario desde JWT
# =========================
def get_current_from_header(
    credentials: HTTPAuthorizationCredentials = Depends(security),
    db: Session = Depends(get_db),
) -> User:
    token = credentials.credentials  # solo el JWT
    #print("TOKEN RECIBIDO:", token)

    payload = decode_token(token)
    #print("PAYLOAD:", payload)

    user_id = payload.get("user_id")
    if not user_id:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Token inválido"
        )

    user = db.query(User).filter(User.id == user_id).first()
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Usuario no encontrado"
        )

    return user


# =========================
# Crear tarjeta
# =========================
@router.post("/", response_model=CardRead, status_code=status.HTTP_201_CREATED)
def create_card(
    data: CardCreate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_from_header),
):
    #board = db.query(Board).filter(Board.id == data.board_id).first()
    board = (
        db.query(Board)
        .filter(Board.owner_id == current_user.id)
        .first()
    )
    if not board:
        raise HTTPException(status_code=404, detail="Board not found")

    if board.owner_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="No tienes permiso para este board"
        )

    card = Card(
        board_id=board.id,
        title=data.title,
        description=data.description,
        due_date=data.due_date,
        status="To Do",
        order=data.order or 0, 
        user_id=current_user.id,
    )

    db.add(card)
    db.commit()
    db.refresh(card)

    return card


# =========================
# Listar tarjetas por board
# =========================
@router.get("/", response_model=list[CardRead])
def get_cards(
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_from_header),
):
    # Obtener todas las tarjetas del usuario autenticado
    cards = (
        db.query(Card)
        .filter(Card.user_id == current_user.id)
        .order_by(Card.order.asc(), Card.created_at.asc())
        .all()
    )

    return cards



# =========================
# Obtener una tarjeta
# =========================
@router.get("/{card_id}", response_model=CardRead)
def get_card(
    card_id: int,
    board_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_from_header),
):
    card = (
        db.query(Card)
        .filter(Card.id == card_id, Card.board_id == board_id)
        .first()
    )

    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    if card.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="No tienes permiso para esta tarjeta"
        )

    return card


# =========================
# Actualizar tarjeta
# =========================
@router.patch("/{card_id}", response_model=CardRead)
def update_card(
    card_id: int,
    data: CardUpdate,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_from_header),
):
    card = (
        db.query(Card)
        .filter(Card.id == card_id, Card.user_id == current_user.id)
        .first()
    )

    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    update_data = data.model_dump(exclude_unset=True)
    for key, value in update_data.items():
        setattr(card, key, value)

    db.commit()
    db.refresh(card)

    return card


# =========================
# Eliminar tarjeta
# =========================
@router.delete("/{card_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_card(
    card_id: int,
    board_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_from_header),
):
    card = (
        db.query(Card)
        .filter(Card.id == card_id, Card.board_id == board_id)
        .first()
    )

    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    if card.user_id != current_user.id:
        raise HTTPException(
            status_code=403,
            detail="No tienes permiso para esta tarjeta"
        )

    db.delete(card)
    db.commit()



@router.patch("/{card_id}/move", response_model=CardRead)
def move_card(
    card_id: int,
    data: CardMove,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_from_header),
):
    # 1️⃣ Obtener tarjeta
    card = db.query(Card).filter(Card.id == card_id).first()

    if not card:
        raise HTTPException(status_code=404, detail="Card not found")

    # 2️⃣ Seguridad: la tarjeta pertenece al usuario
    if card.user_id != current_user.id:
        raise HTTPException(status_code=403, detail="No autorizado")

    old_status = card.status
    old_order = card.order
    new_status = data.status
    new_order = data.order

    # 3️⃣ Shift DOWN en la columna destino
    db.query(Card).filter(
        and_(
            Card.user_id == current_user.id,
            Card.status == new_status,
            Card.order >= new_order,
            Card.id != card.id,
        )
    ).update(
        {Card.order: Card.order + 1},
        synchronize_session=False
    )

    # 4️⃣ Actualizar tarjeta movida
    card.status = new_status
    card.order = new_order

    # 5️⃣ Compactar la columna origen (opcional pero recomendado)
    db.query(Card).filter(
        and_(
            Card.user_id == current_user.id,
            Card.status == old_status,
            Card.order > old_order,
        )
    ).update(
        {Card.order: Card.order - 1},
        synchronize_session=False
    )

    db.commit()
    db.refresh(card)

    return card