import { exigirAutenticacao } from "../guard.js";
import { initLayout } from "../layout.js";
import { getEmail, sair } from "../state.js";

exigirAutenticacao(".");
initLayout(".");

document.getElementById("conta-email").textContent = getEmail();
document.getElementById("btn-sair").addEventListener("click", () => {
  sair();
  window.location.href = "index.html";
});
