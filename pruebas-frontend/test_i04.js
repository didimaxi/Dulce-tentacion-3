// Prueba de integración del I04 (RC3): Mis pedidos con GraphQL (orders + inventory + payments).
const { JSDOM, VirtualConsole, CookieJar } = require("jsdom");
const fs = require("fs");
const BASE = "http://localhost:8000", CLAVE = process.env.DEMO_PASSWORD, FLAGS = process.env.HOME + "/work/";
const [DT1, DT2, DT3] = process.argv.slice(2);           // pagado, pendiente, pagado (para EN_PREPARACION)
const res = []; const ok = (id, c, d) => res.push(`${c ? "OK   " : "FALLA"} ${id} ${d}`);
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));
const jars = { c1: new CookieJar(), c2: new CookieJar(), desp: new CookieJar(), admin: new CookieJar(), anon: new CookieJar() };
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

(async () => {
  // P21 sin sesión
  let p = await abrir("mis-pedidos.html", jars.anon);
  const g0 = await gql("{ miHistorial { id } }", jars.anon);
  ok("CA23/P21", vis(p.d, "pedidosRequiereSesion") && g0.status === 401 && g0.body.error === "NO_AUTENTICADO", `sin sesión → pide iniciar sesión; G01 ${g0.status} ${g0.body.error}`);

  for (const [k, c] of [["c1", "cliente1@ejemplo.cl"], ["c2", "cliente2@ejemplo.cl"], ["desp", "despacho@dulce.cl"], ["admin", "admin@dulce.cl"]]) await login(c, jars[k]);

  // P17 historial agregado
  p = await abrir("mis-pedidos.html", jars.c1);
  const t1 = tarjeta(p.d, DT1), t2 = tarjeta(p.d, DT2);
  const llamadasG01 = p.logs.filter((l) => /POST \/api\/v1\/graphql → 200/.test(l));
  ok("CA18/P17", t1 && t2 && llamadasG01.length === 1, `Mis pedidos muestra ${DT1} y ${DT2} con UNA consulta G01 (${(llamadasG01[0] || "").replace("[api] ", "")})`);
  const s12 = await (await f("/api/v1/orders/" + DT1, {}, jars.c1)).json(), s15 = await (await f(`/api/v1/orders/${DT1}/payments`, {}, jars.c1)).json();
  ok("CA18/P17", t1.querySelector(".estado-pedido").textContent === "Pagado" && s12.estado === "PAGADO" && /aprobado/.test(t1.querySelector(".estado-pago").textContent) && s15.estado === "APROBADO" && t1.textContent.includes("$37.800") && s12.total === 37800,
    `${DT1}: estado "${t1.querySelector(".estado-pedido").textContent}" = S12 ${s12.estado}; "${t1.querySelector(".estado-pago").textContent}" = S15 ${s15.estado}; total = S12`);
  ok("CA18/P17", /Bizcocho húmedo/.test(t1.textContent), "los ítems traen la descripción desde inventory (agregación de 3 subsistemas)");
  ok("CA18/P17", t2.querySelector(".estado-pedido").textContent === "Pendiente de pago" && /sin pago iniciado/.test(t2.textContent) && t2.querySelector('a[href^="checkout.html?pedido="]'), `${DT2}: pendiente, sin pago, con enlace "Pagar"`);

  // P18 pedido ajeno
  p = await abrir("mis-pedidos.html?id=" + DT1, jars.c2);
  const s12c2 = await f("/api/v1/orders/" + DT1, {}, jars.c2);
  const g2 = await gql(`{ resumenPedido(id: "${DT1}") { id total } }`, jars.c2);
  ok("CA19/P18", /Pedido no encontrado/.test(p.d.getElementById("listaPedidos").textContent) && !p.d.body.textContent.includes("37.800") && g2.body.data.resumenPedido === null && s12c2.status === 404,
    `cliente2 pide ${DT1}: interfaz "Pedido no encontrado", resumenPedido=null, S12=${s12c2.status}`);

  // P22 campo restringido
  const q = `{ resumenPedido(id: "${DT1}") { id cliente { nombreCompleto telefono } } }`;
  const gc = await gql(q, jars.c1), gd = await gql(q, jars.desp);
  ok("CA20/P22", gc.body.data.resumenPedido.cliente === null && gd.body.data.resumenPedido.cliente && gd.body.data.resumenPedido.cliente.nombreCompleto === "María Pérez Soto",
    `cliente → cliente=null; despacho → ${JSON.stringify(gd.body.data.resumenPedido.cliente && { nombreCompleto: gd.body.data.resumenPedido.cliente.nombreCompleto, telefono: "(presente)" })}`);

  // P19 payments caído
  flag("detener_payments"); for (let i = 0; i < 40 && !hay("payments_abajo"); i++) await esperar(250);
  p = await abrir("mis-pedidos.html", jars.c1);
  const t1b = tarjeta(p.d, DT1);
  ok("CA21/P19", t1b && t1b.querySelector(".advertencias") && /Estado de pago no disponible/.test(t1b.querySelector(".advertencias").textContent) && t1b.querySelector(".estado-pago").style.display === "none",
    `payments detenido → pedidos visibles con aviso "${t1b && t1b.querySelector(".advertencias") ? t1b.querySelector(".advertencias").textContent.slice(0, 55) : "-"}…" y sin estado de pago`);
  flag("iniciar_payments"); for (let i = 0; i < 60 && !hay("payments_arriba"); i++) await esperar(250);
  p = await abrir("mis-pedidos.html", jars.c1);
  ok("CA21/P19", /aprobado/.test(tarjeta(p.d, DT1).querySelector(".estado-pago").textContent) && !tarjeta(p.d, DT1).querySelector(".advertencias"), "con payments de vuelta, al recargar se ve el estado del pago");

  // P20 consulta sobre el límite (profundidad 6 con introspección)
  const gl = await gql("{__schema{types{fields{type{ofType{name}}}}}}", jars.c1);
  const rechazada = gl.body.errors && !gl.body.data;
  ok("CA22/P20", rechazada, `consulta de profundidad 6 → HTTP ${gl.status}, ${rechazada ? "rechazada: " + gl.body.errors[0].message : "ACEPTADA (devolvió data, " + JSON.stringify(gl.body).length + " bytes)"}; rid=${gl.rid}`);
  console.log("RID_P20=" + gl.rid);

  // P29 anulación desde Mis pedidos
  p = await abrir("mis-pedidos.html", jars.c1);
  const t2c = tarjeta(p.d, DT2);
  t2c.querySelector(".btn-outline-danger").click();
  const fa = t2c.querySelector("form.anulacion"); fa.querySelector("input").value = "Cliente cambió de opinión";
  fa.dispatchEvent(new p.w.Event("submit", { cancelable: true })); await esperar(1500);
  const a2 = await (await f("/api/v1/orders/" + DT2, {}, jars.c1)).json();
  ok("CA31/P29", a2.estado === "ANULADO" && a2.anulacion && a2.anulacion.motivo === "Cliente cambió de opinión" && tarjeta(p.d, DT2).querySelector(".estado-pedido").textContent === "Anulado",
    `${DT2} anulado desde la pantalla; motivo guardado; la tarjeta se actualiza`);
  const antes = (await (await f("/api/v1/admin/products", {}, jars.admin)).json()).items.find((x) => x.id === 1);
  let t1c = tarjeta(p.d, DT1); t1c.querySelector(".btn-outline-danger").click();
  t1c.querySelector("form.anulacion input").value = "Cliente cambió de opinión";
  t1c.querySelector("form.anulacion").dispatchEvent(new p.w.Event("submit", { cancelable: true })); await esperar(1500);
  const a1 = await (await f("/api/v1/orders/" + DT1, {}, jars.c1)).json();
  const desp = (await (await f("/api/v1/admin/products", {}, jars.admin)).json()).items.find((x) => x.id === 1);
  ok("CA31/P29", a1.estado === "ANULADO" && Boolean(a1.anulacion.reembolsoPendiente) && desp.stock === antes.stock + 2,
    `${DT1} (pagado) anulado: reembolsoPendiente=${JSON.stringify(a1.anulacion.reembolsoPendiente)} (el backend envía 1, no true: observación de contrato); stock PROD-A ${antes.stock} → ${desp.stock}`);
  await f(`/api/v1/admin/orders/${DT3}/status`, { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ estado: "EN_PREPARACION" }) }, jars.desp);
  p = await abrir("mis-pedidos.html", jars.c1);
  const t3 = tarjeta(p.d, DT3);
  const r409 = await f(`/api/v1/orders/${DT3}/cancellation`, { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ motivo: "Cliente cambió de opinión" }) }, jars.c1);
  ok("CA31/P29", t3.querySelector(".estado-pedido").textContent === "En preparación" && !t3.querySelector(".btn-outline-danger") && r409.status === 409 && (await r409.json()).error === "NO_ANULABLE",
    `${DT3} en preparación: sin botón Anular; por API → 409 NO_ANULABLE`);
  console.log(res.join("\n"));
  const n = res.filter((x) => x.startsWith("OK")).length; console.log(`\n${n}/${res.length} verificaciones OK`);
})().catch((e) => { console.log(res.join("\n")); console.log("ERROR PRUEBA", e); process.exit(1); });
