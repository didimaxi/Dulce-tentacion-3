/* ==========================================================
   Dulce Tentación — admin-productos.js (admin-productos.html) · F12 / CA33
   S18 GET    /admin/products                 lista completa (stock, reservado, activo)
   S19 POST   /admin/products                 crear
   S20 PUT    /admin/products/{id}            editar datos
   S21 DELETE /admin/products/{id}            retirar (baja lógica)
   S22 PUT    /admin/products/{id}/availability  disponibilidad y stock
   Permiso: admin y dueño. La pantalla llama a S18 y, si recibe 403, muestra el aviso (no decide sola).
   ========================================================== */

let productosAdm = [];
let editando = null; // id del producto en el modal, o null si es nuevo

const $a = (id) => document.getElementById(id);
const pesosAdm = (n) => "$" + Number(n).toLocaleString("es-CL");
function el(etiqueta, clase, texto) {
  const n = document.createElement(etiqueta);
  if (clase) n.className = clase;
  if (texto !== undefined) n.textContent = texto;
  return n;
}
function verAdm(id) {
  ["admCargando", "admRequiereSesion", "admSinPermiso", "admContenido"].forEach((s) => { $a(s).style.display = s === id ? "block" : "none"; });
}
function avisoAdm(id, texto, error) {
  const caja = $a(id);
  if (!texto) { caja.style.display = "none"; return; }
  caja.textContent = texto + (error && error.requestId ? ` (código de seguimiento: ${error.requestId})` : "");
  caja.style.display = "block";
}

async function cargarProductos() {
  verAdm("admCargando");
  try {
    const r = await api.get("/admin/products");
    productosAdm = r.items;
    $a("admTotal").textContent = r.total > r.items.length ? `Mostrando ${r.items.length} de ${r.total}` : `${r.total} producto(s)`;
    const cats = [...new Set(productosAdm.map((p) => p.categoria))].sort();
    $a("admFiltroCategoria").replaceChildren(el("option", "", "Todas las categorías"), ...cats.map((c) => { const o = el("option", "", c); o.value = c; return o; }));
    $a("admFiltroCategoria").firstChild.value = "";
    $a("listaCategorias").replaceChildren(...cats.map((c) => { const o = el("option"); o.value = c; return o; }));
    verAdm("admContenido");
    pintar();
  } catch (error) {
    if (error.status === 403) return verAdm("admSinPermiso");
    if (error.status === 401) return verAdm("admRequiereSesion");
    verAdm(null);
    avisoAdm("admError", error.message, error);
  }
}

function pintar() {
  const texto = $a("admFiltroTexto").value.trim().toLowerCase();
  const cat = $a("admFiltroCategoria").value;
  const visibles = productosAdm
    .filter((p) => (!cat || p.categoria === cat) && (!texto || p.nombre.toLowerCase().includes(texto)))
    .sort((a, b) => Number(b.activo) - Number(a.activo) || a.id - b.id);
  $a("listaProductosAdm").replaceChildren(...visibles.map(tarjetaProducto));
  $a("admVacio").style.display = visibles.length ? "none" : "block";
}

