from datetime import datetime, timedelta, timezone

import pytest

from app.domain.entities import Reserva
from app.domain.exceptions import TransicaoInvalidaError
from app.domain.use_cases.gerar_acesso import GerarAcesso
from app.domain.value_objects import Janela, StatusPagamento, StatusReserva, TamanhoVeiculo
from tests.fakes import FakeAccessGateway, FakeReservaRepository

INICIO_JANELA = datetime(2026, 8, 3, 9, 0, tzinfo=timezone.utc)


def _reserva_confirmada(repo: FakeReservaRepository) -> Reserva:
    reserva = Reserva(
        id=None,
        vaga_id=1,
        motorista_id=2,
        placa_hash="hash",
        tamanho_veiculo=TamanhoVeiculo.MEDIO,
        janela=Janela(INICIO_JANELA, INICIO_JANELA + timedelta(hours=1)),
        status=StatusReserva.CONFIRMADA,
        status_pagamento=StatusPagamento.RETIDO,
    )
    return repo.salvar(reserva)


def test_gera_codigo_de_acesso_quando_webhook_simulado_funciona():
    reservas = FakeReservaRepository()
    reserva = _reserva_confirmada(reservas)

    resultado = GerarAcesso(reservas, FakeAccessGateway()).executar(
        reserva.id, agora=INICIO_JANELA + timedelta(minutes=5)
    )

    assert resultado.codigo_acesso is not None
    assert resultado.acesso_pendente is False


def test_falha_simulada_do_webhook_marca_acesso_pendente_sem_derrubar_fluxo():
    reservas = FakeReservaRepository()
    reserva = _reserva_confirmada(reservas)

    resultado = GerarAcesso(reservas, FakeAccessGateway(sempre_falha=True)).executar(
        reserva.id, agora=INICIO_JANELA + timedelta(minutes=5)
    )

    assert resultado.codigo_acesso is None
    assert resultado.acesso_pendente is True


def test_acesso_fora_da_janela_reservada_e_rejeitado():
    reservas = FakeReservaRepository()
    reserva = _reserva_confirmada(reservas)

    with pytest.raises(TransicaoInvalidaError):
        GerarAcesso(reservas, FakeAccessGateway()).executar(
            reserva.id, agora=INICIO_JANELA - timedelta(hours=1)
        )
