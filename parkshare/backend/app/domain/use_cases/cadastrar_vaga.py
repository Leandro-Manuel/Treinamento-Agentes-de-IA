from dataclasses import dataclass

from ...ports.repositories import VagaRepository
from ..entities import Vaga
from ..value_objects import Janela, Localizacao, StatusVaga, TamanhoVeiculo


@dataclass
class CadastrarVagaComando:
    anfitriao_id: int
    localizacao: Localizacao
    tamanho_suportado: TamanhoVeiculo
    fotos: list[str]
    janelas_disponibilidade: list[Janela]


class CadastrarVaga:
    def __init__(self, vaga_repository: VagaRepository):
        self._vagas = vaga_repository

    def executar(self, comando: CadastrarVagaComando) -> Vaga:
        if not comando.fotos:
            raise ValueError("vaga precisa de ao menos uma foto")
        if not comando.janelas_disponibilidade:
            raise ValueError("vaga precisa de ao menos uma janela de disponibilidade")

        vaga = Vaga(
            id=None,
            anfitriao_id=comando.anfitriao_id,
            localizacao=comando.localizacao,
            tamanho_suportado=comando.tamanho_suportado,
            fotos=comando.fotos,
            janelas_disponibilidade=comando.janelas_disponibilidade,
            status=StatusVaga.ATIVA,
        )
        return self._vagas.salvar(vaga)