function tarjetaProducto(p) {
  const card = el("article", "tarjeta-producto p-3" + (p.activo ? "" : " opacity-50"));
  card.dataset.productoId = p.id;
  const cab = el("div", "d-flex flex-wrap justify-content-between align-items-start gap-2 mb-1");
  cab.append(el("h2", "h6 mb-0 nombre-producto", `${p.emoji ? p.emoji + " " : ""}${p.nombre}`));
  const badges = el("div", "d-flex flex-wrap gap-1");
  if (!p.activo) badges.append(el("span", "badge text-bg-secondary", "Retirado"));
  else badges.append(el("span", "badge estado-venta " + (p.disponible ? "text-bg-success" : "text-bg-warning"), p.disponible ? "A la venta" : "Agotado"));
  if (p.destacado) badges.append(el("span", "badge text-bg-light border", "Destacado"));
  cab.append(badges);
  card.append(cab);
  const libre = p.stock - p.reservado;
  card.append(el("p", "small text-muted mb-2", `#${p.id} · ${p.categoria} · ${pesosAdm(p.precio)} · stock ${p.stock} · reservado ${p.reservado} · libre ${libre}`));
  if (!p.activo) return card;

  const fila = el("div", "row g-2 align-items-end");
  const c1 = el("div", "col-auto form-check form-switch ms-2");
  const chk = el("input", "form-check-input chk-disponible"); chk.type = "checkbox"; chk.id = "disp-" + p.id;
  // S18 entrega el "disponible" calculado (marcado y con stock libre); no hay un campo con solo la marca (C15)
  chk.checked = p.disponible || libre <= 0;
  const lbl = el("label", "form-check-label small", "Disponible para la venta"); lbl.htmlFor = chk.id;
  c1.append(chk, lbl);
  const c2 = el("div", "col-auto");
  const lblStock = el("label", "form-label small mb-0", "Stock"); lblStock.htmlFor = "stock-" + p.id;
  const stock = el("input", "form-control form-control-sm inp-stock"); stock.type = "number"; stock.min = "0"; stock.step = "1"; stock.value = p.stock; stock.id = "stock-" + p.id; stock.style.width = "7rem";
  c2.append(lblStock, stock);
  const c3 = el("div", "col-auto d-flex flex-wrap gap-2");
  const bDisp = el("button", "btn btn-pedir btn-sm btn-guardar-disp", "Guardar disponibilidad"); bDisp.type = "button";
  const bEdit = el("button", "btn btn-outline-secondary btn-sm btn-editar", "Editar"); bEdit.type = "button";
  const bRet = el("button", "btn btn-outline-danger btn-sm btn-retirar", "Retirar"); bRet.type = "button";
  c3.append(bDisp, bEdit, bRet);
  fila.append(c1, c2, c3);
  card.append(fila);
  if (libre <= 0) card.append(el("p", "small text-warning mt-2 mb-0", "Sin stock libre: en la Carta aparece agotado aunque esté marcado como disponible."));
  card.append(el("div", "alert alert-danger small mt-2 mb-0 d-none error-tarjeta"));
  return card;
}

function errorTarjeta(card, texto, error) {
  const caja = card.querySelector(".error-tarjeta");
  caja.textContent = texto + (error && error.requestId ? ` (código de seguimiento: ${error.requestId})` : "");
  caja.classList.toggle("d-none", !texto);
}

async function guardarDisponibilidad(card) {
  const id = Number(card.dataset.productoId);
  const stock = Number(card.querySelector(".inp-stock").value);
  if (!Number.isInteger(stock) || stock < 0) return errorTarjeta(card, "El stock debe ser un número entero mayor o igual a 0.");
  card.querySelectorAll("button").forEach((b) => { b.disabled = true; });
  try {
    await api.put(`/admin/products/${id}/availability`, { disponible: card.querySelector(".chk-disponible").checked, stock });
    avisoAdm("admOk", `Producto #${id} actualizado.`);
    await cargarProductos();
  } catch (error) {
    const texto = error.codigo === "STOCK_MENOR_A_RESERVADO" ? "El stock no puede ser menor que las unidades reservadas por pedidos pendientes." : error.message;
    errorTarjeta(card, texto, error);
    card.querySelectorAll("button").forEach((b) => { b.disabled = false; });
  }
}

async function retirar(card, boton) {
  const id = Number(card.dataset.productoId);
  if (boton.dataset.confirmar !== "1") {
    // Confirmación en dos pasos, sin diálogos del navegador
    boton.dataset.confirmar = "1";
    boton.textContent = "Confirmar retiro";
    setTimeout(() => { if (boton.isConnected) { boton.dataset.confirmar = ""; boton.textContent = "Retirar"; } }, 5000);
    return;
  }
  card.querySelectorAll("button").forEach((b) => { b.disabled = true; });
  try {
    await api.del(`/admin/products/${id}`);
    avisoAdm("admOk", `Producto #${id} retirado del catálogo.`);
    await cargarProductos();
  } catch (error) {
    errorTarjeta(card, error.message, error);
    card.querySelectorAll("button").forEach((b) => { b.disabled = false; });
  }
}

// ---- Modal de creación y edición (S19, S20) ----
/** Abre o cierra el modal sin depender de que Bootstrap haya cargado (CDN): si falta, solo se muestra u oculta.
    Así un fallo del CDN nunca convierte una operación exitosa en un mensaje de error. */
