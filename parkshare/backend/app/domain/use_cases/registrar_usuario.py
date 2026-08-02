from dataclasses import dataclass

from ...ports.repositories import UsuarioRepository
from ...ports.security import IdentityMasker, PasswordHasher
from ..entities import Usuario
from ..exceptions import EmailJaCadastradoError


@dataclass
class RegistrarUsuarioComando:
    nome: str
    email: str
    senha: str
    cpf: str


class RegistrarUsuario:
    def __init__(
        self,
        usuario_repository: UsuarioRepository,
        password_hasher: PasswordHasher,
        identity_masker: IdentityMasker,
    ):
        self._usuarios = usuario_repository
        self._hasher = password_hasher
        self._masker = identity_masker

    def executar(self, comando: RegistrarUsuarioComando) -> Usuario:
        if self._usuarios.buscar_por_email(comando.email) is not None:
            raise EmailJaCadastradoError(f"email {comando.email} já cadastrado")

        usuario = Usuario(
            id=None,
            nome=comando.nome,
            email=comando.email,
            senha_hash=self._hasher.hash(comando.senha),
            cpf_hash=self._masker.mascarar_cpf(comando.cpf),
        )
        return self._usuarios.salvar(usuario)
