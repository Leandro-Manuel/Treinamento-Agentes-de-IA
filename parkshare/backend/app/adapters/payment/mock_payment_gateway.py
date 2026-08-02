class MockPaymentGateway:
    """Implementação de PaymentGateway (C-01). Nenhuma chamada de rede —
    apenas simula o resultado da retenção. `sempre_falha` existe para permitir
    exercitar deterministicamente o caminho de recusa/expiração em teste e
    demonstração, sem depender de aleatoriedade real."""

    def __init__(self, sempre_falha: bool = False):
        self._sempre_falha = sempre_falha

    def reter(self, reserva_id: int, valor: float) -> bool:
        if self._sempre_falha:
            return False
        return valor > 0

    def liberar(self, reserva_id: int) -> None:
        return None

    def reverter(self, reserva_id: int) -> None:
        return None
