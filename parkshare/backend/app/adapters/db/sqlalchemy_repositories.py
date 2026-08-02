from datetime import datetime, timezone
from typing import Optional

from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from ...domain.entities import Reserva, Usuario, Vaga
from ...domain.exceptions import JanelaIndisponivelError
from ...domain.value_objects import (
    Janela,
    Localizacao,
    StatusPagamento,
    StatusReserva,
    StatusVaga,
    TamanhoVeiculo,
)
from .models import JanelaDisponibilidadeModel, ReservaModel, UsuarioModel, VagaModel


def _aware_utc(momento: datetime) -> datetime:
    """SQLite não preserva tzinfo através de um round-trip (o driver devolve
    datetime naive). O contrato do domínio é UTC sempre-aware, então tudo que
    volta do banco é reancorado em UTC aqui — na fronteira do adapter, não no
    domínio."""
    if momento.tzinfo is None:
        return momento.replace(tzinfo=timezone.utc)
    return momento


class SqlAlchemyUsuarioRepository:
    def __init__(self, session: Session):
        self._session = session

    def salvar(self, usuario: Usuario) -> Usuario:
        if usuario.id is None:
            modelo = UsuarioModel(
                nome=usuario.nome,
                email=usuario.email,
                senha_hash=usuario.senha_hash,
                cpf_hash=usuario.cpf_hash,
            )
            self._session.add(modelo)
        else:
            modelo = self._session.get(UsuarioModel, usuario.id)
            modelo.nome = usuario.nome
            modelo.email = usuario.email
            modelo.senha_hash = usuario.senha_hash
            modelo.cpf_hash = usuario.cpf_hash
        self._session.commit()
        self._session.refresh(modelo)
        return self._to_entity(modelo)

    def buscar_por_id(self, usuario_id: int) -> Optional[Usuario]:
        modelo = self._session.get(UsuarioModel, usuario_id)
        return self._to_entity(modelo) if modelo else None

    def buscar_por_email(self, email: str) -> Optional[Usuario]:
        modelo = self._session.query(UsuarioModel).filter_by(email=email).first()
        return self._to_entity(modelo) if modelo else None

    @staticmethod
    def _to_entity(modelo: UsuarioModel) -> Usuario:
        return Usuario(
            id=modelo.id,
            nome=modelo.nome,
            email=modelo.email,
            senha_hash=modelo.senha_hash,
            cpf_hash=modelo.cpf_hash,
        )


class SqlAlchemyVagaRepository:
    def __init__(self, session: Session):
        self._session = session

    def salvar(self, vaga: Vaga) -> Vaga:
        if vaga.id is None:
            modelo = VagaModel(
                anfitriao_id=vaga.anfitriao_id,
                latitude=vaga.localizacao.latitude,
                longitude=vaga.localizacao.longitude,
                tamanho_suportado=vaga.tamanho_suportado.value,
                fotos=list(vaga.fotos),
                status=vaga.status.value,
                ocorrencias_ocupacao_indevida=[
                    dt.isoformat() for dt in vaga.ocorrencias_ocupacao_indevida
                ],
            )
            modelo.janelas = [
                JanelaDisponibilidadeModel(inicio=j.inicio, fim=j.fim)
                for j in vaga.janelas_disponibilidade
            ]
            self._session.add(modelo)
        else:
            modelo = self._session.get(VagaModel, vaga.id)
            modelo.status = vaga.status.value
            modelo.ocorrencias_ocupacao_indevida = [
                dt.isoformat() for dt in vaga.ocorrencias_ocupacao_indevida
            ]
        self._session.commit()
        self._session.refresh(modelo)
        return self._to_entity(modelo)

    def buscar_por_id(self, vaga_id: int) -> Optional[Vaga]:
        modelo = self._session.get(VagaModel, vaga_id)
        return self._to_entity(modelo) if modelo else None

    def buscar_por_raio(
        self, centro: Localizacao, raio_km: float, tamanho_veiculo: TamanhoVeiculo
    ) -> list[Vaga]:
        candidatas = (
            self._session.query(VagaModel).filter(VagaModel.status == StatusVaga.ATIVA.value).all()
        )
        resultado = []
        for modelo in candidatas:
            vaga = self._to_entity(modelo)
            if not vaga.compativel_com(tamanho_veiculo):
                continue
            if vaga.localizacao.distancia_km(centro) <= raio_km:
                resultado.append(vaga)
        return resultado

    def buscar_por_anfitriao(self, anfitriao_id: int) -> list[Vaga]:
        modelos = self._session.query(VagaModel).filter_by(anfitriao_id=anfitriao_id).all()
        return [self._to_entity(m) for m in modelos]

    @staticmethod
    def _to_entity(modelo: VagaModel) -> Vaga:
        return Vaga(
            id=modelo.id,
            anfitriao_id=modelo.anfitriao_id,
            localizacao=Localizacao(modelo.latitude, modelo.longitude),
            tamanho_suportado=TamanhoVeiculo(modelo.tamanho_suportado),
            fotos=list(modelo.fotos or []),
            janelas_disponibilidade=[
                Janela(_aware_utc(j.inicio), _aware_utc(j.fim)) for j in modelo.janelas
            ],
            status=StatusVaga(modelo.status),
            ocorrencias_ocupacao_indevida=[
                _aware_utc(datetime.fromisoformat(dt))
                for dt in (modelo.ocorrencias_ocupacao_indevida or [])
            ],
        )


