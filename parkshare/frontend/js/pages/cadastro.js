import { auth as authApi } from "../api.js";
import { initLayout } from "../layout.js";
import { autenticar } from "../state.js";

initLayout(".");

const form = document.getElementById("form-registro");
const erro = document.getElementById("err-registro");

form.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  erro.textContent = "";
  const dados = new FormData(form);
  try {
    const resposta = await authApi.registrar({
      nome: dados.get("nome"),
      email: dados.get("email"),
      senha: dados.get("senha"),
      cpf: dados.get("cpf"),
    });
    autenticar(resposta.access_token, dados.get("email"));
    const parametros = new URLSearchParams(location.search);
    window.location.href = parametros.get("next") || "index.html";
  } catch (e) {
    erro.textContent = e.message;
  }
});
