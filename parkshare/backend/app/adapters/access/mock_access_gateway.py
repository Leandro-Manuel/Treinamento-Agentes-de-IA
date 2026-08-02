import random


class MockAccessGateway:
    """Implementação de AccessGateway (C-02). Simula o webhook de portaria —
    nenhuma chamada real a sistema físico de terceiros. `taxa_falha` permite
    exercitar deterministicamente o caminho de erro (FR-04 / NFR-01)."""

    def __init__(self, taxa_falha: float = 0.0):
        self._taxa_falha = taxa_falha

    def disparar_liberacao(self, reserva_id: int) -> bool:
        if self._taxa_falha <= 0:
            return True
        return random.random() >= self._taxa_falha
