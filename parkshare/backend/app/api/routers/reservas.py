from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status

from ...domain.entities import Reserva, Vaga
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
from ...ports.repositories import ReservaRepository, VagaRepository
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
    get_reserva_repository,
    get_vaga_repository,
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


def _buscar_reserva_ou_404(reservas: ReservaRepository, reserva_id: int) -> Reserva:
    reserva = reservas.buscar_por_id(reserva_id)
    if reserva is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"reserva {reserva_id} não encontrada"
        )
    return reserva


def _buscar_vaga_ou_404(vagas: VagaRepository, vaga_id: int) -> Vaga:
    vaga = vagas.buscar_por_id(vaga_id)
    if vaga is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail=f"vaga {vaga_id} não encontrada"
        )
    return vaga


def _exigir_motorista_dono(reserva: Reserva, motorista_id: int) -> None:
    if reserva.motorista_id != motorista_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="reserva não pertence ao usuário autenticado"
        )


def _exigir_anfitriao_dono(
    reserva: Reserva, anfitriao_id: int, vagas: VagaRepository
) -> None:
    vaga = _buscar_vaga_ou_404(vagas, reserva.vaga_id)
    if vaga.anfitriao_id != anfitriao_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="vaga não pertence ao usuário autenticado"
        )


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
    anfitriao_id: int = Depends(get_current_user_id),
    use_case: ListarReservasDaVaga = Depends(get_listar_reservas_da_vaga),
    vagas: VagaRepository = Depends(get_vaga_repository),
):
    vaga = _buscar_vaga_ou_404(vagas, vaga_id)
    if vaga.anfitriao_id != anfitriao_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="vaga não pertence ao usuário autenticado"
        )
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
    motorista_id: int = Depends(get_current_user_id),
    use_case: ConfirmarCheckout = Depends(get_confirmar_checkout),
    reservas: ReservaRepository = Depends(get_reserva_repository),
):
    reserva_atual = _buscar_reserva_ou_404(reservas, reserva_id)
    _exigir_motorista_dono(reserva_atual, motorista_id)
    try:
        reserva = use_case.executar(reserva_id)
    except DomainError as exc:
        raise _http_error(exc) from exc
    return _to_response(reserva)


@router.post("/{reserva_id}/cancelar", response_model=ReservaResponse)
def cancelar(
    reserva_id: int,
    payload: CancelarReservaRequest,
    usuario_id: int = Depends(get_current_user_id),
    use_case: CancelarReserva = Depends(get_cancelar_reserva),
    reservas: ReservaRepository = Depends(get_reserva_repository),
    vagas: VagaRepository = Depends(get_vaga_repository),
):
    reserva_atual = _buscar_reserva_ou_404(reservas, reserva_id)
    ator = AtorCancelamento(payload.ator)
    if ator == AtorCancelamento.MOTORISTA:
        _exigir_motorista_dono(reserva_atual, usuario_id)
    else:
        _exigir_anfitriao_dono(reserva_atual, usuario_id, vagas)

    agora = payload.agora or datetime.now(timezone.utc)
    try:
        reserva = use_case.executar(
            CancelarReservaComando(reserva_id=reserva_id, ator=ator, agora=agora)
        )
    except DomainError as exc:
        raise _http_error(exc) from exc
    return _to_response(reserva)


@router.post("/{reserva_id}/no-show", response_model=ReservaResponse)
def no_show(
    reserva_id: int,
    anfitriao_id: int = Depends(get_current_user_id),
    use_case: MarcarNoShow = Depends(get_marcar_no_show),
    reservas: ReservaRepository = Depends(get_reserva_repository),
    vagas: VagaRepository = Depends(get_vaga_repository),
):
    reserva_atual = _buscar_reserva_ou_404(reservas, reserva_id)
    _exigir_anfitriao_dono(reserva_atual, anfitriao_id, vagas)
    try:
        reserva = use_case.executar(reserva_id, datetime.now(timezone.utc))
    except DomainError as exc:
        raise _http_error(exc) from exc
    return _to_response(reserva)


@router.post("/{reserva_id}/overstay", response_model=ReservaResponse)
def overstay(
    reserva_id: int,
    payload: OverstayRequest,
    anfitriao_id: int = Depends(get_current_user_id),
    use_case: ProcessarOverstay = Depends(get_processar_overstay),
    reservas: ReservaRepository = Depends(get_reserva_repository),
    vagas: VagaRepository = Depends(get_vaga_repository),
):
    reserva_atual = _buscar_reserva_ou_404(reservas, reserva_id)
    _exigir_anfitriao_dono(reserva_atual, anfitriao_id, vagas)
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
    anfitriao_id: int = Depends(get_current_user_id),
    use_case: GerarAcesso = Depends(get_gerar_acesso),
    reservas: ReservaRepository = Depends(get_reserva_repository),
    vagas: VagaRepository = Depends(get_vaga_repository),
):
    reserva_atual = _buscar_reserva_ou_404(reservas, reserva_id)
    _exigir_anfitriao_dono(reserva_atual, anfitriao_id, vagas)
    try:
        reserva = use_case.executar(reserva_id, datetime.now(timezone.utc))
    except DomainError as exc:
        raise _http_error(exc) from exc
    return _to_response(reserva)
