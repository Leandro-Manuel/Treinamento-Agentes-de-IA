import { reservas as reservasApi } from "../api.js";
import { estadoCarregando, estadoErro, estadoVazio, formatarDataHora, tagStatus } from "../components.js";
import { exigirAutenticacao } from "../guard.js";
import { initLayout } from "../layout.js";

exigirAutenticacao("..");
initLayout("..");

const listaReservas = document.getElementById("lista-minhas-reservas");

async function carregarMinhasReservas() {
  listaReservas.innerHTML = estadoCarregando();
  try {
    renderizarReservas(await reservasApi.minhas());
  } catch (e) {
    listaReservas.innerHTML = estadoErro(`Não foi possível carregar: ${e.message}`);
  }
}

function renderizarReservas(dados) {
  if (dados.length === 0) {
    listaReservas.innerHTML = estadoVazio("Nenhuma reserva ainda. Bora achar uma vaga?", "🚗");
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
              <button class="ghost" data-acao="checkout" data-reserva-id="${r.id}">✅ Confirmar checkout</button>
              <button class="ghost danger" data-acao="cancelar" data-reserva-id="${r.id}">❌ Cancelar</button>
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

carregarMinhasReservas();
