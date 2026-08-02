import pytest

from app.domain.exceptions import CredenciaisInvalidasError, EmailJaCadastradoError
from app.domain.use_cases.autenticar_usuario import AutenticarUsuario, AutenticarUsuarioComando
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


def test_autentica_usuario_com_credenciais_corretas():
    repo = FakeUsuarioRepository()
    _registrar(repo, senha="senha-forte-123")

    usuario = AutenticarUsuario(repo, FakePasswordHasher()).executar(
        AutenticarUsuarioComando(email="ana@example.com", senha="senha-forte-123")
    )

    assert usuario.email == "ana@example.com"


def test_rejeita_senha_incorreta():
    repo = FakeUsuarioRepository()
    _registrar(repo, senha="senha-forte-123")

    with pytest.raises(CredenciaisInvalidasError):
        AutenticarUsuario(repo, FakePasswordHasher()).executar(
            AutenticarUsuarioComando(email="ana@example.com", senha="senha-errada")
        )


def test_rejeita_email_inexistente():
    repo = FakeUsuarioRepository()

    with pytest.raises(CredenciaisInvalidasError):
        AutenticarUsuario(repo, FakePasswordHasher()).executar(
            AutenticarUsuarioComando(email="ninguem@example.com", senha="qualquer")
        )
