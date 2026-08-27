from pathlib import Path

from alembic import command
from alembic.config import Config
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from ..config import get_settings
from .routers import auth, reservas, vagas


def _aplicar_migrations() -> None:
    alembic_ini = Path(__file__).resolve().parents[2] / "alembic.ini"
    cfg = Config(str(alembic_ini))
    cfg.set_main_option("script_location", str(alembic_ini.parent / "alembic"))
    cfg.set_main_option("sqlalchemy.url", get_settings().database_url)
    command.upgrade(cfg, "head")


_aplicar_migrations()

app = FastAPI(title="ParkShare API", version="0.2.0")

app.add_middleware(
    CORSMiddleware,
    # a API usa Bearer token (Authorization header), não cookies — sem necessidade
    # de allow_credentials. Origens vêm de CORS_ORIGINS (lista separada por vírgula).
    allow_origins=get_settings().cors_origins,
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(vagas.router)
app.include_router(reservas.router)


@app.get("/health")
def health():
    return {"status": "ok"}
