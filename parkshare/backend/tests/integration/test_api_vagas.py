from datetime import datetime, timedelta, timezone

AGORA = datetime.now(timezone.utc) + timedelta(days=1)


def _registrar(client, email):
    resp = client.post(
        "/auth/registrar",
        json={
            "nome": "Teste",
            "email": email,
            "senha": "senha-forte-123",
            "cpf": "123.456.789-00",
        },
    )
    assert resp.status_code == 201, resp.text
    return resp.json()["access_token"]


def _auth(token):
    return {"Authorization": f"Bearer {token}"}


def _cadastrar_vaga(client, token, **overrides):
    inicio = overrides.pop("inicio", AGORA)
    fim = overrides.pop("fim", inicio + timedelta(hours=8))
    payload = {
        "latitude": -8.05,
        "longitude": -34.9,
        "tamanho_suportado": "medio",
        "fotos": ["foto.jpg"],
        "janelas_disponibilidade": [{"inicio": inicio.isoformat(), "fim": fim.isoformat()}],
        **overrides,
    }
    return client.post("/vagas", headers=_auth(token), json=payload)


def test_cadastrar_vaga_sem_token_e_rejeitada(client):
    resp = client.post(
        "/vagas",
        json={
            "latitude": -8.05,
            "longitude": -34.9,
            "tamanho_suportado": "medio",
            "fotos": ["foto.jpg"],
            "janelas_disponibilidade": [
                {"inicio": AGORA.isoformat(), "fim": (AGORA + timedelta(hours=8)).isoformat()}
            ],
        },
    )
    assert resp.status_code in (401, 403)


def test_cadastrar_vaga_sem_fotos_e_rejeitada(client):
    token = _registrar(client, "anfitriao-vagas-1@example.com")
    resp = _cadastrar_vaga(client, token, fotos=[])
    assert resp.status_code == 422


def test_obter_vaga_inexistente_retorna_404(client):
    resp = client.get("/vagas/999999")
    assert resp.status_code == 404


def test_obter_vaga_existente_retorna_dados(client):
    token = _registrar(client, "anfitriao-vagas-2@example.com")
    resp = _cadastrar_vaga(client, token)
    assert resp.status_code == 201, resp.text
    vaga_id = resp.json()["id"]

    resp = client.get(f"/vagas/{vaga_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == vaga_id
    assert resp.json()["status"] == "ativa"


def test_minhas_vagas_nao_mostra_vagas_de_outro_anfitriao(client):
    token_a = _registrar(client, "anfitriao-vagas-3@example.com")
    token_b = _registrar(client, "anfitriao-vagas-4@example.com")
    resp = _cadastrar_vaga(client, token_a)
    assert resp.status_code == 201, resp.text
    vaga_a_id = resp.json()["id"]

    resp = client.get("/vagas/minhas", headers=_auth(token_b))
    assert resp.status_code == 200
    assert all(v["id"] != vaga_a_id for v in resp.json())

    resp = client.get("/vagas/minhas", headers=_auth(token_a))
    assert resp.status_code == 200
    assert any(v["id"] == vaga_a_id for v in resp.json())


def test_denunciar_vaga_duas_vezes_retorna_409_e_nao_500(client):
    token_anfitriao = _registrar(client, "anfitriao-vagas-5@example.com")
    token_denunciante = _registrar(client, "motorista-vagas-5@example.com")
    resp = _cadastrar_vaga(client, token_anfitriao)
    assert resp.status_code == 201, resp.text
    vaga_id = resp.json()["id"]

    resp = client.post(f"/vagas/{vaga_id}/denunciar", headers=_auth(token_denunciante))
    assert resp.status_code == 200
    assert resp.json()["status"] == "em_analise"

    resp = client.post(f"/vagas/{vaga_id}/denunciar", headers=_auth(token_denunciante))
    assert resp.status_code == 409


def test_denunciar_vaga_inexistente_retorna_404(client):
    token = _registrar(client, "motorista-vagas-6@example.com")
    resp = client.post("/vagas/999999/denunciar", headers=_auth(token))
    assert resp.status_code == 404


def test_ocupacao_indevida_pelo_dono_da_vaga(client):
    token_anfitriao = _registrar(client, "anfitriao-vagas-7@example.com")
    resp = _cadastrar_vaga(client, token_anfitriao)
    assert resp.status_code == 201, resp.text
    vaga_id = resp.json()["id"]

    resp = client.post(
        f"/vagas/{vaga_id}/ocupacao-indevida", headers=_auth(token_anfitriao)
    )
    assert resp.status_code == 200
    assert len(resp.json()["janelas_disponibilidade"]) == 1
