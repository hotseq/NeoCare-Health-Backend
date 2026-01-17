from fastapi import FastAPI, Depends # type: ignore
from app.routers import auth, card
#Elena
from fastapi.middleware.cors import CORSMiddleware # type: ignore
#from fastapi.security import OAuth2PasswordBearer
#from typing_extensions import Annotated
#Neli
from app.db.session import engine, Base
#David
from app.models import user, board, worklog
from app.models import card as card_model

from app.routers import worklogs


app = FastAPI()

#Neli -> creaccion automática de tablas
Base.metadata.create_all(bind=engine)

# ---- Configuración de CORS ----
origins = [
    "http://localhost:5173"  # la URL de tu frontend
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,  # permite solo tu frontend
    allow_credentials=True,
    allow_methods=["*"],    # permite GET, POST, PUT, DELETE...
    allow_headers=["*"],
)

# -------------------------------

app.include_router(auth.router)
app.include_router(card.router)
app.include_router(worklogs.router)

#oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/login")


@app.get("/")
def root():
    return {"message": "API funcionando"}

#@app.get("/items")
#async def read_items(token: Annotated[str, Depends(oauth2_scheme)]):
#    return {"token": token}