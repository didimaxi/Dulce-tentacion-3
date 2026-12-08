// Prueba de integración del I06 (prioridad 2): Mi perfil (S08, S09), productos y stock (S18–S22) y reporte de ventas (S34).
const { JSDOM, VirtualConsole, CookieJar } = require("jsdom");
const fs = require("fs");
const BASE = "http://localhost:8000", CLAVE = process.env.DEMO_PASSWORD, FLAGS = process.env.HOME + "/work/";

const res = []; const ok = (id, c, d) => res.push(`${c ? "OK   " : "FALLA"} ${id} ${d}`);
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));
const jars = { c1: new CookieJar(), c2: new CookieJar(), desp: new CookieJar(), admin: new CookieJar(), anon: new CookieJar(), dueno: new CookieJar() };
async function f(u, o = {}, j) {
  const url = new URL(String(u), BASE).href; const c = await j.getCookieString(url);
  const r = await fetch(url, { ...o, headers: { ...(o.headers || {}), ...(c ? { Cookie: c } : {}) } });
  for (const s of r.headers.getSetCookie()) await j.setCookie(s, url); return r;
}
const login = (correo, j) => f("/api/v1/auth/login", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ correo, clave: CLAVE }) }, j);
const gql = async (query, j, variables) => { const r = await f("/api/v1/graphql", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ query, variables }) }, j); return { status: r.status, rid: r.headers.get("x-request-id"), body: await r.json() }; };
async function abrir(pagina, j) {
  const html = await (await f(BASE + "/" + pagina, {}, j)).text();
  const vc = new VirtualConsole(); const logs = [];
  vc.on("info", (m) => logs.push(m)); vc.on("warn", (m) => logs.push("WARN " + m)); vc.on("jsdomError", (e) => logs.push("JSDOM " + e.message));
  const dom = new JSDOM(html, { url: BASE + "/" + pagina, runScripts: "dangerously", resources: "usable", virtualConsole: vc, cookieJar: j,
    beforeParse(w) { w.fetch = (u, o) => f(u, o, j); w.AbortController = AbortController; w.IntersectionObserver = class { observe() {} }; } });
  await new Promise((r) => dom.window.addEventListener("load", r)); await esperar(1200);
  return { d: dom.window.document, w: dom.window, logs };
}
const vis = (d, id) => d.getElementById(id).style.display !== "none";
const tarjeta = (d, id) => d.querySelector(`[data-pedido-id="${id}"]`);
const flag = (n) => fs.writeFileSync(FLAGS + n, "1"), hay = (n) => fs.existsSync(FLAGS + n);

