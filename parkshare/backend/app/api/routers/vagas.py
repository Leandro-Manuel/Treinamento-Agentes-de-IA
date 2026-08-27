from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status

from ...domain.exceptions import DomainError, TransicaoInvalidaError, VagaNaoEncontradaError
from ...domain.use_cases.buscar_vagas import BuscarVagas
from ...domain.use_cases.cadastrar_vaga import CadastrarVaga, CadastrarVagaComando
from ...domain.use_cases.listar_minhas_vagas import ListarMinhasVagas
from ...domain.use_cases.obter_vaga import ObterVaga
from ...domain.use_cases.registrar_ocupacao_indevida import RegistrarOcupacaoIndevida
from ...domain.use_cases.reportar_vaga import ReportarVaga
from ...domain.value_objects import Janela, Localizacao, TamanhoVeiculo
from ...ports.repositories import VagaRepository
from ..deps import (
    get_buscar_vagas,
    get_cadastrar_vaga,
    get_current_user_id,
    get_listar_minhas_vagas,
    get_obter_vaga,
    get_registrar_ocupacao_indevida,
    get_reportar_vaga,
    get_vaga_repository,
)
from ..schemas import JanelaRequest, VagaCreateRequest, VagaResponse

router = APIRouter(prefix="/vagas", tags=["vagas"])

_DOMAIN_ERROR_STATUS = {
    VagaNaoEncontradaError: status.HTTP_404_NOT_FOUND,
    TransicaoInvalidaError: status.HTTP_409_CONFLICT,
}


def _http_error(exc: DomainError) -> HTTPException:
    codigo = _DOMAIN_ERROR_STATUS.get(type(exc), status.HTTP_400_BAD_REQUEST)
    return HTTPException(status_code=codigo, detail=str(exc))


def _to_response(vaga) -> VagaResponse:
    return VagaResponse(
        id=vaga.id,
        anfitriao_id=vaga.anfitriao_id,
        latitude=vaga.localizacao.latitude,
        longitude=vaga.localizacao.longitude,
        tamanho_suportado=vaga.tamanho_suportado,
        fotos=vaga.fotos,
        status=vaga.status,
        janelas_disponibilidade=[
            JanelaRequest(inicio=j.inicio, fim=j.fim) for j in vaga.janelas_disponibilidade
        ],
    )


@router.post("", status_code=status.HTTP_201_CREATED, response_model=VagaResponse)
def cadastrar(
    payload: VagaCreateRequest,
    anfitriao_id: int = Depends(get_current_user_id),
    use_case: CadastrarVaga = Depends(get_cadastrar_vaga),
):
    try:
        vaga = use_case.executar(
            CadastrarVagaComando(
                anfitriao_id=anfitriao_id,
                localizacao=Localizacao(payload.latitude, payload.longitude),
                tamanho_suportado=payload.tamanho_suportado,
                fotos=payload.fotos,
                janelas_disponibilidade=[
                    Janela(j.inicio, j.fim) for j in payload.janelas_disponibilidade
                ],
            )
        )
    except ValueError as exc:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail=str(exc)) from exc
    return _to_response(vaga)


@router.get("/minhas", response_model=list[VagaResponse])
def minhas_vagas(
    anfitriao_id: int = Depends(get_current_user_id),
    use_case: ListarMinhasVagas = Depends(get_listar_minhas_vagas),
):
    return [_to_response(v) for v in use_case.executar(anfitriao_id)]


@router.get("", response_model=list[VagaResponse])
def buscar(
    latitude: float,
    longitude: float,
    raio_km: float = 5.0,
    tamanho_veiculo: TamanhoVeiculo = TamanhoVeiculo.PEQUENO,
    use_case: BuscarVagas = Depends(get_buscar_vagas),
):
    vagas = use_case.executar(Localizacao(latitude, longitude), raio_km, tamanho_veiculo)
    return [_to_response(v) for v in vagas]


@router.get("/{vaga_id}", response_model=VagaResponse)
def obter(vaga_id: int, use_case: ObterVaga = Depends(get_obter_vaga)):
    try:
        vaga = use_case.executar(vaga_id)
    except DomainError as exc:
        raise _http_error(exc) from exc
    return _to_response(vaga)


@router.post("/{vaga_id}/denunciar", response_model=VagaResponse)
def denunciar(
    vaga_id: int,
    _: int = Depends(get_current_user_id),
    use_case: ReportarVaga = Depends(get_reportar_vaga),
):
    try:
        vaga = use_case.executar(vaga_id)
    except DomainError as exc:
        raise _http_error(exc) from exc
    return _to_response(vaga)


@router.post("/{vaga_id}/ocupacao-indevida", response_model=VagaResponse)
def registrar_ocupacao_indevida(
    vaga_id: int,
    anfitriao_id: int = Depends(get_current_user_id),
    use_case: RegistrarOcupacaoIndevida = Depends(get_registrar_ocupacao_indevida),
    vagas: VagaRepository = Depends(get_vaga_repository),
):
    vaga_atual = vagas.buscar_por_id(vaga_id)
    if vaga_atual is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"vaga {vaga_id} não encontrada")
    if vaga_atual.anfitriao_id != anfitriao_id:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN, detail="vaga não pertence ao usuário autenticado"
        )
    try:
        vaga = use_case.executar(vaga_id, datetime.now(timezone.utc))
    except DomainError as exc:
        raise _http_error(exc) from exc
    return _to_response(vaga)
