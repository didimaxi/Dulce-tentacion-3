# RUN24 — Bloque C (RC2 Compra y pago) · 390x844 (emulado) · ejecución 1

## Contexto
- Prueba(s): P09, P10, P08, P14, P11, P13, P12, P15
- Criterio(s): CA09, CA10, CA11, CA12, CA13, CA14, CA15, CA16
- Versión o commit: `e3-correccion-1`
- Protocolo: versión 1.0
- Fecha y hora de inicio (zona): 2026-12-09T00:15:28-03:00
- Ejecutor: Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido
- Entorno: Windows-11-10.0.26300-SP0 / Python 3.14.7 / modo local (run_all.py)
- Navegador y versión: Google Chrome 158.0.8127.108 (controlado por Playwright)
- Viewport: 390x844 (emulado)
- Ejecución n.°: 1 del bloque
- Carpeta de logs: backend/logs/20261209-001522/
- Nota del plan: regresión por C12 · revalidación de la Etapa 5 sobre e3-correccion-1 · ejecución automatizada (suite pruebas-e2e)

## Preparación
- Estado inicial: EI (`iniciar-windows.bat`, que ejecuta `run_all.py --reset --seed`) + preparación del bloque:
- Salida de `e3 preparar-bloque` (ids DT-…):  (detalle en RUN24-preparacion.txt)
- Cuentas usadas (sin claves): admin@dulce.cl, cliente1@ejemplo.cl
- Condición de las dependencias (activas, detenida X, demora Y ms): todas activas, salvo las órdenes detener/iniciar y la demora registradas en consola-run_all.txt

## Observación
Escribir el resultado observado ANTES de elegir el estado. En Estado dejar una sola palabra: aprobada, fallida, bloqueada o no ejecutada.

