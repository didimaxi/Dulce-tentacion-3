/* ==========================================================
   Dulce Tentación — main.js
   Comportamiento general del sitio (no relacionado al carrito):
   - Link activo del navbar
   - Sesión de usuario real (S05 login, S06 me, S07 logout) desde el incremento I02
   - Buscador de la carta (pide-aqui.html)
   - Categoría activa al hacer scroll (pide-aqui.html)
   - Cierre automático del menú móvil al navegar
   ========================================================== */

/* ---------- Sesión real (I02) ----------
   La sesión la maneja el backend: S05 crea una cookie HttpOnly que este código no puede leer,
   S06 (/auth/me) dice quién es el usuario y S07 la revoca. En el navegador solo se guarda en
   memoria el nombre y los roles que devuelve S06, nunca contraseñas ni tokens. */

let sesionActual = null; // { id, nombre, roles } o null

// Claves de la versión simulada anterior: guardaban usuarios con la contraseña en texto plano.
["dulceTentacionUsuarios", "dulceTentacionSesion"].forEach((clave) => localStorage.removeItem(clave));

function obtenerUsuarioSesion() {
  return sesionActual;
}

async function cargarSesion() {
  try {
    sesionActual = await api.get("/auth/me", undefined, { avisar401: false });
  } catch (error) {
    sesionActual = null; // 401 = sin sesión; otros errores: se muestra como sin sesión
    if (error.status !== 401) console.warn("[sesion] no se pudo consultar /auth/me:", error.message);
  }
  actualizarInterfazSesion();
  window.dispatchEvent(new CustomEvent("dt:sesion-cambio", { detail: sesionActual }));
  return sesionActual;
}

function mostrarMensaje(id, texto) {
  const el = document.getElementById(id);
  if (!el) return;
  el.textContent = texto || "";
  el.style.display = texto ? "block" : "none";
}

async function iniciarSesion(correo, clave) {
  await api.post("/auth/login", { correo, clave }, undefined, { avisar401: false });
  return cargarSesion();
}

async function cerrarSesion() {
  try {
    await api.post("/auth/logout", undefined, undefined, { avisar401: false });
  } catch (error) {
    // Si la sesión ya había vencido (401), el resultado es el mismo: no hay sesión.
    if (error.status !== 401) {
      mostrarMensaje("logoutError", error.message);
      return;
    }
  }
  mostrarMensaje("logoutError", "");
  await cargarSesion();
}

/* Enlaces del menú de sesión según el rol. Es comodidad: el permiso real lo decide el gateway en cada ruta. */
const ENLACES_ROL = [
  { id: "enlaceMiPerfil", href: "mi-perfil.html", texto: "Mi perfil", roles: ["cliente"] },
  { id: "enlacePanelDespacho", href: "panel-despacho.html", texto: "Panel de despacho", roles: ["admin", "despacho", "dueno"] },
  { id: "enlaceAdminProductos", href: "admin-productos.html", texto: "Productos y stock", roles: ["admin", "dueno"] },
  { id: "enlaceReporteVentas", href: "reporte-ventas.html", texto: "Reporte de ventas", roles: ["admin", "dueno"] },
];
function actualizarEnlacesRol(roles, panelSesion) {
  if (!panelSesion) return;
  const misPedidos = panelSesion.querySelector('a[href="mis-pedidos.html"]');
  if (misPedidos) misPedidos.style.display = roles.includes("cliente") ? "" : "none";
  ENLACES_ROL.forEach((e) => {
    let a = document.getElementById(e.id);
    const corresponde = e.roles.some((r) => roles.includes(r));
    if (corresponde && !a) {
      a = document.createElement("a");
      a.id = e.id;
      a.href = e.href;
      a.className = "btn btn-outline-secondary w-100 mb-2";
      a.textContent = e.texto;
      panelSesion.insertBefore(a, document.getElementById("btnCerrarSesion"));
    }
    if (a) a.style.display = corresponde ? "block" : "none";
  });
}

function actualizarInterfazSesion() {
  const usuario = sesionActual;
  const iconoCuenta = document.getElementById("iconoCuenta");
  const panelSesion = document.getElementById("panelSesionActiva");
  const panelFormularios = document.getElementById("panelFormularios");
  const nombreSesion = document.getElementById("nombreUsuarioSesion");

  if (usuario) {
    if (iconoCuenta) {
      iconoCuenta.innerHTML = `<i class="bi bi-person-check-fill"></i>`;
      iconoCuenta.title = "Hola, " + usuario.nombre;
    }
    if (panelSesion) panelSesion.style.display = "block";
    if (panelFormularios) panelFormularios.style.display = "none";
    if (nombreSesion) nombreSesion.textContent = usuario.nombre;
    actualizarEnlacesRol(usuario.roles || [], panelSesion);
    mostrarMensaje("avisoSesion", "");
  } else {
    if (iconoCuenta) {
      iconoCuenta.innerHTML = `<i class="bi bi-person"></i>`;
      iconoCuenta.title = "Mi cuenta";
    }
    if (panelSesion) panelSesion.style.display = "none";
    if (panelFormularios) panelFormularios.style.display = "block";
  }
}

