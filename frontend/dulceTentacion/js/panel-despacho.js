/* ==========================================================
   Dulce Tentación — panel-despacho.js (panel-despacho.html) · I05 / RC4
   Panel interno para preparar y despachar pedidos pagados.
     S31 GET /admin/orders?estado=…&orden=llegada  → lista por orden de llegada del pago (CA24)
     S32 PUT /admin/orders/{id}/status             → avanza un paso del ciclo de vida (CA25, CA26)
     S33 GET /admin/orders/{id}/dispatch-order     → orden de despacho (HTML del backend)
     G01 resumenPedido(id){ cliente{…} }           → nombre y teléfono del cliente (campo solo para personal)
   La interfaz NO decide quién puede entrar: llama a S31 y, si el gateway responde 403,
   muestra el aviso sin pedidos (CA27). Ocultar botones es comodidad, no seguridad.
   ========================================================== */

// Mismo ciclo que SIGUIENTE en services/orders/main.py; el backend es quien lo hace cumplir.
const SIGUIENTE_ESTADO = { PAGADO: "EN_PREPARACION", EN_PREPARACION: "LISTO", LISTO: "EN_DESPACHO", EN_DESPACHO: "ENTREGADO" };
const NOMBRE_ESTADO_PANEL = { PENDIENTE_PAGO: "Pendiente de pago", PAGADO: "Pagado", EN_PREPARACION: "En preparación",
  LISTO: "Listo", EN_DESPACHO: "En despacho", ENTREGADO: "Entregado", ANULADO: "Anulado" };
const ROLES_QUE_AVANZAN = ["admin", "despacho"];
const pesos = (n) => "$" + Number(n).toLocaleString("es-CL");

let usuarioPanel = null;
let cargaEnCurso = 0;

const $ = (id) => document.getElementById(id);
function crear(etiqueta, clase, texto) {
  const n = document.createElement(etiqueta);
  if (clase) n.className = clase;
  if (texto !== undefined) n.textContent = texto;
  return n;
}
function mostrarSolo(id) {
  ["panelCargando", "panelRequiereSesion", "panelSinPermiso", "panelVacio"].forEach((s) => { $(s).style.display = s === id ? "block" : "none"; });
}
function aviso(idCaja, texto, error) {
  const caja = $(idCaja);
  if (!texto) { caja.style.display = "none"; return; }
  caja.textContent = texto + (error && error.requestId ? ` (código de seguimiento: ${error.requestId})` : "");
  caja.style.display = "block";
}

/** Para pedidos de retiro en tienda, LISTO pasa directo a ENTREGADO (misma regla que el backend). */
function siguienteEstado(p) {
  if (p.tipoEntrega === "retiro" && p.estado === "LISTO") return "ENTREGADO";
  return SIGUIENTE_ESTADO[p.estado];
}

/** Una sola consulta G01 con alias trae el contacto de todos los pedidos listados. */
async function contactos(ids) {
  if (!ids.length) return {};
  const vars = ids.map((_, i) => `$i${i}: String!`).join(", ");
  const campos = ids.map((_, i) => `p${i}: resumenPedido(id: $i${i}) { id cliente { nombreCompleto telefono } advertencias }`).join("\n");
  const variables = Object.fromEntries(ids.map((id, i) => ["i" + i, id]));
  const r = await api.post("/graphql", { query: `query Contactos(${vars}) {\n${campos}\n}`, variables });
  if (r.errors && r.errors.length) console.warn("[graphql] errores:", r.errors.map((e) => e.message).join("; "));
  const salida = {};
  Object.values((r && r.data) || {}).forEach((x) => { if (x) salida[x.id] = x; });
  return salida;
}

function tarjeta(p, contacto, puedeAvanzar) {
  const card = crear("article", "tarjeta-producto p-3");
  card.dataset.pedidoId = p.id;

  const cab = crear("div", "d-flex flex-wrap justify-content-between align-items-center gap-2 mb-2");
  cab.append(crear("h2", "h5 mb-0", p.id));
  const badge = crear("span", "badge text-bg-info estado-pedido", NOMBRE_ESTADO_PANEL[p.estado] || p.estado);
  cab.append(badge);
  card.append(cab);

  const pagado = p.pagadoEn ? new Date(p.pagadoEn).toLocaleString("es-CL") : "sin pago";
  card.append(crear("p", "small text-muted mb-2 pagado-en", "Pagado: " + pagado));

  const entrega = p.tipoEntrega === "despacho" ? `Despacho a ${p.direccion || "(sin dirección)"}, ${p.comuna || ""}` : "Retiro en tienda";
  card.append(crear("p", "mb-1 entrega", entrega));

  const cli = crear("p", "mb-2 contacto-cliente");
  if (contacto && contacto.cliente) {
    cli.textContent = `Cliente: ${contacto.cliente.nombreCompleto} · ${contacto.cliente.telefono}`;
  } else {
    cli.textContent = "Cliente: datos de contacto no disponibles en este momento";
    cli.classList.add("text-warning");
  }
  card.append(cli);

  const lista = crear("ul", "mb-2 small");
  (p.items || []).forEach((i) => lista.append(crear("li", "", `${i.cantidad} × ${i.nombre}`)));
  card.append(lista);
  card.append(crear("p", "fw-semibold mb-2", "Total: " + pesos(p.total)));

  const acciones = crear("div", "d-flex flex-wrap gap-2");
  const sig = siguienteEstado(p);
  if (puedeAvanzar && sig) {
    const b = crear("button", "btn btn-pedir btn-sm btn-avanzar", "Avanzar a " + NOMBRE_ESTADO_PANEL[sig]);
    b.type = "button"; b.dataset.id = p.id; b.dataset.estado = sig;
    acciones.append(b);
  }
  if (puedeAvanzar && p.estado !== "PENDIENTE_PAGO" && p.estado !== "ANULADO") {
    const o = crear("button", "btn btn-outline-secondary btn-sm btn-orden", "Orden de despacho");
    o.type = "button"; o.dataset.id = p.id;
    acciones.append(o);
  }
  card.append(acciones);
  card.append(crear("div", "alert alert-danger small mt-2 mb-0 error-tarjeta d-none"));
  return card;
}

