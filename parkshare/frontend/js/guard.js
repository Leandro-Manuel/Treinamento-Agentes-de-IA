import { isAutenticado } from "./state.js";

// Redireciona para o login quando a página exige sessão ativa. Chamar no topo
// do controlador de cada página protegida, antes de qualquer outra coisa.
export function exigirAutenticacao(basePath = ".") {
  if (!isAutenticado()) {
    const destino = encodeURIComponent(location.pathname + location.search);
    window.location.replace(`${basePath}/login.html?next=${destino}`);
  }
}
