from dataclasses import dataclass

from ...ports.gateways import PaymentGateway
from ...ports.repositories import ReservaRepository, VagaRepository
from ..entities import Reserva
from ..exceptions import JanelaIndisponivelError, VagaIncompativelError, VagaNaoEncontradaError
from ..value_objects import Janela, TamanhoVeiculo


@dataclass
class CriarReservaComando:
    vaga_id: int
    motorista_id: int
    placa_hash: str
    tamanho_veiculo: TamanhoVeiculo
    janela: Janela
    valor: float


class CriarReserva:
    def __init__(
        self,
        vaga_repository: VagaRepository,
        reserva_repository: ReservaRepository,
        payment_gateway: PaymentGateway,
    ):
        self._vagas = vaga_repository
        self._reservas = reserva_repository
        self._pagamento = payment_gateway

    def executar(self, comando: CriarReservaComando) -> Reserva:
        vaga = self._vagas.buscar_por_id(comando.vaga_id)
        if vaga is None:
            raise VagaNaoEncontradaError(f"vaga {comando.vaga_id} não encontrada")
        if not vaga.compativel_com(comando.tamanho_veiculo):
            raise VagaIncompativelError("tamanho do veículo incompatível com a vaga")
        if not vaga.aceita_janela(comando.janela):
            raise JanelaIndisponivelError("janela fora da disponibilidade cadastrada da vaga")

        reserva = Reserva(
            id=None,
            vaga_id=comando.vaga_id,
            motorista_id=comando.motorista_id,
            placa_hash=comando.placa_hash,
            tamanho_veiculo=comando.tamanho_veiculo,
            janela=comando.janela,
        )

        # Única fonte de verdade sobre exclusividade da janela é o adapter,
        # via constraint de banco (NFR-04). `salvar` levanta JanelaIndisponivelError
        # se outra reserva ativa já ocupa este slot — inclusive sob concorrência real.
        reserva = self._reservas.salvar(reserva)

        pagamento_retido = self._pagamento.reter(reserva.id, comando.valor)
        if pagamento_retido:
            reserva.confirmar_pagamento_retido()
        else:
            reserva.cancelar_por_falha_pagamento()
        return self._reservas.salvar(reserva)
