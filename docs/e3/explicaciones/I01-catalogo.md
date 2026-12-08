# I01 — Cliente HTTP y catálogo real: qué cambió y por qué

Guía para explicar el incremento en la defensa. Cada punto responde a un requisito o a un problema de la línea base.

## Qué se hizo

| Archivo | Cambio | Por qué |
|---|---|---|
| `js/api.js` (nuevo) | Una sola función `apiFetch` para todas las llamadas: usa `/api/v1` del mismo origen, `credentials: "same-origin"`, tiempo máximo de 8 s, lee la cabecera `X-Request-Id` y la deja en la consola, y convierte errores en `ApiError` (estado, código, mensaje, requestId) | RI01 (servicios reales vía gateway). Un único punto evita repetir manejo de errores en cada pantalla y permite enlazar lo que ve el usuario con los logs (evidencias de la Etapa 4) |
| `js/catalogo.js` (nuevo) | Pinta los productos de S01 en Inicio (destacados), Tortas y Carta; estados de carga, vacío, error con "Reintentar" y "Agotado" | CA01–CA03. Resuelve A01 y A02 para el catálogo (D01) |
| `index.html`, `tortas.html`, `pide-aqui.html` | Se quitaron las tarjetas escritas a mano y quedó un contenedor `data-catalogo` | Los datos fijos sustituían respuestas del backend (lo que la pauta pide eliminar) |
| `js/carrito.js` | Ítems por `productoId` y no por nombre; clic en "Agregar" por delegación de eventos; filas armadas con `textContent` | El backend recibe ids en S10 (I03). Las tarjetas se crean después de cargar la página. Los nombres ahora vienen del servidor: `innerHTML` permitiría inyectar HTML (A19) |
| `js/main.js` | El buscador busca las secciones en cada búsqueda | Las secciones ya no existen al cargar la página |
| `css/estilos.css` | Estilo gris para productos agotados | CA02 |

Las fotos son las que ya tenía el frontend, asignadas por id de producto (y por categoría para productos nuevos). El backend no maneja imágenes, así que no se cambió su contrato.

## Preguntas probables

- **¿Por qué no se usa `localStorage` para los productos?** Porque la fuente de verdad del catálogo, el precio y la disponibilidad es inventory. El carrito sí sigue en `localStorage`: es estado del navegador antes de confirmar, y el servidor recalcula el total al crear el pedido.
- **¿Qué pasa si inventory se cae?** El gateway responde 502 (o 504 si tarda más de 5 s). La Carta muestra un mensaje, el código de seguimiento (`X-Request-Id`) y un botón que vuelve a pedir S01 sin recargar la página. No se muestran productos inventados.
- **¿Por qué la interfaz cambia el mensaje de un 502?** El mensaje técnico del gateway ("El servicio no responde") se reemplaza por uno comprensible para el cliente; el código técnico queda en la consola y en el código de seguimiento.
- **¿Por qué `textContent` y no `innerHTML`?** Un administrador puede escribir cualquier nombre de producto. Con `innerHTML` un nombre como `<img onerror=…>` se ejecutaría en el navegador de cada cliente (XSS). La prueba automatizada comprueba que se muestra como texto.
- **¿Qué pasó con lo que la gente tenía en el carrito?** Los ítems sin `productoId` correspondían al catálogo antiguo, que no existe en el backend; se descartan al leer el carrito y se informa en la consola.
