# I05 — Panel de despacho (RC4): qué cambió y por qué

## Qué hace la pantalla

`panel-despacho.html` es la pantalla del personal para preparar y despachar pedidos (F10, RF11).

1. **Lista (S31):** `GET /api/v1/admin/orders?estado=PAGADO&orden=llegada`. Los pedidos salen ordenados por la hora del pago, no por la de creación: el primero que pagó es el primero que se prepara (CA24). Un selector permite ver los otros estados.
2. **Contacto del cliente (G01):** S31 no trae nombre ni teléfono. En vez de una llamada por pedido, la pantalla arma **una** consulta GraphQL con alias (`p0: resumenPedido(id: $i0) { cliente { nombreCompleto telefono } }`, `p1: …`). El campo `cliente` solo lo entrega el servidor al personal interno (CA20). Si el servicio de clientes no responde, el panel igual muestra los pedidos con "datos de contacto no disponibles".
3. **Avanzar (S32):** cada tarjeta ofrece solo el paso siguiente del ciclo (`PAGADO → EN_PREPARACION → LISTO → EN_DESPACHO → ENTREGADO`; un retiro en tienda pasa de `LISTO` a `ENTREGADO`). El botón se bloquea mientras espera la respuesta (CA25).
4. **Orden de despacho (S33):** se muestra dentro de la página, en una ventana modal.

## Seguridad

- **La pantalla no decide quién entra.** Siempre llama a S31; si el gateway responde 403, muestra "No tienes permiso para ver esta página" y no lista nada (CA27). Ocultar botones o el enlace del menú es comodidad, no control de acceso: una llamada directa a S32 con sesión de cliente también recibe 403 y el estado no cambia (P24).
- **El ciclo lo impone el backend.** Aunque alguien mande `PAGADO → LISTO` desde la consola, orders responde 409 `TRANSICION_INVALIDA` (CA26). La orden de despacho de un pedido sin pago responde 409 `NO_PAGADO`.
- **Dos personas sobre el mismo pedido.** Si otra persona ya avanzó el pedido, S32 responde 409; la pantalla lo explica ("el pedido ya no está en el estado que muestra esta pantalla") y recarga la lista en vez de quedar desactualizada.
- **Dueña:** S31 la deja consultar, pero S32 no la deja cambiar estados. La pantalla lo muestra en solo lectura.
- **A27 (hallazgo nuevo):** S33 arma su HTML con el nombre, teléfono y dirección del cliente **sin escapar**. Esos datos los escribe el cliente, así que un nombre con HTML se ejecutaría si el personal abriera S33 directamente en una pestaña del sitio. La pantalla lo muestra en un `iframe` con `sandbox` vacío (sin scripts y con origen aislado), lo que neutraliza el riesgo desde el panel. **No lo explotamos**: lo detectamos leyendo el código. La corrección real (escapar en el backend con `html.escape`) va en la Etapa 5.

## Cómo se probó

`pruebas-frontend/test_i05.js` contra el backend real, con tres pedidos creados por `e3_verificar.py` (dos pagados en orden y uno pendiente): 16/16 verificaciones, incluidas P23, P24 y P25 y el caso concurrente. La regresión de I01–I04 y pytest no cambió.

## Preguntas probables en la defensa

- *¿Por qué GraphQL para el contacto y no REST?* Porque son N pedidos: REST serían N llamadas a clients a través del gateway; con alias es una sola solicitud, y el permiso del campo `cliente` ya está implementado y probado en graphql (CA20).
- *¿Qué pasa si un cliente adivina la URL del panel?* Ve el aviso de CA27; los datos nunca llegan al navegador porque S31 responde 403.
- *¿Por qué no se imprime la orden?* El `sandbox` vacío impide ejecutar scripts dentro del iframe, incluido `print()`. Es una decisión consciente: primero la seguridad (A27); al escapar el HTML en el backend se podrá permitir impresión.
