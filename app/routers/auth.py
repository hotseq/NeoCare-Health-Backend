from fastapi import APIRouter, Depends, HTTPException
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.db.session import get_db
from app.schemas.user import UserCreate
from app.models.user import User
from app.models.board import Board
from app.auth.jwt_handler import create_token
from app.auth.password import hash_password, verify_password

router = APIRouter(prefix="/auth", tags=["Auth"])


@router.post("/register")
def register(user: UserCreate, db: Session = Depends(get_db)):
    exists = db.query(User).filter(User.email == user.email).first()
    if exists:
        raise HTTPException(400, "Usuario ya existe")

    new_user = User(
        email=user.email,
        password=hash_password(user.password)
    )

    db.add(new_user)
    db.commit()
    db.refresh(new_user)

    # Crear tablero por defecto
    board = Board(title="Mi primer tablero", owner_id=new_user.id)
    db.add(board)
    db.commit()

    token = create_token({"user_id": new_user.id})
    return {
        "access_token": token,
        "token_type": "bearer"
    }


@router.post("/login")
def login(
    form_data: OAuth2PasswordRequestForm = Depends(),
    db: Session = Depends(get_db)
):
    db_user = db.query(User).filter(User.email == form_data.username).first()
    if not db_user:
        raise HTTPException(400, "Credenciales incorrectas")

    if not verify_password(form_data.password, db_user.password):
        raise HTTPException(400, "Credenciales incorrectas")

    token = create_token({"user_id": db_user.id})
    return {
        "access_token": token,
        "token_type": "bearer"
    }
