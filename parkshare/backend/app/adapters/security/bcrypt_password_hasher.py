from passlib.context import CryptContext

_pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")


class BcryptPasswordHasher:
    """Implementação de PasswordHasher (ports.security) via passlib/bcrypt."""

    def hash(self, senha: str) -> str:
        return _pwd_context.hash(senha)

    def verificar(self, senha: str, hash_: str) -> bool:
        return _pwd_context.verify(senha, hash_)
