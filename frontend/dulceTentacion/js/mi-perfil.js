/* ==========================================================
   Dulce Tentación — mi-perfil.js (mi-perfil.html) · F11 / CA32
   S08 GET  /clients/me → datos del cliente con sesión
   S09 PUT  /clients/me → actualiza SOLO datos de contacto
   RUN, correo, fecha de nacimiento y sexo se muestran como lectura: el backend no los acepta en S09.
   ========================================================== */

const EDITABLES = ["nombreCompleto", "direccion", "comuna", "provincia", "region", "telefono"];
const NOMBRE_SEXO = { M: "Masculino", F: "Femenino", O: "Otro" };
const REGLAS = {
  nombreCompleto: [(v) => v.length >= 3, "Escribe tu nombre completo (al menos 3 caracteres)."],
  direccion: [(v) => v.length >= 3, "Escribe tu dirección."],
  comuna: [(v) => v.length >= 2, "Escribe tu comuna."],
  provincia: [(v) => v.length >= 2, "Escribe tu provincia."],
  region: [(v) => v.length >= 2, "Escribe tu región."],
  telefono: [(v) => /^\+?[0-9 ]{8,15}$/.test(v), "Usa solo números (8 a 15), por ejemplo +56912345678."],
};
let perfilIniciado = false;

const $p = (id) => document.getElementById(id);
function verPerfil(id) {
  ["perfilCargando", "perfilRequiereSesion", "perfilSoloClientes", "formPerfil"].forEach((s) => { $p(s).style.display = s === id ? "block" : "none"; });
}
function avisoPerfil(id, texto, error) {
  const caja = $p(id);
  if (!texto) { caja.style.display = "none"; return; }
  caja.textContent = texto + (error && error.requestId ? ` (código de seguimiento: ${error.requestId})` : "");
  caja.style.display = "block";
}
function marcar(campo, mensaje) {
  const input = $p("perfil_" + campo);
  if (!input) return;
  input.classList.toggle("is-invalid", Boolean(mensaje));
  const fb = $p("error_" + campo);
  if (fb && mensaje) fb.textContent = mensaje;
}

function llenar(c) {
  EDITABLES.forEach((k) => { $p("perfil_" + k).value = c[k] ?? ""; marcar(k, ""); });
  $p("perfil_run").value = c.run;
  $p("perfil_correo").value = c.correo;
  $p("perfil_fechaNacimiento").value = c.fechaNacimiento;
  $p("perfil_sexo").value = NOMBRE_SEXO[c.sexo] || c.sexo;
}

async function cargarPerfil() {
  verPerfil("perfilCargando");
  avisoPerfil("perfilError", "");
  try {
    llenar(await api.get("/clients/me"));
    verPerfil("formPerfil");
  } catch (error) {
    if (error.status === 401) return verPerfil("perfilRequiereSesion");
    verPerfil(null);
    avisoPerfil("perfilError", error.message, error);
  }
}

async function guardarPerfil(evento) {
  evento.preventDefault();
  avisoPerfil("perfilOk", "");
  avisoPerfil("perfilError", "");
  const cuerpo = {};
  let valido = true;
  EDITABLES.forEach((k) => {
    cuerpo[k] = $p("perfil_" + k).value.trim();
    const [regla, mensaje] = REGLAS[k];
    const ok = regla(cuerpo[k]);
    marcar(k, ok ? "" : mensaje);
    valido = valido && ok;
  });
  if (!valido) return;
  const boton = $p("btnGuardarPerfil");
  boton.disabled = true;
  try {
    llenar(await api.put("/clients/me", cuerpo));
    avisoPerfil("perfilOk", "Tus datos se guardaron.");
  } catch (error) {
    if (error.codigo === "VALIDACION" && Array.isArray(error.campos)) error.campos.forEach((c) => marcar(c, "Revisa este dato."));
    avisoPerfil("perfilError", error.message, error);
  } finally {
    boton.disabled = false;
  }
}

window.addEventListener("dt:sesion-cambio", (e) => {
  const usuario = e.detail;
  if (!usuario) { perfilIniciado = false; return verPerfil("perfilRequiereSesion"); }
  if (!usuario.roles.includes("cliente")) return verPerfil("perfilSoloClientes");
  if (perfilIniciado) return;
  perfilIniciado = true;
  cargarPerfil();
});

document.addEventListener("DOMContentLoaded", () => {
  $p("formPerfil").addEventListener("submit", guardarPerfil);
  $p("btnLoginPerfil").addEventListener("click", () => bootstrap.Modal.getOrCreateInstance($p("modalAcceso")).show());
});
