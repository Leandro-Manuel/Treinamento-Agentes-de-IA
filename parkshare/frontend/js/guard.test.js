import { beforeEach, describe, expect, it, vi } from "vitest";

vi.mock("./state.js", () => ({
  isAutenticado: vi.fn(),
}));

import { isAutenticado } from "./state.js";
import { exigirAutenticacao } from "./guard.js";

beforeEach(() => {
  vi.resetAllMocks();
  Object.defineProperty(window, "location", {
    value: { replace: vi.fn(), pathname: "/motorista/index.html", search: "?foo=bar" },
    writable: true,
  });
});

describe("exigirAutenticacao", () => {
  it("não redireciona quando o usuário está autenticado", () => {
    isAutenticado.mockReturnValue(true);

    exigirAutenticacao("..");

    expect(window.location.replace).not.toHaveBeenCalled();
  });

  it("redireciona para login preservando a página de origem quando não autenticado", () => {
    isAutenticado.mockReturnValue(false);

    exigirAutenticacao("..");

    expect(window.location.replace).toHaveBeenCalledWith(
      "../login.html?next=%2Fmotorista%2Findex.html%3Ffoo%3Dbar"
    );
  });

  it("usa basePath padrão '.' quando nenhum é informado", () => {
    isAutenticado.mockReturnValue(false);

    exigirAutenticacao();

    expect(window.location.replace).toHaveBeenCalledWith(
      expect.stringMatching(/^\.\/login\.html\?next=/)
    );
  });
});
