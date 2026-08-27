from datetime import datetime, timedelta, timezone

import pytest

from app.domain.entities import Vaga
from app.domain.exceptions import VagaNaoEncontradaError
from app.domain.use_cases.obter_vaga import ObterVaga
from app.domain.value_objects import Janela, Localizacao, TamanhoVeiculo
from tests.fakes import FakeVagaRepository

AGORA = datetime(2026, 8, 3, 8, 0, tzinfo=timezone.utc)


def test_obtem_vaga_existente():
    repo = FakeVagaRepository()
    vaga = repo.salvar(
        Vaga(
            id=None,
            anfitriao_id=1,
            localizacao=Localizacao(-8.05, -34.9),
            tamanho_suportado=TamanhoVeiculo.MEDIO,
            fotos=["f.jpg"],
            janelas_disponibilidade=[Janela(AGORA, AGORA + timedelta(hours=2))],
        )
    )

    resultado = ObterVaga(repo).executar(vaga.id)

    assert resultado.id == vaga.id


def test_obter_vaga_inexistente_falha():
    repo = FakeVagaRepository()

    with pytest.raises(VagaNaoEncontradaError):
        ObterVaga(repo).executar(999)
