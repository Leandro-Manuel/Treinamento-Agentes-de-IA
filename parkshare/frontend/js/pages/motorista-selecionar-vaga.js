import { reservas as reservasApi, vagas as vagasApi } from "../api.js";
import { estadoErro, NOME_TAMANHO } from "../components.js";
import { initLayout } from "../layout.js";
import { isAutenticado } from "../state.js";

initLayout("..");

const container = document.getElementById("detalhe-vaga");
const parametros = new URLSearchParams(location.search);
const vagaId = parametros.get("vaga_id");

async function carregar() {
  if (!vagaId) {
    container.innerHTML = estadoErro("Nenhuma vaga selecionada. Volte para a busca e escolha uma vaga.");
    return;
  }
  try {
    const vaga = await vagasApi.obter(vagaId);
    renderizar(vaga);
  } catch (e) {
    container.innerHTML = estadoErro(`Não foi possível carregar a vaga: ${e.message}`);
  }
}

function renderizar(vaga) {
  container.innerHTML = `
    <div class="card">
      <h3>🅿️ Vaga #${vaga.id}</h3>
      <div class="meta">
        📍 ${vaga.latitude.toFixed(4)}, ${vaga.longitude.toFixed(4)}<br>
        Aceita até: ${NOME_TAMANHO[vaga.tamanho_suportado] || vaga.tamanho_suportado}
      </div>
    </div>
    <div class="card">
      <h3>Reservar</h3>
      <form id="form-reserva">
        <label>Placa</label>
        <input required id="placa" placeholder="ABC1D23">
        <label>Tamanho do veículo</label>
        <select id="tamanho">
          <option value="pequeno">🚗 Pequeno</option>
          <option value="medio" selected>🚙 Médio</option>
          <option value="grande">🚐 Grande</option>
        </select>
        <div class="row">
          <div><label>Início</label><input required id="inicio" type="datetime-local"></div>
          <div><label>Fim</label><input required id="fim" type="datetime-local"></div>
        </div>
        <label>Valor (R$)</label>
        <input required id="valor" type="number" step="any" value="20">
        <div class="err" id="err-reserva"></div>
        <button class="primary" type="submit">✅ Confirmar reserva</button>
      </form>
    </div>
  `;

  document.getElementById("form-reserva").addEventListener("submit", async (evento) => {
    evento.preventDefault();
    const erroEl = document.getElementById("err-reserva");
    erroEl.textContent = "";

    if (!isAutenticado()) {
      const destino = encodeURIComponent(location.pathname + location.search);
      window.location.href = `../login.html?next=${destino}`;
      return;
    }

    const placa = document.getElementById("placa").value.trim();
    const tamanho = document.getElementById("tamanho").value;
    const inicio = document.getElementById("inicio").value;
    const fim = document.getElementById("fim").value;
    const valor = parseFloat(document.getElementById("valor").value);

    if (!placa || !inicio || !fim || new Date(fim) <= new Date(inicio)) {
      erroEl.textContent = "Preencha placa e uma janela válida (fim depois do início).";
      return;
    }

    try {
      await reservasApi.criar({
        vaga_id: parseInt(vagaId, 10),
        placa,
        tamanho_veiculo: tamanho,
        inicio: new Date(inicio).toISOString(),
        fim: new Date(fim).toISOString(),
        valor,
      });
      window.location.href = "minhas-reservas.html";
    } catch (e) {
      erroEl.textContent = e.message;
    }
  });
}

carregar();