### P09 — Comuna fuera de cobertura
- Criterio(s): CA10
- Resultado esperado (protocolo 1.0): 422 `FUERA_COBERTURA`; mensaje junto a la comuna; el carrito sigue igual; `reservado` de PROD-A sin cambio; S11 sin pedidos nuevos
- Verificación pedida: V-UI, V-RED, V-LOG, V-API (producto antes y después)
- Resultado observado: ✔ S10 con comuna "Puente Alto" → 422 FUERA_COBERTURA (rid 1ea20a342007) · ✔ mensaje junto a la comuna: "Despachamos solo dentro de la zona de cobertura" · ✔ el carrito sigue con 2 × producto 1 · ✔ reservado de PROD-A 0 → 0; pedidos de cliente1 0 → 0
- X-Request-Id principal: 1ea20a342007
- Evidencias (E…): E341, E342, E343, E344, E345
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P10 — Cantidad mayor al stock
- Criterio(s): CA10
- Resultado esperado (protocolo 1.0): 409 `SIN_STOCK`; mensaje que identifica el producto; `reservado` de PROD-B sigue en 0; sin pedido nuevo
- Verificación pedida: V-UI, V-RED, V-LOG, V-API
- Resultado observado: ✔ S10 con 3 × producto 9 (stock 2) → 409 SIN_STOCK (rid 5de08c7830e2) · ✔ mensaje: "No hay stock suficiente de: Brownie con nueces. Ajusta las cantidades en el carrito. (códi" · ✔ reservado de PROD-B 0 → 0; pedidos 0 → 0
- X-Request-Id principal: 5de08c7830e2
- Evidencias (E…): E346, E347, E348, E349, E350
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P08 — Confirmar pedido
- Criterio(s): CA09
- Resultado esperado (protocolo 1.0): S10 201 con `PENDIENTE_PAGO` y total = 2 × el precio de S01; la interfaz muestra id y total; `reservado` de PROD-A +2 y `stock` sin cambio
- Verificación pedida: V-UI, V-RED, V-LOG (el mismo rid en gateway, orders e inventory `POST /reservations`), V-API (`pedido DT-…` y `producto 1`)
- Resultado observado: ✔ S10 → 201: pedido DT-54DE19BF PENDIENTE_PAGO, total 37800 = 2 × 18900 (rid 176c4d3276f9) · ✔ la pantalla muestra el pedido DT-54DE19BF y el total $37.800 · ✔ PROD-A: reservado 0 → 2; stock 20 → 20 · ✔ el mismo rid aparece en gateway, orders e inventory (POST /reservations)
- X-Request-Id principal: 176c4d3276f9
- Evidencias (E…): E351, E352, E353, E354, E355
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P14 — Doble envío del pedido
- Criterio(s): CA14
- Resultado esperado (protocolo 1.0): un solo S10 en la pestaña Red (o un segundo bloqueado por el botón deshabilitado); S11 muestra un único pedido nuevo
- Verificación pedida: V-UI, V-RED, V-API (S11 como cliente1)
- Resultado observado: ✔ doble clic en Confirmar: 1 solicitud(es) S10 en la red · ✔ S11: 1 pedido nuevo (DT-ED79AF45) · Notas: mide la protección de la interfaz; S10 no tiene idempotencia en el servidor (A13/C07)
- X-Request-Id principal: 9fa4609c4d4f
- Evidencias (E…): E356, E357, E358
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P11 — Pago aprobado, boleta y persistencia
- Criterio(s): CA11, CA15
- Resultado esperado (protocolo 1.0): el de CA11 y CA15
  - CA11: "Pagar" llama a S14 (201, `estado` `INICIADO`) y lleva a `pago.html`, la página del proveedor de prueba, que se identifica como tal. "Aprobar" llama a S16b (200). Resultado: S12 da `PAGADO` con `pagadoEn`; PROD-A baja `stock` en 2 y `reservado` en 2; hay exactamente 1 venta en `CAJA-VIRTUAL-01` y 1 boleta; S17 devuelve la boleta con el total; hay 1 correo con la boleta en `data/outbox`. La interfaz muestra "Pago aprobado" y un enlace a la boleta
  - CA15: El pedido pagado muestra el mismo estado y total al recargar la página y en una sesión nueva (cerrar sesión, volver a entrar o usar una ventana privada)
- Verificación pedida: V-UI (pago aprobado, boleta, estado tras la nueva sesión), V-RED (S14, S16b, S17), V-LOG (rid de S16b en gateway, payments, orders, inventory `commit` y clients), V-API + V-DB (`pedido DT-…`: `PAGADO`, 1 venta, 1 boleta, 1 evento), V-OUT
- Resultado observado: ✔ Pagar → S14 201 INICIADO (PAG-826AC3DA); pago.html se identifica como proveedor de prueba · ✔ Aprobar → S16b 200 (rid 40674b83e625); "Pago aprobado. Tu pedido DT-54DE19BF quedó pagado " y enlace a la boleta · ✔ S17 → 200: boleta con el total $37.800 · ✔ S12 (como admin): PAGADO, pagadoEn 2026-12-09T00:18:05-03:00 · ✔ PROD-A: stock 20 → 18; reservado 3 → 1 · ✔ V-DB: 1 venta, 1 boleta, 1 evento · ✔ la venta está en CAJA-VIRTUAL-01 · ✔ 1 correo con la boleta en data/outbox (1796786285272528700-cliente1@ejemplo.cl.txt) · ✔ en una sesión nueva, Mis pedidos muestra DT-54DE19BF "Pagado" con total $37.800 · ✔ el rid de S16b aparece en gateway, payments, orders, inventory (commit) y clients
- X-Request-Id principal: 40674b83e625
- Evidencias (E…): E359, E360, E361, E362, E363, E364, E365, E366, E367
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P13 — Pago repetido y aprobación duplicada
- Criterio(s): CA13
- Resultado esperado (protocolo 1.0): a) todas las respuestas de S14 traen el mismo `pagoId` y `pedido` lo muestra con un solo pago. b) 200 con `duplicado: true`. En V-DB, P11 sigue con 1 venta, 1 boleta y 1 evento, y el stock de PROD-A bajó solo por las cantidades pagadas
- Verificación pedida: V-RED, V-LOG, V-API + V-DB de ambos pedidos
- Resultado observado: ✔ a) 2 solicitudes S14 (doble clic y volver atrás) → pagoId {'PAG-91A88527'}; V-DB: 1 pago · ✔ b) aprobar otra vez PAG-826AC3DA → 200 duplicado=True (rid c1f4c7333b34) · ✔ b) el pedido de P11 sigue con 1 venta, 1 boleta y 1 evento · ✔ stock de PROD-A 18 → 17 (solo la unidad pagada en a)
- X-Request-Id principal: c1f4c7333b34
- Evidencias (E…): E368, E369, E370, E371, E372
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P12 — Pago rechazado
- Criterio(s): CA12
- Resultado esperado (protocolo 1.0): el de CA12
  - CA12: "Rechazar" en el proveedor de prueba deja el pago en `RECHAZADO` (S15). El pedido sigue en `PENDIENTE_PAGO`, la reserva se mantiene y el stock no cambia. La interfaz muestra "El pago fue rechazado" y permite volver a intentarlo
