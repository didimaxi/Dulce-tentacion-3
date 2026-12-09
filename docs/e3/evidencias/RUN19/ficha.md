# RUN19 — Bloque E (RC4 Despacho) · 1366x768 · ejecución 2

## Contexto
- Prueba(s): P23, P24, P25
- Criterio(s): CA24, CA25, CA26, CA27
- Versión o commit: `e3-ejecucion-2`
- Protocolo: versión 1.1
- Fecha y hora de inicio (zona): 2026-12-09T01:38:50-03:00
- Ejecutor: Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido
- Entorno: Windows-11-10.0.26300-SP0 / Python 3.14.7 / modo local (run_all.py)
- Navegador y versión: Google Chrome 158.0.8127.108 (controlado por Playwright)
- Viewport: 1366x768
- Ejecución n.°: 2 del bloque
- Carpeta de logs: backend/logs/20261209-013844/
- Nota del plan: ejecución automatizada (suite pruebas-e2e), cambio 1.1 del protocolo

## Preparación
- Estado inicial: EI (`iniciar-windows.bat`, que ejecuta `run_all.py --reset --seed`) + preparación del bloque:
- Salida de `e3 preparar-bloque` (ids DT-…): DT-3 = DT-1001300D, DT-4 = DT-1FBC82FB, DT-5 = DT-BE5E9E23 (detalle en RUN19-preparacion.txt)
- Cuentas usadas (sin claves): admin@dulce.cl, cliente1@ejemplo.cl, despacho@dulce.cl
- Condición de las dependencias (activas, detenida X, demora Y ms): todas activas, salvo las órdenes detener/iniciar y la demora registradas en consola-run_all.txt

## Observación
Escribir el resultado observado ANTES de elegir el estado. En Estado dejar una sola palabra: aprobada, fallida, bloqueada o no ejecutada.

### P23 — Panel por orden de llegada y avance de estado
- Criterio(s): CA24, CA25
- Resultado esperado (protocolo 1.1): el panel lista DT-3 antes que DT-4 y no ofrece preparar DT-5; DT-3 queda `EN_PREPARACION` (S32 200); S33 200; cliente1 ve `EN_PREPARACION`
- Verificación pedida: V-UI (panel y vista del cliente), V-RED, V-LOG, V-API
- Resultado observado: ✔ el menú de la cuenta de despacho ofrece "Panel de despacho" · ✔ S31 → 200; orden mostrado: DT-1001300D, DT-1FBC82FB (DT-BE5E9E23 pendiente no aparece) · ✔ contacto de DT-1001300D: "Cliente: María Pérez Soto · +56911112222" · ✔ Avanzar DT-1001300D → S32 200 (rid ef64e41e5525); mensaje "DT-1001300D pasó a "En preparación"." · ✔ S12 (como admin): DT-1001300D queda EN_PREPARACION · ✔ DT-1001300D sale de la lista de pagados · ✔ orden de despacho de DT-1001300D → S33 200; se muestra en un iframe con sandbox vacío · ✔ cliente1 ve DT-1001300D "En preparación" en Mis pedidos
- X-Request-Id principal: ef64e41e5525
- Evidencias (E…): E623, E624, E625, E626, E627, E628, E629
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P24 — Cliente en el panel de despacho
- Criterio(s): CA27
- Resultado esperado (protocolo 1.1): S31 403 y mensaje de CA27 sin pedidos; S32 403; V-API: DT-4 sigue `PAGADO`
- Verificación pedida: V-UI, V-RED, V-LOG, V-API
- Resultado observado: ✔ cliente1 en el panel: S31 → 403; "No tienes permiso para ver esta página."; 0 pedidos listados · ✔ S32 con sesión de cliente → 403 (rid 899f103484a2) · ✔ V-API: DT-1FBC82FB sigue PAGADO
- X-Request-Id principal: 899f103484a2
- Evidencias (E…): E630, E631, E632, E633
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P25 — Transición inválida y orden sin pago
- Criterio(s): CA26
- Resultado esperado (protocolo 1.1): 409 `TRANSICION_INVALIDA` (DT-4 sigue `PAGADO`) y 409 `NO_PAGADO`
- Verificación pedida: V-RED, V-LOG, V-API
- Resultado observado: ✔ PAGADO → LISTO → 409 TRANSICION_INVALIDA (rid fe3d35325eff) · ✔ DT-1FBC82FB sigue PAGADO · ✔ orden de despacho de DT-BE5E9E23 (pendiente) → 409 NO_PAGADO (rid 2e4a37592bc0)
- X-Request-Id principal: fe3d35325eff
- Evidencias (E…): E634, E635, E636, E637
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

## Vinculación
- Pedido(s) DT-… / pago(s) PAG-…: DT-3=DT-1001300D, DT-4=DT-1FBC82FB, DT-5=DT-BE5E9E23

## Seguimiento
- Restricciones de interpretación (qué NO permite concluir): ejecución automatizada: el estado se calculó comparando lo observado con el criterio; las capturas son del navegador controlado (la hora está en el índice de evidencias, no en la imagen)
- Enmascaramientos o recortes realizados: no se guardan cabeceras (cookies) ni cuerpos de login, registro y verificación; código de verificación de P28 enmascarado
- ¿Requiere repetición? Sí/No, por qué: No
