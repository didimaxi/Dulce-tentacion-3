/* ==========================================================
   Dulce Tentación — registro.js (registro.html)
   Paso 1: S03 POST /api/v1/auth/register  (crea cliente + credencial pendiente)
   Paso 2: S04 POST /api/v1/auth/verify-email (activa la cuenta con el código del correo)
   La validación del navegador es solo ayuda al usuario: el backend vuelve a validar todo
   (RUN con dígito verificador, formato de correo, largo de la clave, duplicados).
   La contraseña nunca se guarda: se envía una vez y se borra del formulario.
   ========================================================== */

/** Mismo algoritmo de módulo 11 que valid_run() del backend. */
function runValido(run) {
  const limpio = run.replace(/[.\-\s]/g, "").toUpperCase();
  if (!/^\d{7,8}[0-9K]$/.test(limpio)) return false;
  let suma = 0, multiplo = 2;
  for (const digito of limpio.slice(0, -1).split("").reverse()) {
    suma += Number(digito) * multiplo;
    multiplo = multiplo === 7 ? 2 : multiplo + 1;
  }
  const resto = 11 - (suma % 11);
  const dv = resto === 11 ? "0" : resto === 10 ? "K" : String(resto);
  return dv === limpio.slice(-1);
}

const CAMPO_DE_ERROR = { RUN_INVALIDO: "run", CORREO_INVALIDO: "correo", CLAVE_DEBIL: "clave" };

function marcarCampo(form, nombre, invalido) {
  const input = nombre === "clave2" ? document.getElementById("regClave2") : form.elements[nombre];
  if (input) input.classList.toggle("is-invalid", invalido);
}

function mostrarPaso(id) {
  ["pasoRegistro", "pasoVerificar", "pasoListo"].forEach((p) => {
    document.getElementById(p).style.display = p === id ? "block" : "none";
  });
}

function mostrarError(id, error) {
  const caja = document.getElementById(id);
  if (!error) { caja.style.display = "none"; return; }
  caja.textContent = error.message + (error.requestId ? ` (código de seguimiento: ${error.requestId})` : "");
  caja.style.display = "block";
}

document.addEventListener("DOMContentLoaded", () => {
  const form = document.getElementById("formRegistroCompleto");
  const formVerificar = document.getElementById("formVerificar");
  if (!form) return;

  if (window.location.hash === "#verificar") mostrarPaso("pasoVerificar");

  form.addEventListener("submit", async (evento) => {
    evento.preventDefault();
    mostrarError("registroError", null);
    const datos = Object.fromEntries(new FormData(form).entries());
    Object.keys(datos).forEach((k) => { if (k !== "clave") datos[k] = datos[k].trim(); });

    // Validaciones locales (ayuda inmediata; el servidor tiene la última palabra)
    const errores = {
      run: !runValido(datos.run),
      nombreCompleto: datos.nombreCompleto.length < 3,
      correo: !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(datos.correo),
      telefono: !/^\+?[0-9 ]{8,15}$/.test(datos.telefono),
      fechaNacimiento: !datos.fechaNacimiento,
      sexo: !datos.sexo,
      direccion: datos.direccion.length < 3,
      comuna: datos.comuna.length < 2,
      provincia: datos.provincia.length < 2,
      region: !datos.region,
      clave: datos.clave.length < 10,
      clave2: datos.clave !== document.getElementById("regClave2").value,
    };
    Object.entries(errores).forEach(([campo, malo]) => marcarCampo(form, campo, malo));
    if (Object.values(errores).some(Boolean)) {
      form.querySelector(".is-invalid")?.focus();
      return;
    }

    const boton = document.getElementById("btnRegistrar");
    boton.disabled = true;
    try {
      const r = await api.post("/auth/register", datos);
      form.reset();
      document.getElementById("verCorreo").value = r.correo;
      mostrarPaso("pasoVerificar");
      document.getElementById("verCodigo").focus();
    } catch (error) {
      // Errores del servidor junto al campo que corresponde
      const campo = CAMPO_DE_ERROR[error.codigo];
      if (campo) marcarCampo(form, campo, true);
      (error.campos || []).forEach((c) => marcarCampo(form, c, true));
      mostrarError("registroError", error);
      document.getElementById("regClave").value = "";
      document.getElementById("regClave2").value = "";
    } finally {
      boton.disabled = false;
    }
  });

  formVerificar.addEventListener("submit", async (evento) => {
    evento.preventDefault();
    mostrarError("verificarError", null);
    const correo = document.getElementById("verCorreo").value.trim();
    const codigo = document.getElementById("verCodigo").value.trim();
    if (!correo || !/^\d{6}$/.test(codigo)) {
      mostrarError("verificarError", { message: "Ingresa tu correo y el código de 6 dígitos." });
      return;
    }
    const boton = document.getElementById("btnVerificar");
    boton.disabled = true;
    try {
      await api.post("/auth/verify-email", { correo, codigo });
      document.getElementById("loginEmail").value = correo;
      mostrarPaso("pasoListo");
    } catch (error) {
      mostrarError("verificarError", error);
    } finally {
      boton.disabled = false;
    }
  });

  document.getElementById("btnIrLogin").addEventListener("click", () => {
    bootstrap.Modal.getOrCreateInstance(document.getElementById("modalAcceso")).show();
  });
});
