def _payload(email, **overrides):
    return {
        "nome": "Teste",
        "email": email,
        "senha": "senha-forte-123",
        "cpf": "123.456.789-00",
        **overrides,
    }


def test_registrar_usuario_com_sucesso_retorna_token(client):
    resp = client.post("/auth/registrar", json=_payload("auth-registrar-1@example.com"))
    assert resp.status_code == 201, resp.text
    corpo = resp.json()
    assert corpo["token_type"] == "bearer"
    assert corpo["access_token"]


def test_registrar_email_duplicado_retorna_409(client):
    resp = client.post("/auth/registrar", json=_payload("auth-registrar-2@example.com"))
    assert resp.status_code == 201, resp.text

    resp = client.post("/auth/registrar", json=_payload("auth-registrar-2@example.com"))
    assert resp.status_code == 409


def test_registrar_senha_curta_e_rejeitada(client):
    resp = client.post(
        "/auth/registrar", json=_payload("auth-registrar-3@example.com", senha="curta")
    )
    assert resp.status_code == 422


def test_registrar_email_invalido_e_rejeitado(client):
    resp = client.post("/auth/registrar", json=_payload("nao-e-um-email"))
    assert resp.status_code == 422


def test_login_com_sucesso_retorna_token(client):
    client.post("/auth/registrar", json=_payload("auth-login-1@example.com"))

    resp = client.post(
        "/auth/login", json={"email": "auth-login-1@example.com", "senha": "senha-forte-123"}
    )
    assert resp.status_code == 200
    assert resp.json()["access_token"]


def test_login_com_email_inexistente_retorna_401(client):
    resp = client.post(
        "/auth/login", json={"email": "nao-cadastrado@example.com", "senha": "qualquer-senha"}
    )
    assert resp.status_code == 401


def test_rota_autenticada_sem_token_e_rejeitada(client):
    resp = client.get("/vagas/minhas")
    assert resp.status_code in (401, 403)


def test_rota_autenticada_com_token_invalido_e_rejeitada(client):
    resp = client.get("/vagas/minhas", headers={"Authorization": "Bearer token-invalido"})
    assert resp.status_code == 401


def test_login_bloqueia_apos_muitas_tentativas_com_senha_errada(client):
    email = "auth-lockout@example.com"
    client.post("/auth/registrar", json=_payload(email))

    for _ in range(5):
        resp = client.post("/auth/login", json={"email": email, "senha": "senha-errada"})
        assert resp.status_code == 401

    resp = client.post("/auth/login", json={"email": email, "senha": "senha-errada"})
    assert resp.status_code == 429

    # mesmo com a senha certa, continua bloqueado até a janela expirar
    resp = client.post("/auth/login", json={"email": email, "senha": "senha-forte-123"})
    assert resp.status_code == 429


def test_login_com_sucesso_nao_e_afetado_por_bloqueio_de_outro_email(client):
    email = "auth-lockout-outro@example.com"
    client.post("/auth/registrar", json=_payload(email))

    resp = client.post("/auth/login", json={"email": email, "senha": "senha-forte-123"})
    assert resp.status_code == 200