function modalProducto(accion) {
  const m = $a("modalProducto");
  if (window.bootstrap) return bootstrap.Modal.getOrCreateInstance(m)[accion]();
  m.style.display = accion === "show" ? "block" : "none";
  m.classList.toggle("show", accion === "show");
}
const CAMPOS_PROD = ["nombre", "categoria", "precio", "descripcion", "emoji", "stock"];
function marcarProd(campo, mensaje) {
  const i = $a("prod_" + campo);
  if (!i) return;
  i.classList.toggle("is-invalid", Boolean(mensaje));
  if (mensaje) $a("errProd_" + campo).textContent = mensaje;
}
function abrirModal(p) {
  editando = p ? p.id : null;
  $a("tituloModalProducto").textContent = p ? `Editar producto #${p.id}` : "Nuevo producto";
  $a("prod_nombre").value = p ? p.nombre : "";
  $a("prod_categoria").value = p ? p.categoria : "";
  $a("prod_precio").value = p ? p.precio : "";
  $a("prod_descripcion").value = p ? p.descripcion : "";
  $a("prod_emoji").value = p ? p.emoji : "";
  $a("prod_destacado").checked = p ? p.destacado : false;
  $a("prod_stock").value = "0";
  $a("grupoStockNuevo").style.display = p ? "none" : "block";
  CAMPOS_PROD.forEach((c) => marcarProd(c, ""));
  avisoAdm("modalProdError", "");
  modalProducto("show");
}

async function guardarProducto(ev) {
  ev.preventDefault();
  const d = {
    nombre: $a("prod_nombre").value.trim(), categoria: $a("prod_categoria").value.trim(),
    precio: Number($a("prod_precio").value), descripcion: $a("prod_descripcion").value.trim(),
    emoji: $a("prod_emoji").value.trim(), destacado: $a("prod_destacado").checked,
  };
  const errores = {
    nombre: d.nombre.length < 2 || d.nombre.length > 100 ? "Entre 2 y 100 caracteres." : "",
    categoria: d.categoria.length < 2 || d.categoria.length > 40 ? "Entre 2 y 40 caracteres." : "",
    precio: !Number.isInteger(d.precio) || d.precio <= 0 || d.precio > 10000000 ? "Precio entero entre 1 y 10.000.000." : "",
    descripcion: d.descripcion.length > 300 ? "Máximo 300 caracteres." : "",
    emoji: d.emoji.length > 8 ? "Máximo 8 caracteres." : "",
  };
  if (editando === null) {
    d.stock = Number($a("prod_stock").value);
    errores.stock = !Number.isInteger(d.stock) || d.stock < 0 ? "Stock entero mayor o igual a 0." : "";
  }
  Object.entries(errores).forEach(([c, m]) => marcarProd(c, m));
  if (Object.values(errores).some(Boolean)) return;
  const boton = $a("btnGuardarProducto");
  boton.disabled = true;
  try {
    const r = editando === null ? await api.post("/admin/products", d) : await api.put(`/admin/products/${editando}`, d);
    avisoAdm("admOk", editando === null ? `Producto #${r.id} creado.` : `Producto #${r.id} actualizado.`);
    modalProducto("hide");
    await cargarProductos();
  } catch (error) {
    if (error.codigo === "VALIDACION" && Array.isArray(error.campos)) error.campos.forEach((c) => marcarProd(c, "Revisa este dato."));
    avisoAdm("modalProdError", error.message, error);
  } finally {
    boton.disabled = false;
  }
}

window.addEventListener("dt:sesion-cambio", (e) => {
  if (!e.detail) { productosAdm = []; return verAdm("admRequiereSesion"); }
  cargarProductos();
});

document.addEventListener("DOMContentLoaded", () => {
  $a("admFiltroTexto").addEventListener("input", pintar);
  $a("admFiltroCategoria").addEventListener("change", pintar);
  $a("btnNuevoProducto").addEventListener("click", () => abrirModal(null));
  $a("formProducto").addEventListener("submit", guardarProducto);
  $a("btnLoginAdm").addEventListener("click", () => bootstrap.Modal.getOrCreateInstance($a("modalAcceso")).show());
  $a("listaProductosAdm").addEventListener("click", (ev) => {
    const b = ev.target.closest("button");
    if (!b || b.disabled) return;
    const card = b.closest("[data-producto-id]");
    avisoAdm("admOk", "");
    if (b.classList.contains("btn-guardar-disp")) guardarDisponibilidad(card);
    if (b.classList.contains("btn-editar")) abrirModal(productosAdm.find((p) => p.id === Number(card.dataset.productoId)));
    if (b.classList.contains("btn-retirar")) retirar(card, b);
  });
});
