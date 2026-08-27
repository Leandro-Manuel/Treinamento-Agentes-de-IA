from datetime import datetime, timedelta, timezone

from app.adapters.security.login_rate_limiter import LoginRateLimiter

AGORA = datetime(2026, 8, 3, 8, 0, tzinfo=timezone.utc)


def test_nao_bloqueia_antes_do_limite_de_tentativas():
    limiter = LoginRateLimiter(max_tentativas=3, janela_bloqueio=timedelta(minutes=1))

    limiter.registrar_falha("a@a.com", AGORA)
    limiter.registrar_falha("a@a.com", AGORA)

    assert not limiter.bloqueado("a@a.com", AGORA)


def test_bloqueia_ao_atingir_o_limite_de_tentativas():
    limiter = LoginRateLimiter(max_tentativas=3, janela_bloqueio=timedelta(minutes=1))

    for _ in range(3):
        limiter.registrar_falha("a@a.com", AGORA)

    assert limiter.bloqueado("a@a.com", AGORA)


def test_bloqueio_expira_apos_a_janela():
    limiter = LoginRateLimiter(max_tentativas=3, janela_bloqueio=timedelta(minutes=1))
    for _ in range(3):
        limiter.registrar_falha("a@a.com", AGORA)

    depois_da_janela = AGORA + timedelta(minutes=2)

    assert not limiter.bloqueado("a@a.com", depois_da_janela)


def test_sucesso_reseta_as_falhas_registradas():
    limiter = LoginRateLimiter(max_tentativas=3, janela_bloqueio=timedelta(minutes=1))
    for _ in range(3):
        limiter.registrar_falha("a@a.com", AGORA)

    limiter.registrar_sucesso("a@a.com")

    assert not limiter.bloqueado("a@a.com", AGORA)


def test_bloqueio_e_isolado_por_email():
    limiter = LoginRateLimiter(max_tentativas=2, janela_bloqueio=timedelta(minutes=1))
    for _ in range(2):
        limiter.registrar_falha("a@a.com", AGORA)

    assert limiter.bloqueado("a@a.com", AGORA)
    assert not limiter.bloqueado("b@b.com", AGORA)
