// Prueba de integración del I01: páginas reales servidas por el gateway + JS real + backend real.
const { JSDOM, VirtualConsole } = require("jsdom");
const BASE = "http://localhost:8000";
const fase = process.argv[2] || "normal";
const resultados = [];
const ok = (id, cond, detalle) => { resultados.push(`${cond ? "OK   " : "FALLA"} ${id} ${detalle}`); };
const esperar = (ms) => new Promise((r) => setTimeout(r, ms));

async function abrir(pagina, storage) {
  const html = await (await fetch(BASE + "/" + pagina)).text();
  const vc = new VirtualConsole();
  const logs = [];
  vc.on("info", (m) => logs.push(m)); vc.on("error", (m) => logs.push("ERR " + m)); vc.on("jsdomError", (e) => { if (!/bootstrap|Could not load script.*cdn/.test(e.message)) logs.push("JSDOM " + e.message); });
  const dom = new JSDOM(html, {
    url: BASE + "/" + pagina, runScripts: "dangerously", resources: "usable", virtualConsole: vc, pretendToBeVisual: true,
    beforeParse(w) {
      w.fetch = (u, o) => fetch(String(u), o);
      w.AbortController = AbortController;
      w.IntersectionObserver = class { observe() {} };
      w.alert = () => logs.push("ALERT ejecutado");
      if (storage) for (const [k, v] of Object.entries(storage)) w.localStorage.setItem(k, v);
    },
  });
  await new Promise((r) => dom.window.addEventListener("load", r));
  for (let i = 0; i < 40; i++) {              // espera a que el catálogo termine de cargar
    if (!dom.window.document.querySelector(".spinner-border")) break;
    await esperar(150);
  }
  return { dom, d: dom.window.document, w: dom.window, logs };
}
const tarjetas = (d) => [...d.querySelectorAll(".tarjeta-producto")];

(async () => {
  const api = await (await fetch(BASE + "/api/v1/products?limit=50")).json();
  if (fase === "normal" || fase === "agotado") {
    const { d, w, logs } = await abrir("pide-aqui.html");
    const ts = tarjetas(d);
    ok("CA01", ts.length === api.total, `carta: ${ts.length} tarjetas, S01 total=${api.total}`);
    const coincide = api.items.every((p) => {
      const t = d.querySelector(`.tarjeta-producto[data-producto-id="${p.id}"]`);
      return t && t.querySelector(".nombre").textContent === p.nombre && t.querySelector(".precio").textContent === "$" + p.precio.toLocaleString("es-CL");
    });
    ok("CA01", coincide, "nombres y precios de las 18 tarjetas = S01");
    ok("CA01", d.querySelectorAll("#catalogoCarta section").length === new Set(api.items.map((p) => p.categoria)).size, `secciones=${d.querySelectorAll("#catalogoCarta section").length}, filtros=${d.querySelectorAll("#filtrosCategoria a").length}`);
    ok("CA01", logs.some((l) => /GET \/api\/v1\/products → 200 \(X-Request-Id: [0-9a-f]{12}\)/.test(l)), "consola registra S01 200 con X-Request-Id: " + (logs.find((l) => l.includes("products")) || "-"));
    if (fase === "agotado") {
      const t17 = d.querySelector('.tarjeta-producto[data-producto-id="17"]');
      const b = t17.querySelector("button");
      ok("CA02", b.disabled && b.textContent === "Agotado" && t17.classList.contains("agotado"), `producto 17: disabled=${b.disabled}, texto="${b.textContent}"`);
      b.click(); await esperar(50);
      ok("CA02", !(w.localStorage.getItem("dulceTentacionCarrito") || "").includes('"productoId":17'), "producto 17 no llega al carrito al hacer clic");
    } else {
      const b1 = d.querySelector('.btn-agregar[data-producto-id="1"]');
      b1.click(); b1.click(); await esperar(50);
      const carrito = JSON.parse(w.localStorage.getItem("dulceTentacionCarrito"));
      ok("CARRITO", carrito.length === 1 && carrito[0].productoId === 1 && carrito[0].cantidad === 2, "dos clics en producto 1 → " + JSON.stringify(carrito));
      const input = d.getElementById("buscadorCarta");
      input.value = "zzzz"; input.dispatchEvent(new w.Event("input"));
      ok("CA04", d.getElementById("sinResultadosCarta").style.display === "block", "búsqueda 'zzzz' muestra: " + d.getElementById("sinResultadosCarta").textContent.trim());
      input.value = "torta"; input.dispatchEvent(new w.Event("input"));
      const visibles = tarjetas(d).filter((t) => t.closest(".col-6").style.display !== "none").length;
      ok("BUSCAR", visibles === 8, `búsqueda 'torta' deja ${visibles} tarjetas visibles`);
      const idx = await abrir("index.html");
      ok("DEST", tarjetas(idx.d).map((t) => t.dataset.productoId).join(",") === api.items.filter((p) => p.destacado).map((p) => p.id).join(","), "inicio muestra destacados: " + tarjetas(idx.d).map((t) => t.dataset.productoId).join(","));
      const tor = await abrir("tortas.html");
      ok("TORTAS", tarjetas(tor.d).length === api.items.filter((p) => p.categoria === "tortas").length, "tortas.html: " + tarjetas(tor.d).length + " tarjetas");
      const legado = JSON.stringify([{ nombre: "Café Americano", precio: 1800, cantidad: 1 }, { productoId: 99, nombre: '<img src=x onerror=alert(1)>', precio: 1000, cantidad: 1 }]);
      const car = await abrir("carrito.html", { dulceTentacionCarrito: legado });
      const filas = [...car.d.querySelectorAll("#filasCarrito tr")];
      ok("LEGADO", filas.length === 1, `carrito con ítem antiguo sin productoId: ${filas.length} fila(s) tras descartarlo`);
      ok("XSS", !car.d.querySelector("#filasCarrito img") && filas[0].cells[0].textContent.startsWith("<img") && !car.logs.includes("ALERT ejecutado"), "nombre con HTML se muestra como texto");
    }
  }
  if (fase === "caido") {
    const { d } = await abrir("pide-aqui.html");
    const alerta = d.querySelector("#catalogoCarta .alert");
    ok("CA03", alerta && tarjetas(d).length === 0, "inventory detenido → " + (alerta ? alerta.textContent.replace(/\s+/g, " ").trim() : "sin alerta") + `; tarjetas=${tarjetas(d).length}`);
    require("fs").writeFileSync(process.env.HOME + "/work/listo_reintentar", "1");
    for (let i = 0; i < 60 && !require("fs").existsSync(process.env.HOME + "/work/inventory_arriba"); i++) await esperar(250);
    alerta.querySelector("button").click();
    for (let i = 0; i < 40 && tarjetas(d).length === 0; i++) await esperar(150);
    ok("CA03", tarjetas(d).length === 18, `tras iniciar inventory y pulsar Reintentar: ${tarjetas(d).length} tarjetas, sin recargar la página`);
  }
  console.log(resultados.join("\n"));
  process.exit(0);
})().catch((e) => { console.log(resultados.join("\n")); console.log("ERROR PRUEBA", e); process.exit(1); });