// Una acción protegida respondió 401: se ofrece iniciar sesión sin perder lo que el usuario estaba haciendo.
window.addEventListener("dt:sesion-requerida", () => {
  sesionActual = null;
  actualizarInterfazSesion();
  mostrarMensaje("avisoSesion", "Tu sesión expiró o no has iniciado sesión. Inicia sesión para continuar; tu carrito se conserva.");
  const modal = document.getElementById("modalAcceso");
  if (modal && window.bootstrap) bootstrap.Modal.getOrCreateInstance(modal).show();
});

/* ---------- Buscador de la carta (pide-aqui.html) ---------- */

function inicializarBuscadorCarta() {
  const input = document.getElementById("buscadorCarta");
  if (!input) return; // No estamos en pide-aqui.html

  const filtros = document.getElementById("filtrosCategoria");
  const sinResultados = document.getElementById("sinResultadosCarta");

  input.addEventListener("input", () => {
    // Las secciones se buscan en cada búsqueda porque catalogo.js las crea después de cargar la página.
    const secciones = document.querySelectorAll("main section[id]");
    const termino = input.value.trim().toLowerCase();
    let hayResultados = false;

    if (filtros) filtros.style.display = termino ? "none" : "flex";

    secciones.forEach((seccion) => {
      let seccionTieneResultados = false;

      seccion.querySelectorAll(".tarjeta-producto").forEach((tarjeta) => {
        const nombre = tarjeta.querySelector(".nombre")?.textContent.toLowerCase() || "";
        const coincide = !termino || nombre.includes(termino);
        const columna = tarjeta.closest(".col-6, .col-md-3") || tarjeta;
        columna.style.display = coincide ? "" : "none";
        if (coincide) {
          seccionTieneResultados = true;
          hayResultados = true;
        }
      });

      seccion.style.display = !termino || seccionTieneResultados ? "" : "none";
    });

    if (sinResultados) sinResultados.style.display = termino && !hayResultados ? "block" : "none";
  });
}

/* ---------- Categoría activa al hacer scroll ---------- */

function inicializarCategoriaActiva() {
  const secciones = document.querySelectorAll("main section[id]");
  const enlaces = document.querySelectorAll(".filtro-categoria");
  if (secciones.length === 0 || enlaces.length === 0) return;

  const observador = new IntersectionObserver(
    (entradas) => {
      entradas.forEach((entrada) => {
        if (!entrada.isIntersecting) return;
        enlaces.forEach((enlace) => {
          enlace.classList.toggle("active", enlace.getAttribute("href") === "#" + entrada.target.id);
        });
      });
    },
    { rootMargin: "-40% 0px -50% 0px" }
  );

  secciones.forEach((seccion) => observador.observe(seccion));
}

/* ---------- Inicialización general ---------- */

document.addEventListener("DOMContentLoaded", () => {
  // Marca como activo el link del navbar que corresponde a la página actual
  const rutaActual = window.location.pathname.split("/").pop() || "index.html";
  document.querySelectorAll(".navbar-dulce .nav-link").forEach((link) => {
    const href = link.getAttribute("href");
    if (href === rutaActual) {
      link.classList.add("active");
    }
  });

  // Cierra el menú móvil al elegir una opción
  const menu = document.getElementById("menuPrincipal");
  if (menu) {
    menu.querySelectorAll(".nav-link").forEach((link) => {
      link.addEventListener("click", () => {
        if (menu.classList.contains("show") && window.bootstrap) {
          bootstrap.Collapse.getOrCreateInstance(menu).hide();
        }
      });
    });
  }

  // Sesión de usuario (real, contra el backend)
  cargarSesion();

  const formLogin = document.getElementById("formLogin");
  if (formLogin) {
    formLogin.addEventListener("submit", async (evento) => {
      evento.preventDefault();
      const correo = document.getElementById("loginEmail").value.trim();
      const clave = document.getElementById("loginPassword").value;
      if (!correo || !clave) {
        mostrarMensaje("loginError", "Ingresa tu correo y tu contraseña.");
        return;
      }
      const boton = document.getElementById("btnLogin");
      boton.disabled = true;
      try {
        await iniciarSesion(correo, clave);
        mostrarMensaje("loginError", "");
        formLogin.reset();
      } catch (error) {
        // 401 CREDENCIALES: mensaje genérico, sin decir si falló el correo o la clave.
        // 429 BLOQUEADO o límite de intentos: se muestra el mensaje del servidor.
        mostrarMensaje("loginError", error.codigo === "CREDENCIALES" ? "Correo o contraseña incorrectos." : error.message);
        document.getElementById("loginPassword").value = "";
      } finally {
        boton.disabled = false;
      }
    });
  }

  const btnCerrarSesion = document.getElementById("btnCerrarSesion");
  if (btnCerrarSesion) {
    btnCerrarSesion.addEventListener("click", cerrarSesion);
  }

  // Carta
  inicializarBuscadorCarta();
  inicializarCategoriaActiva();
});
