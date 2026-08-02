import { reservas as reservasApi, vagas as vagasApi } from "../api.js";
import { formatarDataHora, NOME_TAMANHO, tagStatus } from "../components.js";
import { isAutenticado } from "../state.js";

export function initAnfitriaoView() {
  const bloqueado = document.getElementById("anfitriao-bloqueado");
  const conteudo = document.getElementById("anfitriao-conteudo");
  const form = document.getElementById("form-vaga");
  const erro = document.getElementById("err-vaga");
  const lista = document.getElementById("lista-minhas-vagas");

  function atualizarVisibilidade() {
    const autenticado = isAutenticado();
    bloqueado.classList.toggle("hidden", autenticado);
    conteudo.classList.toggle("hidden", !autenticado);
    if (autenticado) carregarMinhasVagas();
  }

  async function carregarMinhasVagas() {
    lista.innerHTML = '<div class="state-msg">Carregando…</div>';
    try {
      renderizarLista(await vagasApi.minhas());
    } catch (e) {
      lista.innerHTML = `<div class="state-msg error">Não foi possível carregar suas vagas: ${e.message}</div>`;
    }
  }

  function renderizarLista(dados) {
    if (dados.length === 0) {
      lista.innerHTML = '<div class="state-msg">Nenhuma vaga cadastrada ainda.</div>';
      return;
    }
    lista.innerHTML = dados
      .map(
        (v) => `
      <div class="vaga-item">
        <div class="top">
          <div>
            <strong>Vaga #${v.id}</strong>
            <div class="meta">${v.latitude.toFixed(4)}, ${v.longitude.toFixed(4)}</div>
          </div>
          ${tagStatus(v.status)}
        </div>
        <div class="meta">Veículo suportado até: ${NOME_TAMANHO[v.tamanho_suportado] || v.tamanho_suportado}</div>
        <div class="actions">
          <button class="ghost" data-acao="ver-reservas" data-vaga-id="${v.id}">Ver reservas</button>
          <button class="ghost danger" data-acao="ocupacao-indevida" data-vaga-id="${v.id}">Registrar ocupação indevida</button>
        </div>
        <div class="reservas-da-vaga" id="reservas-vaga-${v.id}"></div>
      </div>
    `
      )
      .join("");
  }

  async function carregarReservasDaVaga(vagaId, container) {
    container.innerHTML = '<div class="state-msg">Carregando reservas…</div>';
    try {
      const dados = await reservasApi.daVaga(vagaId);
      if (dados.length === 0) {
        container.innerHTML = '<div class="state-msg">Nenhuma reserva para esta vaga.</div>';
        return;
      }
      container.innerHTML = dados
        .map(
          (r) => `
        <div class="reserva-item">
          <div class="top">
            <strong>Reserva #${r.id}</strong>
            ${tagStatus(r.status)}
          </div>
          <div class="meta">
            ${formatarDataHora(r.inicio)} — ${formatarDataHora(r.fim)}<br>
            Pagamento: ${r.status_pagamento}
            ${r.overstay_cobranca ? ` · Overstay: R$ ${r.overstay_cobranca.toFixed(2)}` : ""}
            ${r.codigo_acesso ? ` · Código de acesso: <strong>${r.codigo_acesso}</strong>` : ""}
            ${r.acesso_pendente ? " · acesso pendente (nova tentativa necessária)" : ""}
          </div>
          ${
            r.status === "confirmada"
              ? `<div class="actions">
                  <button class="ghost" data-acao="gerar-acesso" data-reserva-id="${r.id}" data-vaga-id="${vagaId}">Gerar acesso</button>
                  <button class="ghost" data-acao="overstay" data-reserva-id="${r.id}" data-vaga-id="${vagaId}">Registrar overstay</button>
                  <button class="ghost" data-acao="no-show" data-reserva-id="${r.id}" data-vaga-id="${vagaId}">Marcar no-show</button>
                  <button class="ghost danger" data-acao="cancelar-anfitriao" data-reserva-id="${r.id}" data-vaga-id="${vagaId}">Cancelar</button>
                </div>`
              : ""
          }
        </div>
      `
        )
        .join("");
    } catch (e) {
      container.innerHTML = `<div class="state-msg error">Não foi possível carregar: ${e.message}</div>`;
    }
  }

  lista.addEventListener("click", async (evento) => {
    const alvo = evento.target.closest("button[data-acao]");
    if (!alvo) return;
    const { acao, vagaId, reservaId } = alvo.dataset;

    if (acao === "ver-reservas") {
      const container = document.getElementById(`reservas-vaga-${vagaId}`);
      if (container.dataset.aberto === "true") {
        container.innerHTML = "";
        container.dataset.aberto = "false";
        return;
      }
      container.dataset.aberto = "true";
      await carregarReservasDaVaga(vagaId, container);
      return;
    }

    if (acao === "ocupacao-indevida") {
      try {
        await vagasApi.registrarOcupacaoIndevida(vagaId);
        alert("Ocupação indevida registrada.");
      } catch (e) {
        alert(`Não foi possível registrar: ${e.message}`);
      }
      return;
    }

    const container = document.getElementById(`reservas-vaga-${vagaId}`);
    try {
      if (acao === "gerar-acesso") {
        await reservasApi.gerarAcesso(reservaId);
      } else if (acao === "no-show") {
        await reservasApi.noShow(reservaId);
      } else if (acao === "overstay") {
        const valorHora = prompt("Valor por hora excedente (R$):", "10");
        if (valorHora === null) return;
        await reservasApi.overstay(reservaId, {
          agora: new Date().toISOString(),
          valor_hora: parseFloat(valorHora),
        });
      } else if (acao === "cancelar-anfitriao") {
        await reservasApi.cancelar(reservaId, { ator: "anfitriao" });
      }
      await carregarReservasDaVaga(vagaId, container);
    } catch (e) {
      alert(`Ação não pôde ser concluída: ${e.message}`);
    }
  });

  form.addEventListener("submit", async (evento) => {
    evento.preventDefault();
    erro.textContent = "";
    const dadosForm = new FormData(form);
    const inicio = dadosForm.get("janela_inicio");
    const fim = dadosForm.get("janela_fim");

    if (!inicio || !fim || new Date(fim) <= new Date(inicio)) {
      erro.textContent = "A janela de disponibilidade final deve ser depois do início.";
      return;
    }

    const botao = form.querySelector("button[type=submit]");
    botao.disabled = true;
    try {
      await vagasApi.cadastrar({
        latitude: parseFloat(dadosForm.get("latitude")),
        longitude: parseFloat(dadosForm.get("longitude")),
        tamanho_suportado: dadosForm.get("tamanho_suportado"),
        fotos: [dadosForm.get("foto")],
        janelas_disponibilidade: [
          { inicio: new Date(inicio).toISOString(), fim: new Date(fim).toISOString() },
        ],
      });
      form.reset();
      await carregarMinhasVagas();
    } catch (e) {
      erro.textContent = e.message;
    } finally {
      botao.disabled = false;
    }
  });

  window.addEventListener("parkshare:auth-changed", atualizarVisibilidade);
  atualizarVisibilidade();
}
