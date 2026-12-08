/* ==========================================================
   Dulce Tentación — catalogo.js
   Muestra los productos reales del backend (S01 GET /api/v1/products).
   Cada página marca dónde va el catálogo con un atributo data-catalogo:
     data-catalogo="destacados"       → index.html (productos con destacado=true)
     data-catalogo="categoria:tortas" → tortas.html
     data-catalogo="carta"            → pide-aqui.html (todas las categorías)
   Requiere api.js (antes) y carrito.js (botones "Agregar").
   ========================================================== */

/* Fotos: se reutilizan las imágenes que ya tenía el frontend. El backend no maneja
   imágenes (solo un emoji), así que la foto es solo presentación y no cambia el contrato. */
const FOTO_BASE = "https://images.unsplash.com/";
const FOTOS_POR_PRODUCTO = {
  1: "photo-1571115177098-24ec42ed204d",  // Torta tres leches
  2: "photo-1606313564200-e75d5e30476c",  // Torta mil hojas manjar
  3: "photo-1578985545062-69928b1d9587",  // Torta selva negra
  4: "photo-1519869325930-281384150729",  // Torta de frutilla
  5: "photo-1499636136210-6f4ee915583e",  // Torta chocolate intenso
  6: "photo-1565958011703-44f9829ba187",  // Torta de lúcuma
  7: "photo-1621303837174-89787a7d4729",  // Torta limón merengue
  8: "photo-1587241321921-91a834d6d191",  // Torta red velvet
  9: "photo-1578985545062-69928b1d9587",  // Brownie con nueces
  10: "photo-1519869325930-281384150729", // Cheesecake de frambuesa
  11: "photo-1572442388796-11668a67e53d", // Café latte
  12: "photo-1517578239113-b03992dcdd25", // Chocolate caliente
  13: "photo-1621263764928-df1444c5e859", // Limonada menta jengibre
  14: "photo-1461023058943-07fcbe16d735", // Frappé de vainilla
  15: "photo-1481070555726-e2fe8357725c", // Sándwich pollo palta
  16: "photo-1509365465985-25d11c17e812", // Croissant jamón queso
  17: "photo-1587241321921-91a834d6d191", // Galletas chips de chocolate
  18: "photo-1621303837174-89787a7d4729", // Alfajores artesanales
};
// Para productos nuevos creados por el administrador: una foto por categoría.
const FOTOS_POR_CATEGORIA = {
  tortas: "photo-1578985545062-69928b1d9587",
  pasteles: "photo-1606313564200-e75d5e30476c",
  calientes: "photo-1509440159596-0249088772ff",
  frias: "photo-1499638673689-79a0b5115d87",
  sandwich: "photo-1553909489-cd47e0ef937f",
  galletas: "photo-1621303837174-89787a7d4729",
};

/* Nombre visible y orden de las categorías que entrega S02. */
const CATEGORIAS = {
  calientes: "Bebestibles calientes",
  frias: "Bebestibles frías",
  pasteles: "Pasteles",
  sandwich: "Sandwiches",
  galletas: "Galletas",
  tortas: "Tortas",
};
const ORDEN_CATEGORIAS = ["calientes", "frias", "pasteles", "sandwich", "galletas", "tortas"];

function urlFoto(producto) {
  const foto = FOTOS_POR_PRODUCTO[producto.id] || FOTOS_POR_CATEGORIA[producto.categoria] || FOTOS_POR_CATEGORIA.calientes;
  return `${FOTO_BASE}${foto}?w=400&q=80`;
}

/** Crea un elemento con clase y texto. Se usa textContent para no interpretar HTML del servidor. */
function crear(etiqueta, clase, texto) {
  const el = document.createElement(etiqueta);
  if (clase) el.className = clase;
  if (texto !== undefined) el.textContent = texto;
  return el;
}

/** Tarjeta de producto con el mismo diseño que tenía el HTML original. */
function crearTarjeta(producto) {
  const columna = crear("div", "col-6 col-md-3");
  const tarjeta = crear("div", "tarjeta-producto");
  tarjeta.dataset.productoId = producto.id;

  const img = document.createElement("img");
  img.src = urlFoto(producto);
  img.alt = producto.nombre;
  img.loading = "lazy";

  const cuerpo = crear("div", "cuerpo");
  cuerpo.appendChild(crear("p", "nombre", producto.nombre));
  if (producto.descripcion) cuerpo.appendChild(crear("p", "descripcion small text-muted mb-1", producto.descripcion));
  cuerpo.appendChild(crear("p", "precio mb-2", formatearPrecio(producto.precio)));

  const boton = crear("button", "btn btn-pedir btn-sm w-100 btn-agregar");
  boton.type = "button";
  if (producto.disponible) {
    boton.textContent = "Agregar";
    boton.dataset.productoId = producto.id;
    boton.dataset.nombre = producto.nombre;
    boton.dataset.precio = producto.precio;
  } else {
    boton.textContent = "Agotado";
    boton.disabled = true;
    tarjeta.classList.add("agotado");
  }
  cuerpo.appendChild(boton);

  tarjeta.append(img, cuerpo);
  columna.appendChild(tarjeta);
  return columna;
}

