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


def test_health(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json() == {"status": "ok"}


def test_fluxo_completo_reserva_concorrencia_e_checkout(client):
    token_anfitriao = _registrar(client, "anfitriao1@example.com")
    token_motorista = _registrar(client, "motorista1@example.com")

    inicio_disponibilidade = AGORA
    fim_disponibilidade = AGORA + timedelta(hours=8)
    resp = client.post(
        "/vagas",
        headers=_auth(token_anfitriao),
        json={
            "latitude": -8.05,
            "longitude": -34.9,
            "tamanho_suportado": "medio",
            "fotos": ["foto.jpg"],
            "janelas_disponibilidade": [
                {
                    "inicio": inicio_disponibilidade.isoformat(),
                    "fim": fim_disponibilidade.isoformat(),
                }
            ],
        },
    )
    assert resp.status_code == 201, resp.text
    vaga_id = resp.json()["id"]

    resp = client.get(
        "/vagas",
        params={
            "latitude": -8.05,
            "longitude": -34.9,
            "raio_km": 5,
            "tamanho_veiculo": "medio",
        },
    )
    assert resp.status_code == 200
    assert any(v["id"] == vaga_id for v in resp.json())

    reserva_inicio = inicio_disponibilidade + timedelta(hours=1)
    reserva_fim = reserva_inicio + timedelta(hours=1)
    payload_reserva = {
        "vaga_id": vaga_id,
        "placa": "ABC1D23",
        "tamanho_veiculo": "medio",
        "inicio": reserva_inicio.isoformat(),
        "fim": reserva_fim.isoformat(),
        "valor": 50.0,
    }

    resp = client.post("/reservas", headers=_auth(token_motorista), json=payload_reserva)
    assert resp.status_code == 201, resp.text
    reserva = resp.json()
    assert reserva["status"] == "confirmada"
    assert reserva["status_pagamento"] == "retido"

    # NFR-04: mesma vaga, mesma janela — a segunda tentativa tem que ser rejeitada
    # pela constraint real de banco, não só por uma checagem de aplicação.
    resp = client.post(
        "/reservas",
        headers=_auth(token_motorista),
        json={**payload_reserva, "placa": "XYZ9A87"},
    )
    assert resp.status_code == 409

    resp = client.post(f"/reservas/{reserva['id']}/checkout", headers=_auth(token_motorista))
    assert resp.status_code == 200
    assert resp.json()["status"] == "concluida"
    assert resp.json()["status_pagamento"] == "liberado"


def test_reserva_recusa_veiculo_incompativel_com_a_vaga(client):
    token_anfitriao = _registrar(client, "anfitriao2@example.com")
    token_motorista = _registrar(client, "motorista2@example.com")

    inicio = AGORA + timedelta(days=1)
    fim = inicio + timedelta(hours=8)
    resp = client.post(
        "/vagas",
        headers=_auth(token_anfitriao),
        json={
            "latitude": -8.05,
            "longitude": -34.9,
            "tamanho_suportado": "pequeno",
            "fotos": ["foto.jpg"],
            "janelas_disponibilidade": [{"inicio": inicio.isoformat(), "fim": fim.isoformat()}],
        },
    )
    vaga_id = resp.json()["id"]

    resp = client.post(
        "/reservas",
        headers=_auth(token_motorista),
        json={
            "vaga_id": vaga_id,
            "placa": "AAA1111",
            "tamanho_veiculo": "grande",
            "inicio": (inicio + timedelta(hours=1)).isoformat(),
            "fim": (inicio + timedelta(hours=2)).isoformat(),
            "valor": 30.0,
        },
    )
    assert resp.status_code == 422


def test_reserva_sem_token_e_rejeitada(client):
    resp = client.post(
        "/reservas",
        json={
            "vaga_id": 1,
            "placa": "AAA1111",
            "tamanho_veiculo": "medio",
            "inicio": AGORA.isoformat(),
            "fim": (AGORA + timedelta(hours=1)).isoformat(),
            "valor": 30.0,
        },
    )
    assert resp.status_code in (401, 403)


def test_login_com_senha_incorreta_retorna_401(client):
    _registrar(client, "usuario3@example.com")
    resp = client.post(
        "/auth/login", json={"email": "usuario3@example.com", "senha": "senha-errada"}
    )
    assert resp.status_code == 401


def _criar_vaga_e_reserva(client, email_anfitriao, email_motorista):
    token_anfitriao = _registrar(client, email_anfitriao)
    token_motorista = _registrar(client, email_motorista)

    inicio = AGORA + timedelta(days=2)
    fim = inicio + timedelta(hours=8)
    resp = client.post(
        "/vagas",
        headers=_auth(token_anfitriao),
        json={
            "latitude": -8.05,
            "longitude": -34.9,
            "tamanho_suportado": "medio",
            "fotos": ["foto.jpg"],
            "janelas_disponibilidade": [{"inicio": inicio.isoformat(), "fim": fim.isoformat()}],
        },
    )
    assert resp.status_code == 201, resp.text
    vaga_id = resp.json()["id"]

    reserva_inicio = inicio + timedelta(hours=1)
    reserva_fim = reserva_inicio + timedelta(hours=1)
    resp = client.post(
        "/reservas",
        headers=_auth(token_motorista),
        json={
            "vaga_id": vaga_id,
            "placa": "ABC1D23",
            "tamanho_veiculo": "medio",
            "inicio": reserva_inicio.isoformat(),
            "fim": reserva_fim.isoformat(),
            "valor": 50.0,
        },
    )
    assert resp.status_code == 201, resp.text
    return token_anfitriao, token_motorista, vaga_id, resp.json()["id"]


def test_usuario_alheio_nao_pode_agir_sobre_reserva_ou_vaga_de_outrem(client):
    _, _, vaga_id, reserva_id = _criar_vaga_e_reserva(
        client, "anfitriao-idor@example.com", "motorista-idor@example.com"
    )
    token_motorista_alheio = _registrar(client, "motorista-alheio@example.com")
    token_anfitriao_alheio = _registrar(client, "anfitriao-alheio@example.com")

    resp = client.post(
        f"/reservas/{reserva_id}/checkout", headers=_auth(token_motorista_alheio)
    )
    assert resp.status_code == 403

    resp = client.post(
        f"/reservas/{reserva_id}/no-show", headers=_auth(token_anfitriao_alheio)
    )
    assert resp.status_code == 403

    resp = client.post(
        f"/reservas/{reserva_id}/overstay",
        headers=_auth(token_anfitriao_alheio),
        json={"agora": (AGORA + timedelta(days=3)).isoformat(), "valor_hora": 10.0},
    )
    assert resp.status_code == 403

    resp = client.post(
        f"/reservas/{reserva_id}/acesso", headers=_auth(token_anfitriao_alheio)
    )
    assert resp.status_code == 403

    resp = client.get(f"/reservas/vaga/{vaga_id}", headers=_auth(token_anfitriao_alheio))
    assert resp.status_code == 403

    resp = client.post(f"/vagas/{vaga_id}/ocupacao-indevida", headers=_auth(token_anfitriao_alheio))
    assert resp.status_code == 403

    # cancelar: mesmo com "ator" enviado pelo cliente, tem que bater com o dono real
    resp = client.post(
        f"/reservas/{reserva_id}/cancelar",
        headers=_auth(token_motorista_alheio),
        json={"ator": "motorista"},
    )
    assert resp.status_code == 403

    resp = client.post(
        f"/reservas/{reserva_id}/cancelar",
        headers=_auth(token_anfitriao_alheio),
        json={"ator": "anfitriao"},
    )
    assert resp.status_code == 403
