from datetime import timedelta
from typing import Generator

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from .. import config
from ..adapters.access.mock_access_gateway import MockAccessGateway
from ..adapters.db.session import SessionLocal
from ..adapters.db.sqlalchemy_repositories import (
    SqlAlchemyReservaRepository,
    SqlAlchemyUsuarioRepository,
    SqlAlchemyVagaRepository,
)
from ..adapters.payment.mock_payment_gateway import MockPaymentGateway
from ..adapters.security.bcrypt_password_hasher import BcryptPasswordHasher
from ..adapters.security.hmac_identity_masker import HmacIdentityMasker
from ..adapters.security.jwt_auth import decodificar_token
from ..adapters.security.login_rate_limiter import LoginRateLimiter
from ..domain.use_cases.autenticar_usuario import AutenticarUsuario
from ..domain.use_cases.buscar_vagas import BuscarVagas
from ..domain.use_cases.cadastrar_vaga import CadastrarVaga
from ..domain.use_cases.cancelar_reserva import CancelarReserva
from ..domain.use_cases.confirmar_checkout import ConfirmarCheckout
from ..domain.use_cases.criar_reserva import CriarReserva
from ..domain.use_cases.gerar_acesso import GerarAcesso
from ..domain.use_cases.listar_minhas_reservas import ListarMinhasReservas, ListarReservasDaVaga
from ..domain.use_cases.listar_minhas_vagas import ListarMinhasVagas
from ..domain.use_cases.marcar_no_show import MarcarNoShow
from ..domain.use_cases.obter_vaga import ObterVaga
from ..domain.use_cases.processar_overstay import ProcessarOverstay
from ..domain.use_cases.registrar_ocupacao_indevida import RegistrarOcupacaoIndevida
from ..domain.use_cases.registrar_usuario import RegistrarUsuario
from ..domain.use_cases.reportar_vaga import ReportarVaga

_bearer_scheme = HTTPBearer()

_login_rate_limiter = LoginRateLimiter(
    max_tentativas=config.get_settings().login_max_tentativas,
    janela_bloqueio=timedelta(minutes=config.get_settings().login_janela_bloqueio_minutos),
)


def get_login_rate_limiter() -> LoginRateLimiter:
    return _login_rate_limiter


def get_db() -> Generator[Session, None, None]:
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def get_password_hasher() -> BcryptPasswordHasher:
    return BcryptPasswordHasher()


def get_identity_masker() -> HmacIdentityMasker:
    return HmacIdentityMasker()


def get_payment_gateway() -> MockPaymentGateway:
    return MockPaymentGateway()


def get_access_gateway() -> MockAccessGateway:
    settings = config.get_settings()
    return MockAccessGateway(taxa_falha=settings.access_gateway_taxa_falha)


def get_usuario_repository(db: Session = Depends(get_db)) -> SqlAlchemyUsuarioRepository:
    return SqlAlchemyUsuarioRepository(db)


def get_vaga_repository(db: Session = Depends(get_db)) -> SqlAlchemyVagaRepository:
    return SqlAlchemyVagaRepository(db)


def get_reserva_repository(db: Session = Depends(get_db)) -> SqlAlchemyReservaRepository:
    return SqlAlchemyReservaRepository(db)


def get_registrar_usuario(
    usuarios: SqlAlchemyUsuarioRepository = Depends(get_usuario_repository),
    hasher: BcryptPasswordHasher = Depends(get_password_hasher),
    masker: HmacIdentityMasker = Depends(get_identity_masker),
) -> RegistrarUsuario:
    return RegistrarUsuario(usuarios, hasher, masker)


def get_autenticar_usuario(
    usuarios: SqlAlchemyUsuarioRepository = Depends(get_usuario_repository),
    hasher: BcryptPasswordHasher = Depends(get_password_hasher),
) -> AutenticarUsuario:
    return AutenticarUsuario(usuarios, hasher)


def get_cadastrar_vaga(
    vagas: SqlAlchemyVagaRepository = Depends(get_vaga_repository),
) -> CadastrarVaga:
    return CadastrarVaga(vagas)


def get_buscar_vagas(vagas: SqlAlchemyVagaRepository = Depends(get_vaga_repository)) -> BuscarVagas:
    return BuscarVagas(vagas)


def get_reportar_vaga(
    vagas: SqlAlchemyVagaRepository = Depends(get_vaga_repository),
) -> ReportarVaga:
    return ReportarVaga(vagas)


def get_registrar_ocupacao_indevida(
    vagas: SqlAlchemyVagaRepository = Depends(get_vaga_repository),
) -> RegistrarOcupacaoIndevida:
    return RegistrarOcupacaoIndevida(vagas)


def get_criar_reserva(
    vagas: SqlAlchemyVagaRepository = Depends(get_vaga_repository),
    reservas: SqlAlchemyReservaRepository = Depends(get_reserva_repository),
    pagamento: MockPaymentGateway = Depends(get_payment_gateway),
) -> CriarReserva:
    return CriarReserva(vagas, reservas, pagamento)


def get_confirmar_checkout(
    reservas: SqlAlchemyReservaRepository = Depends(get_reserva_repository),
    pagamento: MockPaymentGateway = Depends(get_payment_gateway),
) -> ConfirmarCheckout:
    return ConfirmarCheckout(reservas, pagamento)


def get_cancelar_reserva(
    reservas: SqlAlchemyReservaRepository = Depends(get_reserva_repository),
    pagamento: MockPaymentGateway = Depends(get_payment_gateway),
) -> CancelarReserva:
    return CancelarReserva(reservas, pagamento)


def get_marcar_no_show(
    reservas: SqlAlchemyReservaRepository = Depends(get_reserva_repository),
    pagamento: MockPaymentGateway = Depends(get_payment_gateway),
) -> MarcarNoShow:
    return MarcarNoShow(reservas, pagamento)


def get_processar_overstay(
    reservas: SqlAlchemyReservaRepository = Depends(get_reserva_repository),
) -> ProcessarOverstay:
    return ProcessarOverstay(reservas)


def get_obter_vaga(vagas: SqlAlchemyVagaRepository = Depends(get_vaga_repository)) -> ObterVaga:
    return ObterVaga(vagas)


def get_listar_minhas_vagas(
    vagas: SqlAlchemyVagaRepository = Depends(get_vaga_repository),
) -> ListarMinhasVagas:
    return ListarMinhasVagas(vagas)


def get_listar_minhas_reservas(
    reservas: SqlAlchemyReservaRepository = Depends(get_reserva_repository),
) -> ListarMinhasReservas:
    return ListarMinhasReservas(reservas)


def get_listar_reservas_da_vaga(
    reservas: SqlAlchemyReservaRepository = Depends(get_reserva_repository),
) -> ListarReservasDaVaga:
    return ListarReservasDaVaga(reservas)


def get_gerar_acesso(
    reservas: SqlAlchemyReservaRepository = Depends(get_reserva_repository),
    access: MockAccessGateway = Depends(get_access_gateway),
) -> GerarAcesso:
    return GerarAcesso(reservas, access)


def get_current_user_id(
    credentials: HTTPAuthorizationCredentials = Depends(_bearer_scheme),
) -> int:
    try:
        return decodificar_token(credentials.credentials)
    except Exception as exc:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED, detail="token inválido ou expirado"
        ) from exc
