import pytest

from app.domain.exceptions import EmailJaCadastradoError
from app.domain.use_cases.registrar_usuario import RegistrarUsuario, RegistrarUsuarioComando
from tests.fakes import FakeIdentityMasker, FakePasswordHasher, FakeUsuarioRepository


def _registrar(repo, email="ana@example.com", senha="senha-forte-123"):
    return RegistrarUsuario(repo, FakePasswordHasher(), FakeIdentityMasker()).executar(
        RegistrarUsuarioComando(nome="Ana", email=email, senha=senha, cpf="123.456.789-00")
    )


def test_registra_usuario_com_cpf_mascarado():
    repo = FakeUsuarioRepository()
    usuario = _registrar(repo)

    assert usuario.cpf_hash != "123.456.789-00"
    assert usuario.senha_hash != "senha-forte-123"


def test_rejeita_email_duplicado():
    repo = FakeUsuarioRepository()
    _registrar(repo)

    with pytest.raises(EmailJaCadastradoError):
        _registrar(repo)
