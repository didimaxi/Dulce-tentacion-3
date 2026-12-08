/* ==========================================================
   Dulce Tentación — carrito.js
   Maneja el carrito de compras usando localStorage.
   Se incluye en todas las páginas para que el contador del
   navbar y el botón "Agregar" funcionen en cualquier parte.
   Desde el incremento I01 cada ítem se identifica por el productoId
   del backend (no por el nombre). El precio guardado es referencial:
   el total definitivo lo calcula el servidor al confirmar el pedido.
   ========================================================== */

const CLAVE_CARRITO = "dulceTentacionCarrito";

function obtenerCarrito() {
  const datos = localStorage.getItem(CLAVE_CARRITO);
  const carrito = datos ? JSON.parse(datos) : [];
  // Ítems de la versión anterior (catálogo escrito en el HTML, sin productoId) no existen
  // en el backend: se descartan para que no lleguen a un pedido.
  const vigentes = carrito.filter((item) => Number.isInteger(item.productoId));
  if (vigentes.length !== carrito.length) {
    localStorage.setItem(CLAVE_CARRITO, JSON.stringify(vigentes));
    console.info(`[carrito] se descartaron ${carrito.length - vigentes.length} ítem(s) sin productoId (catálogo anterior)`);
  }
  return vigentes;
}

function guardarCarrito(carrito) {
  localStorage.setItem(CLAVE_CARRITO, JSON.stringify(carrito));
  actualizarContadorCarrito();
}

function agregarAlCarrito(productoId, nombre, precio) {
  const carrito = obtenerCarrito();
  const existente = carrito.find((item) => item.productoId === productoId);

  if (existente) {
    existente.cantidad += 1;
  } else {
    carrito.push({ productoId: productoId, nombre: nombre, precio: precio, cantidad: 1 });
  }

  guardarCarrito(carrito);
}

function quitarDelCarrito(productoId) {
  let carrito = obtenerCarrito();
  carrito = carrito.filter((item) => item.productoId !== productoId);
  guardarCarrito(carrito);
  renderizarCarrito();
}

function cambiarCantidad(productoId, delta) {
  const carrito = obtenerCarrito();
  const item = carrito.find((i) => i.productoId === productoId);
  if (!item) return;

  item.cantidad += delta;
  if (item.cantidad <= 0) {
    quitarDelCarrito(productoId);
    return;
  }

  guardarCarrito(carrito);
  renderizarCarrito();
}

function vaciarCarrito() {
  localStorage.removeItem(CLAVE_CARRITO);
  actualizarContadorCarrito();
  renderizarCarrito();
}

function formatearPrecio(numero) {
  return "$" + numero.toLocaleString("es-CL");
}

function actualizarContadorCarrito() {
  const carrito = obtenerCarrito();
  const totalItems = carrito.reduce((suma, item) => suma + item.cantidad, 0);
  const contador = document.getElementById("contadorCarrito");
  if (!contador) return;

  if (totalItems > 0) {
    contador.textContent = totalItems;
    contador.style.display = "inline-block";
  } else {
    contador.style.display = "none";
  }
}

/* ---------- Pintar la tabla de carrito.html ---------- */

