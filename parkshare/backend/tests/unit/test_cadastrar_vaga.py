from datetime import datetime, timedelta, timezone

import pytest

from app.domain.use_cases.cadastrar_vaga import CadastrarVaga, CadastrarVagaComando
from app.domain.value_objects import Janela, Localizacao, StatusVaga, TamanhoVeiculo
from tests.fakes import FakeVagaRepository

AGORA = datetime(2026, 8, 3, 8, 0, tzinfo=timezone.utc)


def _janela():
    return Janela(AGORA, AGORA + timedelta(hours=2))


def test_cadastra_vaga_com_sucesso():
    use_case = CadastrarVaga(FakeVagaRepository())

    vaga = use_case.executar(
        CadastrarVagaComando(
            anfitriao_id=1,
            localizacao=Localizacao(-8.05, -34.9),
            tamanho_suportado=TamanhoVeiculo.MEDIO,
            fotos=["foto1.jpg"],
            janelas_disponibilidade=[_janela()],
        )
    )

    assert vaga.id is not None
    assert vaga.status == StatusVaga.ATIVA


def test_rejeita_vaga_sem_foto():
    use_case = CadastrarVaga(FakeVagaRepository())

    with pytest.raises(ValueError):
        use_case.executar(
            CadastrarVagaComando(
                anfitriao_id=1,
                localizacao=Localizacao(-8.05, -34.9),
                tamanho_suportado=TamanhoVeiculo.MEDIO,
                fotos=[],
                janelas_disponibilidade=[_janela()],
            )
        )


def test_rejeita_vaga_sem_janela_disponibilidade():
    use_case = CadastrarVaga(FakeVagaRepository())

    with pytest.raises(ValueError):
        use_case.executar(
            CadastrarVagaComando(
                anfitriao_id=1,
                localizacao=Localizacao(-8.05, -34.9),
                tamanho_suportado=TamanhoVeiculo.MEDIO,
                fotos=["foto1.jpg"],
                janelas_disponibilidade=[],
            )
        )
