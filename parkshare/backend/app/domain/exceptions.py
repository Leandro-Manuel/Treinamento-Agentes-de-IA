class DomainError(Exception):
    """Erro de regra de negócio do domínio ParkShare."""


class VagaNaoEncontradaError(DomainError):
    pass


class VagaIncompativelError(DomainError):
    pass


class JanelaIndisponivelError(DomainError):
    pass


class ReservaNaoEncontradaError(DomainError):
    pass


class TransicaoInvalidaError(DomainError):
    pass


class EmailJaCadastradoError(DomainError):
    pass


class CredenciaisInvalidasError(DomainError):
    pass
