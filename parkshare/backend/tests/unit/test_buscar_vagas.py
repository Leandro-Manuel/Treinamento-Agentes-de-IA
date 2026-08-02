from datetime import datetime, timedelta, timezone

from app.domain.use_cases.buscar_vagas import BuscarVagas
from app.domain.use_cases.cadastrar_vaga import CadastrarVaga, CadastrarVagaComando
from app.domain.value_objects import Janela, Localizacao, TamanhoVeiculo
from tests.fakes import FakeVagaRepository

AGORA = datetime(2026, 8, 3, 8, 0, tzinfo=timezone.utc)
RECIFE = Localizacao(-8.0476, -34.8770)
OLINDA_PERTO = Localizacao(-8.0089, -34.8553)  # ~6km de Recife
SP_LONGE = Localizacao(-23.5505, -46.6333)


def _cadastrar(repo, localizacao, tamanho):
    return CadastrarVaga(repo).executar(
        CadastrarVagaComando(
            anfitriao_id=1,
            localizacao=localizacao,
            tamanho_suportado=tamanho,
            fotos=["foto.jpg"],
            janelas_disponibilidade=[Janela(AGORA, AGORA + timedelta(hours=2))],
        )
    )


def test_busca_retorna_vagas_dentro_do_raio_e_compativeis():
    repo = FakeVagaRepository()
    _cadastrar(repo, RECIFE, TamanhoVeiculo.GRANDE)
    _cadastrar(repo, SP_LONGE, TamanhoVeiculo.GRANDE)

    resultado = BuscarVagas(repo).executar(RECIFE, raio_km=10, tamanho_veiculo=TamanhoVeiculo.MEDIO)

    assert len(resultado) == 1
    assert resultado[0].localizacao == RECIFE


def test_busca_exclui_vaga_incompativel_com_tamanho_do_veiculo():
    repo = FakeVagaRepository()
    _cadastrar(repo, RECIFE, TamanhoVeiculo.PEQUENO)

    resultado = BuscarVagas(repo).executar(RECIFE, raio_km=10, tamanho_veiculo=TamanhoVeiculo.GRANDE)

    assert resultado == []