function renderizarCarrito() {
  const filas = document.getElementById("filasCarrito");
  if (!filas) return; // No estamos en carrito.html

  const carrito = obtenerCarrito();
  const vacio = document.getElementById("carritoVacio");
  const conProductos = document.getElementById("carritoConProductos");

  if (carrito.length === 0) {
    vacio.style.display = "block";
    conProductos.style.display = "none";
    return;
  }

  vacio.style.display = "none";
  conProductos.style.display = "block";

  filas.innerHTML = "";
  let total = 0;

  carrito.forEach((item) => {
    const subtotal = item.precio * item.cantidad;
    total += subtotal;

    // Se arma con nodos y textContent: el nombre viene del servidor y no debe interpretarse como HTML.
    const fila = document.createElement("tr");
    const celda = (texto) => {
      const td = document.createElement("td");
      if (texto !== undefined) td.textContent = texto;
      return td;
    };
    const boton = (clase, contenido, accion) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = clase;
      b.textContent = contenido;
      b.addEventListener("click", accion);
      return b;
    };

    const tdCantidad = celda();
    const grupo = document.createElement("div");
    grupo.className = "d-flex align-items-center gap-2";
    const cantidad = document.createElement("span");
    cantidad.textContent = item.cantidad;
    grupo.append(
      boton("btn btn-sm btn-outline-secondary btn-restar", "-", () => cambiarCantidad(item.productoId, -1)),
      cantidad,
      boton("btn btn-sm btn-outline-secondary btn-sumar", "+", () => cambiarCantidad(item.productoId, 1))
    );
    tdCantidad.appendChild(grupo);

    const tdQuitar = celda();
    const quitar = boton("btn btn-sm btn-outline-danger btn-quitar", "", () => quitarDelCarrito(item.productoId));
    quitar.setAttribute("aria-label", "Quitar " + item.nombre);
    const icono = document.createElement("i");
    icono.className = "bi bi-trash";
    quitar.appendChild(icono);
    tdQuitar.appendChild(quitar);

    fila.append(celda(item.nombre), celda(formatearPrecio(item.precio)), tdCantidad, celda(formatearPrecio(subtotal)), tdQuitar);
    filas.appendChild(fila);
  });

  document.getElementById("subtotalCarrito").textContent = formatearPrecio(total);
  document.getElementById("totalCarrito").textContent = formatearPrecio(total);
}

/* ---------- Pedido por WhatsApp (sin backend) ---------- */

const NUMERO_WHATSAPP = "56967671111"; // +569 6767 11 11, sin espacios ni símbolos

function construirMensajeWhatsapp() {
  const carrito = obtenerCarrito();
  if (carrito.length === 0) return null;

  let total = 0;
  const lineas = carrito.map((item) => {
    const subtotal = item.precio * item.cantidad;
    total += subtotal;
    return `• ${item.cantidad}x ${item.nombre} — ${formatearPrecio(subtotal)}`;
  });

  const usuario = obtenerUsuarioSesion ? obtenerUsuarioSesion() : null;
  const saludoNombre = usuario ? usuario.nombre : "";

  const mensaje =
    `¡Hola Dulce Tentación! ${saludoNombre ? "Soy " + saludoNombre + ". " : ""}Quiero hacer este pedido:\n\n` +
    lineas.join("\n") +
    `\n\nTotal: ${formatearPrecio(total)}\n\n(Pedido generado desde el sitio web)`;

  return mensaje;
}

function enviarPedidoPorWhatsapp() {
  const mensaje = construirMensajeWhatsapp();
  if (!mensaje) return;
  const url = `https://wa.me/${NUMERO_WHATSAPP}?text=${encodeURIComponent(mensaje)}`;
  window.open(url, "_blank");
}

/* ---------- Botones "Agregar" en cualquier página ---------- */

document.addEventListener("DOMContentLoaded", () => {
  actualizarContadorCarrito();
  renderizarCarrito();

  // Delegación de eventos: las tarjetas del catálogo se crean después de cargar la página
  // (catalogo.js), así que se escucha el clic en el documento y no en cada botón.
  document.addEventListener("click", (evento) => {
    const boton = evento.target.closest(".btn-agregar");
    if (!boton || boton.disabled || !boton.dataset.productoId) return;
    agregarAlCarrito(parseInt(boton.dataset.productoId, 10), boton.dataset.nombre, parseInt(boton.dataset.precio, 10));

    const textoOriginal = boton.textContent;
    boton.textContent = "Agregado ✓";
    setTimeout(() => { boton.textContent = textoOriginal; }, 900);
  });

  const btnVaciar = document.getElementById("btnVaciarCarrito");
  if (btnVaciar) {
    btnVaciar.addEventListener("click", () => {
      if (confirm("¿Vaciar todo el carrito?")) vaciarCarrito();
    });
  }

  const btnWhatsapp = document.getElementById("btnPedirWhatsapp");
  if (btnWhatsapp) {
    btnWhatsapp.addEventListener("click", enviarPedidoPorWhatsapp);
  }
});
