/* ==========================================================
   Dulce Tentación — reporte-ventas.js (reporte-ventas.html) · F15 / CA34
   S34 GET /admin/reports/sales?desde&hasta&agruparPor=dia|producto → [{periodo, ventas, unidades}]
   La validación del rango la hace el backend (400 RANGO_INVALIDO); la pantalla muestra su mensaje.
   ========================================================== */

const $r = (id) => document.getElementById(id);
const pesosRep = (n) => "$" + Number(n).toLocaleString("es-CL");
function fechaLocal(d) {
  return `${d.getFullYear()}-${String(d.getMonth() + 1).padStart(2, "0")}-${String(d.getDate()).padStart(2, "0")}`;
}
function verRep(id) {
  ["repRequiereSesion", "repSinPermiso", "repContenido"].forEach((s) => { $r(s).style.display = s === id ? "block" : "none"; });
}
function avisoRep(texto, error) {
  const caja = $r("repError");
  if (!texto) { caja.style.display = "none"; return; }
  caja.textContent = texto + (error && error.requestId ? ` (código de seguimiento: ${error.requestId})` : "");
  caja.style.display = "block";
}
function celda(fila, texto, clase) {
  const td = document.createElement("td");
  td.textContent = texto;
  if (clase) td.className = clase;
  fila.append(td);
}

async function consultar(ev) {
  if (ev) ev.preventDefault();
  avisoRep("");
  const params = { desde: $r("repDesde").value, hasta: $r("repHasta").value, agruparPor: $r("repAgrupar").value };
  const boton = $r("btnConsultar");
  boton.disabled = true;
  try {
    const filas = await api.get("/admin/reports/sales", params);
    verRep("repContenido");
    $r("repEncabezado").textContent = params.agruparPor === "dia" ? "Día" : "Producto";
    const cuerpo = $r("repFilas");
    cuerpo.replaceChildren(...filas.map((f) => {
      const tr = document.createElement("tr");
      celda(tr, f.periodo); celda(tr, f.unidades, "text-end"); celda(tr, pesosRep(f.ventas), "text-end");
      return tr;
    }));
    $r("repTotalUnidades").textContent = filas.reduce((s, f) => s + f.unidades, 0);
    $r("repTotalVentas").textContent = pesosRep(filas.reduce((s, f) => s + f.ventas, 0));
    $r("repTabla").style.display = filas.length ? "table" : "none";
    $r("repVacio").style.display = filas.length ? "none" : "block";
    $r("repPeriodo").textContent = `Período ${params.desde} a ${params.hasta}`;
  } catch (error) {
    if (error.status === 403) return verRep("repSinPermiso");
    if (error.status === 401) return verRep("repRequiereSesion");
    $r("repTabla").style.display = "none";
    $r("repVacio").style.display = "none";
    $r("repPeriodo").textContent = "";
    avisoRep(error.message, error);
  } finally {
    boton.disabled = false;
  }
}

window.addEventListener("dt:sesion-cambio", (e) => {
  if (!e.detail) return verRep("repRequiereSesion");
  verRep("repContenido");
  consultar();
});

document.addEventListener("DOMContentLoaded", () => {
  const hoy = new Date();
  const hace6 = new Date(hoy.getFullYear(), hoy.getMonth(), hoy.getDate() - 6);
  $r("repHasta").value = fechaLocal(hoy);
  $r("repDesde").value = fechaLocal(hace6);
  $r("formReporte").addEventListener("submit", consultar);
  $r("btnLoginRep").addEventListener("click", () => bootstrap.Modal.getOrCreateInstance($r("modalAcceso")).show());
});
