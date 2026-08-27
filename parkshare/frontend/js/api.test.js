import { beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("./state.js", () => ({
  getToken: vi.fn(),
}));

import { getToken } from "./state.js";
import { ApiError, auth, reservas, vagas } from "./api.js";

function respostaOk(corpo, status = 200) {
  return {
    ok: true,
    status,
    json: async () => corpo,
  };
}

function respostaErro(status, corpo) {
  return {
    ok: false,
    status,
    json: async () => corpo,
  };
}

beforeEach(() => {
  vi.resetAllMocks();
  global.fetch = vi.fn();
});

describe("requisicao (via camada api.js)", () => {
  it("monta a URL com query params, ignorando valores vazios/undefined/null", async () => {
    global.fetch.mockResolvedValue(respostaOk([]));

    await vagas.buscar({ latitude: -8.05, longitude: -34.9, raio_km: undefined, tamanho_veiculo: "" });

    const urlChamada = global.fetch.mock.calls[0][0];
    expect(urlChamada.toString()).toBe(
      "http://localhost:8000/vagas?latitude=-8.05&longitude=-34.9"
    );
  });

  it("requisição pública (autenticado: false) não envia Authorization", async () => {
    global.fetch.mockResolvedValue(respostaOk({ id: 1 }));

    await vagas.obter(1);

    const opcoes = global.fetch.mock.calls[0][1];
    expect(opcoes.headers.Authorization).toBeUndefined();
    expect(getToken).not.toHaveBeenCalled();
  });

  it("requisição autenticada envia Bearer token quando há sessão", async () => {
    getToken.mockReturnValue("token-xyz");
    global.fetch.mockResolvedValue(respostaOk({ id: 1 }));

    await reservas.minhas();

    const opcoes = global.fetch.mock.calls[0][1];
    expect(opcoes.headers.Authorization).toBe("Bearer token-xyz");
  });

  it("requisição autenticada sem sessão falha antes de chamar fetch", async () => {
    getToken.mockReturnValue(null);

    await expect(reservas.minhas()).rejects.toThrow(ApiError);
    expect(global.fetch).not.toHaveBeenCalled();
  });

  it("resposta 204 retorna null sem tentar parsear corpo", async () => {
    global.fetch.mockResolvedValue({ ok: true, status: 204, json: async () => {
      throw new Error("não deveria ser chamado");
    } });

    await expect(auth.login({ email: "a@a.com", senha: "x" })).resolves.toBeNull();
  });

  it("resposta de erro com detail string vira ApiError com essa mensagem", async () => {
    global.fetch.mockResolvedValue(respostaErro(401, { detail: "credenciais inválidas" }));

    await expect(auth.login({ email: "a@a.com", senha: "x" })).rejects.toMatchObject({
      status: 401,
      message: "credenciais inválidas",
    });
  });

  it("resposta de erro com detail em lista (validação Pydantic) junta as mensagens", async () => {
    global.fetch.mockResolvedValue(
      respostaErro(422, {
        detail: [{ msg: "campo obrigatório" }, { msg: "valor inválido" }],
      })
    );

    await expect(auth.registrar({})).rejects.toMatchObject({
      status: 422,
      message: "campo obrigatório; valor inválido",
    });
  });

  it("falha de rede (fetch rejeita) vira ApiError com status 0", async () => {
    global.fetch.mockRejectedValue(new TypeError("failed to fetch"));

    await expect(vagas.obter(1)).rejects.toMatchObject({ status: 0 });
  });
});
