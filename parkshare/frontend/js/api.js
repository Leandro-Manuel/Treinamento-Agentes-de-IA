// Camada de serviço — único lugar do frontend que conhece fetch/HTTP (C-06 /
// FT-MINDSET-02). Views nunca chamam fetch diretamente.
import { API_BASE } from "./config.js";
import { getToken } from "./state.js";

export class ApiError extends Error {
  constructor(status, detail) {
    super(detail || `erro ${status}`);
    this.status = status;
  }
}

async function requisicao(caminho, { method = "GET", body, autenticado = false, params } = {}) {
  const url = new URL(API_BASE + caminho);
  if (params) {
    Object.entries(params).forEach(([chave, valor]) => {
      if (valor !== undefined && valor !== null && valor !== "") {
        url.searchParams.set(chave, valor);
      }
    });
  }

  const headers = { "Content-Type": "application/json" };
  if (autenticado) {
    const token = getToken();
    if (!token) throw new ApiError(401, "sessão expirada — faça login novamente");
    headers.Authorization = `Bearer ${token}`;
  }

  let resposta;
  try {
    resposta = await fetch(url, {
      method,
      headers,
      body: body !== undefined ? JSON.stringify(body) : undefined,
    });
  } catch {
    throw new ApiError(0, "não foi possível conectar à API — verifique sua conexão ou se o backend está no ar");
  }

  if (resposta.status === 204) return null;

  let dados = null;
  try {
    dados = await resposta.json();
  } catch {
    dados = null;
  }

  if (!resposta.ok) {
    const detalhe = Array.isArray(dados?.detail)
      ? dados.detail.map((d) => d.msg).join("; ")
      : dados?.detail;
    throw new ApiError(resposta.status, detalhe || `erro ${resposta.status}`);
  }
  return dados;
}

export const auth = {
  registrar: (payload) => requisicao("/auth/registrar", { method: "POST", body: payload }),
  login: (payload) => requisicao("/auth/login", { method: "POST", body: payload }),
};

export const vagas = {
  cadastrar: (payload) => requisicao("/vagas", { method: "POST", body: payload, autenticado: true }),
  buscar: (params) => requisicao("/vagas", { params }),
  minhas: () => requisicao("/vagas/minhas", { autenticado: true }),
  obter: (vagaId) => requisicao(`/vagas/${vagaId}`),
  registrarOcupacaoIndevida: (vagaId) =>
    requisicao(`/vagas/${vagaId}/ocupacao-indevida`, { method: "POST", autenticado: true }),
};

export const reservas = {
  criar: (payload) => requisicao("/reservas", { method: "POST", body: payload, autenticado: true }),
  minhas: () => requisicao("/reservas/minhas", { autenticado: true }),
  daVaga: (vagaId) => requisicao(`/reservas/vaga/${vagaId}`, { autenticado: true }),
  checkout: (reservaId) =>
    requisicao(`/reservas/${reservaId}/checkout`, { method: "POST", autenticado: true }),
  cancelar: (reservaId, payload) =>
    requisicao(`/reservas/${reservaId}/cancelar`, { method: "POST", body: payload, autenticado: true }),
  noShow: (reservaId) =>
    requisicao(`/reservas/${reservaId}/no-show`, { method: "POST", autenticado: true }),
  overstay: (reservaId, payload) =>
    requisicao(`/reservas/${reservaId}/overstay`, { method: "POST", body: payload, autenticado: true }),
  gerarAcesso: (reservaId) =>
    requisicao(`/reservas/${reservaId}/acesso`, { method: "POST", autenticado: true }),
};
