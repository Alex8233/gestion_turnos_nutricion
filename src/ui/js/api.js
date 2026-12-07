const API_URL = window.location.origin;

const TOKEN_KEY = "nutrigestion_token";

function guardarToken(token) {
  sessionStorage.setItem(TOKEN_KEY, token);
}

function obtenerToken() {
  return sessionStorage.getItem(TOKEN_KEY);
}

function eliminarToken() {
  sessionStorage.removeItem(TOKEN_KEY);
}

function cerrarSesion() {
  eliminarToken();
  window.location.replace("/login");
}

async function apiRequest(endpoint, method = "GET", data = null, auth = true) {
  const headers = {
    "Content-Type": "application/json",
  };

  if (auth) {
    const token = obtenerToken();

    if (!token) {
      cerrarSesion();
      throw new Error("Debe iniciar sesión");
    }

    headers["Authorization"] = `Bearer ${token}`;
  }

  const options = {
    method: method,
    headers: headers,
  };

  if (data !== null) {
    options.body = JSON.stringify(data);
  }

  const response = await fetch(`${API_URL}${endpoint}`, options);

  if (response.status === 401 && auth) {
    cerrarSesion();
    throw new Error("Sesión expirada");
  }

  if (response.status === 204) {
    return null;
  }

  const resultado = await response.json();

  if (!response.ok) {
    let mensaje = "Ocurrió un error";

    if (typeof resultado.detail === "string") {
      mensaje = resultado.detail;
    }

    if (Array.isArray(resultado.detail)) {
      mensaje = resultado.detail.map((error) => error.msg).join(". ");
    }

    throw new Error(mensaje);
  }

  return resultado;
}
