from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, Column, DateTime, Float, ForeignKey, Index, Integer, String, text
from sqlalchemy.orm import declarative_base, relationship

Base = declarative_base()


class UsuarioModel(Base):
    __tablename__ = "usuarios"

    id = Column(Integer, primary_key=True)
    nome = Column(String, nullable=False)
    email = Column(String, nullable=False, unique=True, index=True)
    senha_hash = Column(String, nullable=False)
    cpf_hash = Column(String, nullable=False)


class JanelaDisponibilidadeModel(Base):
    __tablename__ = "janelas_disponibilidade"

    id = Column(Integer, primary_key=True)
    vaga_id = Column(Integer, ForeignKey("vagas.id"), nullable=False)
    inicio = Column(DateTime, nullable=False)
    fim = Column(DateTime, nullable=False)

    vaga = relationship("VagaModel", back_populates="janelas")


class VagaModel(Base):
    __tablename__ = "vagas"

    id = Column(Integer, primary_key=True)
    anfitriao_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    latitude = Column(Float, nullable=False)
    longitude = Column(Float, nullable=False)
    tamanho_suportado = Column(String, nullable=False)
    fotos = Column(JSON, nullable=False, default=list)
    status = Column(String, nullable=False, default="ativa")
    ocorrencias_ocupacao_indevida = Column(JSON, nullable=False, default=list)

    janelas = relationship(
        "JanelaDisponibilidadeModel", back_populates="vaga", cascade="all, delete-orphan"
    )


class ReservaModel(Base):
    __tablename__ = "reservas"

    id = Column(Integer, primary_key=True)
    vaga_id = Column(Integer, ForeignKey("vagas.id"), nullable=False)
    motorista_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    placa_hash = Column(String, nullable=False)
    tamanho_veiculo = Column(String, nullable=False)
    janela_inicio = Column(DateTime, nullable=False)
    janela_fim = Column(DateTime, nullable=False)
    status = Column(String, nullable=False, default="pendente")
    status_pagamento = Column(String, nullable=False, default="pendente")
    codigo_acesso = Column(String, nullable=True)
    acesso_pendente = Column(Boolean, nullable=False, default=False)
    overstay_cobranca = Column(Float, nullable=True)
    penalidade_cancelamento = Column(Boolean, nullable=False, default=False)
    criado_em = Column(DateTime, nullable=False, default=lambda: datetime.now(timezone.utc))

    __table_args__ = (
        # NFR-04: exclusividade de janela garantida no banco, não só em código.
        # Índice parcial — só considera reservas com status ainda ativo (pendente/confirmada).
        Index(
            "ux_reserva_vaga_janela_ativa",
            "vaga_id",
            "janela_inicio",
            "janela_fim",
            unique=True,
            sqlite_where=text("status IN ('pendente', 'confirmada')"),
            postgresql_where=text("status IN ('pendente', 'confirmada')"),
        ),
    )
