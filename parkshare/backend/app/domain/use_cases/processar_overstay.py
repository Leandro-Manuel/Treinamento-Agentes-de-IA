from dataclasses import dataclass
from datetime import datetime

from ...ports.repositories import ReservaRepository
from ..entities import Reserva
from ..exceptions import ReservaNaoEncontradaError, TransicaoInvalidaError


@dataclass
class ProcessarOverstayComando:
    reserva_id: int
    agora: datetime
    valor_hora: float


class ProcessarOverstay:
    def __init__(self, reserva_repository: ReservaRepository):
        self._reservas = reserva_repository

    def executar(self, comando: ProcessarOverstayComando) -> Reserva:
        reserva = self._reservas.buscar_por_id(comando.reserva_id)
        if reserva is None:
            raise ReservaNaoEncontradaError(f"reserva {comando.reserva_id} não encontrada")
        if comando.agora <= reserva.janela.fim:
            raise TransicaoInvalidaError("reserva ainda dentro da janela — não há overstay")

        horas_excedentes = (comando.agora - reserva.janela.fim).total_seconds() / 3600
        cobranca = round(horas_excedentes * comando.valor_hora, 2)
        reserva.aplicar_overstay(cobranca)
        return self._reservas.salvar(reserva)
