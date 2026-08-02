from datetime import datetime, timedelta, timezone

import pytest

from app.domain.entities import Reserva
from app.domain.exceptions import ReservaNaoEncontradaError, TransicaoInvalidaError
from app.domain.use_cases.confirmar_checkout import ConfirmarCheckout
from app.domain.value_objects import Janela, StatusPagamento, StatusReserva, TamanhoVeiculo
from tests.fakes import FakePaymentGateway, FakeReservaRepository

AGORA = datetime(2026, 8, 3, 8, 0, tzinfo=timezone.utc)


def _reserva_confirmada(repo: FakeReservaRepository) -> Reserva:
    reserva = Reserva(
        id=None,
        vaga_id=1,
        motorista_id=2,
        placa_hash="hash",
        tamanho_veiculo=TamanhoVeiculo.MEDIO,
        janela=Janela(AGORA, AGORA + timedelta(hours=1)),
        status=StatusReserva.CONFIRMADA,
        status_pagamento=StatusPagamento.RETIDO,
    )
    return repo.salvar(reserva)


def test_checkout_libera_pagamento_e_conclui_reserva():
    reservas = FakeReservaRepository()
    pagamento = FakePaymentGateway()
    reserva = _reserva_confirmada(reservas)

    resultado = ConfirmarCheckout(reservas, pagamento).executar(reserva.id)

    assert resultado.status == StatusReserva.CONCLUIDA
    assert resultado.status_pagamento == StatusPagamento.LIBERADO
    assert f"liberar:{reserva.id}" in pagamento.chamadas


def test_checkout_de_reserva_inexistente_falha():
    reservas = FakeReservaRepository()
    pagamento = FakePaymentGateway()

    with pytest.raises(ReservaNaoEncontradaError):
        ConfirmarCheckout(reservas, pagamento).executar(999)


def test_checkout_de_reserva_ja_concluida_falha():
    reservas = FakeReservaRepository()
    pagamento = FakePaymentGateway()
    reserva = _reserva_confirmada(reservas)
    ConfirmarCheckout(reservas, pagamento).executar(reserva.id)

    with pytest.raises(TransicaoInvalidaError):
        ConfirmarCheckout(reservas, pagamento).executar(reserva.id)
