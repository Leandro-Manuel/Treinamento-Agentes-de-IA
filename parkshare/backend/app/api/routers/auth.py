from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status

from ...adapters.security.jwt_auth import criar_token
from ...adapters.security.login_rate_limiter import LoginRateLimiter
from ...domain.exceptions import CredenciaisInvalidasError, EmailJaCadastradoError
from ...domain.use_cases.autenticar_usuario import AutenticarUsuario, AutenticarUsuarioComando
from ...domain.use_cases.registrar_usuario import RegistrarUsuario, RegistrarUsuarioComando
from ..deps import get_autenticar_usuario, get_login_rate_limiter, get_registrar_usuario
from ..schemas import LoginRequest, RegistrarUsuarioRequest, TokenResponse

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/registrar", status_code=status.HTTP_201_CREATED, response_model=TokenResponse)
def registrar(
    payload: RegistrarUsuarioRequest,
    use_case: RegistrarUsuario = Depends(get_registrar_usuario),
):
    try:
        usuario = use_case.executar(
            RegistrarUsuarioComando(
                nome=payload.nome, email=payload.email, senha=payload.senha, cpf=payload.cpf
            )
        )
    except EmailJaCadastradoError as exc:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail=str(exc)) from exc
    return TokenResponse(access_token=criar_token(usuario.id))


@router.post("/login", response_model=TokenResponse)
def login(
    payload: LoginRequest,
    use_case: AutenticarUsuario = Depends(get_autenticar_usuario),
    limiter: LoginRateLimiter = Depends(get_login_rate_limiter),
):
    agora = datetime.now(timezone.utc)
    if limiter.bloqueado(payload.email, agora):
        raise HTTPException(
            status_code=status.HTTP_429_TOO_MANY_REQUESTS,
            detail="muitas tentativas de login — aguarde antes de tentar novamente",
        )
    try:
        usuario = use_case.executar(
            AutenticarUsuarioComando(email=payload.email, senha=payload.senha)
        )
    except CredenciaisInvalidasError as exc:
        limiter.registrar_falha(payload.email, agora)
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail=str(exc)) from exc
    limiter.registrar_sucesso(payload.email)
    return TokenResponse(access_token=criar_token(usuario.id))
