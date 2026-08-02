from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status

from ...domain.exceptions import (
    DomainError,
    JanelaIndisponivelError,
    ReservaNaoEncontradaError,
    TransicaoInvalidaError,
    VagaIncompativelError,
    VagaNaoEncontradaError,
)
from ...domain.use_cases.cancelar_reserva import AtorCancelamento, CancelarReserva, CancelarReservaComando
from ...domain.use_cases.confirmar_checkout import ConfirmarCheckout
from ...domain.use_cases.criar_reserva import CriarReserva, CriarReservaComando
from ...domain.use_cases.gerar_acesso import GerarAcesso
from ...domain.use_cases.listar_minhas_reservas import ListarMinhasReservas, ListarReservasDaVaga
from ...domain.use_cases.marcar_no_show import MarcarNoShow
from ...domain.use_cases.processar_overstay import ProcessarOverstay, ProcessarOverstayComando
from ...domain.value_objects import Janela
from ..deps import (
    get_cancelar_reserva,
    get_confirmar_checkout,
    get_criar_reserva,
    get_current_user_id,
    get_gerar_acesso,
    get_identity_masker,
    get_listar_minhas_reservas,
    get_listar_reservas_da_vaga,
    get_marcar_no_show,
    get_processar_overstay,
)
from ..schemas import (
    CancelarReservaRequest,
    OverstayRequest,
    ReservaCreateRequest,
    ReservaResponse,
)

router = APIRouter(prefix="/reservas", tags=["reservas"])

_DOMAIN_ERROR_STATUS = {
    VagaNaoEncontradaError: status.HTTP_404_NOT_FOUND,
    ReservaNaoEncontradaError: status.HTTP_404_NOT_FOUND,
    VagaIncompativelError: status.HTTP_422_UNPROCESSABLE_ENTITY,
    JanelaIndisponivelError: status.HTTP_409_CONFLICT,
    TransicaoInvalidaError: status.HTTP_409_CONFLICT,
}


def _http_error(exc: DomainError) -> HTTPException:
    codigo = _DOMAIN_ERROR_STATUS.get(type(exc), status.HTTP_400_BAD_REQUEST)
    return HTTPException(status_code=codigo, detail=str(exc))


def _to_response(reserva) -> ReservaResponse:
    return ReservaResponse(
        id=reserva.id,
        vaga_id=reserva.vaga_id,
        motorista_id=reserva.motorista_id,
        tamanho_veiculo=reserva.tamanho_veiculo,
        inicio=reserva.janela.inicio,
        fim=reserva.janela.fim,
        status=reserva.status,
        status_pagamento=reserva.status_pagamento,
        codigo_acesso=reserva.codigo_acesso,
        acesso_pendente=reserva.acesso_pendente,
        overstay_cobranca=reserva.overstay_cobranca,
        penalidade_cancelamento=reserva.penalidade_cancelamento,
    )


@router.get("/minhas", response_model=list[ReservaResponse])
def minhas_reservas(
    motorista_id: int = Depends(get_current_user_id),
    use_case: ListarMinhasReservas = Depends(get_listar_minhas_reservas),
):
    return [_to_response(r) for r in use_case.executar(motorista_id)]


@router.get("/vaga/{vaga_id}", response_model=list[ReservaResponse])
def reservas_da_vaga(
    vaga_id: int,
    _: int = Depends(get_current_user_id),
    use_case: ListarReservasDaVaga = Depends(get_listar_reservas_da_vaga),
):
    return [_to_response(r) for r in use_case.executar(vaga_id)]


@router.post("", status_code=status.HTTP_201_CREATED, response_model=ReservaResponse)
def criar(
    payload: ReservaCreateRequest,
    motorista_id: int = Depends(get_current_user_id),
    use_case: CriarReserva = Depends(get_criar_reserva),
    masker=Depends(get_identity_masker),
):
    try:
        reserva = use_case.executar(
            CriarReservaComando(
                vaga_id=payload.vaga_id,
                motorista_id=motorista_id,
                placa_hash=masker.mascarar_placa(payload.placa),
                tamanho_veiculo=payload.tamanho_veiculo,
                janela=Janela(payload.inicio, payload.fim),
                valor=payload.valor,
            )
        )
    except DomainError as exc:
        raise _http_error(exc) from exc
    return _to_response(reserva)


@router.post("/{reserva_id}/checkout", response_model=ReservaResponse)
def checkout(
    reserva_id: int,
    _: int = Depends(get_current_user_id),
    use_case: ConfirmarCheckout = Depends(get_confirmar_checkout),
):
    try:
        reserva = use_case.executar(reserva_id)
    except DomainError as exc:
        raise _http_error(exc) from exc
    return _to_response(reserva)


@router.post("/{reserva_id}/cancelar", response_model=ReservaResponse)
def cancelar(
    reserva_id: int,
    payload: CancelarReservaRequest,
    _: int = Depends(get_current_user_id),
    use_case: CancelarReserva = Depends(get_cancelar_reserva),
):
    agora = payload.agora or datetime.now(timezone.utc)
    try:
        reserva = use_case.executar(
            CancelarReservaComando(
                reserva_id=reserva_id, ator=AtorCancelamento(payload.ator), agora=agora
            )
        )
    except DomainError as exc:
        raise _http_error(exc) from exc
    return _to_response(reserva)


@router.post("/{reserva_id}/no-show", response_model=ReservaResponse)
def no_show(
    reserva_id: int,
    _: int = Depends(get_current_user_id),
    use_case: MarcarNoShow = Depends(get_marcar_no_show),
):
    try:
        reserva = use_case.executar(reserva_id, datetime.now(timezone.utc))
    except DomainError as exc:
        raise _http_error(exc) from exc
    return _to_response(reserva)


@router.post("/{reserva_id}/overstay", response_model=ReservaResponse)
def overstay(
    reserva_id: int,
    payload: OverstayRequest,
    _: int = Depends(get_current_user_id),
    use_case: ProcessarOverstay = Depends(get_processar_overstay),
):
    try:
        reserva = use_case.executar(
            ProcessarOverstayComando(
                reserva_id=reserva_id, agora=payload.agora, valor_hora=payload.valor_hora
            )
        )
    except DomainError as exc:
        raise _http_error(exc) from exc
    return _to_response(reserva)


@router.post("/{reserva_id}/acesso", response_model=ReservaResponse)
def gerar_acesso(
    reserva_id: int,
    _: int = Depends(get_current_user_id),
    use_case: GerarAcesso = Depends(get_gerar_acesso),
):
    try:
        reserva = use_case.executar(reserva_id, datetime.now(timezone.utc))
    except DomainError as exc:
        raise _http_error(exc) from exc
    return _to_response(reserva)
