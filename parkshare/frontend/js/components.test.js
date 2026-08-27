import { describe, expect, it } from "vitest";
import { estadoErro, estadoVazio, tagStatus } from "./components.js";

describe("tagStatus", () => {
  it("usa o ícone conhecido e troca underscore por espaço", () => {
    expect(tagStatus("no_show")).toBe('<span class="tag status-no_show">👻 no show</span>');
  });

  it("usa ícone genérico para status desconhecido", () => {
    expect(tagStatus("algo_novo")).toContain("•");
  });
});

describe("estados de UI", () => {
  it("estadoVazio inclui a mensagem", () => {
    expect(estadoVazio("nada aqui")).toContain("nada aqui");
  });

  it("estadoErro inclui a mensagem", () => {
    expect(estadoErro("deu ruim")).toContain("deu ruim");
  });
});
