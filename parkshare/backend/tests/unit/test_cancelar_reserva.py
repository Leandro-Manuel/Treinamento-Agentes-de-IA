from datetime import datetime, timedelta, timezone

from app.domain.entities import Reserva
from app.domain.use_cases.cancelar_reserva import AtorCancelamento, CancelarReserva, CancelarReservaComando
from app.domain.value_objects import Janela, StatusPagamento, StatusReserva, TamanhoVeiculo
from tests.fakes import FakePaymentGateway, FakeReservaRepository

INICIO_JANELA = datetime(2026, 8, 3, 12, 0, tzinfo=timezone.utc)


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


def test_anfitriao_cancela_em_cima_da_hora_gera_penalidade():
    reservas = FakeReservaRepository()
    pagamento = FakePaymentGateway()
    reserva = _reserva_confirmada(reservas)
    agora = INICIO_JANELA - timedelta(minutes=30)  # menos de 2h de antecedência

    resultado = CancelarReserva(reservas, pagamento).executar(
        CancelarReservaComando(reserva_id=reserva.id, ator=AtorCancelamento.ANFITRIAO, agora=agora)
    )

    assert resultado.status == StatusReserva.CANCELADA
    assert resultado.penalidade_cancelamento is True
    assert resultado.status_pagamento == StatusPagamento.REVERTIDO


def test_anfitriao_cancela_com_antecedencia_sem_penalidade():
    reservas = FakeReservaRepository()
    pagamento = FakePaymentGateway()
    reserva = _reserva_confirmada(reservas)
    agora = INICIO_JANELA - timedelta(hours=5)

    resultado = CancelarReserva(reservas, pagamento).executar(
        CancelarReservaComando(reserva_id=reserva.id, ator=AtorCancelamento.ANFITRIAO, agora=agora)
    )

    assert resultado.penalidade_cancelamento is False


def test_motorista_cancela_em_cima_da_hora_nao_gera_penalidade_ao_anfitriao():
    reservas = FakeReservaRepository()
    pagamento = FakePaymentGateway()
    reserva = _reserva_confirmada(reservas)
    agora = INICIO_JANELA - timedelta(minutes=30)

    resultado = CancelarReserva(reservas, pagamento).executar(
        CancelarReservaComando(reserva_id=reserva.id, ator=AtorCancelamento.MOTORISTA, agora=agora)
    )

    assert resultado.penalidade_cancelamento is False
