/* ==========================================================
   Dulce Tentación — api.js
   Cliente HTTP único para hablar con el backend a través del API Gateway.
   - Todas las llamadas van a /api/v1 en el mismo origen (el gateway sirve este sitio).
   - La sesión viaja en una cookie HttpOnly: este código nunca la lee ni la guarda.
   - Cada respuesta trae X-Request-Id; se conserva para mostrarlo en los errores y
     poder encontrar la misma solicitud en los logs del backend (evidencias).
   ========================================================== */

const API_BASE = "/api/v1";
const API_TIEMPO_MAXIMO_MS = 8000; // el gateway corta a los 5 s; esto cubre la red

/** Error de la API con la información que necesita la interfaz y la evidencia. */
class ApiError extends Error {
  constructor(status, codigo, mensaje, requestId) {
    super(mensaje);
    this.status = status;       // código HTTP (0 si no hubo respuesta)
    this.codigo = codigo;       // código del backend, p. ej. "SIN_STOCK"
    this.requestId = requestId; // X-Request-Id para buscar en los logs
  }
}

/** Mensajes para cuando el backend no envía uno propio o no responde. */
const MENSAJES_RED = {
  0: "No pudimos conectarnos con el servidor. Revisa tu conexión e inténtalo de nuevo.",
  502: "El servicio no está disponible en este momento. Inténtalo en unos minutos.",
  503: "El servicio no está disponible en este momento. Inténtalo en unos minutos.",
  504: "El servicio tardó demasiado en responder. Inténtalo de nuevo.",
};

/**
 * Llama al backend y devuelve el JSON de la respuesta.
 * Lanza ApiError si la respuesta no es 2xx o si no hubo respuesta.
 */
async function apiFetch(ruta, { metodo = "GET", cuerpo, params, cabeceras = {}, avisar401 = true } = {}) {
  const url = new URL(API_BASE + ruta, window.location.origin);
  if (params) {
    Object.entries(params).forEach(([clave, valor]) => {
      if (valor !== undefined && valor !== null && valor !== "") url.searchParams.set(clave, valor);
    });
  }

  const controlador = new AbortController();
  const temporizador = setTimeout(() => controlador.abort(), API_TIEMPO_MAXIMO_MS);
  let respuesta;
  try {
    respuesta = await fetch(url, {
      method: metodo,
      credentials: "same-origin",
      headers: cuerpo !== undefined ? { "Content-Type": "application/json", ...cabeceras } : cabeceras,
      body: cuerpo !== undefined ? JSON.stringify(cuerpo) : undefined,
      signal: controlador.signal,
    });
  } catch (e) {
    throw new ApiError(0, "SIN_CONEXION", MENSAJES_RED[0], null);
  } finally {
    clearTimeout(temporizador);
  }

  const requestId = respuesta.headers.get("X-Request-Id");
  console.info(`[api] ${metodo} ${url.pathname} → ${respuesta.status} (X-Request-Id: ${requestId})`);

  const tipo = respuesta.headers.get("Content-Type") || "";
  const datos = tipo.includes("application/json") ? await respuesta.json().catch(() => null) : await respuesta.text();

  if (!respuesta.ok) {
    const codigo = (datos && datos.error) || "ERROR_" + respuesta.status;
    const mensaje = MENSAJES_RED[respuesta.status] || (datos && datos.mensaje) || "Ocurrió un error inesperado.";
    const error = new ApiError(respuesta.status, codigo, mensaje, requestId);
    error.campos = datos && datos.campos; // en errores de validación (400 VALIDACION), qué campos fallaron
    error.datos = datos;                  // cuerpo completo, p. ej. { productos: [...] } en 409 SIN_STOCK
    // Una acción protegida sin sesión válida (no hay cookie o venció a los 15 min): se avisa a la página
    // para que ofrezca iniciar sesión. El estado de la página (p. ej. el carrito) no se toca.
    if (respuesta.status === 401 && codigo === "NO_AUTENTICADO" && avisar401) {
      window.dispatchEvent(new CustomEvent("dt:sesion-requerida", { detail: { requestId } }));
    }
    throw error;
  }
  return datos;
}

const api = {
  get: (ruta, params, opciones = {}) => apiFetch(ruta, { params, ...opciones }),
  post: (ruta, cuerpo, cabeceras, opciones = {}) => apiFetch(ruta, { metodo: "POST", cuerpo, cabeceras, ...opciones }),
  put: (ruta, cuerpo) => apiFetch(ruta, { metodo: "PUT", cuerpo }),
  del: (ruta) => apiFetch(ruta, { metodo: "DELETE" }),
};
