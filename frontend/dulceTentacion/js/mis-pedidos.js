/* ==========================================================
   Dulce Tentación — mis-pedidos.js (mis-pedidos.html)
   Usa GraphQL (G01 POST /api/v1/graphql), que agrega en UNA consulta:
     orders (pedido, ítems, entrega) + inventory (descripción de cada producto)
     + payments (estado del pago).
   Si un subsistema falla, GraphQL entrega igual el resto y lo informa en `advertencias`:
   la pantalla lo muestra y NO presenta ese dato como completo (CA21).
   mis-pedidos.html?id=DT-… muestra un solo pedido con resumenPedido (null si no es tuyo: CA19).
   ========================================================== */

const POR_PAGINA = 10;
const ID_EN_URL = new URLSearchParams(window.location.search).get("id");
let desplazamiento = 0;
let pedidosIniciado = false;

const CAMPOS = `id estado total creado
  entrega { tipo direccion comuna }
  items { nombre descripcion cantidad precioUnitario }
  pago { estado }
  advertencias`;

const NOMBRE_ESTADO = { PENDIENTE_PAGO: "Pendiente de pago", PAGADO: "Pagado", EN_PREPARACION: "En preparación",
  LISTO: "Listo", EN_DESPACHO: "En despacho", ENTREGADO: "Entregado", ANULADO: "Anulado" };
const COLOR_ESTADO = { PENDIENTE_PAGO: "warning", PAGADO: "success", EN_PREPARACION: "info", LISTO: "info",
  EN_DESPACHO: "primary", ENTREGADO: "secondary", ANULADO: "dark" };
const NOMBRE_PAGO = { INICIADO: "iniciado, sin respuesta del proveedor", APROBADO: "aprobado", RECHAZADO: "rechazado" };

const el = (id) => document.getElementById(id);
function nodo(etiqueta, clase, texto) {
  const n = document.createElement(etiqueta);
  if (clase) n.className = clase;
  if (texto !== undefined) n.textContent = texto;
  return n;
}
function verEstado(id) {
  ["pedidosCargando", "pedidosRequiereSesion", "pedidosSoloClientes", "pedidosVacio"].forEach((s) => { el(s).style.display = s === id ? "block" : "none"; });
}
function errorPedidos(error) {
  const caja = el("pedidosError");
  if (!error) { caja.style.display = "none"; return; }
  caja.textContent = error.message + (error.requestId ? ` (código de seguimiento: ${error.requestId})` : "");
  caja.style.display = "block";
}

/** Envía una consulta a G01. GraphQL responde 200 aunque haya errores: se revisa `errors`. */
async function graphql(query, variables) {
  const r = await api.post("/graphql", { query, variables });
  if (r.errors && r.errors.length) {
    const e = new Error("No pudimos obtener tus pedidos en este momento. Inténtalo de nuevo.");
    e.detalle = r.errors.map((x) => x.message).join("; ");
    console.warn("[graphql] errores:", e.detalle);
    throw e;
  }
  return r.data;
}

function tarjetaPedido(p) {
  const card = nodo("article", "tarjeta-producto p-3");
  card.dataset.pedidoId = p.id;

  const cabecera = nodo("div", "d-flex flex-wrap justify-content-between align-items-center gap-2 mb-2");
  const titulo = nodo("div");
  titulo.append(nodo("strong", "", p.id), nodo("span", "text-muted small ms-2", new Date(p.creado).toLocaleString("es-CL")));
  const estado = nodo("span", `badge text-bg-${COLOR_ESTADO[p.estado] || "secondary"} estado-pedido`, NOMBRE_ESTADO[p.estado] || p.estado);
  cabecera.append(titulo, estado);

  const items = nodo("ul", "list-unstyled small mb-2");
  p.items.forEach((i) => {
    const li = nodo("li", "mb-1");
    li.append(nodo("span", "", `${i.cantidad} × ${i.nombre} — ${formatearPrecio(i.precioUnitario * i.cantidad)}`));
    if (i.descripcion) li.append(nodo("div", "text-muted", i.descripcion));
    items.appendChild(li);
  });

  const pie = nodo("div", "d-flex flex-wrap justify-content-between gap-2 small");
  pie.append(nodo("span", "", p.entrega.tipo === "despacho" ? `Despacho a ${p.entrega.direccion}, ${p.entrega.comuna}` : "Retiro en el local"));
  pie.append(nodo("strong", "", "Total " + formatearPrecio(p.total)));

  // Estado del pago: si payments no respondió, se informa la advertencia y NO se muestra un estado (CA21).
  const sinPago = p.advertencias.includes("Estado de pago no disponible");
  const lineaPago = nodo("p", "small mb-2 mt-2 estado-pago",
    sinPago ? "" : "Pago: " + (p.pago ? NOMBRE_PAGO[p.pago.estado] || p.pago.estado : "sin pago iniciado"));
  if (sinPago) lineaPago.style.display = "none";

  card.append(cabecera, items, pie, lineaPago);
  if (p.advertencias.length) {
    const aviso = nodo("div", "alert alert-warning py-1 px-2 small mb-2 advertencias", "Información incompleta: " + p.advertencias.join("; ") + ". Vuelve a cargar en unos minutos.");
    card.appendChild(aviso);
  }

  const acciones = nodo("div", "d-flex flex-wrap gap-2");
  if (p.estado === "PENDIENTE_PAGO") {
    const pagar = nodo("a", "btn btn-pedir btn-sm", "Pagar");
    pagar.href = "checkout.html?pedido=" + encodeURIComponent(p.id);
    acciones.appendChild(pagar);
  } else if (p.estado !== "ANULADO") {
    const boleta = nodo("a", "btn btn-outline-secondary btn-sm", "Ver boleta");
    boleta.href = `/api/v1/orders/${encodeURIComponent(p.id)}/receipt`;
    boleta.target = "_blank"; boleta.rel = "noopener";
    acciones.appendChild(boleta);
  }
  if (p.estado === "PENDIENTE_PAGO" || p.estado === "PAGADO") acciones.appendChild(formularioAnulacion(p));
  card.appendChild(acciones);
  return card;
}

