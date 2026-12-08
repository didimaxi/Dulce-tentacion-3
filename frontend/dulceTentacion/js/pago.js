/* ==========================================================
   Dulce Tentación — pago.js (pago.html)
   Página del PROVEEDOR DE PRUEBA (doble de prueba declarado en la línea base).
   El backend la indica en urlPago (S14). "Aprobar" o "Rechazar" llaman a S16b, que procesa el
   evento con la misma verificación (monto, idempotencia) que un aviso firmado real (S16).
   ========================================================== */

const parametros = new URLSearchParams(window.location.search);
const PAGO_ID = parametros.get("pagoId");
const PEDIDO_ID = parametros.get("pedido");
let pagoIniciado = false;

const _ = (id) => document.getElementById(id);

function verSolo(id) {
  ["pagoCargando", "requiereSesionPago", "pagoPendiente", "pagoResultado"].forEach((s) => { _(s).style.display = s === id ? "block" : "none"; });
}

function errorProveedor(error) {
  const caja = _("pagoErrorProveedor");
  if (!error) { caja.style.display = "none"; return; }
  caja.textContent = error.message + (error.requestId ? ` (código de seguimiento: ${error.requestId})` : "");
  caja.style.display = "block";
}

function resultado(tipo, texto, { boleta = false, reintentar = false } = {}) {
  const caja = _("cajaResultado");
  caja.className = "alert alert-" + tipo;
  caja.textContent = texto;
  _("btnBoleta").style.display = boleta ? "inline-block" : "none";
  _("btnBoleta").href = `/api/v1/orders/${encodeURIComponent(PEDIDO_ID)}/receipt`;
  _("btnReintentar").style.display = reintentar ? "inline-block" : "none";
  _("btnReintentar").href = "checkout.html?pedido=" + encodeURIComponent(PEDIDO_ID);
  verSolo("pagoResultado");
}

async function cargarEstado() {
  const [pedido, pago] = await Promise.all([
    api.get("/orders/" + encodeURIComponent(PEDIDO_ID)),
    api.get(`/orders/${encodeURIComponent(PEDIDO_ID)}/payments`),
  ]);
  _("pagoPedido").textContent = pedido.id;
  _("pagoId").textContent = PAGO_ID;
  _("pagoTotal").textContent = formatearPrecio(pedido.total);

  if (pedido.estado === "PAGADO" || (pago.pagoId === PAGO_ID && pago.estado === "APROBADO")) {
    sessionStorage.removeItem("dt-idem-" + PEDIDO_ID);
    return resultado("success", `Pago aprobado. Tu pedido ${pedido.id} quedó pagado y ya lo estamos preparando.`, { boleta: true });
  }
  if (pago.pagoId === PAGO_ID && pago.estado === "RECHAZADO") {
    // Un pago rechazado no se reutiliza: el próximo intento usará una clave de idempotencia nueva.
    sessionStorage.removeItem("dt-idem-" + PEDIDO_ID);
    return resultado("danger", `El pago fue rechazado. Tu pedido ${pedido.id} sigue pendiente y puedes volver a intentarlo.`, { reintentar: true });
  }
  if (pedido.estado !== "PENDIENTE_PAGO") {
    return resultado("info", `El pedido ${pedido.id} ya no está pendiente de pago.`);
  }
  verSolo("pagoPendiente");
}

async function decidir(decision) {
  errorProveedor(null);
  _("btnAprobar").disabled = true;
  _("btnRechazar").disabled = true;
  try {
    await api.post(`/payments/sandbox/${encodeURIComponent(PAGO_ID)}/${decision}`);
    await cargarEstado();
  } catch (error) {
    errorProveedor(error);
    _("btnAprobar").disabled = false;
    _("btnRechazar").disabled = false;
  }
}

async function iniciarPago(usuario) {
  if (!usuario) return verSolo("requiereSesionPago");
  if (pagoIniciado) return;
  pagoIniciado = true;
  if (!PAGO_ID || !PEDIDO_ID) return resultado("warning", "Faltan los datos del pago. Vuelve a tu pedido e inténtalo de nuevo.");
  try {
    await cargarEstado();
  } catch (error) {
    resultado("warning", error.status === 404 ? "Pedido o pago no encontrado." : error.message);
  }
}

window.addEventListener("dt:sesion-cambio", (e) => {
  if (!e.detail) { pagoIniciado = false; verSolo("requiereSesionPago"); return; }
  iniciarPago(e.detail);
});

document.addEventListener("DOMContentLoaded", () => {
  _("btnAprobar").addEventListener("click", () => decidir("aprobar"));
  _("btnRechazar").addEventListener("click", () => decidir("rechazar"));
  _("btnLoginPago").addEventListener("click", () => bootstrap.Modal.getOrCreateInstance(_("modalAcceso")).show());
});