- Verificación pedida: V-UI, V-RED, V-LOG, V-API + V-DB (pago `RECHAZADO`, 0 ventas)
- Resultado observado: ✔ Rechazar → S16b 200; "El pago fue rechazado. Tu pedido DT-6C737C96 sigue" con opción de reintentar · ✔ S15: pago RECHAZADO; S12: pedido PENDIENTE_PAGO · ✔ stock 17 → 17, reservado 1 → 1; 0 ventas
- X-Request-Id principal: ef887ec2b4e8
- Evidencias (E…): E373, E374, E375, E376
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P15 — Payments caído al pagar y recuperación
- Criterio(s): CA16
- Resultado esperado (protocolo 1.0): el de CA16; tras la recuperación, el pedido queda `PAGADO` con 1 venta
  - CA16: Con payments detenido, "Pagar" recibe 502 `SERVICIO_NO_DISPONIBLE` y la interfaz muestra "El servicio de pagos no está disponible. Tu pedido quedó pendiente y puedes pagarlo más tarde desde Mis pedidos". El pedido queda en `PENDIENTE_PAGO` con su reserva. Con payments restablecido, pagar desde Mis pedidos cumple CA11
- Verificación pedida: V-UI (mensaje y pago posterior), V-RED (502 con rid), V-LOG (orden `detener` y el 502 en `gateway.log`), V-API + V-DB
- Resultado observado: ✔ payments detenido: S14 → 502 SERVICIO_NO_DISPONIBLE (rid efe70f6cf38d) · ✔ mensaje: "El servicio de pagos no está disponible. Tu pedido quedó pendiente y puedes pagarlo más tarde desde Mis pedido" · ✔ el pedido DT-05E4CE4E queda PENDIENTE_PAGO · ✔ con payments de vuelta, desde Mis pedidos: S14 201, pedido PAGADO, 1 venta
- X-Request-Id principal: efe70f6cf38d
- Evidencias (E…): E377, E378, E379, E380, E381
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

## Vinculación
- Pedido(s) DT-… / pago(s) PAG-…: DT_P08=DT-54DE19BF, DT_P14=DT-ED79AF45, PAG_P11=PAG-826AC3DA

## Seguimiento
- Restricciones de interpretación (qué NO permite concluir): ejecución automatizada: el estado se calculó comparando lo observado con el criterio; las capturas son del navegador controlado (la hora está en el índice de evidencias, no en la imagen)
- Enmascaramientos o recortes realizados: no se guardan cabeceras (cookies) ni cuerpos de login, registro y verificación; código de verificación de P28 enmascarado
- ¿Requiere repetición? Sí/No, por qué: No
