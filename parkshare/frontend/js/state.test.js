import { beforeEach, describe, expect, it } from "vitest";
import { autenticar, getEmail, getToken, isAutenticado, sair } from "./state.js";

beforeEach(() => {
  localStorage.clear();
  sair();
});

describe("state", () => {
  it("começa sem sessão autenticada", () => {
    expect(isAutenticado()).toBe(false);
    expect(getToken()).toBeNull();
    expect(getEmail()).toBeNull();
  });

  it("autenticar guarda token e email e persiste em localStorage", () => {
    autenticar("token-abc", "ana@example.com");

    expect(isAutenticado()).toBe(true);
    expect(getToken()).toBe("token-abc");
    expect(getEmail()).toBe("ana@example.com");
    expect(JSON.parse(localStorage.getItem("parkshare_auth"))).toEqual({
      token: "token-abc",
      email: "ana@example.com",
    });
  });

  it("sair limpa a sessão e o localStorage", () => {
    autenticar("token-abc", "ana@example.com");

    sair();

    expect(isAutenticado()).toBe(false);
    expect(getToken()).toBeNull();
    expect(localStorage.getItem("parkshare_auth")).toBeNull();
  });
});
