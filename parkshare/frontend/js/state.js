const STORAGE_KEY = "parkshare_auth";

function carregar() {
  const bruto = localStorage.getItem(STORAGE_KEY);
  return bruto ? JSON.parse(bruto) : { token: null, email: null };
}

let estado = carregar();

export function getToken() {
  return estado.token;
}

export function getEmail() {
  return estado.email;
}

export function isAutenticado() {
  return Boolean(estado.token);
}

export function autenticar(token, email) {
  estado = { token, email };
  localStorage.setItem(STORAGE_KEY, JSON.stringify(estado));
}

export function sair() {
  estado = { token: null, email: null };
  localStorage.removeItem(STORAGE_KEY);
}
