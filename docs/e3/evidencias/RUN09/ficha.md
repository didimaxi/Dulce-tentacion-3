# RUN09 — Bloque E (RC4 Despacho) · 1366x768 · ejecución 1

## Contexto
- Prueba(s): P23, P24, P25
- Criterio(s): CA24, CA25, CA26, CA27
- Versión o commit: `e3-ejecucion-1`
- Protocolo: versión 1.0
- Fecha y hora de inicio (zona): 2026-12-08T23:41:03-03:00
- Ejecutor: Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido
- Entorno: Windows-11-10.0.26300-SP0 / Python 3.14.7 / modo local (run_all.py)
- Navegador y versión: Google Chrome 158.0.8127.108 (controlado por Playwright)
- Viewport: 1366x768
- Ejecución n.°: 1 del bloque
- Carpeta de logs: backend/logs/20261208-234057/
- Nota del plan: ejecución automatizada (suite pruebas-e2e)

## Preparación
- Estado inicial: EI (`iniciar-windows.bat`, que ejecuta `run_all.py --reset --seed`) + preparación del bloque:
- Salida de `e3 preparar-bloque` (ids DT-…): DT-3 = DT-4DC2F1A4, DT-4 = DT-3CACFA69, DT-5 = DT-7ADB760B (detalle en RUN09-preparacion.txt)
- Cuentas usadas (sin claves): admin@dulce.cl, cliente1@ejemplo.cl, despacho@dulce.cl
- Condición de las dependencias (activas, detenida X, demora Y ms): todas activas, salvo las órdenes detener/iniciar y la demora registradas en consola-run_all.txt

## Observación
Escribir el resultado observado ANTES de elegir el estado. En Estado dejar una sola palabra: aprobada, fallida, bloqueada o no ejecutada.

### P23 — Panel por orden de llegada y avance de estado
- Criterio(s): CA24, CA25
- Resultado esperado (protocolo 1.0): el panel lista DT-3 antes que DT-4 y no ofrece preparar DT-5; DT-3 queda `EN_PREPARACION` (S32 200); S33 200; cliente1 ve `EN_PREPARACION`
- Verificación pedida: V-UI (panel y vista del cliente), V-RED, V-LOG, V-API
- Resultado observado: ✔ el menú de la cuenta de despacho ofrece "Panel de despacho" · ✔ S31 → 200; orden mostrado: DT-4DC2F1A4, DT-3CACFA69 (DT-7ADB760B pendiente no aparece) · ✔ contacto de DT-4DC2F1A4: "Cliente: María Pérez Soto · +56911112222" · ✔ Avanzar DT-4DC2F1A4 → S32 200 (rid 7438435ee507); mensaje "DT-4DC2F1A4 pasó a "En preparación"." · ✔ S12 (como admin): DT-4DC2F1A4 queda EN_PREPARACION · ✔ DT-4DC2F1A4 sale de la lista de pagados · ✔ orden de despacho de DT-4DC2F1A4 → S33 200; se muestra en un iframe con sandbox vacío · ✔ cliente1 ve DT-4DC2F1A4 "En preparación" en Mis pedidos
- X-Request-Id principal: 7438435ee507
- Evidencias (E…): E163, E164, E165, E166, E167, E168, E169
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P24 — Cliente en el panel de despacho
- Criterio(s): CA27
- Resultado esperado (protocolo 1.0): S31 403 y mensaje de CA27 sin pedidos; S32 403; V-API: DT-4 sigue `PAGADO`
- Verificación pedida: V-UI, V-RED, V-LOG, V-API
- Resultado observado: ✔ cliente1 en el panel: S31 → 403; "No tienes permiso para ver esta página."; 0 pedidos listados · ✔ S32 con sesión de cliente → 403 (rid 6fdb1d0495a8) · ✔ V-API: DT-3CACFA69 sigue PAGADO
- X-Request-Id principal: 6fdb1d0495a8
- Evidencias (E…): E170, E171, E172, E173
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P25 — Transición inválida y orden sin pago
- Criterio(s): CA26
- Resultado esperado (protocolo 1.0): 409 `TRANSICION_INVALIDA` (DT-4 sigue `PAGADO`) y 409 `NO_PAGADO`
- Verificación pedida: V-RED, V-LOG, V-API
- Resultado observado: ✔ PAGADO → LISTO → 409 TRANSICION_INVALIDA (rid 6dff6c0135cb) · ✔ DT-3CACFA69 sigue PAGADO · ✔ orden de despacho de DT-7ADB760B (pendiente) → 409 NO_PAGADO (rid 1523cef0b69d)
- X-Request-Id principal: 6dff6c0135cb
- Evidencias (E…): E174, E175, E176, E177
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

## Vinculación
- Pedido(s) DT-… / pago(s) PAG-…: DT-3=DT-4DC2F1A4, DT-4=DT-3CACFA69, DT-5=DT-7ADB760B

## Seguimiento
- Restricciones de interpretación (qué NO permite concluir): ejecución automatizada: el estado se calculó comparando lo observado con el criterio; las capturas son del navegador controlado (la hora está en el índice de evidencias, no en la imagen)
- Enmascaramientos o recortes realizados: no se guardan cabeceras (cookies) ni cuerpos de login, registro y verificación; código de verificación de P28 enmascarado
- ¿Requiere repetición? Sí/No, por qué: No
