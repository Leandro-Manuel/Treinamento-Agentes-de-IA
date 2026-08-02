from dataclasses import dataclass

from ...ports.repositories import UsuarioRepository
from ...ports.security import PasswordHasher
from ..entities import Usuario
from ..exceptions import CredenciaisInvalidasError


@dataclass
class AutenticarUsuarioComando:
    email: str
    senha: str


class AutenticarUsuario:
    def __init__(self, usuario_repository: UsuarioRepository, password_hasher: PasswordHasher):
        self._usuarios = usuario_repository
        self._hasher = password_hasher

    def executar(self, comando: AutenticarUsuarioComando) -> Usuario:
        usuario = self._usuarios.buscar_por_email(comando.email)
        if usuario is None or not self._hasher.verificar(comando.senha, usuario.senha_hash):
            raise CredenciaisInvalidasError("email ou senha inválidos")
        return usuario
