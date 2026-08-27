import { vagas as vagasApi } from "../api.js";
import { exigirAutenticacao } from "../guard.js";
import { initLayout } from "../layout.js";

exigirAutenticacao("..");
initLayout("..");

const form = document.getElementById("form-vaga");
const erro = document.getElementById("err-vaga");

form.addEventListener("submit", async (evento) => {
  evento.preventDefault();
  erro.textContent = "";
  const dadosForm = new FormData(form);
  const inicio = dadosForm.get("janela_inicio");
  const fim = dadosForm.get("janela_fim");

  if (!inicio || !fim || new Date(fim) <= new Date(inicio)) {
    erro.textContent = "A janela de disponibilidade final deve ser depois do início.";
    return;
  }

  const botao = form.querySelector("button[type=submit]");
  botao.disabled = true;
  try {
    await vagasApi.cadastrar({
      latitude: parseFloat(dadosForm.get("latitude")),
      longitude: parseFloat(dadosForm.get("longitude")),
      tamanho_suportado: dadosForm.get("tamanho_suportado"),
      fotos: [dadosForm.get("foto")],
      janelas_disponibilidade: [
        { inicio: new Date(inicio).toISOString(), fim: new Date(fim).toISOString() },
      ],
    });
    window.location.href = "minhas-vagas.html";
  } catch (e) {
    erro.textContent = e.message;
    botao.disabled = false;
  }
});
