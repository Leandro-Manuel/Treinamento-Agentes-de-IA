import { initAnfitriaoView } from "./views/anfitriao.js";
import { initAuthView } from "./views/auth.js";
import { initMotoristaView } from "./views/motorista.js";

function initTabs() {
  document.querySelectorAll("nav button").forEach((botao) => {
    botao.addEventListener("click", () => {
      document.querySelectorAll("nav button").forEach((b) => b.classList.remove("active"));
      document.querySelectorAll("section.tab").forEach((s) => s.classList.remove("active"));
      botao.classList.add("active");
      document.getElementById("tab-" + botao.dataset.tab).classList.add("active");
    });
  });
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
    document.getElementById("theme-toggle").textContent =
      tema === "dark" ? "Ativar modo claro" : "Ativar modo escuro";
    localStorage.setItem("parkshare_theme", tema);
  }
  document.getElementById("theme-toggle").addEventListener("click", () => {
    const atual = document.documentElement.getAttribute("data-theme") || "dark";
    aplicarTema(atual === "dark" ? "light" : "dark");
  });
  aplicarTema(localStorage.getItem("parkshare_theme") || "dark");
}

initTabs();
initA11y();
initAuthView();
initAnfitriaoView();
initMotoristaView();
