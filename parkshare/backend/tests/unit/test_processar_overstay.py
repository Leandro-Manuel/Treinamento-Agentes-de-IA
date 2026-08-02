from datetime import datetime, timedelta, timezone

import pytest

from app.domain.entities import Reserva
from app.domain.exceptions import TransicaoInvalidaError
from app.domain.use_cases.processar_overstay import ProcessarOverstay, ProcessarOverstayComando
from app.domain.value_objects import Janela, StatusPagamento, StatusReserva, TamanhoVeiculo
from tests.fakes import FakeReservaRepository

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


def test_overstay_calcula_cobranca_proporcional_ao_tempo_excedente():
    reservas = FakeReservaRepository()
    reserva = _reserva_confirmada(reservas)
    duas_horas_depois = FIM_JANELA + timedelta(hours=2)

    resultado = ProcessarOverstay(reservas).executar(
        ProcessarOverstayComando(reserva_id=reserva.id, agora=duas_horas_depois, valor_hora=10.0)
    )

    assert resultado.overstay_cobranca == 20.0


def test_overstay_dentro_da_janela_e_rejeitado():
    reservas = FakeReservaRepository()
    reserva = _reserva_confirmada(reservas)

    with pytest.raises(TransicaoInvalidaError):
        ProcessarOverstay(reservas).executar(
            ProcessarOverstayComando(
                reserva_id=reserva.id, agora=FIM_JANELA - timedelta(minutes=5), valor_hora=10.0
            )
        )
