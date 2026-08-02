from typing import Optional, Protocol

from ..domain.entities import Reserva, Usuario, Vaga
from ..domain.value_objects import Janela, Localizacao, TamanhoVeiculo


class UsuarioRepository(Protocol):
    def salvar(self, usuario: Usuario) -> Usuario: ...

    def buscar_por_id(self, usuario_id: int) -> Optional[Usuario]: ...

    def buscar_por_email(self, email: str) -> Optional[Usuario]: ...


class VagaRepository(Protocol):
    def salvar(self, vaga: Vaga) -> Vaga: ...

    def buscar_por_id(self, vaga_id: int) -> Optional[Vaga]: ...

    def buscar_por_raio(
        self, centro: Localizacao, raio_km: float, tamanho_veiculo: TamanhoVeiculo
    ) -> list[Vaga]: ...

    def buscar_por_anfitriao(self, anfitriao_id: int) -> list[Vaga]: ...


class ReservaRepository(Protocol):
    def salvar(self, reserva: Reserva) -> Reserva:
        """Persiste a reserva. Deve levantar JanelaIndisponivelError se a
        constraint de exclusividade de janela (vaga_id, janela) for violada —
        inclusive sob concorrência real, traduzindo o erro de integridade do
        banco para o domínio (NFR-04)."""
        ...

    def buscar_por_id(self, reserva_id: int) -> Optional[Reserva]: ...

    def buscar_por_motorista(self, motorista_id: int) -> list[Reserva]: ...

    def buscar_por_vaga(self, vaga_id: int) -> list[Reserva]: ...
