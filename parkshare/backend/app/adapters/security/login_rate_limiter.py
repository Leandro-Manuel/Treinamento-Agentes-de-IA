from collections import defaultdict
from datetime import datetime, timedelta


class LoginRateLimiter:
    """Bloqueia tentativas de login por email após muitas falhas seguidas.

    Estado em memória de processo — não compartilha bloqueios entre múltiplos
    workers/instâncias, o que é aceitável para o escopo deste MVP.
    """

    def __init__(self, max_tentativas: int = 5, janela_bloqueio: timedelta = timedelta(minutes=1)):
        self._max_tentativas = max_tentativas
        self._janela_bloqueio = janela_bloqueio
        self._falhas_por_email: dict[str, list[datetime]] = defaultdict(list)

    def _falhas_recentes(self, email: str, agora: datetime) -> list[datetime]:
        falhas = [t for t in self._falhas_por_email[email] if agora - t < self._janela_bloqueio]
        self._falhas_por_email[email] = falhas
        return falhas

    def bloqueado(self, email: str, agora: datetime) -> bool:
        return len(self._falhas_recentes(email, agora)) >= self._max_tentativas

    def registrar_falha(self, email: str, agora: datetime) -> None:
        self._falhas_por_email[email].append(agora)

    def registrar_sucesso(self, email: str) -> None:
        self._falhas_por_email.pop(email, None)
