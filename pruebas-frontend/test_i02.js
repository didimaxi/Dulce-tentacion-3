// Prueba de integración del I02: sesión y registro reales (jsdom + cookies + backend real).
const { JSDOM, VirtualConsole, CookieJar } = require("jsdom");
const fs = require("fs"), path = require("path");
const BASE = "http://localhost:8000";
const CLAVE = process.env.DEMO_PASSWORD;               // se lee de backend/.env; nunca se imprime
const OUTBOX = process.env.OUTBOX;                      // backend/data/outbox (doble de prueba del correo)
const resultados = [];
const ok = (id, cond, detalle) => resultados.push(`${cond ? "OK   " : "FALLA"} ${id} ${detalle}`);
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));
const jar = new CookieJar();

async function fetchConCookies(u, o = {}) {
  const url = String(u);
  const cookie = await jar.getCookieString(url);
  const r = await fetch(url, { ...o, headers: { ...(o.headers || {}), ...(cookie ? { Cookie: cookie } : {}) } });
  for (const c of r.headers.getSetCookie()) await jar.setCookie(c, url);
  return r;
}

async function abrir(pagina, storage) {
  const html = await (await fetchConCookies(BASE + "/" + pagina)).text();
  const vc = new VirtualConsole(); const logs = [];
  vc.on("info", (m) => logs.push(m)); vc.on("warn", (m) => logs.push("WARN " + m));
  vc.on("jsdomError", (e) => { if (!/Could not load script.*cdn/.test(e.message)) logs.push("JSDOM " + e.message); });
  const dom = new JSDOM(html, {
    url: BASE + "/" + pagina, runScripts: "dangerously", resources: "usable", virtualConsole: vc, cookieJar: jar,
    beforeParse(w) {
      w.fetch = fetchConCookies; w.AbortController = AbortController;
      w.IntersectionObserver = class { observe() {} };
      if (storage) for (const [k, v] of Object.entries(storage)) w.localStorage.setItem(k, v);
    },
  });
  await new Promise((r) => dom.window.addEventListener("load", r));
  await esperar(600);
  return { d: dom.window.document, w: dom.window, logs };
}
const visible = (d, id) => d.getElementById(id).style.display !== "none";
const texto = (d, id) => d.getElementById(id).textContent.trim();
async function enviar(w, form, esperaMs = 900) { form.dispatchEvent(new w.Event("submit", { cancelable: true })); await esperar(esperaMs); }
const me = async () => (await fetchConCookies(BASE + "/api/v1/auth/me")).status;

