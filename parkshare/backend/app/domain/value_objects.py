import math
from dataclasses import dataclass
from datetime import datetime
from enum import Enum


class TamanhoVeiculo(str, Enum):
    PEQUENO = "pequeno"
    MEDIO = "medio"
    GRANDE = "grande"


_ORDEM_TAMANHO = [TamanhoVeiculo.PEQUENO, TamanhoVeiculo.MEDIO, TamanhoVeiculo.GRANDE]


def tamanho_cabe(tamanho_veiculo: TamanhoVeiculo, tamanho_vaga: TamanhoVeiculo) -> bool:
    return _ORDEM_TAMANHO.index(tamanho_veiculo) <= _ORDEM_TAMANHO.index(tamanho_vaga)


class StatusVaga(str, Enum):
    ATIVA = "ativa"
    EM_ANALISE = "em_analise"


class StatusReserva(str, Enum):
    PENDENTE = "pendente"
    CONFIRMADA = "confirmada"
    CONCLUIDA = "concluida"
    CANCELADA = "cancelada"
    NO_SHOW = "no_show"


class StatusPagamento(str, Enum):
    PENDENTE = "pendente"
    RETIDO = "retido"
    LIBERADO = "liberado"
    REVERTIDO = "revertido"


@dataclass(frozen=True)
class Localizacao:
    latitude: float
    longitude: float

    def distancia_km(self, outra: "Localizacao") -> float:
        raio_terra_km = 6371.0
        lat1, lon1, lat2, lon2 = (
            math.radians(self.latitude),
            math.radians(self.longitude),
            math.radians(outra.latitude),
            math.radians(outra.longitude),
        )
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        a = math.sin(dlat / 2) ** 2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon / 2) ** 2
        return raio_terra_km * 2 * math.asin(math.sqrt(a))


@dataclass(frozen=True)
class Janela:
    inicio: datetime
    fim: datetime

    def __post_init__(self) -> None:
        if self.fim <= self.inicio:
            raise ValueError("janela.fim deve ser posterior a janela.inicio")

    def sobrepoe(self, outra: "Janela") -> bool:
        return self.inicio < outra.fim and outra.inicio < self.fim

    def contem(self, outra: "Janela") -> bool:
        return self.inicio <= outra.inicio and outra.fim <= self.fim
