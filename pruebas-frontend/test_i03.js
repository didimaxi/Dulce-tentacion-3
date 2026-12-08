// Prueba de integración del I03 (RC2): checkout, pago con el proveedor de prueba, boleta.
const { JSDOM, VirtualConsole, CookieJar } = require("jsdom");
const fs = require("fs");
const BASE = "http://localhost:8000", CLAVE = process.env.DEMO_PASSWORD, FLAGS = process.env.HOME + "/work/";
const res = []; const ok = (id, c, d) => res.push(`${c ? "OK   " : "FALLA"} ${id} ${d}`);
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));
const jar = new CookieJar(), jarAdmin = new CookieJar();
async function f(u, o = {}, j = jar) {
  const url = new URL(String(u), BASE).href; const c = await j.getCookieString(url);
  const r = await fetch(url, { ...o, headers: { ...(o.headers || {}), ...(c ? { Cookie: c } : {}) } });
  for (const s of r.headers.getSetCookie()) await j.setCookie(s, url); return r;
}
const json = async (u, o, j) => (await f(u, o, j)).json();
async function abrir(pagina, carrito) {
  const html = await (await f(BASE + "/" + pagina)).text();
  const vc = new VirtualConsole(); const logs = [];
  vc.on("info", (m) => logs.push(m)); vc.on("jsdomError", (e) => logs.push("JSDOM " + e.message));
  const dom = new JSDOM(html, { url: BASE + "/" + pagina, runScripts: "dangerously", resources: "usable", virtualConsole: vc, cookieJar: jar,
    beforeParse(w) { w.fetch = (u, o) => f(u, o); w.AbortController = AbortController; w.IntersectionObserver = class { observe() {} };
      w.crypto.randomUUID = () => require("crypto").randomUUID();
      if (carrito) w.localStorage.setItem("dulceTentacionCarrito", JSON.stringify(carrito)); } });
  await new Promise((r) => dom.window.addEventListener("load", r)); await esperar(800);
  return { d: dom.window.document, w: dom.window, logs };
}
const vis = (d, id) => d.getElementById(id).style.display !== "none";
const txt = (d, id) => d.getElementById(id).textContent.trim();
const enviar = async (p, id, ms = 900) => { p.d.getElementById(id).dispatchEvent(new p.w.Event("submit", { cancelable: true })); await esperar(ms); };
const pedidos = async () => (await json("/api/v1/orders?limit=100")).items || (await json("/api/v1/orders?limit=100"));
const producto = async (id) => (await json("/api/v1/admin/products", {}, jarAdmin)).items.find((p) => p.id === id);
const flag = (n) => fs.writeFileSync(FLAGS + n, "1"), hayFlag = (n) => fs.existsSync(FLAGS + n);
const T1 = { productoId: 1, nombre: "Torta tres leches", precio: 18900, cantidad: 2 };

