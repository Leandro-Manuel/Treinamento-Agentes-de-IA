from datetime import datetime

from ...ports.gateways import PaymentGateway
from ...ports.repositories import ReservaRepository
from ..entities import Reserva
from ..exceptions import ReservaNaoEncontradaError, TransicaoInvalidaError


class MarcarNoShow:
    def __init__(self, reserva_repository: ReservaRepository, payment_gateway: PaymentGateway):
        self._reservas = reserva_repository
        self._pagamento = payment_gateway

    def executar(self, reserva_id: int, agora: datetime) -> Reserva:
        reserva = self._reservas.buscar_por_id(reserva_id)
        if reserva is None:
            raise ReservaNaoEncontradaError(f"reserva {reserva_id} não encontrada")
        if agora <= reserva.janela.fim:
            raise TransicaoInvalidaError("janela reservada ainda não terminou")

        reserva.marcar_no_show()
        self._pagamento.liberar(reserva_id)
        return self._reservas.salvar(reserva)
