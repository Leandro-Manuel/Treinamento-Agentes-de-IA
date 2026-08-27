import { vagas as vagasApi } from "../api.js";
import { estadoCarregando, estadoErro, estadoVazio, NOME_TAMANHO } from "../components.js";
import { initLayout } from "../layout.js";

initLayout("..");

const formBusca = document.getElementById("form-busca");
const listaBusca = document.getElementById("lista-busca");

async function buscar(params) {
  listaBusca.innerHTML = estadoCarregando("Buscando vagas por perto…");
  try {
    renderizarBusca(await vagasApi.buscar(params));
  } catch (e) {
    listaBusca.innerHTML = estadoErro(`Não foi possível buscar: ${e.message}`);
  }
}

function renderizarBusca(dados) {
  if (dados.length === 0) {
    listaBusca.innerHTML = estadoVazio("Nenhuma vaga encontrada com esses filtros.", "🔍");
    return;
  }
  listaBusca.innerHTML = dados
    .map(
      (v) => `
    <div class="vaga-item">
      <strong>Vaga #${v.id}</strong>
      <div class="meta">${v.latitude.toFixed(4)}, ${v.longitude.toFixed(4)} · Aceita até: ${NOME_TAMANHO[v.tamanho_suportado] || v.tamanho_suportado}</div>
      <div class="actions">
        <a class="primary" style="margin-top:0" href="selecionar-vaga.html?vaga_id=${v.id}">🚗 Ver e reservar</a>
      </div>
    </div>
  `
    )
    .join("");
}

formBusca.addEventListener("submit", (evento) => {
  evento.preventDefault();
  const dadosForm = new FormData(formBusca);
  buscar({
    latitude: dadosForm.get("latitude"),
    longitude: dadosForm.get("longitude"),
    raio_km: dadosForm.get("raio_km"),
    tamanho_veiculo: dadosForm.get("tamanho_veiculo"),
  });
});
