from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ..adapters.db.models import Base
from ..adapters.db.session import engine
from .routers import auth, reservas, vagas

Base.metadata.create_all(bind=engine)

app = FastAPI(title="ParkShare API", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # dev local — restringir em produção
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(vagas.router)
app.include_router(reservas.router)


@app.get("/health")
def health():
    return {"status": "ok"}
