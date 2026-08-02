from ...ports.repositories import ReservaRepository
from ..entities import Reserva


class ListarMinhasReservas:
    def __init__(self, reserva_repository: ReservaRepository):
        self._reservas = reserva_repository

    def executar(self, motorista_id: int) -> list[Reserva]:
        return self._reservas.buscar_por_motorista(motorista_id)


class ListarReservasDaVaga:
    def __init__(self, reserva_repository: ReservaRepository):
        self._reservas = reserva_repository

    def executar(self, vaga_id: int) -> list[Reserva]:
        return self._reservas.buscar_por_vaga(vaga_id)
