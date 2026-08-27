// Injeta o header/nav compartilhado em todas as páginas a partir de um único
// ponto — evita duplicar o mesmo HTML de navegação em cada arquivo .html.
import { getEmail, isAutenticado, sair } from "./state.js";

export function initLayout(basePath = ".") {
  const montagem = document.getElementById("app-header");
  if (!montagem) return;

  montagem.innerHTML = `
    <header>
      <div class="header-top">
        <a class="brand" href="${basePath}/index.html">
          <span class="brand-badge">🅿️</span>
          <span class="brand-name">ParkShare</span>
        </a>
        <div class="a11y-controls">
          <div class="fs-group" role="group" aria-label="Tamanho do texto">
            <button class="fs-btn" data-size="sm" aria-label="Texto pequeno">A-</button>
            <button class="fs-btn" data-size="md" aria-label="Texto médio">A</button>
            <button class="fs-btn" data-size="lg" aria-label="Texto grande">A+</button>
          </div>
          <button id="theme-toggle" class="ghost"></button>
        </div>
      </div>
    </header>
    <nav id="app-nav"></nav>
  `;

  renderNav(basePath);
  initA11y();
}

function renderNav(basePath) {
  const nav = document.getElementById("app-nav");
  if (isAutenticado()) {
    nav.innerHTML = `
      <a href="${basePath}/anfitriao/index.html">🅿️ Anfitrião</a>
      <a href="${basePath}/motorista/index.html">🚗 Motorista</a>
      <a href="${basePath}/conta.html">👤 ${getEmail()}</a>
      <button id="btn-sair-nav">Sair</button>
    `;
    document.getElementById("btn-sair-nav").addEventListener("click", () => {
      sair();
      window.location.href = `${basePath}/index.html`;
    });
  } else {
    nav.innerHTML = `
      <a href="${basePath}/login.html">Entrar</a>
      <a class="cta" href="${basePath}/cadastro.html">Criar conta</a>
    `;
  }
}

function initA11y() {
  function aplicarTamanho(tamanho) {
    document.documentElement.classList.remove("fs-sm", "fs-md", "fs-lg");
    document.documentElement.classList.add("fs-" + tamanho);
    document
      .querySelectorAll(".fs-btn")
      .forEach((b) => b.classList.toggle("active", b.dataset.size === tamanho));
    localStorage.setItem("parkshare_fontsize", tamanho);
  }
  document
    .querySelectorAll(".fs-btn")
    .forEach((b) => b.addEventListener("click", () => aplicarTamanho(b.dataset.size)));
  aplicarTamanho(localStorage.getItem("parkshare_fontsize") || "md");

  function aplicarTema(tema) {
    document.documentElement.setAttribute("data-theme", tema);
    const botao = document.getElementById("theme-toggle");
    if (botao) botao.textContent = tema === "dark" ? "☀️ Claro" : "🌙 Escuro";
    localStorage.setItem("parkshare_theme", tema);
  }
  const botaoTema = document.getElementById("theme-toggle");
  if (botaoTema) {
    botaoTema.addEventListener("click", () => {
      const atual = document.documentElement.getAttribute("data-theme") || "light";
      aplicarTema(atual === "dark" ? "light" : "dark");
    });
  }
  aplicarTema(localStorage.getItem("parkshare_theme") || "light");
}
