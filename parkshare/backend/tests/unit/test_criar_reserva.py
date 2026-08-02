from datetime import datetime, timedelta, timezone

import pytest

from app.domain.entities import Vaga
from app.domain.exceptions import JanelaIndisponivelError, VagaIncompativelError, VagaNaoEncontradaError
from app.domain.use_cases.criar_reserva import CriarReserva, CriarReservaComando
from app.domain.value_objects import Janela, Localizacao, StatusPagamento, StatusReserva, TamanhoVeiculo
from tests.fakes import FakePaymentGateway, FakeReservaRepository, FakeVagaRepository

AGORA = datetime(2026, 8, 3, 8, 0, tzinfo=timezone.utc)


def _vaga_ativa(repo: FakeVagaRepository, tamanho=TamanhoVeiculo.MEDIO) -> Vaga:
    vaga = Vaga(
        id=None,
        anfitriao_id=1,
        localizacao=Localizacao(-8.05, -34.9),
        tamanho_suportado=tamanho,
        fotos=["foto.jpg"],
        janelas_disponibilidade=[Janela(AGORA, AGORA + timedelta(hours=8))],
    )
    return repo.salvar(vaga)


def _comando(vaga_id, inicio=None, fim=None, tamanho=TamanhoVeiculo.MEDIO, valor=50.0):
    inicio = inicio or (AGORA + timedelta(hours=1))
    fim = fim or (inicio + timedelta(hours=1))
    return CriarReservaComando(
        vaga_id=vaga_id,
        motorista_id=2,
        placa_hash="placa-hash-1",
        tamanho_veiculo=tamanho,
        janela=Janela(inicio, fim),
        valor=valor,
    )


def test_cria_reserva_com_sucesso_e_confirma_pagamento():
    vagas = FakeVagaRepository()
    reservas = FakeReservaRepository()
    pagamento = FakePaymentGateway()
    vaga = _vaga_ativa(vagas)

    use_case = CriarReserva(vagas, reservas, pagamento)
    reserva = use_case.executar(_comando(vaga.id))

    assert reserva.status == StatusReserva.CONFIRMADA
    assert reserva.status_pagamento == StatusPagamento.RETIDO


def test_reserva_com_pagamento_recusado_e_revertida_automaticamente():
    vagas = FakeVagaRepository()
    reservas = FakeReservaRepository()
    pagamento = FakePaymentGateway(sempre_falha=True)
    vaga = _vaga_ativa(vagas)

    use_case = CriarReserva(vagas, reservas, pagamento)
    reserva = use_case.executar(_comando(vaga.id))

    assert reserva.status == StatusReserva.CANCELADA
    assert reserva.status_pagamento == StatusPagamento.REVERTIDO


def test_duas_reservas_concorrentes_na_mesma_janela_a_segunda_falha():
    vagas = FakeVagaRepository()
    reservas = FakeReservaRepository()
    pagamento = FakePaymentGateway()
    vaga = _vaga_ativa(vagas)
    use_case = CriarReserva(vagas, reservas, pagamento)

    primeira = use_case.executar(_comando(vaga.id))
    assert primeira.status == StatusReserva.CONFIRMADA

    with pytest.raises(JanelaIndisponivelError):
        use_case.executar(_comando(vaga.id))


def test_reserva_com_veiculo_incompativel_e_rejeitada():
    vagas = FakeVagaRepository()
    reservas = FakeReservaRepository()
    pagamento = FakePaymentGateway()
    vaga = _vaga_ativa(vagas, tamanho=TamanhoVeiculo.PEQUENO)
    use_case = CriarReserva(vagas, reservas, pagamento)

    with pytest.raises(VagaIncompativelError):
        use_case.executar(_comando(vaga.id, tamanho=TamanhoVeiculo.GRANDE))


def test_reserva_em_vaga_inexistente_e_rejeitada():
    vagas = FakeVagaRepository()
    reservas = FakeReservaRepository()
    pagamento = FakePaymentGateway()
    use_case = CriarReserva(vagas, reservas, pagamento)

    with pytest.raises(VagaNaoEncontradaError):
        use_case.executar(_comando(vaga_id=999))


def test_reserva_fora_da_janela_de_disponibilidade_da_vaga_e_rejeitada():
    vagas = FakeVagaRepository()
    reservas = FakeReservaRepository()
    pagamento = FakePaymentGateway()
    vaga = _vaga_ativa(vagas)
    use_case = CriarReserva(vagas, reservas, pagamento)

    fora_do_expediente = AGORA + timedelta(days=1)
    with pytest.raises(JanelaIndisponivelError):
        use_case.executar(
            _comando(vaga.id, inicio=fora_do_expediente, fim=fora_do_expediente + timedelta(hours=1))
        )