class SqlAlchemyReservaRepository:
    def __init__(self, session: Session):
        self._session = session

    def salvar(self, reserva: Reserva) -> Reserva:
        if reserva.id is None:
            modelo = ReservaModel(
                vaga_id=reserva.vaga_id,
                motorista_id=reserva.motorista_id,
                placa_hash=reserva.placa_hash,
                tamanho_veiculo=reserva.tamanho_veiculo.value,
                janela_inicio=reserva.janela.inicio,
                janela_fim=reserva.janela.fim,
                status=reserva.status.value,
                status_pagamento=reserva.status_pagamento.value,
            )
            self._session.add(modelo)
        else:
            modelo = self._session.get(ReservaModel, reserva.id)
            modelo.status = reserva.status.value
            modelo.status_pagamento = reserva.status_pagamento.value
            modelo.codigo_acesso = reserva.codigo_acesso
            modelo.acesso_pendente = reserva.acesso_pendente
            modelo.overstay_cobranca = reserva.overstay_cobranca
            modelo.penalidade_cancelamento = reserva.penalidade_cancelamento

        try:
            self._session.commit()
        except IntegrityError as exc:
            self._session.rollback()
            # Traduz a violação da constraint de banco (NFR-04) para o domínio.
            # É aqui — não em uma checagem prévia na aplicação — que a exclusividade
            # de janela é de fato garantida sob concorrência real.
            raise JanelaIndisponivelError(
                "já existe reserva ativa para esta vaga nesta janela"
            ) from exc

        self._session.refresh(modelo)
        return self._to_entity(modelo)

    def buscar_por_id(self, reserva_id: int) -> Optional[Reserva]:
        modelo = self._session.get(ReservaModel, reserva_id)
        return self._to_entity(modelo) if modelo else None

    def buscar_por_motorista(self, motorista_id: int) -> list[Reserva]:
        modelos = self._session.query(ReservaModel).filter_by(motorista_id=motorista_id).all()
        return [self._to_entity(m) for m in modelos]

    def buscar_por_vaga(self, vaga_id: int) -> list[Reserva]:
        modelos = self._session.query(ReservaModel).filter_by(vaga_id=vaga_id).all()
        return [self._to_entity(m) for m in modelos]

    @staticmethod
    def _to_entity(modelo: ReservaModel) -> Reserva:
        return Reserva(
            id=modelo.id,
            vaga_id=modelo.vaga_id,
            motorista_id=modelo.motorista_id,
            placa_hash=modelo.placa_hash,
            tamanho_veiculo=TamanhoVeiculo(modelo.tamanho_veiculo),
            janela=Janela(_aware_utc(modelo.janela_inicio), _aware_utc(modelo.janela_fim)),
            status=StatusReserva(modelo.status),
            status_pagamento=StatusPagamento(modelo.status_pagamento),
            codigo_acesso=modelo.codigo_acesso,
            acesso_pendente=modelo.acesso_pendente,
            overstay_cobranca=modelo.overstay_cobranca,
            penalidade_cancelamento=modelo.penalidade_cancelamento,
            criado_em=_aware_utc(modelo.criado_em) if modelo.criado_em else None,
        )
