from datetime import datetime
from typing import Optional

from pydantic import BaseModel, EmailStr, Field

from ..domain.value_objects import StatusPagamento, StatusReserva, StatusVaga, TamanhoVeiculo


class RegistrarUsuarioRequest(BaseModel):
    nome: str
    email: EmailStr
    senha: str = Field(min_length=8)
    cpf: str


class LoginRequest(BaseModel):
    email: EmailStr
    senha: str


class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"


class JanelaRequest(BaseModel):
    inicio: datetime
    fim: datetime


class VagaCreateRequest(BaseModel):
    latitude: float
    longitude: float
    tamanho_suportado: TamanhoVeiculo
    fotos: list[str] = Field(min_length=1)
    janelas_disponibilidade: list[JanelaRequest] = Field(min_length=1)


class VagaResponse(BaseModel):
    id: int
    anfitriao_id: int
    latitude: float
    longitude: float
    tamanho_suportado: TamanhoVeiculo
    fotos: list[str]
    status: StatusVaga
    janelas_disponibilidade: list[JanelaRequest]


class ReservaCreateRequest(BaseModel):
    vaga_id: int
    placa: str
    tamanho_veiculo: TamanhoVeiculo
    inicio: datetime
    fim: datetime
    valor: float = Field(gt=0)


class ReservaResponse(BaseModel):
    id: int
    vaga_id: int
    motorista_id: int
    tamanho_veiculo: TamanhoVeiculo
    inicio: datetime
    fim: datetime
    status: StatusReserva
    status_pagamento: StatusPagamento
    codigo_acesso: Optional[str] = None
    acesso_pendente: bool
    overstay_cobranca: Optional[float] = None
    penalidade_cancelamento: bool


class OverstayRequest(BaseModel):
    agora: datetime
    valor_hora: float = Field(gt=0)


class CancelarReservaRequest(BaseModel):
    ator: str
    agora: Optional[datetime] = None
