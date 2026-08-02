from datetime import datetime, timedelta, timezone

from app.domain.entities import Reserva, Vaga
from app.domain.use_cases.listar_minhas_reservas import ListarMinhasReservas, ListarReservasDaVaga
from app.domain.use_cases.listar_minhas_vagas import ListarMinhasVagas
from app.domain.value_objects import Janela, Localizacao, StatusPagamento, StatusReserva, TamanhoVeiculo
from tests.fakes import FakeReservaRepository, FakeVagaRepository

AGORA = datetime(2026, 8, 3, 8, 0, tzinfo=timezone.utc)


def test_listar_minhas_vagas_filtra_por_anfitriao():
    repo = FakeVagaRepository()
    repo.salvar(
        Vaga(
            id=None,
            anfitriao_id=1,
            localizacao=Localizacao(-8.05, -34.9),
            tamanho_suportado=TamanhoVeiculo.MEDIO,
            fotos=["f.jpg"],
            janelas_disponibilidade=[Janela(AGORA, AGORA + timedelta(hours=2))],
        )
    )
    repo.salvar(
        Vaga(
            id=None,
            anfitriao_id=2,
            localizacao=Localizacao(-8.05, -34.9),
            tamanho_suportado=TamanhoVeiculo.MEDIO,
            fotos=["f.jpg"],
            janelas_disponibilidade=[Janela(AGORA, AGORA + timedelta(hours=2))],
        )
    )

    resultado = ListarMinhasVagas(repo).executar(anfitriao_id=1)

    assert len(resultado) == 1
    assert resultado[0].anfitriao_id == 1


def test_listar_minhas_reservas_filtra_por_motorista():
    repo = FakeReservaRepository()
    repo.salvar(
        Reserva(
            id=None,
            vaga_id=1,
            motorista_id=10,
            placa_hash="h1",
            tamanho_veiculo=TamanhoVeiculo.MEDIO,
            janela=Janela(AGORA, AGORA + timedelta(hours=1)),
        )
    )
    repo.salvar(
        Reserva(
            id=None,
            vaga_id=2,
            motorista_id=20,
            placa_hash="h2",
            tamanho_veiculo=TamanhoVeiculo.MEDIO,
            janela=Janela(AGORA, AGORA + timedelta(hours=1)),
        )
    )

    resultado = ListarMinhasReservas(repo).executar(motorista_id=10)

    assert len(resultado) == 1
    assert resultado[0].motorista_id == 10


def test_listar_reservas_da_vaga_filtra_por_vaga():
    repo = FakeReservaRepository()
    repo.salvar(
        Reserva(
            id=None,
            vaga_id=1,
            motorista_id=10,
            placa_hash="h1",
            tamanho_veiculo=TamanhoVeiculo.MEDIO,
            janela=Janela(AGORA, AGORA + timedelta(hours=1)),
        )
    )
    repo.salvar(
        Reserva(
            id=None,
            vaga_id=1,
            motorista_id=11,
            placa_hash="h2",
            tamanho_veiculo=TamanhoVeiculo.MEDIO,
            janela=Janela(AGORA + timedelta(hours=2), AGORA + timedelta(hours=3)),
        )
    )
    repo.salvar(
        Reserva(
            id=None,
            vaga_id=2,
            motorista_id=12,
            placa_hash="h3",
            tamanho_veiculo=TamanhoVeiculo.MEDIO,
            janela=Janela(AGORA, AGORA + timedelta(hours=1)),
        )
    )

    resultado = ListarReservasDaVaga(repo).executar(vaga_id=1)

    assert len(resultado) == 2
    assert all(r.vaga_id == 1 for r in resultado)
