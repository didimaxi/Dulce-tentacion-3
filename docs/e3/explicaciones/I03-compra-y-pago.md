# I03 — Compra y pago (RC2): qué cambió y por qué

## Recorrido

1. **Carrito** → "Continuar con la compra" (el total es referencial).
2. **checkout.html**: si no hay sesión, pide iniciarla y conserva el carrito. Con sesión: retiro o despacho; la dirección se precarga desde el perfil (S08). "Confirmar pedido" llama a S10.
3. **orders** reserva el stock en inventory y calcula el total con los precios del servidor. El navegador nunca envía precios: solo `productoId` y `cantidad`. El carrito se vacía porque los productos ya quedaron reservados.
4. "Pagar" llama a S14 con una **Idempotency-Key** guardada por pedido en `sessionStorage`, y payments devuelve `urlPago`.
5. **pago.html** es el proveedor de prueba (se declara en pantalla). "Aprobar" o "Rechazar" llama a S16b; payments aplica el evento con la misma verificación que un aviso firmado real.
6. Al aprobar, orders confirma la reserva (descuenta stock), registra la venta en `CAJA-VIRTUAL-01`, genera la boleta (S17) y la envía al correo (en `data/outbox`).

## Cómo se evitan los efectos duplicados

| Riesgo | Protección | Dónde |
|---|---|---|
| Doble clic en "Confirmar pedido" crea dos pedidos | El botón se deshabilita mientras espera. El backend no tiene idempotencia en S10 (A13): es una protección de la interfaz y se declara así | `checkout.js` |
| Doble clic en "Pagar", o volver atrás y pagar de nuevo | La misma `Idempotency-Key` del pedido hace que payments devuelva el mismo pago | `checkout.js` + payments |
| El proveedor avisa dos veces | Cada evento tiene `eventoId` y payments ignora los repetidos (`duplicado: true`); la venta y el descuento de stock ocurren una sola vez | payments + orders |
| Reintentar después de un rechazo | Un pago rechazado no se reutiliza: se borra la clave y el nuevo intento crea otro pago | `pago.js` |

## Qué pasa ante errores

- **Comuna fuera de cobertura (422)** o **stock insuficiente (409)**: se muestra el mensaje junto al campo o con el nombre del producto. No se crea pedido ni reserva y el carrito queda igual.
- **payments no responde (502/503/504)**: el pedido queda `PENDIENTE_PAGO` con su reserva y se puede pagar después desde `checkout.html?pedido=…`. En I04 se podrá también desde Mis pedidos.
- **Sesión vencida** en medio del checkout: se abre el inicio de sesión (I02) sin perder nada.

## Preguntas probables

- **¿Por qué no se paga de verdad?** El proveedor es un doble de prueba declarado en la línea base. Las conclusiones valen para el contrato (montos, idempotencia, estados), no para la interoperabilidad con un proveedor real.
- **¿Qué impide que alguien marque un pedido como pagado?** Solo payments puede llamar a `payment-approved` en orders, con su secreto interno, y solo después de verificar el monto. El aviso externo (S16) además exige firma HMAC.
- **¿Por qué se cambiaron los textos de despacho y del carrusel?** Decían cosas que el sistema no hace (costo fijo, toda la RM, "la más pedida de la semana"). La interfaz debe coincidir con las reglas del backend (A18).
