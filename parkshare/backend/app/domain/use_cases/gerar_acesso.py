import secrets
from datetime import datetime

from ...ports.gateways import AccessGateway
from ...ports.repositories import ReservaRepository
from ..entities import Reserva
from ..exceptions import ReservaNaoEncontradaError, TransicaoInvalidaError
from ..value_objects import StatusReserva


class GerarAcesso:
    def __init__(self, reserva_repository: ReservaRepository, access_gateway: AccessGateway):
        self._reservas = reserva_repository
        self._access = access_gateway

    def executar(self, reserva_id: int, agora: datetime) -> Reserva:
        reserva = self._reservas.buscar_por_id(reserva_id)
        if reserva is None:
            raise ReservaNaoEncontradaError(f"reserva {reserva_id} não encontrada")
        if reserva.status != StatusReserva.CONFIRMADA:
            raise TransicaoInvalidaError("acesso só é gerado para reserva confirmada")
        if not (reserva.janela.inicio <= agora <= reserva.janela.fim):
            raise TransicaoInvalidaError("fora da janela reservada")

        sucesso = self._access.disparar_liberacao(reserva_id)
        if sucesso:
            reserva.gerar_codigo_acesso(secrets.token_hex(4))
        else:
            reserva.marcar_acesso_pendente()
        return self._reservas.salvar(reserva)
