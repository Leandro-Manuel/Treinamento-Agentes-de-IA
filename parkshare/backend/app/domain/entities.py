from dataclasses import dataclass, field
from datetime import datetime
from typing import Optional

from .exceptions import TransicaoInvalidaError
from .value_objects import (
    Janela,
    Localizacao,
    StatusPagamento,
    StatusReserva,
    StatusVaga,
    TamanhoVeiculo,
    tamanho_cabe,
)


@dataclass
class Usuario:
    id: Optional[int]
    nome: str
    email: str
    senha_hash: str
    cpf_hash: str


@dataclass
class Vaga:
    id: Optional[int]
    anfitriao_id: int
    localizacao: Localizacao
    tamanho_suportado: TamanhoVeiculo
    fotos: list[str]
    janelas_disponibilidade: list[Janela]
    status: StatusVaga = StatusVaga.ATIVA
    ocorrencias_ocupacao_indevida: list[datetime] = field(default_factory=list)

    def compativel_com(self, tamanho_veiculo: TamanhoVeiculo) -> bool:
        return tamanho_cabe(tamanho_veiculo, self.tamanho_suportado)

    def aceita_janela(self, janela: Janela) -> bool:
        return any(disponivel.contem(janela) for disponivel in self.janelas_disponibilidade)

    def denunciar(self) -> None:
        if self.status != StatusVaga.ATIVA:
            raise TransicaoInvalidaError("só é possível denunciar uma vaga ativa")
        self.status = StatusVaga.EM_ANALISE

    def registrar_ocupacao_indevida(self, quando: datetime) -> None:
        self.ocorrencias_ocupacao_indevida.append(quando)


@dataclass
class Reserva:
    id: Optional[int]
    vaga_id: int
    motorista_id: int
    placa_hash: str
    tamanho_veiculo: TamanhoVeiculo
    janela: Janela
    status: StatusReserva = StatusReserva.PENDENTE
    status_pagamento: StatusPagamento = StatusPagamento.PENDENTE
    codigo_acesso: Optional[str] = None
    acesso_pendente: bool = False
    overstay_cobranca: Optional[float] = None
    penalidade_cancelamento: bool = False
    criado_em: Optional[datetime] = None

    def confirmar_pagamento_retido(self) -> None:
        if self.status != StatusReserva.PENDENTE:
            raise TransicaoInvalidaError("só é possível confirmar pagamento de reserva pendente")
        self.status = StatusReserva.CONFIRMADA
        self.status_pagamento = StatusPagamento.RETIDO

    def cancelar_por_falha_pagamento(self) -> None:
        if self.status != StatusReserva.PENDENTE:
            raise TransicaoInvalidaError("falha de pagamento só se aplica a reserva pendente")
        self.status = StatusReserva.CANCELADA
        self.status_pagamento = StatusPagamento.REVERTIDO

    def concluir_checkout(self) -> None:
        if self.status != StatusReserva.CONFIRMADA:
            raise TransicaoInvalidaError("checkout só se aplica a reserva confirmada")
        self.status = StatusReserva.CONCLUIDA
        self.status_pagamento = StatusPagamento.LIBERADO

    def cancelar(self, penalidade: bool) -> None:
        if self.status not in (StatusReserva.PENDENTE, StatusReserva.CONFIRMADA):
            raise TransicaoInvalidaError("reserva não pode mais ser cancelada neste estado")
        self.status = StatusReserva.CANCELADA
        self.status_pagamento = StatusPagamento.REVERTIDO
        self.penalidade_cancelamento = penalidade

    def marcar_no_show(self) -> None:
        if self.status != StatusReserva.CONFIRMADA:
            raise TransicaoInvalidaError("no-show só se aplica a reserva confirmada")
        self.status = StatusReserva.NO_SHOW
        self.status_pagamento = StatusPagamento.LIBERADO
        self.penalidade_cancelamento = True

    def aplicar_overstay(self, cobranca: float) -> None:
        if self.status != StatusReserva.CONFIRMADA:
            raise TransicaoInvalidaError("overstay só se aplica a reserva confirmada em andamento")
        self.overstay_cobranca = cobranca

    def gerar_codigo_acesso(self, codigo: str) -> None:
        self.codigo_acesso = codigo
        self.acesso_pendente = False

    def marcar_acesso_pendente(self) -> None:
        self.acesso_pendente = True
