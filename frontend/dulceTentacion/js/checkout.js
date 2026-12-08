/* ==========================================================
   Dulce Tentación — checkout.js (checkout.html)
   Paso 1: S10 POST /api/v1/orders      → pedido PENDIENTE_PAGO con total calculado por el servidor
   Paso 2: S14 POST /api/v1/orders/{id}/payments con Idempotency-Key → redirige a la página del proveedor
   checkout.html?pedido=DT-… permite pagar un pedido pendiente (reintento o "pagar más tarde").
   ========================================================== */

const pedidoEnUrl = new URLSearchParams(window.location.search).get("pedido");
let checkoutIniciado = false;

const $ = (id) => document.getElementById(id);

function mostrarSolo(id) {
  ["checkoutCargando", "requiereSesion", "carritoVacioCheckout", "pasoConfirmar", "pasoPagar", "pedidoNoPagable"]
    .forEach((s) => { $(s).style.display = s === id ? "block" : "none"; });
}

function alerta(id, error) {
  const caja = $(id);
  if (!error) { caja.style.display = "none"; return; }
  caja.textContent = error.message + (error.requestId ? ` (código de seguimiento: ${error.requestId})` : "");
  caja.style.display = "block";
}

function lineaLista(texto) {
  const li = document.createElement("li");
  li.textContent = texto;
  return li;
}

/** Clave de idempotencia por pedido: el mismo intento de pago reutiliza la misma clave aunque
    se haga doble clic o se vuelva atrás desde la página del proveedor (CA13). */
function claveIdempotencia(pedidoId) {
  const nombre = "dt-idem-" + pedidoId;
  let clave = sessionStorage.getItem(nombre);
  if (!clave) {
    clave = (crypto.randomUUID ? crypto.randomUUID() : Date.now().toString(16) + Math.random().toString(16).slice(2));
    sessionStorage.setItem(nombre, clave);
  }
  return clave;
}

/* ---------- Paso 1 ---------- */

function pintarResumenCarrito(carrito) {
  $("resumenCarrito").replaceChildren(...carrito.map((i) => lineaLista(`${i.cantidad} × ${i.nombre} — ${formatearPrecio(i.precio * i.cantidad)}`)));
  $("totalReferencial").textContent = formatearPrecio(carrito.reduce((s, i) => s + i.precio * i.cantidad, 0));
}

function actualizarCamposEntrega() {
  const despacho = document.querySelector('input[name="tipoEntrega"]:checked').value === "despacho";
  $("camposDespacho").style.display = despacho ? "block" : "none";
}

async function precargarDireccion() {
  // Se sugiere la dirección del perfil (S08); si no se puede leer, el usuario la escribe.
  try {
    const perfil = await api.get("/clients/me", undefined, { avisar401: false });
    if (!$("chkDireccion").value) $("chkDireccion").value = perfil.direccion || "";
    if (!$("chkComuna").value) $("chkComuna").value = perfil.comuna || "";
  } catch (e) { /* sin perfil (p. ej. cuenta interna): campos vacíos */ }
}

async function confirmarPedido(evento) {
  evento.preventDefault();
  alerta("checkoutError", null);
  ["chkDireccion", "chkComuna"].forEach((id) => $(id).classList.remove("is-invalid"));
  $("errorComuna").textContent = "Ingresa la comuna.";

  const carrito = obtenerCarrito();
  if (carrito.length === 0) return mostrarSolo("carritoVacioCheckout");
  const tipoEntrega = document.querySelector('input[name="tipoEntrega"]:checked').value;
  const cuerpo = { tipoEntrega, items: carrito.map((i) => ({ productoId: i.productoId, cantidad: i.cantidad })) };
  if (tipoEntrega === "despacho") {
    cuerpo.direccion = $("chkDireccion").value.trim();
    cuerpo.comuna = $("chkComuna").value.trim();
    let falta = false;
    if (!cuerpo.direccion) { $("chkDireccion").classList.add("is-invalid"); falta = true; }
    if (!cuerpo.comuna) { $("chkComuna").classList.add("is-invalid"); falta = true; }
    if (falta) return;
  }

  // El botón queda deshabilitado mientras se espera: un doble clic no crea dos pedidos (CA14).
  const boton = $("btnConfirmar");
  if (boton.disabled) return;
  boton.disabled = true;
  boton.textContent = "Confirmando…";
  try {
    const pedido = await api.post("/orders", cuerpo);
    const referencial = carrito.reduce((s, i) => s + i.precio * i.cantidad, 0);
    vaciarCarrito();                                   // los productos ya quedaron reservados en el pedido
    history.replaceState(null, "", "checkout.html?pedido=" + encodeURIComponent(pedido.id));
    mostrarPedidoParaPagar(pedido, referencial);
  } catch (error) {
    if (error.codigo === "FUERA_COBERTURA" || error.codigo === "DIRECCION_REQUERIDA") {
      $("chkComuna").classList.add("is-invalid");
      $("errorComuna").textContent = error.message;
    } else if (error.codigo === "SIN_STOCK") {
      const ids = (error.datos && error.datos.productos) || [];
      const nombres = carrito.filter((i) => ids.includes(i.productoId)).map((i) => i.nombre);
      error.message = "No hay stock suficiente" + (nombres.length ? " de: " + nombres.join(", ") : "") + ". Ajusta las cantidades en el carrito.";
    }
    alerta("checkoutError", error);   // el carrito no se toca: no se creó pedido ni reserva
  } finally {
    boton.disabled = false;
    boton.textContent = "Confirmar pedido";
  }
}

