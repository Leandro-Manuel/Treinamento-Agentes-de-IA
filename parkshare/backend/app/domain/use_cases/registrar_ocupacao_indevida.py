from datetime import datetime

from ...ports.repositories import VagaRepository
from ..entities import Vaga
from ..exceptions import VagaNaoEncontradaError


class RegistrarOcupacaoIndevida:
    def __init__(self, vaga_repository: VagaRepository):
        self._vagas = vaga_repository

    def executar(self, vaga_id: int, agora: datetime) -> Vaga:
        vaga = self._vagas.buscar_por_id(vaga_id)
        if vaga is None:
            raise VagaNaoEncontradaError(f"vaga {vaga_id} não encontrada")
        vaga.registrar_ocupacao_indevida(agora)
        return self._vagas.salvar(vaga)
