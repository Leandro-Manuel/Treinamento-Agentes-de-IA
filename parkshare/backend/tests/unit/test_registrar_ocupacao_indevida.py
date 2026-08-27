from datetime import datetime, timedelta, timezone

import pytest

from app.domain.entities import Vaga
from app.domain.exceptions import VagaNaoEncontradaError
from app.domain.use_cases.registrar_ocupacao_indevida import RegistrarOcupacaoIndevida
from app.domain.value_objects import Janela, Localizacao, StatusVaga, TamanhoVeiculo
from tests.fakes import FakeVagaRepository

AGORA = datetime(2026, 8, 3, 8, 0, tzinfo=timezone.utc)


def _vaga_ativa(repo: FakeVagaRepository) -> Vaga:
    vaga = Vaga(
        id=None,
        anfitriao_id=1,
        localizacao=Localizacao(-8.05, -34.9),
        tamanho_suportado=TamanhoVeiculo.MEDIO,
        fotos=["foto.jpg"],
        janelas_disponibilidade=[Janela(AGORA, AGORA + timedelta(hours=8))],
    )
    return repo.salvar(vaga)


def test_registrar_ocupacao_indevida_acumula_ocorrencias():
    repo = FakeVagaRepository()
    vaga = _vaga_ativa(repo)

    RegistrarOcupacaoIndevida(repo).executar(vaga.id, AGORA)
    resultado = RegistrarOcupacaoIndevida(repo).executar(vaga.id, AGORA + timedelta(hours=1))

    assert len(resultado.ocorrencias_ocupacao_indevida) == 2


def test_registrar_ocupacao_indevida_nao_muda_status_da_vaga():
    repo = FakeVagaRepository()
    vaga = _vaga_ativa(repo)

    resultado = RegistrarOcupacaoIndevida(repo).executar(vaga.id, AGORA)

    assert resultado.status == StatusVaga.ATIVA


def test_registrar_ocupacao_indevida_em_vaga_inexistente_falha():
    repo = FakeVagaRepository()

    with pytest.raises(VagaNaoEncontradaError):
        RegistrarOcupacaoIndevida(repo).executar(999, AGORA)
