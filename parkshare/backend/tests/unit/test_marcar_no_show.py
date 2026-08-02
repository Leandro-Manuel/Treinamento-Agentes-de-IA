from datetime import datetime, timedelta, timezone

import pytest

from app.domain.entities import Reserva
from app.domain.exceptions import TransicaoInvalidaError
from app.domain.use_cases.marcar_no_show import MarcarNoShow
from app.domain.value_objects import Janela, StatusPagamento, StatusReserva, TamanhoVeiculo
from tests.fakes import FakePaymentGateway, FakeReservaRepository

FIM_JANELA = datetime(2026, 8, 3, 10, 0, tzinfo=timezone.utc)


def _reserva_confirmada(repo: FakeReservaRepository) -> Reserva:
    reserva = Reserva(
        id=None,
        vaga_id=1,
        motorista_id=2,
        placa_hash="hash",
        tamanho_veiculo=TamanhoVeiculo.MEDIO,
        janela=Janela(FIM_JANELA - timedelta(hours=1), FIM_JANELA),
        status=StatusReserva.CONFIRMADA,
        status_pagamento=StatusPagamento.RETIDO,
    )
    return repo.salvar(reserva)


def test_no_show_libera_vaga_e_paga_anfitriao_como_compensacao():
    reservas = FakeReservaRepository()
    pagamento = FakePaymentGateway()
    reserva = _reserva_confirmada(reservas)

    resultado = MarcarNoShow(reservas, pagamento).executar(
        reserva.id, agora=FIM_JANELA + timedelta(minutes=10)
    )

    assert resultado.status == StatusReserva.NO_SHOW
    assert resultado.status_pagamento == StatusPagamento.LIBERADO
    assert resultado.penalidade_cancelamento is True
    assert f"liberar:{reserva.id}" in pagamento.chamadas


def test_no_show_antes_do_fim_da_janela_e_rejeitado():
    reservas = FakeReservaRepository()
    pagamento = FakePaymentGateway()
    reserva = _reserva_confirmada(reservas)

    with pytest.raises(TransicaoInvalidaError):
        MarcarNoShow(reservas, pagamento).executar(reserva.id, agora=FIM_JANELA - timedelta(minutes=5))
