from ...ports.gateways import PaymentGateway
from ...ports.repositories import ReservaRepository
from ..entities import Reserva
from ..exceptions import ReservaNaoEncontradaError


class ConfirmarCheckout:
    def __init__(self, reserva_repository: ReservaRepository, payment_gateway: PaymentGateway):
        self._reservas = reserva_repository
        self._pagamento = payment_gateway

    def executar(self, reserva_id: int) -> Reserva:
        reserva = self._reservas.buscar_por_id(reserva_id)
        if reserva is None:
            raise ReservaNaoEncontradaError(f"reserva {reserva_id} não encontrada")

        reserva.concluir_checkout()
        self._pagamento.liberar(reserva_id)
        return self._reservas.salvar(reserva)
