from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status

from ...domain.exceptions import VagaNaoEncontradaError
from ...domain.use_cases.buscar_vagas import BuscarVagas
from ...domain.use_cases.cadastrar_vaga import CadastrarVaga, CadastrarVagaComando
from ...domain.use_cases.listar_minhas_vagas import ListarMinhasVagas
from ...domain.use_cases.registrar_ocupacao_indevida import RegistrarOcupacaoIndevida
from ...domain.use_cases.reportar_vaga import ReportarVaga
from ...domain.value_objects import Janela, Localizacao, TamanhoVeiculo
from ..deps import (
    get_buscar_vagas,
    get_cadastrar_vaga,
    get_current_user_id,
    get_listar_minhas_vagas,
    get_registrar_ocupacao_indevida,
    get_reportar_vaga,
)
from ..schemas import JanelaRequest, VagaCreateRequest, VagaResponse

router = APIRouter(prefix="/vagas", tags=["vagas"])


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


@router.post("/{vaga_id}/denunciar", response_model=VagaResponse)
def denunciar(
    vaga_id: int,
    _: int = Depends(get_current_user_id),
    use_case: ReportarVaga = Depends(get_reportar_vaga),
):
    try:
        vaga = use_case.executar(vaga_id)
    except VagaNaoEncontradaError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return _to_response(vaga)


@router.post("/{vaga_id}/ocupacao-indevida", response_model=VagaResponse)
def registrar_ocupacao_indevida(
    vaga_id: int,
    _: int = Depends(get_current_user_id),
    use_case: RegistrarOcupacaoIndevida = Depends(get_registrar_ocupacao_indevida),
):
    try:
        vaga = use_case.executar(vaga_id, datetime.now(timezone.utc))
    except VagaNaoEncontradaError as exc:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=str(exc)) from exc
    return _to_response(vaga)
