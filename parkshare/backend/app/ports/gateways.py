from typing import Protocol


class PaymentGateway(Protocol):
    """Porta de escrow mockado (C-01). Nenhuma implementação real de PSP
    nesta fase — apenas transições de estado local."""

    def reter(self, reserva_id: int, valor: float) -> bool: ...

    def liberar(self, reserva_id: int) -> None: ...

    def reverter(self, reserva_id: int) -> None: ...


class AccessGateway(Protocol):
    """Porta de integração de portaria simulada (C-02). Nenhuma chamada real
    a sistema físico de terceiros."""

    def disparar_liberacao(self, reserva_id: int) -> bool: ...