async function cargarPanel() {
  const turno = ++cargaEnCurso;
  const estado = $("filtroEstado").value;
  aviso("panelError", "");
  mostrarSolo("panelCargando");
  try {
    const r = await api.get("/admin/orders", { estado, orden: "llegada" });
    if (turno !== cargaEnCurso) return;               // llegó una carga más nueva
    let contacto = {};
    try {
      contacto = await contactos(r.items.map((p) => p.id));
    } catch (e) {
      console.warn("[panel] no se pudo obtener el contacto de los clientes:", e.message);
    }
    if (turno !== cargaEnCurso) return;
    const puede = ROLES_QUE_AVANZAN.some((x) => usuarioPanel && usuarioPanel.roles.includes(x));
    $("listaPanel").replaceChildren(...r.items.map((p) => tarjeta(p, contacto[p.id], puede)));
    $("totalPanel").textContent = r.total > r.items.length ? `Mostrando ${r.items.length} de ${r.total} pedidos` : `${r.total} pedido(s)`;
    $("soloLectura").style.display = puede ? "none" : "block";
    mostrarSolo(r.items.length ? null : "panelVacio");
  } catch (error) {
    if (turno !== cargaEnCurso) return;
    $("listaPanel").replaceChildren();
    $("totalPanel").textContent = "";
    if (error.status === 403) return mostrarSolo("panelSinPermiso");      // CA27: sin listar nada
    if (error.status === 401) return mostrarSolo("panelRequiereSesion");
    mostrarSolo(null);
    aviso("panelError", error.message, error);
  }
}

async function avanzar(boton) {
  const card = boton.closest("[data-pedido-id]");
  const caja = card.querySelector(".error-tarjeta");
  card.querySelectorAll("button").forEach((b) => { b.disabled = true; });
  caja.classList.add("d-none");
  try {
    await api.put(`/admin/orders/${encodeURIComponent(boton.dataset.id)}/status`, { estado: boton.dataset.estado });
    aviso("panelOk", `${boton.dataset.id} pasó a "${NOMBRE_ESTADO_PANEL[boton.dataset.estado]}".`);
    await cargarPanel();
  } catch (error) {
    // 409 TRANSICION_INVALIDA: otra persona ya lo movió o el salto no está permitido. Se informa y se recarga.
    const texto = error.codigo === "TRANSICION_INVALIDA"
      ? "No se pudo cambiar el estado: el pedido ya no está en el estado que muestra esta pantalla. Se actualizó la lista."
      : error.message;
    aviso("panelError", `${boton.dataset.id}: ${texto}`, error);
    if (error.status === 409) await cargarPanel();
    else card.querySelectorAll("button").forEach((b) => { b.disabled = false; });
  }
}

async function verOrden(boton) {
  aviso("panelError", "");
  try {
    const html = await api.get(`/admin/orders/${encodeURIComponent(boton.dataset.id)}/dispatch-order`);
    // El HTML viene del backend e incluye datos escritos por clientes (nombre, dirección).
    // Se muestra en un iframe con sandbox vacío: sin scripts y con origen aislado (ver A27).
    const marco = $("marcoOrden");
    marco.srcdoc = String(html);
    $("tituloOrden").textContent = "Orden de despacho " + boton.dataset.id;
    bootstrap.Modal.getOrCreateInstance($("modalOrden")).show();
  } catch (error) {
    aviso("panelError", `${boton.dataset.id}: ${error.message}`, error);
  }
}

window.addEventListener("dt:sesion-cambio", (e) => {
  usuarioPanel = e.detail;
  if (!usuarioPanel) { $("listaPanel").replaceChildren(); return mostrarSolo("panelRequiereSesion"); }
  cargarPanel();
});

document.addEventListener("DOMContentLoaded", () => {
  $("filtroEstado").addEventListener("change", () => { aviso("panelOk", ""); cargarPanel(); });
  $("btnRecargarPanel").addEventListener("click", () => { aviso("panelOk", ""); cargarPanel(); });
  $("btnLoginPanel").addEventListener("click", () => bootstrap.Modal.getOrCreateInstance($("modalAcceso")).show());
  $("listaPanel").addEventListener("click", (ev) => {
    const b = ev.target.closest("button");
    if (!b || b.disabled) return;
    if (b.classList.contains("btn-avanzar")) avanzar(b);
    if (b.classList.contains("btn-orden")) verOrden(b);
  });
});
