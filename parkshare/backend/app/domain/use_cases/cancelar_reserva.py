from dataclasses import dataclass
from datetime import datetime
from enum import Enum

from ...ports.gateways import PaymentGateway
from ...ports.repositories import ReservaRepository
from ..entities import Reserva
from ..exceptions import ReservaNaoEncontradaError

LIMITE_ANTECEDENCIA_HORAS_PADRAO = 2.0


class AtorCancelamento(str, Enum):
    ANFITRIAO = "anfitriao"
    MOTORISTA = "motorista"


@dataclass
class CancelarReservaComando:
    reserva_id: int
    ator: AtorCancelamento
    agora: datetime


class CancelarReserva:
    def __init__(
        self,
        reserva_repository: ReservaRepository,
        payment_gateway: PaymentGateway,
        limite_antecedencia_horas: float = LIMITE_ANTECEDENCIA_HORAS_PADRAO,
    ):
        self._reservas = reserva_repository
        self._pagamento = payment_gateway
        self._limite_horas = limite_antecedencia_horas

    def executar(self, comando: CancelarReservaComando) -> Reserva:
        reserva = self._reservas.buscar_por_id(comando.reserva_id)
        if reserva is None:
            raise ReservaNaoEncontradaError(f"reserva {comando.reserva_id} não encontrada")

        antecedencia_horas = (reserva.janela.inicio - comando.agora).total_seconds() / 3600
        penalidade = (
            comando.ator == AtorCancelamento.ANFITRIAO and antecedencia_horas < self._limite_horas
        )

        reserva.cancelar(penalidade=penalidade)
        self._pagamento.reverter(comando.reserva_id)
        return self._reservas.salvar(reserva)
