import hashlib
import hmac

from ...config import get_settings


class HmacIdentityMasker:
    """Implementação de IdentityMasker (ports.security). Usa HMAC-SHA256
    determinístico — permite checar duplicidade sem nunca persistir o valor
    original (C-03), diferente de bcrypt (que é salgado e não-determinístico,
    inadequado para busca por igualdade)."""

    def _hmac(self, valor: str) -> str:
        secret = get_settings().masking_secret.encode("utf-8")
        return hmac.new(secret, valor.encode("utf-8"), hashlib.sha256).hexdigest()

    def mascarar_cpf(self, cpf: str) -> str:
        apenas_digitos = "".join(c for c in cpf if c.isdigit())
        return self._hmac(apenas_digitos)

    def mascarar_placa(self, placa: str) -> str:
        return self._hmac(placa.strip().upper())