/* ---------- Paso 2 ---------- */

function mostrarPedidoParaPagar(pedido, referencial) {
  $("pedidoId").textContent = pedido.id;
  $("pedidoEstado").textContent = "pendiente de pago";
  $("resumenPedido").replaceChildren(...pedido.items.map((i) => lineaLista(`${i.cantidad} × ${i.nombre} — ${formatearPrecio(i.precioUnitario * i.cantidad)}`)));
  $("pedidoTotal").textContent = formatearPrecio(pedido.total);
  $("pedidoEntrega").textContent = pedido.tipoEntrega === "despacho" ? `Despacho a ${pedido.direccion}, ${pedido.comuna}` : "Retiro en el local";
  if (referencial !== undefined && referencial !== pedido.total) {
    $("avisoDiferencia").textContent = `El total cambió respecto del carrito (${formatearPrecio(referencial)}) porque se usaron los precios vigentes.`;
    $("avisoDiferencia").style.display = "block";
  }
  $("btnPagar").dataset.pedidoId = pedido.id;
  mostrarSolo("pasoPagar");
}

async function pagar() {
  const boton = $("btnPagar");
  if (boton.disabled) return;
  const pedidoId = boton.dataset.pedidoId;
  alerta("pagoError", null);
  boton.disabled = true;
  boton.textContent = "Conectando con el proveedor…";
  try {
    const pago = await api.post(`/orders/${encodeURIComponent(pedidoId)}/payments`, undefined, { "Idempotency-Key": claveIdempotencia(pedidoId) });
    window.location.href = pago.urlPago;               // página del proveedor (doble de prueba)
    return;
  } catch (error) {
    if ([0, 502, 503, 504].includes(error.status)) {
      error.message = "El servicio de pagos no está disponible. Tu pedido quedó pendiente y puedes pagarlo más tarde desde esta misma página.";
    } else if (error.codigo === "NO_PAGABLE") {
      return cargarPedido(pedidoId);                    // ya se pagó o se anuló: se muestra su estado
    }
    alerta("pagoError", error);
  }
  boton.disabled = false;
  boton.textContent = "Pagar";
}

const ESTADOS = { PAGADO: "pagado", EN_PREPARACION: "en preparación", LISTO: "listo", EN_DESPACHO: "en despacho",
  ENTREGADO: "entregado", ANULADO: "anulado", PENDIENTE_PAGO: "pendiente de pago" };

async function cargarPedido(pedidoId) {
  try {
    const pedido = await api.get("/orders/" + encodeURIComponent(pedidoId));
    if (pedido.estado === "PENDIENTE_PAGO") return mostrarPedidoParaPagar(pedido);
    $("textoNoPagable").textContent = `El pedido ${pedido.id} está ${ESTADOS[pedido.estado] || pedido.estado}.`;
    if (pedido.estado !== "ANULADO") {
      $("linkBoleta").href = `/api/v1/orders/${encodeURIComponent(pedido.id)}/receipt`;
      $("linkBoleta").style.display = "inline-block";
    }
    mostrarSolo("pedidoNoPagable");
  } catch (error) {
    $("textoNoPagable").textContent = error.status === 404 ? "Pedido no encontrado." : error.message;
    mostrarSolo("pedidoNoPagable");
  }
}

/* ---------- Inicio ---------- */

function iniciarCheckout(usuario) {
  if (!usuario) return mostrarSolo("requiereSesion");
  if (checkoutIniciado) return;
  checkoutIniciado = true;
  if (pedidoEnUrl) return cargarPedido(pedidoEnUrl);
  const carrito = obtenerCarrito();
  if (carrito.length === 0) return mostrarSolo("carritoVacioCheckout");
  pintarResumenCarrito(carrito);
  actualizarCamposEntrega();
  mostrarSolo("pasoConfirmar");
  precargarDireccion();
}

// main.js consulta la sesión (S06) y avisa con este evento; también se dispara al iniciar o cerrar sesión.
window.addEventListener("dt:sesion-cambio", (e) => {
  if (!e.detail) { checkoutIniciado = false; mostrarSolo("requiereSesion"); return; }
  iniciarCheckout(e.detail);
});

document.addEventListener("DOMContentLoaded", () => {
  $("formCheckout").addEventListener("submit", confirmarPedido);
  document.querySelectorAll('input[name="tipoEntrega"]').forEach((r) => r.addEventListener("change", actualizarCamposEntrega));
  $("btnPagar").addEventListener("click", pagar);
  $("btnAbrirLogin").addEventListener("click", () => bootstrap.Modal.getOrCreateInstance($("modalAcceso")).show());
});
