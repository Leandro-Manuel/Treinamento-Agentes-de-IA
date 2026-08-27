const ICONE_STATUS = {
  ativa: "🟢",
  em_analise: "🔎",
  pendente: "⏳",
  confirmada: "🔵",
  concluida: "✅",
  cancelada: "🚫",
  no_show: "👻",
};

export function tagStatus(status) {
  const icone = ICONE_STATUS[status] || "•";
  return `<span class="tag status-${status}">${icone} ${status.replace("_", " ")}</span>`;
}

export function formatarDataHora(iso) {
  return new Date(iso).toLocaleString("pt-BR");
}

export const NOME_TAMANHO = { pequeno: "🚗 Pequeno", medio: "🚙 Médio", grande: "🚐 Grande" };

export function estadoCarregando(mensagem = "Carregando…") {
  return `<div class="state-msg"><div class="spinner"></div>${mensagem}</div>`;
}

export function estadoVazio(mensagem, icone = "🅿️") {
  return `<div class="state-msg"><span class="state-icon">${icone}</span>${mensagem}</div>`;
}

export function estadoErro(mensagem) {
  return `<div class="state-msg error"><span class="state-icon">⚠️</span>${mensagem}</div>`;
}
