from ...ports.repositories import VagaRepository
from ..entities import Vaga
from ..value_objects import Localizacao, TamanhoVeiculo


class BuscarVagas:
    def __init__(self, vaga_repository: VagaRepository):
        self._vagas = vaga_repository

    def executar(
        self, centro: Localizacao, raio_km: float, tamanho_veiculo: TamanhoVeiculo
    ) -> list[Vaga]:
        return self._vagas.buscar_por_raio(centro, raio_km, tamanho_veiculo)