function mostrarCargando(contenedor) {
  contenedor.replaceChildren();
  const caja = crear("div", "col-12 text-center text-muted py-4 estado-catalogo");
  caja.appendChild(crear("div", "spinner-border spinner-border-sm me-2"));
  caja.appendChild(document.createTextNode("Cargando productos…"));
  contenedor.appendChild(caja);
}

function mostrarError(contenedor, error, reintentar) {
  contenedor.replaceChildren();
  const caja = crear("div", "col-12 estado-catalogo");
  const alerta = crear("div", "alert alert-warning text-center mb-0");
  alerta.setAttribute("role", "alert");
  alerta.appendChild(crear("p", "fw-semibold mb-1", "No pudimos cargar los productos."));
  alerta.appendChild(crear("p", "mb-2", error.message));
  const boton = crear("button", "btn btn-pedir btn-sm", "Reintentar");
  boton.type = "button";
  boton.addEventListener("click", reintentar);
  alerta.appendChild(boton);
  if (error.requestId) alerta.appendChild(crear("p", "small text-muted mt-2 mb-0", "Código de seguimiento: " + error.requestId));
  caja.appendChild(alerta);
  contenedor.appendChild(caja);
}

function mostrarVacio(contenedor, texto) {
  contenedor.replaceChildren(crear("p", "col-12 text-muted text-center py-4 estado-catalogo", texto));
}

/** Pide los productos a S01 (todas las páginas, hasta 50 por página). */
async function obtenerProductos(params = {}) {
  const productos = [];
  let pagina = 1;
  // El backend pagina de a máximo 50; se recorren las páginas hasta completar el total.
  while (true) {
    const respuesta = await api.get("/products", { ...params, page: pagina, limit: 50 });
    productos.push(...respuesta.items);
    if (productos.length >= respuesta.total || respuesta.items.length === 0) return productos;
    pagina += 1;
  }
}

/* ---------- Vistas ---------- */

async function cargarGrilla(contenedor, params, filtro, textoVacio) {
  mostrarCargando(contenedor);
  try {
    const productos = (await obtenerProductos(params)).filter(filtro);
    if (productos.length === 0) return mostrarVacio(contenedor, textoVacio);
    contenedor.replaceChildren(...productos.map(crearTarjeta));
  } catch (error) {
    mostrarError(contenedor, error, () => cargarGrilla(contenedor, params, filtro, textoVacio));
  }
}

async function cargarCarta(contenedor) {
  const filtros = document.getElementById("filtrosCategoria");
  mostrarCargando(contenedor);
  if (filtros) filtros.replaceChildren();
  try {
    const productos = await obtenerProductos();
    if (productos.length === 0) return mostrarVacio(contenedor, "No hay productos disponibles por ahora.");

    const categorias = [...new Set(productos.map((p) => p.categoria))].sort(
      (a, b) => (ORDEN_CATEGORIAS.indexOf(a) + 1 || 99) - (ORDEN_CATEGORIAS.indexOf(b) + 1 || 99)
    );
    const secciones = categorias.map((categoria) => {
      const nombre = CATEGORIAS[categoria] || categoria;
      const seccion = crear("section", "mb-5");
      seccion.id = categoria;
      seccion.appendChild(crear("h2", "seccion-titulo", nombre));
      const fila = crear("div", "row g-4");
      fila.append(...productos.filter((p) => p.categoria === categoria).map(crearTarjeta));
      seccion.appendChild(fila);

      if (filtros) {
        const enlace = crear("a", "filtro-categoria text-decoration-none", nombre);
        enlace.href = "#" + categoria;
        filtros.appendChild(enlace);
      }
      return seccion;
    });
    contenedor.replaceChildren(...secciones);
    if (typeof inicializarCategoriaActiva === "function") inicializarCategoriaActiva();
  } catch (error) {
    mostrarError(contenedor, error, () => cargarCarta(contenedor));
  }
}

document.addEventListener("DOMContentLoaded", () => {
  document.querySelectorAll("[data-catalogo]").forEach((contenedor) => {
    const tipo = contenedor.dataset.catalogo;
    if (tipo === "carta") {
      cargarCarta(contenedor);
    } else if (tipo === "destacados") {
      cargarGrilla(contenedor, {}, (p) => p.destacado, "Pronto tendremos productos destacados.");
    } else if (tipo.startsWith("categoria:")) {
      const categoria = tipo.split(":")[1];
      cargarGrilla(contenedor, { category: categoria }, () => true, "No hay productos en esta categoría por ahora.");
    }
  });
});
