import { reservas as reservasApi, vagas as vagasApi } from "../api.js";
import { formatarDataHora, NOME_TAMANHO, tagStatus } from "../components.js";
import { isAutenticado } from "../state.js";

export function initMotoristaView() {
  const bloqueado = document.getElementById("motorista-bloqueado");
  const conteudo = document.getElementById("motorista-conteudo");
  const formBusca = document.getElementById("form-busca");
  const listaBusca = document.getElementById("lista-busca");
  const listaReservas = document.getElementById("lista-minhas-reservas");

  function atualizarVisibilidade() {
    const autenticado = isAutenticado();
    bloqueado.classList.toggle("hidden", autenticado);
    conteudo.classList.toggle("hidden", !autenticado);
    if (autenticado) carregarMinhasReservas();
  }

  async function carregarMinhasReservas() {
    listaReservas.innerHTML = '<div class="state-msg">Carregando…</div>';
    try {
      renderizarReservas(await reservasApi.minhas());
    } catch (e) {
      listaReservas.innerHTML = `<div class="state-msg error">Não foi possível carregar: ${e.message}</div>`;
    }
  }

  function renderizarReservas(dados) {
    if (dados.length === 0) {
      listaReservas.innerHTML = '<div class="state-msg">Nenhuma reserva ainda.</div>';
      return;
    }
    listaReservas.innerHTML = dados
      .map(
        (r) => `
      <div class="reserva-item">
        <div class="top">
          <strong>Reserva #${r.id} · Vaga #${r.vaga_id}</strong>
          ${tagStatus(r.status)}
        </div>
        <div class="meta">
          ${formatarDataHora(r.inicio)} — ${formatarDataHora(r.fim)}<br>
          Pagamento: ${r.status_pagamento}
          ${r.codigo_acesso ? ` · Código de acesso: <strong>${r.codigo_acesso}</strong>` : ""}
          ${r.penalidade_cancelamento ? " · penalidade aplicada" : ""}
        </div>
        ${
          r.status === "confirmada"
            ? `<div class="actions">
                <button class="ghost" data-acao="checkout" data-reserva-id="${r.id}">Confirmar checkout</button>
                <button class="ghost danger" data-acao="cancelar" data-reserva-id="${r.id}">Cancelar</button>
              </div>`
            : ""
        }
      </div>
    `
      )
      .join("");
  }

  listaReservas.addEventListener("click", async (evento) => {
    const alvo = evento.target.closest("button[data-acao]");
    if (!alvo) return;
    const reservaId = alvo.dataset.reservaId;
    try {
      if (alvo.dataset.acao === "checkout") {
        await reservasApi.checkout(reservaId);
      } else if (alvo.dataset.acao === "cancelar") {
        await reservasApi.cancelar(reservaId, { ator: "motorista" });
      }
      await carregarMinhasReservas();
    } catch (e) {
      alert(`Ação não pôde ser concluída: ${e.message}`);
    }
  });

  async function buscar(params) {
    listaBusca.innerHTML = '<div class="state-msg">Buscando…</div>';
    try {
      renderizarBusca(await vagasApi.buscar(params));
    } catch (e) {
      listaBusca.innerHTML = `<div class="state-msg error">Não foi possível buscar: ${e.message}</div>`;
    }
  }

  function renderizarBusca(dados) {
    if (dados.length === 0) {
      listaBusca.innerHTML = '<div class="state-msg">Nenhuma vaga encontrada com esses filtros.</div>';
      return;
    }
    listaBusca.innerHTML = dados
      .map(
        (v) => `
      <div class="vaga-item">
        <strong>Vaga #${v.id}</strong>
        <div class="meta">${v.latitude.toFixed(4)}, ${v.longitude.toFixed(4)} · Aceita até: ${NOME_TAMANHO[v.tamanho_suportado] || v.tamanho_suportado}</div>
        <div class="actions">
          <button class="primary" style="margin-top:0" data-acao="reservar" data-vaga-id="${v.id}">Reservar</button>
        </div>
        <div id="form-reserva-${v.id}"></div>
      </div>
    `
      )
      .join("");
  }

  function abrirFormularioReserva(vagaId) {
    const container = document.getElementById(`form-reserva-${vagaId}`);
    if (container.innerHTML) {
      container.innerHTML = "";
      return;
    }
    container.innerHTML = `
      <div class="card" style="margin-top:0.625rem;">
        <label>Placa</label>
        <input id="placa-${vagaId}" placeholder="ABC1D23">
        <label>Tamanho do veículo</label>
        <select id="tamanho-${vagaId}">
          <option value="pequeno">Pequeno</option>
          <option value="medio" selected>Médio</option>
          <option value="grande">Grande</option>
        </select>
        <div class="row">
          <div><label>Início</label><input id="inicio-${vagaId}" type="datetime-local"></div>
          <div><label>Fim</label><input id="fim-${vagaId}" type="datetime-local"></div>
        </div>
        <label>Valor (R$)</label>
        <input id="valor-${vagaId}" type="number" step="any" value="20">
        <div class="err" id="err-reserva-${vagaId}"></div>
        <button class="primary" data-acao="confirmar-reserva" data-vaga-id="${vagaId}">Confirmar reserva</button>
      </div>
    `;
  }

  listaBusca.addEventListener("click", async (evento) => {
    const alvoReservar = evento.target.closest('button[data-acao="reservar"]');
    if (alvoReservar) {
      abrirFormularioReserva(alvoReservar.dataset.vagaId);
      return;
    }

    const alvoConfirmar = evento.target.closest('button[data-acao="confirmar-reserva"]');
    if (!alvoConfirmar) return;

    const vagaId = alvoConfirmar.dataset.vagaId;
    const erroEl = document.getElementById(`err-reserva-${vagaId}`);
    const placa = document.getElementById(`placa-${vagaId}`).value.trim();
    const tamanho = document.getElementById(`tamanho-${vagaId}`).value;
    const inicio = document.getElementById(`inicio-${vagaId}`).value;
    const fim = document.getElementById(`fim-${vagaId}`).value;
    const valor = parseFloat(document.getElementById(`valor-${vagaId}`).value);

    if (!placa || !inicio || !fim || new Date(fim) <= new Date(inicio)) {
      erroEl.textContent = "Preencha placa e uma janela válida (fim depois do início).";
      return;
    }
    erroEl.textContent = "";

    try {
      await reservasApi.criar({
        vaga_id: parseInt(vagaId, 10),
        placa,
        tamanho_veiculo: tamanho,
        inicio: new Date(inicio).toISOString(),
        fim: new Date(fim).toISOString(),
        valor,
      });
      document.getElementById(`form-reserva-${vagaId}`).innerHTML = "";
      await carregarMinhasReservas();
    } catch (e) {
      erroEl.textContent = e.message;
    }
  });

  formBusca.addEventListener("submit", (evento) => {
    evento.preventDefault();
    const dadosForm = new FormData(formBusca);
    buscar({
      latitude: dadosForm.get("latitude"),
      longitude: dadosForm.get("longitude"),
      raio_km: dadosForm.get("raio_km"),
      tamanho_veiculo: dadosForm.get("tamanho_veiculo"),
    });
  });

  window.addEventListener("parkshare:auth-changed", atualizarVisibilidade);
  atualizarVisibilidade();
}
