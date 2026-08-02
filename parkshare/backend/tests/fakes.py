"""Implementações fake (in-memory) das portas, usadas só nos testes unitários
de domínio — nenhum teste de use case depende de banco ou rede."""

from itertools import count
from typing import Optional

from app.domain.entities import Reserva, Usuario, Vaga
from app.domain.exceptions import JanelaIndisponivelError
from app.domain.value_objects import Localizacao, StatusReserva, TamanhoVeiculo


class FakeUsuarioRepository:
    def __init__(self):
        self._por_id: dict[int, Usuario] = {}
        self._ids = count(1)

    def salvar(self, usuario: Usuario) -> Usuario:
        if usuario.id is None:
            usuario.id = next(self._ids)
        self._por_id[usuario.id] = usuario
        return usuario

    def buscar_por_id(self, usuario_id: int) -> Optional[Usuario]:
        return self._por_id.get(usuario_id)

    def buscar_por_email(self, email: str) -> Optional[Usuario]:
        return next((u for u in self._por_id.values() if u.email == email), None)


class FakeVagaRepository:
    def __init__(self):
        self._por_id: dict[int, Vaga] = {}
        self._ids = count(1)

    def salvar(self, vaga: Vaga) -> Vaga:
        if vaga.id is None:
            vaga.id = next(self._ids)
        self._por_id[vaga.id] = vaga
        return vaga

    def buscar_por_id(self, vaga_id: int) -> Optional[Vaga]:
        return self._por_id.get(vaga_id)

    def buscar_por_raio(
        self, centro: Localizacao, raio_km: float, tamanho_veiculo: TamanhoVeiculo
    ) -> list[Vaga]:
        return [
            v
            for v in self._por_id.values()
            if v.compativel_com(tamanho_veiculo) and v.localizacao.distancia_km(centro) <= raio_km
        ]

    def buscar_por_anfitriao(self, anfitriao_id: int) -> list[Vaga]:
        return [v for v in self._por_id.values() if v.anfitriao_id == anfitriao_id]


class FakeReservaRepository:
    """Simula, em memória, a mesma garantia de exclusividade de janela que o
    adapter SQL implementa via constraint de banco (NFR-04) — permite testar
    a regra de concorrência sem precisar de um banco real."""

    def __init__(self):
        self._por_id: dict[int, Reserva] = {}
        self._ids = count(1)

    def salvar(self, reserva: Reserva) -> Reserva:
        if reserva.id is None:
            conflito = any(
                r.vaga_id == reserva.vaga_id
                and r.status in (StatusReserva.PENDENTE, StatusReserva.CONFIRMADA)
                and r.janela.sobrepoe(reserva.janela)
                for r in self._por_id.values()
            )
            if conflito:
                raise JanelaIndisponivelError("já existe reserva ativa para esta vaga nesta janela")
            reserva.id = next(self._ids)
        self._por_id[reserva.id] = reserva
        return reserva

    def buscar_por_id(self, reserva_id: int) -> Optional[Reserva]:
        return self._por_id.get(reserva_id)

    def buscar_por_motorista(self, motorista_id: int) -> list[Reserva]:
        return [r for r in self._por_id.values() if r.motorista_id == motorista_id]

    def buscar_por_vaga(self, vaga_id: int) -> list[Reserva]:
        return [r for r in self._por_id.values() if r.vaga_id == vaga_id]


class FakePaymentGateway:
    def __init__(self, sempre_falha: bool = False):
        self.sempre_falha = sempre_falha
        self.chamadas: list[str] = []

    def reter(self, reserva_id: int, valor: float) -> bool:
        self.chamadas.append(f"reter:{reserva_id}:{valor}")
        return not self.sempre_falha and valor > 0

    def liberar(self, reserva_id: int) -> None:
        self.chamadas.append(f"liberar:{reserva_id}")

    def reverter(self, reserva_id: int) -> None:
        self.chamadas.append(f"reverter:{reserva_id}")


class FakeAccessGateway:
    def __init__(self, sempre_falha: bool = False):
        self.sempre_falha = sempre_falha

    def disparar_liberacao(self, reserva_id: int) -> bool:
        return not self.sempre_falha


class FakePasswordHasher:
    """Não usa bcrypt de verdade — só para acelerar os testes de domínio,
    que não precisam validar o algoritmo criptográfico, apenas o contrato."""

    def hash(self, senha: str) -> str:
        return f"hash::{senha}"

    def verificar(self, senha: str, hash_: str) -> bool:
        return hash_ == f"hash::{senha}"


class FakeIdentityMasker:
    def mascarar_cpf(self, cpf: str) -> str:
        return f"cpf_masked::{cpf}"

    def mascarar_placa(self, placa: str) -> str:
        return f"placa_masked::{placa}"
