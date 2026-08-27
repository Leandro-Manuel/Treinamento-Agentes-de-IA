import pytest

from app.config import (
    JWT_SECRET_DEV_PADRAO,
    MASKING_SECRET_DEV_PADRAO,
    ConfiguracaoInseguraError,
    Settings,
)


def _settings(**overrides):
    base = dict(
        app_env="development",
        database_url="sqlite:///./x.db",
        jwt_secret="segredo-customizado",
        masking_secret="outro-segredo-customizado",
        jwt_expira_minutos=60,
        access_gateway_taxa_falha=0.0,
        cors_origins=[],
        login_max_tentativas=5,
        login_janela_bloqueio_minutos=1,
    )
    base.update(overrides)
    return Settings(**base)


def test_producao_com_jwt_secret_padrao_falha():
    with pytest.raises(ConfiguracaoInseguraError):
        _settings(app_env="production", jwt_secret=JWT_SECRET_DEV_PADRAO).validar()


def test_producao_com_masking_secret_padrao_falha():
    with pytest.raises(ConfiguracaoInseguraError):
        _settings(app_env="production", masking_secret=MASKING_SECRET_DEV_PADRAO).validar()


def test_producao_com_segredos_customizados_nao_falha():
    _settings(app_env="production").validar()


def test_dev_com_segredos_padrao_nao_falha():
    _settings(
        app_env="development",
        jwt_secret=JWT_SECRET_DEV_PADRAO,
        masking_secret=MASKING_SECRET_DEV_PADRAO,
    ).validar()