const json = async (ruta, j, o = {}) => { const r = await f("/api/v1" + ruta, o, j); return { status: r.status, rid: r.headers.get("x-request-id"), body: await r.json() }; };
const logApi = (p, re) => p.logs.filter((l) => re.test(l)).map((l) => l.replace("[api] ", ""));
const fijar = (p, id, valor) => { const i = p.d.getElementById(id); i.value = valor; i.dispatchEvent(new p.w.Event("input")); };
const tarjetaProd = (d, id) => d.querySelector(`#listaProductosAdm [data-producto-id="${id}"]`);
const hoy = () => { const d = new Date(); return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`; };

(async () => {
  for (const [k, c] of [["c1", "cliente1@ejemplo.cl"], ["desp", "despacho@dulce.cl"], ["admin", "admin@dulce.cl"], ["dueno", "dueno@dulce.cl"]]) await login(c, jars[k]);

  // ===== Mi perfil (F11 · CA32 · P30) =====
  let p = await abrir("mi-perfil.html", jars.anon);
  ok("RI02", vis(p.d, "perfilRequiereSesion"), "Mi perfil sin sesión pide iniciar sesión");
  p = await abrir("mi-perfil.html", jars.c1);
  ok("CA32/P30", p.d.getElementById("perfil_run").value === "12345678-5" && p.d.getElementById("perfil_run").readOnly && p.d.getElementById("perfil_correo").readOnly
     && p.d.getElementById("perfil_nombreCompleto").value === "María Pérez Soto", `cliente1: datos cargados por S08; RUN y correo de solo lectura`);
  fijar(p, "perfil_telefono", "abc");
  p.d.getElementById("btnGuardarPerfil").click(); await esperar(500);
  ok("CA32", p.d.getElementById("perfil_telefono").classList.contains("is-invalid") && logApi(p, /PUT \/api\/v1\/clients\/me/).length === 0, "teléfono inválido: se marca el campo y no se envía S09");
  fijar(p, "perfil_telefono", "+56933334444");
  p.d.getElementById("btnGuardarPerfil").click(); await esperar(1200);
  const s09 = logApi(p, /PUT \/api\/v1\/clients\/me → /);
  ok("CA32/P30", /→ 200/.test(s09[0] || "") && vis(p.d, "perfilOk"), `guardar → ${s09[0]}`);
  p = await abrir("mi-perfil.html", jars.c1);
  const s08 = await json("/clients/me", jars.c1);
  ok("CA32/P30", p.d.getElementById("perfil_telefono").value === "+56933334444" && s08.body.telefono === "+56933334444" && s08.body.run === "12345678-5",
     "al recargar el teléfono se mantiene (pantalla y S08); el RUN no cambió");
  const enlaces = (d) => ["enlaceMiPerfil", "enlacePanelDespacho", "enlaceAdminProductos", "enlaceReporteVentas"].filter((id) => d.getElementById(id) && d.getElementById(id).style.display !== "none");
  const misPed = (d) => d.querySelector('#panelSesionActiva a[href="mis-pedidos.html"]').style.display !== "none";
  ok("RI02", enlaces(p.d).join() === "enlaceMiPerfil" && misPed(p.d), `menú de cliente1: Mis pedidos + ${enlaces(p.d).join(", ")}`);
  p = await abrir("mi-perfil.html", jars.desp);
  ok("RI02", vis(p.d, "perfilSoloClientes") && enlaces(p.d).join() === "enlacePanelDespacho" && !misPed(p.d), `despacho: aviso de solo clientes; menú: ${enlaces(p.d).join(", ")}`);

  // ===== Reporte de ventas (F15 · CA34 · P32) — antes de tocar productos =====
  const pagados = (await json("/admin/orders?estado=PAGADO", jars.admin)).body.items.filter((x) => (x.pagadoEn || "").startsWith(hoy()));
  const esperado = pagados.reduce((s, x) => s + x.total, 0);
  p = await abrir("reporte-ventas.html", jars.dueno);
  const s34 = logApi(p, /GET \/api\/v1\/admin\/reports\/sales → /);
  const totalUI = p.d.getElementById("repTotalVentas").textContent;
  ok("CA34/P32", /→ 200/.test(s34[0] || "") && pagados.length === 3 && totalUI === "$" + esperado.toLocaleString("es-CL"),
     `dueña: total del período ${totalUI} = suma de los ${pagados.length} pedidos pagados hoy (S31) ${esperado} (${s34[0]})`);
  const filaHoy = [...p.d.querySelectorAll("#repFilas tr")].find((tr) => tr.firstChild.textContent === hoy());
  ok("CA34/P32", filaHoy && filaHoy.lastChild.textContent === "$" + esperado.toLocaleString("es-CL"), `fila de hoy (${hoy()}): ${filaHoy && filaHoy.lastChild.textContent}`);
  p.d.getElementById("repAgrupar").value = "producto"; p.d.getElementById("formReporte").dispatchEvent(new p.w.Event("submit", { cancelable: true })); await esperar(1000);
  ok("CA34", p.d.getElementById("repEncabezado").textContent === "Producto" && p.d.getElementById("repTotalVentas").textContent === totalUI && p.d.querySelectorAll("#repFilas tr").length === 3,
     `agrupado por producto: ${p.d.querySelectorAll("#repFilas tr").length} filas, mismo total`);
  p.d.getElementById("repDesde").value = "2026-12-31"; p.d.getElementById("repHasta").value = "2026-12-01";
  p.d.getElementById("formReporte").dispatchEvent(new p.w.Event("submit", { cancelable: true })); await esperar(1000);
  const inv = logApi(p, /GET \/api\/v1\/admin\/reports\/sales → /).pop();
  ok("CA34/P32", /→ 400/.test(inv) && vis(p.d, "repError") && p.d.getElementById("repError").textContent.includes("El rango debe ser válido") && p.d.getElementById("repTabla").style.display === "none",
     `rango invertido → ${inv}; mensaje "${p.d.getElementById("repError").textContent.slice(0, 50)}…"`);
  const inv2 = await json("/admin/reports/sales?desde=2026-12-31&hasta=2026-12-01", jars.dueno);
  ok("CA34/P32", inv2.status === 400 && inv2.body.error === "RANGO_INVALIDO", `S34 por API: ${inv2.status} ${inv2.body.error}`);
  p = await abrir("reporte-ventas.html", jars.desp);
  ok("RI02", vis(p.d, "repSinPermiso") && p.d.getElementById("repTabla").style.display === "none", "despacho en el reporte: 403 y sin datos");

  // ===== Productos y stock (F12 · CA33 · P31) =====
  p = await abrir("admin-productos.html", jars.c1);
  ok("RI02", vis(p.d, "admSinPermiso") && !p.d.querySelector("#listaProductosAdm [data-producto-id]"), "cliente1: \"No tienes permiso\" y ningún producto");
  p = await abrir("admin-productos.html", jars.desp);
  ok("RI02", vis(p.d, "admSinPermiso"), "despacho: \"No tienes permiso\" (S18 403)");
  p = await abrir("admin-productos.html", jars.dueno);
  ok("RI02", p.d.querySelectorAll("#listaProductosAdm [data-producto-id]").length === 18, "dueña: ve los 18 productos");
  p = await abrir("admin-productos.html", jars.admin);
  let t17 = tarjetaProd(p.d, 17);
  ok("CA33", t17 && t17.querySelector(".estado-venta").textContent === "A la venta", "admin: producto 17 a la venta");
  t17.querySelector(".chk-disponible").checked = false; t17.querySelector(".btn-guardar-disp").click(); await esperar(1500);
  const s22 = logApi(p, /PUT \/api\/v1\/admin\/products\/17\/availability → /);
  t17 = tarjetaProd(p.d, 17);
  ok("CA33/P31", /→ 200/.test(s22[0] || "") && t17.querySelector(".estado-venta").textContent === "Agotado" && vis(p.d, "admOk"), `marcar no disponible → ${s22[0]}`);
  let cat = await abrir("pide-aqui.html", jars.anon);
  const t17c = cat.d.querySelector('.tarjeta-producto[data-producto-id="17"]'), b17 = t17c && t17c.querySelector("button");
  ok("CA33/P31", b17 && b17.disabled && b17.textContent === "Agotado" && t17c.classList.contains("agotado"), "la Carta (sin sesión) muestra el producto 17 Agotado");

  // 409: stock menor que lo reservado
  await json("/orders", jars.c1, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ tipoEntrega: "retiro", items: [{ productoId: 5, cantidad: 3 }] }) });
  p = await abrir("admin-productos.html", jars.admin);
  let t5 = tarjetaProd(p.d, 5);
  t5.querySelector(".inp-stock").value = "1"; t5.querySelector(".btn-guardar-disp").click(); await esperar(1200);
  t5 = tarjetaProd(p.d, 5);
  ok("CA33", /→ 409/.test(logApi(p, /availability → /).pop() || "") && !t5.querySelector(".error-tarjeta").classList.contains("d-none") && t5.querySelector(".error-tarjeta").textContent.includes("reservadas"),
     `stock 1 con 3 reservados → 409; la tarjeta explica: "${t5.querySelector(".error-tarjeta").textContent.slice(0, 60)}…"`);

  // Crear con un nombre que contiene HTML (debe verse como texto), validar, editar y retirar
  p.d.getElementById("btnNuevoProducto").click(); await esperar(300);
  fijar(p, "prod_nombre", '<img src=x onerror="window.__xss=1">Torta de prueba'); fijar(p, "prod_categoria", "tortas"); fijar(p, "prod_precio", "0"); fijar(p, "prod_stock", "5");
  p.d.getElementById("formProducto").dispatchEvent(new p.w.Event("submit", { cancelable: true })); await esperar(400);
  ok("CA33", p.d.getElementById("prod_precio").classList.contains("is-invalid") && logApi(p, /POST \/api\/v1\/admin\/products → /).length === 0, "precio 0: se marca el campo y no se envía S19");
  fijar(p, "prod_precio", "15000");
  p.d.getElementById("formProducto").dispatchEvent(new p.w.Event("submit", { cancelable: true })); await esperar(1500);
  const s19 = logApi(p, /POST \/api\/v1\/admin\/products → /);
  const nuevo = [...p.d.querySelectorAll("#listaProductosAdm [data-producto-id]")].find((t) => t.textContent.includes("Torta de prueba"));
  ok("CA33", /→ 201/.test(s19[0] || "") && nuevo && nuevo.querySelector(".nombre-producto").textContent.includes("<img") && !p.d.querySelector("#listaProductosAdm img") && p.w.__xss === undefined,
     `crear → ${s19[0]}; el nombre con HTML se muestra como texto (sin ejecutar)`);
  const idNuevo = Number(nuevo.dataset.productoId);
  cat = await abrir("pide-aqui.html", jars.anon);
  const tn = cat.d.querySelector(`.tarjeta-producto[data-producto-id="${idNuevo}"]`);
  ok("CA33", tn && !tn.querySelector("img[src='x']") && cat.w.__xss === undefined, `el producto nuevo #${idNuevo} aparece en la Carta, con el nombre como texto`);
  p = await abrir("admin-productos.html", jars.admin);
  tarjetaProd(p.d, idNuevo).querySelector(".btn-editar").click(); await esperar(300);
  ok("CA33", p.d.getElementById("prod_nombre").value.includes("Torta de prueba") && p.d.getElementById("grupoStockNuevo").style.display === "none", "editar abre el formulario con los datos y sin stock inicial");
  fijar(p, "prod_precio", "16000");
  p.d.getElementById("formProducto").dispatchEvent(new p.w.Event("submit", { cancelable: true })); await esperar(1500);
  ok("CA33", /→ 200/.test(logApi(p, /PUT \/api\/v1\/admin\/products\/\d+ → /).pop() || "") && tarjetaProd(p.d, idNuevo).textContent.includes("$16.000"), "editar precio → S20 200; la tarjeta muestra $16.000");
  let br = tarjetaProd(p.d, idNuevo).querySelector(".btn-retirar"); br.click(); await esperar(200);
  ok("CA33", br.textContent === "Confirmar retiro" && logApi(p, /DELETE/).length === 0, "Retirar pide confirmación en dos pasos (sin enviar nada todavía)");
  br.click(); await esperar(1500);
  ok("CA33", /→ 200/.test(logApi(p, /DELETE \/api\/v1\/admin\/products\/\d+ → /).pop() || "") && tarjetaProd(p.d, idNuevo).textContent.includes("Retirado") && !tarjetaProd(p.d, idNuevo).querySelector("button"),
     "confirmar → S21 200; queda como Retirado y sin acciones");
  cat = await abrir("pide-aqui.html", jars.anon);
  ok("CA33", !cat.d.querySelector(`.tarjeta-producto[data-producto-id="${idNuevo}"]`), "el producto retirado ya no aparece en la Carta");
  ok("RI02", ["enlacePanelDespacho", "enlaceAdminProductos", "enlaceReporteVentas"].every((id) => p.d.getElementById(id) && p.d.getElementById(id).style.display !== "none"), "menú del admin: panel, productos y reporte");

  console.log(res.join("\n"));
  const n = res.filter((x) => x.startsWith("OK")).length; console.log(`\n${n}/${res.length} verificaciones OK`);
})().catch((e) => { console.log(res.join("\n")); console.log("ERROR", e); });
