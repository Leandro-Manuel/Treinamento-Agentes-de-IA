from typing import Protocol


class PasswordHasher(Protocol):
    def hash(self, senha: str) -> str: ...

    def verificar(self, senha: str, hash_: str) -> bool: ...


class IdentityMasker(Protocol):
    """Mascaramento de dados pessoais (C-03) — CPF e placa nunca são
    persistidos em texto plano, independentemente do ambiente."""

    def mascarar_cpf(self, cpf: str) -> str: ...

    def mascarar_placa(self, placa: str) -> str: ...
