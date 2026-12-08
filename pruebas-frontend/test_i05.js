// Prueba de integración del I05 (RC4): panel de despacho (S31, S32, S33 y G01 para el contacto).
const { JSDOM, VirtualConsole, CookieJar } = require("jsdom");
const fs = require("fs");
const BASE = "http://localhost:8000", CLAVE = process.env.DEMO_PASSWORD, FLAGS = process.env.HOME + "/work/";
const [DT3, DT4, DT5] = process.argv.slice(2);           // pagado primero, pagado después, pendiente de pago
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

const put = async (id, estado, j) => { const r = await f(`/api/v1/admin/orders/${id}/status`, { method: "PUT", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ estado }) }, j); return { status: r.status, rid: r.headers.get("x-request-id"), body: await r.json() }; };
const estadoDe = async (id) => (await (await f("/api/v1/orders/" + id, {}, jars.admin)).json()).estado;
const logApi = (p, re) => p.logs.filter((l) => re.test(l)).map((l) => l.replace("[api] ", ""));

(async () => {
  for (const [k, c] of [["c1", "cliente1@ejemplo.cl"], ["desp", "despacho@dulce.cl"], ["admin", "admin@dulce.cl"], ["dueno", "dueno@dulce.cl"]]) await login(c, jars[k]);

  // P24 — cliente en el panel (CA27)
  let p = await abrir("panel-despacho.html", jars.c1);
  const s31c = logApi(p, /GET \/api\/v1\/admin\/orders → /);
  ok("CA27/P24", vis(p.d, "panelSinPermiso") && p.d.getElementById("panelSinPermiso").textContent.includes("No tienes permiso para ver esta página")
     && p.d.querySelectorAll("[data-pedido-id]").length === 0 && /→ 403/.test(s31c[0] || ""), `cliente1: aviso sin pedidos; ${s31c[0]}`);
  const enl = p.d.getElementById("enlacePanelDespacho");
  ok("RI02", !enl || enl.style.display === "none", "cliente1 no ve el enlace al panel en su menú de sesión");
  let r = await put(DT4, "EN_PREPARACION", jars.c1);
  ok("CA27/P24", r.status === 403 && r.body.error === "SIN_PERMISO" && (await estadoDe(DT4)) === "PAGADO", `S32 con sesión de cliente → ${r.status} ${r.body.error}; ${DT4} sigue PAGADO (rid ${r.rid})`);

  // P25 — transición inválida y orden sin pago (CA26)
  r = await put(DT4, "LISTO", jars.desp);
  ok("CA26/P25", r.status === 409 && r.body.error === "TRANSICION_INVALIDA" && (await estadoDe(DT4)) === "PAGADO", `PAGADO → LISTO → ${r.status} ${r.body.error}; ${DT4} sigue PAGADO (rid ${r.rid})`);
  const o5 = await f(`/api/v1/admin/orders/${DT5}/dispatch-order`, {}, jars.desp); const b5 = await o5.json();
  ok("CA26/P25", o5.status === 409 && b5.error === "NO_PAGADO", `orden de despacho de ${DT5} (pendiente) → ${o5.status} ${b5.error} (rid ${o5.headers.get("x-request-id")})`);

  // P23 — panel por orden de llegada, contacto y avance (CA24, CA25)
  p = await abrir("panel-despacho.html", jars.desp);
  const ids = [...p.d.querySelectorAll("[data-pedido-id]")].map((t) => t.dataset.pedidoId);
  ok("CA24/P23", ids.indexOf(DT3) === 0 && ids.indexOf(DT4) === 1 && !ids.includes(DT5), `orden mostrado: ${ids.join(", ")} (${DT5} pendiente no aparece)`);
  const t3 = tarjeta(p.d, DT3);
  const g = logApi(p, /POST \/api\/v1\/graphql → /);
  ok("CA24/P23", /María Pérez Soto · \+?\d/.test(t3.querySelector(".contacto-cliente").textContent) && g.length === 1 && /→ 200/.test(g[0]),
     `contacto "${t3.querySelector(".contacto-cliente").textContent}" con UNA consulta G01 (${g[0]})`);
  ok("CA24/P23", !p.d.querySelector(`[data-pedido-id="${DT5}"] .btn-avanzar`) && t3.querySelector(".btn-avanzar").textContent === "Avanzar a En preparación", "solo se ofrece el paso siguiente válido");
  const e = p.d.getElementById("enlacePanelDespacho");
  ok("RI02", e && e.style.display !== "none", "el personal de despacho ve el enlace al panel en su menú de sesión");

  t3.querySelector(".btn-avanzar").click(); await esperar(1800);
  const s32 = logApi(p, /PUT \/api\/v1\/admin\/orders\/.*\/status → /);
  ok("CA25/P23", /→ 200/.test(s32[0] || "") && (await estadoDe(DT3)) === "EN_PREPARACION" && !tarjeta(p.d, DT3) && p.d.getElementById("panelOk").textContent.includes(DT3),
     `Avanzar → ${s32[0]}; ${DT3} queda EN_PREPARACION y sale de la lista de pagados`);

  tarjeta(p.d, DT4).querySelector(".btn-orden").click(); await esperar(1200);
  const s33 = logApi(p, /GET \/api\/v1\/admin\/orders\/.*\/dispatch-order → /);
  const marco = p.d.getElementById("marcoOrden");
  ok("CA25/P23", /→ 200/.test(s33[0] || "") && marco.srcdoc.includes("Orden de despacho " + DT4) && marco.getAttribute("sandbox") === "",
     `orden de despacho ${s33[0]}; se muestra en un iframe con sandbox vacío`);

  // Concurrencia: otra persona avanza DT4 mientras el panel lo muestra como PAGADO → la UI recibe 409 y se actualiza
  r = await put(DT4, "EN_PREPARACION", jars.admin);
  tarjeta(p.d, DT4).querySelector(".btn-avanzar").click(); await esperar(1800);
  const err = p.d.getElementById("panelError").textContent;
  ok("CA26", r.status === 200 && /→ 409/.test(logApi(p, /PUT .*status → /).pop() || "") && err.includes("ya no está en el estado") && !tarjeta(p.d, DT4),
     `pedido movido por otra persona: la UI informa "${err.slice(0, 70)}…" y recarga`);

  // Filtro: en preparación aparecen ambos
  p.d.getElementById("filtroEstado").value = "EN_PREPARACION"; p.d.getElementById("filtroEstado").dispatchEvent(new p.w.Event("change")); await esperar(1500);
  const ids2 = [...p.d.querySelectorAll("[data-pedido-id]")].map((t) => t.dataset.pedidoId);
  ok("CA24", ids2.includes(DT3) && ids2.includes(DT4) && tarjeta(p.d, DT3).querySelector(".btn-avanzar").textContent === "Avanzar a Listo", `filtro "En preparación": ${ids2.join(", ")}`);

  // Cliente ve el nuevo estado en Mis pedidos (CA25)
  p = await abrir("mis-pedidos.html", jars.c1);
  ok("CA25/P23", tarjeta(p.d, DT3) && tarjeta(p.d, DT3).querySelector(".estado-pedido").textContent === "En preparación", `cliente1 ve ${DT3} "En preparación" en Mis pedidos`);

  // Dueño: S31 permitido, S32 no → solo lectura
  p = await abrir("panel-despacho.html", jars.dueno);
  p.d.getElementById("filtroEstado").value = ""; p.d.getElementById("filtroEstado").dispatchEvent(new p.w.Event("change")); await esperar(1500);
  ok("RI02", p.d.querySelectorAll("[data-pedido-id]").length >= 3 && !p.d.querySelector(".btn-avanzar") && vis(p.d, "soloLectura"), "dueña: ve los pedidos en solo lectura, sin botones de avance");

  // Sin sesión
  p = await abrir("panel-despacho.html", jars.anon);
  ok("RI02", vis(p.d, "panelRequiereSesion") && p.d.querySelectorAll("[data-pedido-id]").length === 0, "sin sesión: pide iniciar sesión y no lista pedidos");

  console.log(res.join("\n"));
  const n = res.filter((x) => x.startsWith("OK")).length; console.log(`\n${n}/${res.length} verificaciones OK`);
})().catch((e) => { console.log(res.join("\n")); console.log("ERROR", e); });
