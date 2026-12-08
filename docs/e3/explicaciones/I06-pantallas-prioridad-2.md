# I06 — Mi perfil, productos y stock, reporte de ventas (prioridad 2)

## Por qué se hicieron

La decisión D02 dejó estas tres pantallas en prioridad 2. Sin ellas, las pruebas P30, P31 y P32 iban a quedar **bloqueadas** y los requisitos RF05 (parte), RF06, RF08 y RF09 solo se podrían declarar "parcialmente demostrados". Se hicieron antes de congelar el protocolo 1.0 para que entren en las mismas ejecuciones formales.

## Qué hace cada pantalla

| Pantalla | Rutas | Quién | Puntos clave |
|---|---|---|---|
| `mi-perfil.html` | S08, S09 | Cliente | RUN, correo, nacimiento y sexo se muestran como texto: S09 no los acepta. El teléfono se valida antes de enviar con la misma regla del backend. Si el backend rechaza un campo (400 `VALIDACION`), se marca ese campo |
| `admin-productos.html` | S18–S22 | Admin y dueña | Disponibilidad y stock por producto (S22); si el stock queda bajo lo reservado por pedidos pendientes, el backend responde 409 y la tarjeta lo explica. Crear y editar en un formulario con las reglas del backend; retirar pide confirmar dos veces y es baja lógica (el producto sale de la Carta pero no se borra) |
| `reporte-ventas.html` | S34 | Admin y dueña | Ventas por día o por producto en un rango, con total. La pantalla **no** valida el rango: deja que el backend responda 400 `RANGO_INVALIDO` y muestra su mensaje, que es lo que mide CA34 |

El menú de la cuenta muestra los enlaces que corresponden al rol: el cliente ve Mis pedidos y Mi perfil; el personal ve el panel, productos y reporte según su rol. **Es solo comodidad**: si un cliente escribe la URL de productos o del reporte, el gateway responde 403 y la pantalla dice "No tienes permiso para ver esta página" sin mostrar datos.

## Lo que encontramos al construirlas

- **C13 — El reporte cuenta pedidos anulados después del pago.** La venta se registra al aprobarse el pago y no se descuenta al anular. La pantalla lo advierte al pie. Es una observación de contrato, no una falla de CA34 (que pide sumar las ventas de pedidos pagados).
- **C15 — S18 no dice si un producto está "marcado" disponible.** Solo trae el `disponible` calculado, que también es falso cuando no hay stock libre. La pantalla lo explica junto al producto.
- **Robustez ante el CDN.** En la prueba automatizada, donde Bootstrap no carga, una creación exitosa terminaba mostrando un mensaje de error porque cerrar el formulario fallaba. Se corrigió: primero se registra el éxito y el formulario se cierra con o sin Bootstrap. En un navegador normal no se notaba, pero con una conexión lenta habría llevado a crear productos repetidos.

## Cómo se probó

`pruebas-frontend/test_p2.js` contra el backend real: 29/29 verificaciones, incluido un producto cuyo nombre contiene HTML (se muestra como texto en la administración y en la Carta, sin ejecutarse). La regresión de I01–I05 y pytest no cambió.
