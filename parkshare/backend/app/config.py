import os
from dataclasses import dataclass
from functools import lru_cache


@dataclass(frozen=True)
class Settings:
    database_url: str
    jwt_secret: str
    masking_secret: str
    jwt_expira_minutos: int
    access_gateway_taxa_falha: float


@lru_cache
def get_settings() -> Settings:
    return Settings(
        database_url=os.getenv("DATABASE_URL", "sqlite:///./parkshare.db"),
        jwt_secret=os.getenv("JWT_SECRET", "dev-secret-troque-em-producao"),
        masking_secret=os.getenv("MASKING_SECRET", "dev-masking-secret-troque-em-producao"),
        jwt_expira_minutos=int(os.getenv("JWT_EXPIRA_MINUTOS", "60")),
        access_gateway_taxa_falha=float(os.getenv("ACCESS_GATEWAY_TAXA_FALHA", "0.0")),
    )
