export function tagStatus(status) {
  return `<span class="tag status-${status}">${status.replace("_", " ")}</span>`;
}

export function formatarDataHora(iso) {
  return new Date(iso).toLocaleString("pt-BR");
}

export const NOME_TAMANHO = { pequeno: "Pequeno", medio: "Médio", grande: "Grande" };