/** Anulación con motivo (S13, RF03). Un pedido en preparación o posterior ya no se puede anular. */
function formularioAnulacion(p) {
  const cont = nodo("div", "w-100");
  const abrir = nodo("button", "btn btn-outline-danger btn-sm", "Anular pedido");
  abrir.type = "button";
  const form = nodo("form", "mt-2 anulacion");
  form.style.display = "none";
  form.noValidate = true;
  const motivo = nodo("input", "form-control form-control-sm mb-2");
  motivo.placeholder = "Motivo de la anulación (mínimo 5 caracteres)";
  motivo.maxLength = 200;
  const confirmar = nodo("button", "btn btn-danger btn-sm", "Confirmar anulación");
  confirmar.type = "submit";
  const msg = nodo("div", "small text-danger mt-1");
  form.append(motivo, confirmar, msg);
  abrir.addEventListener("click", () => { form.style.display = "block"; abrir.style.display = "none"; motivo.focus(); });
  form.addEventListener("submit", async (e) => {
    e.preventDefault();
    if (motivo.value.trim().length < 5) { msg.textContent = "Escribe un motivo de al menos 5 caracteres."; return; }
    confirmar.disabled = true;
    try {
      await api.post(`/orders/${encodeURIComponent(p.id)}/cancellation`, { motivo: motivo.value.trim() });
      recargar();
    } catch (error) {
      msg.textContent = error.message + (error.requestId ? ` (código de seguimiento: ${error.requestId})` : "");
      confirmar.disabled = false;
    }
  });
  cont.append(abrir, form);
  return cont;
}

async function cargarHistorial() {
  errorPedidos(null);
  const boton = el("btnMasPedidos");
  boton.disabled = true;
  try {
    const data = await graphql(`query Historial($first: Int!, $offset: Int!) { miHistorial(first: $first, offset: $offset) { ${CAMPOS} } }`,
      { first: POR_PAGINA, offset: desplazamiento });
    const pedidos = data.miHistorial;
    if (desplazamiento === 0 && pedidos.length === 0) return verEstado("pedidosVacio");
    el("listaPedidos").append(...pedidos.map(tarjetaPedido));
    desplazamiento += pedidos.length;
    verEstado(null);
    boton.style.display = pedidos.length === POR_PAGINA ? "inline-block" : "none";
  } catch (error) {
    verEstado(null);
    errorPedidos(error);
  } finally {
    boton.disabled = false;
  }
}

async function cargarUno(id) {
  el("volverHistorial").style.display = "inline-block";
  try {
    const data = await graphql(`query Uno($id: String!) { resumenPedido(id: $id) { ${CAMPOS} } }`, { id });
    verEstado(null);
    if (!data.resumenPedido) {
      // El backend no distingue "no existe" de "no es tuyo": no se revela nada del pedido (CA19).
      el("listaPedidos").replaceChildren(nodo("p", "alert alert-info", "Pedido no encontrado."));
      return;
    }
    el("listaPedidos").replaceChildren(tarjetaPedido(data.resumenPedido));
  } catch (error) {
    verEstado(null);
    errorPedidos(error);
  }
}

function recargar() {
  el("listaPedidos").replaceChildren();
  desplazamiento = 0;
  verEstado("pedidosCargando");
  return ID_EN_URL ? cargarUno(ID_EN_URL) : cargarHistorial();
}

window.addEventListener("dt:sesion-cambio", (e) => {
  const usuario = e.detail;
  if (!usuario) { pedidosIniciado = false; el("listaPedidos").replaceChildren(); return verEstado("pedidosRequiereSesion"); }
  if (!usuario.roles.includes("cliente")) return verEstado("pedidosSoloClientes");
  if (pedidosIniciado) return;
  pedidosIniciado = true;
  recargar();
});

document.addEventListener("DOMContentLoaded", () => {
  el("btnMasPedidos").addEventListener("click", cargarHistorial);
  el("btnLoginPedidos").addEventListener("click", () => bootstrap.Modal.getOrCreateInstance(el("modalAcceso")).show());
});
