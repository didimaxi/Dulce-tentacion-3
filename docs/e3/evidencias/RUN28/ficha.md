# RUN28 — Bloque E (RC4 Despacho) · 390x844 (emulado) · ejecución 1

## Contexto
- Prueba(s): P23, P24
- Criterio(s): CA24, CA25, CA27
- Versión o commit: `e3-correccion-1`
- Protocolo: versión 1.0
- Fecha y hora de inicio (zona): 2026-12-09T00:22:27-03:00
- Ejecutor: Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido
- Entorno: Windows-11-10.0.26300-SP0 / Python 3.14.7 / modo local (run_all.py)
- Navegador y versión: Google Chrome 158.0.8127.108 (controlado por Playwright)
- Viewport: 390x844 (emulado)
- Ejecución n.°: 1 del bloque
- Carpeta de logs: backend/logs/20261209-002220/
- Nota del plan: regresión por C11 · revalidación de la Etapa 5 sobre e3-correccion-1 · ejecución automatizada (suite pruebas-e2e)

## Preparación
- Estado inicial: EI (`iniciar-windows.bat`, que ejecuta `run_all.py --reset --seed`) + preparación del bloque:
- Salida de `e3 preparar-bloque` (ids DT-…): DT-3 = DT-8EE7C264, DT-4 = DT-654E2F94, DT-5 = DT-A9F73E0C (detalle en RUN28-preparacion.txt)
- Cuentas usadas (sin claves): admin@dulce.cl, cliente1@ejemplo.cl, despacho@dulce.cl
- Condición de las dependencias (activas, detenida X, demora Y ms): todas activas, salvo las órdenes detener/iniciar y la demora registradas en consola-run_all.txt

## Observación
Escribir el resultado observado ANTES de elegir el estado. En Estado dejar una sola palabra: aprobada, fallida, bloqueada o no ejecutada.

### P23 — Panel por orden de llegada y avance de estado
- Criterio(s): CA24, CA25
- Resultado esperado (protocolo 1.0): el panel lista DT-3 antes que DT-4 y no ofrece preparar DT-5; DT-3 queda `EN_PREPARACION` (S32 200); S33 200; cliente1 ve `EN_PREPARACION`
- Verificación pedida: V-UI (panel y vista del cliente), V-RED, V-LOG, V-API
- Resultado observado: ✔ el menú de la cuenta de despacho ofrece "Panel de despacho" · ✔ S31 → 200; orden mostrado: DT-8EE7C264, DT-654E2F94 (DT-A9F73E0C pendiente no aparece) · ✔ contacto de DT-8EE7C264: "Cliente: María Pérez Soto · +56911112222" · ✔ Avanzar DT-8EE7C264 → S32 200 (rid 40a4ed134697); mensaje "DT-8EE7C264 pasó a "En preparación"." · ✔ S12 (como admin): DT-8EE7C264 queda EN_PREPARACION · ✔ DT-8EE7C264 sale de la lista de pagados · ✔ orden de despacho de DT-8EE7C264 → S33 200; se muestra en un iframe con sandbox vacío · ✔ cliente1 ve DT-8EE7C264 "En preparación" en Mis pedidos
- X-Request-Id principal: 40a4ed134697
- Evidencias (E…): E434, E435, E436, E437, E438, E439, E440
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P24 — Cliente en el panel de despacho
- Criterio(s): CA27
- Resultado esperado (protocolo 1.0): S31 403 y mensaje de CA27 sin pedidos; S32 403; V-API: DT-4 sigue `PAGADO`
- Verificación pedida: V-UI, V-RED, V-LOG, V-API
- Resultado observado: ✔ cliente1 en el panel: S31 → 403; "No tienes permiso para ver esta página."; 0 pedidos listados · ✔ S32 con sesión de cliente → 403 (rid 098d16c36268) · ✔ V-API: DT-654E2F94 sigue PAGADO
- X-Request-Id principal: 098d16c36268
- Evidencias (E…): E441, E442, E443, E444
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

## Vinculación
- Pedido(s) DT-… / pago(s) PAG-…: DT-3=DT-8EE7C264, DT-4=DT-654E2F94, DT-5=DT-A9F73E0C

## Seguimiento
- Restricciones de interpretación (qué NO permite concluir): ejecución automatizada: el estado se calculó comparando lo observado con el criterio; las capturas son del navegador controlado (la hora está en el índice de evidencias, no en la imagen)
- Enmascaramientos o recortes realizados: no se guardan cabeceras (cookies) ni cuerpos de login, registro y verificación; código de verificación de P28 enmascarado
- ¿Requiere repetición? Sí/No, por qué: No
