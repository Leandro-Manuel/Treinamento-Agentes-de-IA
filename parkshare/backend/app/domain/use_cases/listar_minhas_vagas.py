from ...ports.repositories import VagaRepository
from ..entities import Vaga


class ListarMinhasVagas:
    def __init__(self, vaga_repository: VagaRepository):
        self._vagas = vaga_repository

    def executar(self, anfitriao_id: int) -> list[Vaga]:
        return self._vagas.buscar_por_anfitriao(anfitriao_id)