(async () => {
  // Sin sesión
  let p = await abrir("checkout.html", [T1]);
  ok("CA07", vis(p.d, "requiereSesion") && JSON.parse(p.w.localStorage.getItem("dulceTentacionCarrito")).length === 1, "checkout sin sesión pide iniciar sesión y conserva el carrito");

  await f("/api/v1/auth/login", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ correo: "cliente1@ejemplo.cl", clave: CLAVE }) });
  await f("/api/v1/auth/login", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ correo: "admin@dulce.cl", clave: CLAVE }) }, jarAdmin);
  const n0 = (await pedidos()).length, r1 = (await producto(1)).reservado;

  // P09 fuera de cobertura
  p = await abrir("checkout.html", [T1]);
  ok("CHK", vis(p.d, "pasoConfirmar") && p.d.getElementById("chkComuna").value === "Providencia", `checkout con sesión; dirección precargada del perfil (comuna "${p.d.getElementById("chkComuna").value}")`);
  p.d.getElementById("chkComuna").value = "Puente Alto"; await enviar(p, "formCheckout");
  ok("CA10/P09", p.d.getElementById("chkComuna").classList.contains("is-invalid") && /cobertura/.test(txt(p.d, "errorComuna")), `comuna fuera de cobertura → "${txt(p.d, "errorComuna")}"`);
  ok("CA10/P09", (await pedidos()).length === n0 && (await producto(1)).reservado === r1 && JSON.parse(p.w.localStorage.getItem("dulceTentacionCarrito")).length === 1, "sin pedido nuevo, sin reserva, carrito intacto");

  // P10 sin stock (producto 9 preparado con stock 2)
  const r9 = (await producto(9)).reservado;
  p = await abrir("checkout.html", [{ productoId: 9, nombre: "Brownie con nueces", precio: 2500, cantidad: 3 }]);
  await enviar(p, "formCheckout");
  ok("CA10/P10", /Brownie con nueces/.test(txt(p.d, "checkoutError")) && (await producto(9)).reservado === r9 && (await pedidos()).length === n0, `cantidad > stock → "${txt(p.d, "checkoutError").slice(0, 80)}"; reservado sin cambio`);

  // P08 + P14 confirmar con doble envío
  p = await abrir("checkout.html", [T1]);
  const form = p.d.getElementById("formCheckout");
  form.dispatchEvent(new p.w.Event("submit", { cancelable: true })); form.dispatchEvent(new p.w.Event("submit", { cancelable: true }));
  await esperar(1200);
  const lista = await pedidos(); const nuevo = lista.find((x) => x.id === txt(p.d, "pedidoId"));
  ok("CA14/P14", lista.length === n0 + 1, `doble envío → ${lista.length - n0} pedido nuevo`);
  ok("CA09/P08", vis(p.d, "pasoPagar") && nuevo && nuevo.estado === "PENDIENTE_PAGO" && nuevo.total === 37800 && txt(p.d, "pedidoTotal") === "$37.800", `pedido ${txt(p.d, "pedidoId")} PENDIENTE_PAGO, total servidor ${txt(p.d, "pedidoTotal")}`);
  ok("CA09/P08", (await producto(1)).reservado === r1 + 2 && !p.w.localStorage.getItem("dulceTentacionCarrito"), "reservado de PROD-A +2; carrito vaciado tras crear el pedido");
  const OID = nuevo.id;

  // CA13: misma clave → mismo pago
  const k1 = p.w.eval(`claveIdempotencia("${OID}")`), k2 = p.w.eval(`claveIdempotencia("${OID}")`);
  const a = await p.w.eval(`api.post("/orders/${OID}/payments", undefined, {"Idempotency-Key": "${k1}"})`);
  const b = await p.w.eval(`api.post("/orders/${OID}/payments", undefined, {"Idempotency-Key": "${k2}"})`);
  ok("CA13/P13", k1 === k2 && a.pagoId === b.pagoId, `misma clave de idempotencia → mismo pagoId (${a.pagoId})`);
  p.d.getElementById("btnPagar").click(); await esperar(700);
  ok("CA11", (await json(`/api/v1/orders/${OID}/payments`)).pagoId === a.pagoId && p.logs.some((l) => /Not implemented: navigation/.test(l)), `botón Pagar → S14 y redirección a ${a.urlPago.split("&")[0]}…`);

  // P11 aprobar en pago.html
  let g = await abrir(a.urlPago.slice(1));
  ok("CA11", vis(g.d, "pagoPendiente") && txt(g.d, "pagoTotal") === "$37.800" && /PRUEBA/.test(g.d.body.textContent), "pago.html muestra total y se identifica como proveedor de prueba");
  g.d.getElementById("btnAprobar").click(); await esperar(1200);
  ok("CA11/P11", vis(g.d, "pagoResultado") && /Pago aprobado/.test(txt(g.d, "cajaResultado")) && g.d.getElementById("btnBoleta").style.display !== "none", `aprobar → "${txt(g.d, "cajaResultado").slice(0, 50)}" + enlace a boleta`);
  const pagado = await json("/api/v1/orders/" + OID); const p1 = await producto(1);
  ok("CA11/P11", pagado.estado === "PAGADO" && pagado.pagadoEn && p1.reservado === r1, `S12: ${pagado.estado}, pagadoEn ${pagado.pagadoEn}; reservado de PROD-A vuelve a ${p1.reservado}`);
  const boleta = await (await f(`/api/v1/orders/${OID}/receipt`)).text();
  ok("CA11", /Boleta N°/.test(boleta) && /37\.800/.test(boleta), "S17 devuelve la boleta con el total $37.800");
  const dup = await json(`/api/v1/payments/sandbox/${a.pagoId}/aprobar`, { method: "POST" });
  ok("CA13/P13", dup.duplicado === true, "aprobar de nuevo → duplicado: true");

  // CA15 persistencia (nueva carga de página)
  p = await abrir("checkout.html?pedido=" + OID);
  ok("CA15", vis(p.d, "pedidoNoPagable") && /pagado/.test(txt(p.d, "textoNoPagable")), `al volver: "${txt(p.d, "textoNoPagable")}"`);

  // P12 rechazo y reintento
  p = await abrir("checkout.html", [{ ...T1, cantidad: 1 }]); await enviar(p, "formCheckout", 1200);
  const OID2 = txt(p.d, "pedidoId");
  p.d.getElementById("btnPagar").click(); await esperar(700);
  const pago2 = await json(`/api/v1/orders/${OID2}/payments`);
  g = await abrir(`pago.html?pagoId=${pago2.pagoId}&pedido=${OID2}`);
  g.d.getElementById("btnRechazar").click(); await esperar(1000);
  const tras = await json("/api/v1/orders/" + OID2);
  ok("CA12/P12", /rechazado/.test(txt(g.d, "cajaResultado")) && tras.estado === "PENDIENTE_PAGO" && (await json(`/api/v1/orders/${OID2}/payments`)).estado === "RECHAZADO", `rechazar → "${txt(g.d, "cajaResultado").slice(0, 40)}…"; pedido sigue PENDIENTE_PAGO`);
  p = await abrir(g.d.getElementById("btnReintentar").getAttribute("href"));
  p.d.getElementById("btnPagar").click(); await esperar(700);
  const pago3 = await json(`/api/v1/orders/${OID2}/payments`);
  ok("CA12", pago3.pagoId !== pago2.pagoId && pago3.estado === "INICIADO", `reintento crea un pago nuevo (${pago3.pagoId})`);

  // P15 payments caído
  p = await abrir("checkout.html", [{ ...T1, cantidad: 1 }]); await enviar(p, "formCheckout", 1200);
  const OID3 = txt(p.d, "pedidoId");
  flag("detener_payments"); for (let i = 0; i < 40 && !hayFlag("payments_abajo"); i++) await esperar(250);
  p.d.getElementById("btnPagar").click(); await esperar(900);
  ok("CA16/P15", /servicio de pagos no está disponible/.test(txt(p.d, "pagoError")) && /código de seguimiento/.test(txt(p.d, "pagoError")) && !p.d.getElementById("btnPagar").disabled, `payments detenido → "${txt(p.d, "pagoError").slice(0, 60)}…"`);
  ok("CA16/P15", (await json("/api/v1/orders/" + OID3)).estado === "PENDIENTE_PAGO", "el pedido queda PENDIENTE_PAGO con su reserva");
  flag("iniciar_payments"); for (let i = 0; i < 60 && !hayFlag("payments_arriba"); i++) await esperar(250);
  p.d.getElementById("btnPagar").click(); await esperar(900);
  const pago4 = await json(`/api/v1/orders/${OID3}/payments`);
  ok("CA16/P15", pago4.estado === "INICIADO", "con payments de vuelta, el mismo botón inicia el pago");
  console.log(res.join("\n")); console.log("PEDIDO_PAGADO=" + OID);
})().catch((e) => { console.log(res.join("\n")); console.log("ERROR PRUEBA", e); process.exit(1); });
