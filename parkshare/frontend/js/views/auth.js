import { auth as authApi } from "../api.js";
import { autenticar, getEmail, isAutenticado, sair } from "../state.js";

function dispararMudancaDeAuth() {
  window.dispatchEvent(new CustomEvent("parkshare:auth-changed"));
}

export function initAuthView() {
  const deslogado = document.getElementById("conta-deslogado");
  const logado = document.getElementById("conta-logado");
  const emailEl = document.getElementById("conta-email");
  const formLogin = document.getElementById("form-login");
  const formRegistro = document.getElementById("form-registro");
  const erroLogin = document.getElementById("err-login");
  const erroRegistro = document.getElementById("err-registro");

  function atualizarVisibilidade() {
    const autenticado = isAutenticado();
    deslogado.classList.toggle("hidden", autenticado);
    logado.classList.toggle("hidden", !autenticado);
    if (autenticado) emailEl.textContent = getEmail();
  }

  formLogin.addEventListener("submit", async (evento) => {
    evento.preventDefault();
    erroLogin.textContent = "";
    const dados = new FormData(formLogin);
    try {
      const resposta = await authApi.login({
        email: dados.get("email"),
        senha: dados.get("senha"),
      });
      autenticar(resposta.access_token, dados.get("email"));
      formLogin.reset();
      atualizarVisibilidade();
      dispararMudancaDeAuth();
    } catch (e) {
      erroLogin.textContent = e.message;
    }
  });

  formRegistro.addEventListener("submit", async (evento) => {
    evento.preventDefault();
    erroRegistro.textContent = "";
    const dados = new FormData(formRegistro);
    try {
      const resposta = await authApi.registrar({
        nome: dados.get("nome"),
        email: dados.get("email"),
        senha: dados.get("senha"),
        cpf: dados.get("cpf"),
      });
      autenticar(resposta.access_token, dados.get("email"));
      formRegistro.reset();
      atualizarVisibilidade();
      dispararMudancaDeAuth();
    } catch (e) {
      erroRegistro.textContent = e.message;
    }
  });

  document.getElementById("btn-sair").addEventListener("click", () => {
    sair();
    atualizarVisibilidade();
    dispararMudancaDeAuth();
  });

  atualizarVisibilidade();
}
