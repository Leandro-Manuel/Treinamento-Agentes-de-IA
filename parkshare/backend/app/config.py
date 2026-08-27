import os
from dataclasses import dataclass
from functools import lru_cache


_CORS_ORIGINS_DEV_PADRAO = (
    "http://localhost:5500,http://127.0.0.1:5500,"
    "http://localhost:5173,http://127.0.0.1:5173,"
    "http://localhost:8080,http://127.0.0.1:8080"
)

JWT_SECRET_DEV_PADRAO = "dev-secret-troque-em-producao"
MASKING_SECRET_DEV_PADRAO = "dev-masking-secret-troque-em-producao"


class ConfiguracaoInseguraError(RuntimeError):
    """Levantado quando APP_ENV=production roda com segredos de desenvolvimento."""


@dataclass(frozen=True)
class Settings:
    app_env: str
    database_url: str
    jwt_secret: str
    masking_secret: str
    jwt_expira_minutos: int
    access_gateway_taxa_falha: float
    cors_origins: list[str]
    login_max_tentativas: int
    login_janela_bloqueio_minutos: int

    def validar(self) -> None:
        if self.app_env != "production":
            return
        if self.jwt_secret == JWT_SECRET_DEV_PADRAO:
            raise ConfiguracaoInseguraError(
                "JWT_SECRET não pode usar o valor padrão de desenvolvimento em produção"
            )
        if self.masking_secret == MASKING_SECRET_DEV_PADRAO:
            raise ConfiguracaoInseguraError(
                "MASKING_SECRET não pode usar o valor padrão de desenvolvimento em produção"
            )


@lru_cache
def get_settings() -> Settings:
    settings = Settings(
        app_env=os.getenv("APP_ENV", "development"),
        database_url=os.getenv("DATABASE_URL", "sqlite:///./parkshare.db"),
        jwt_secret=os.getenv("JWT_SECRET", JWT_SECRET_DEV_PADRAO),
        masking_secret=os.getenv("MASKING_SECRET", MASKING_SECRET_DEV_PADRAO),
        jwt_expira_minutos=int(os.getenv("JWT_EXPIRA_MINUTOS", "60")),
        access_gateway_taxa_falha=float(os.getenv("ACCESS_GATEWAY_TAXA_FALHA", "0.0")),
        cors_origins=[
            origem.strip()
            for origem in os.getenv("CORS_ORIGINS", _CORS_ORIGINS_DEV_PADRAO).split(",")
            if origem.strip()
        ],
        login_max_tentativas=int(os.getenv("LOGIN_MAX_TENTATIVAS", "5")),
        login_janela_bloqueio_minutos=int(os.getenv("LOGIN_JANELA_BLOQUEIO_MINUTOS", "1")),
    )
    settings.validar()
    return settings