(async () => {
  // --- Sesión (F04)
  let p = await abrir("index.html", { dulceTentacionUsuarios: '[{"email":"x@x.cl","password":"secreta"}]', dulceTentacionSesion: '{"nombre":"X"}' });
  ok("LIMPIEZA", p.w.localStorage.getItem("dulceTentacionUsuarios") === null && p.w.localStorage.getItem("dulceTentacionSesion") === null, "se borran usuarios/contraseñas guardados por la versión simulada");
  ok("SIN-SESION", visible(p.d, "panelFormularios") && !visible(p.d, "panelSesionActiva"), "sin sesión: el modal muestra los formularios");

  p.d.getElementById("loginEmail").value = "cliente1@ejemplo.cl"; p.d.getElementById("loginPassword").value = "incorrecta-123";
  await enviar(p.w, p.d.getElementById("formLogin"));
  ok("CA06", texto(p.d, "loginError") === "Correo o contraseña incorrectos." && p.d.getElementById("loginPassword").value === "", `clave incorrecta → "${texto(p.d, "loginError")}"; campo de clave vaciado`);
  ok("CA06", (await me()) === 401, "después del fallo S06 responde 401 (no hay sesión)");

  p.d.getElementById("loginPassword").value = CLAVE;
  await enviar(p.w, p.d.getElementById("formLogin"));
  ok("CA05", visible(p.d, "panelSesionActiva") && texto(p.d, "nombreUsuarioSesion") === "María Pérez Soto", `login correcto → barra/modal muestran "${texto(p.d, "nombreUsuarioSesion")}"`);
  ok("CA05", !p.d.cookie.includes("session_token") && (await jar.getCookieString(BASE)).includes("session_token"), "la cookie de sesión existe pero document.cookie no la ve (HttpOnly)");
  ok("CA05", !Object.keys(p.w.localStorage).some((k) => /usuario|sesion|token/i.test(k)) && !JSON.stringify({ ...p.w.localStorage }).includes(CLAVE), "localStorage sin usuarios, sesión, token ni la contraseña");

  p = await abrir("pide-aqui.html");
  ok("CA05", texto(p.d, "nombreUsuarioSesion") === "María Pérez Soto" && p.d.getElementById("iconoCuenta").title === "Hola, María Pérez Soto", "la sesión se conserva al cambiar de página / recargar");

  p.d.getElementById("btnCerrarSesion").click(); await esperar(900);
  ok("CA08", visible(p.d, "panelFormularios") && (await me()) === 401, "cerrar sesión → formularios visibles y S06 401");
  ok("CA08", p.logs.some((l) => /POST \/api\/v1\/auth\/logout → 204/.test(l)), "consola: " + (p.logs.find((l) => l.includes("logout")) || "-"));

  // --- Acción protegida sin sesión (CA07)
  p.w.localStorage.setItem("dulceTentacionCarrito", JSON.stringify([{ productoId: 1, nombre: "Torta tres leches", precio: 18900, cantidad: 1 }]));
  let codigo401 = null;
  await p.w.eval(`api.post("/orders", { tipoEntrega: "retiro", items: [{ productoId: 1, cantidad: 1 }] })`).catch((e) => (codigo401 = e.status + " " + e.codigo));
  await esperar(100);
  ok("CA07", codigo401 === "401 NO_AUTENTICADO" && visible(p.d, "avisoSesion") && texto(p.d, "avisoSesion").startsWith("Tu sesión expiró o no has iniciado sesión"), `S10 sin sesión → ${codigo401}; aviso: "${texto(p.d, "avisoSesion").slice(0, 60)}…"`);
  ok("CA07", JSON.parse(p.w.localStorage.getItem("dulceTentacionCarrito")).length === 1, "el carrito se conserva");

  // --- Registro y verificación (F03, CA30)
  p = await abrir("registro.html");
  const f = p.d.getElementById("formRegistroCompleto");
  const llenar = (datos) => Object.entries(datos).forEach(([k, v]) => { if (k === "clave2") p.d.getElementById("regClave2").value = v; else f.elements[k].value = v; });
  const base = { run: "12345678-9", nombreCompleto: "Prueba Evaluación Tres", correo: "nuevo.e3@ejemplo.cl", telefono: "+56911112222", fechaNacimiento: "1999-05-10", sexo: "O", direccion: "Av. Siempre Viva 742", comuna: "Providencia", provincia: "Santiago", region: "Metropolitana", clave: "clave-larga-de-prueba", clave2: "clave-larga-de-prueba" };
  llenar(base);
  const antes = p.logs.length;
  await enviar(p.w, f, 300);
  ok("CA30", f.elements.run.classList.contains("is-invalid") && !p.logs.slice(antes).some((l) => l.includes("register")), "RUN inválido 12345678-9 → marcado en el campo sin llamar al servidor");

  llenar({ ...base, run: "7654321-6", correo: "cliente1@ejemplo.cl" });
  await enviar(p.w, f);
  ok("CA30", visible(p.d, "registroError") && /ya están registrados/.test(texto(p.d, "registroError")), `correo ya registrado → "${texto(p.d, "registroError").slice(0, 70)}"`);

  llenar({ ...base, run: "7654321-6" });
  await enviar(p.w, f);
  ok("CA30", visible(p.d, "pasoVerificar") && p.d.getElementById("verCorreo").value === "nuevo.e3@ejemplo.cl", "registro válido → paso de verificación con el correo precargado");

  p.d.getElementById("verCodigo").value = "000000";
  await enviar(p.w, p.d.getElementById("formVerificar"));
  ok("CA30", visible(p.d, "verificarError") && /Código inválido/.test(texto(p.d, "verificarError")), `código incorrecto → "${texto(p.d, "verificarError").slice(0, 45)}"`);

  const archivo = fs.readdirSync(OUTBOX).filter((n) => n.includes("nuevo.e3@ejemplo.cl")).sort().pop();
  const codigo = fs.readFileSync(path.join(OUTBOX, archivo), "utf8").match(/\b(\d{6})\b/)[1];
  p.d.getElementById("verCodigo").value = codigo;
  await enviar(p.w, p.d.getElementById("formVerificar"));
  ok("CA30", visible(p.d, "pasoListo"), "código correcto (tomado de data/outbox) → cuenta activa");

  p.d.getElementById("loginPassword").value = "clave-larga-de-prueba";
  await enviar(p.w, p.d.getElementById("formLogin"));
  ok("CA30", texto(p.d, "nombreUsuarioSesion") === "Prueba Evaluación Tres", "la cuenta nueva inicia sesión (correo precargado en el modal)");

  llenar({ ...base, run: "7654321-6" });
  await enviar(p.w, f);
  ok("CA30", /ya están registrados/.test(texto(p.d, "registroError")), "registrar de nuevo el mismo correo → 409 sin crear otra cuenta");

  console.log(resultados.join("\n"));
})().catch((e) => { console.log(resultados.join("\n")); console.log("ERROR PRUEBA", e); process.exit(1); });
