# RUN10 — Bloque E (RC4 Despacho) · 390x844 (emulado) · ejecución 1

## Contexto
- Prueba(s): P23, P24
- Criterio(s): CA24, CA25, CA27
- Versión o commit: `e3-ejecucion-1`
- Protocolo: versión 1.0
- Fecha y hora de inicio (zona): 2026-12-08T23:41:49-03:00
- Ejecutor: Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido
- Entorno: Windows-11-10.0.26300-SP0 / Python 3.14.7 / modo local (run_all.py)
- Navegador y versión: Google Chrome 158.0.8127.108 (controlado por Playwright)
- Viewport: 390x844 (emulado)
- Ejecución n.°: 1 del bloque
- Carpeta de logs: backend/logs/20261208-234143/
- Nota del plan: ejecución automatizada (suite pruebas-e2e)

## Preparación
- Estado inicial: EI (`iniciar-windows.bat`, que ejecuta `run_all.py --reset --seed`) + preparación del bloque:
- Salida de `e3 preparar-bloque` (ids DT-…): DT-3 = DT-7B0C8A1A, DT-4 = DT-0AD18CAF, DT-5 = DT-09494003 (detalle en RUN10-preparacion.txt)
- Cuentas usadas (sin claves): admin@dulce.cl, cliente1@ejemplo.cl, despacho@dulce.cl
- Condición de las dependencias (activas, detenida X, demora Y ms): todas activas, salvo las órdenes detener/iniciar y la demora registradas en consola-run_all.txt

## Observación
Escribir el resultado observado ANTES de elegir el estado. En Estado dejar una sola palabra: aprobada, fallida, bloqueada o no ejecutada.

### P23 — Panel por orden de llegada y avance de estado
- Criterio(s): CA24, CA25
- Resultado esperado (protocolo 1.0): el panel lista DT-3 antes que DT-4 y no ofrece preparar DT-5; DT-3 queda `EN_PREPARACION` (S32 200); S33 200; cliente1 ve `EN_PREPARACION`
- Verificación pedida: V-UI (panel y vista del cliente), V-RED, V-LOG, V-API
- Resultado observado: ✔ el menú de la cuenta de despacho ofrece "Panel de despacho" · ✔ S31 → 200; orden mostrado: DT-7B0C8A1A, DT-0AD18CAF (DT-09494003 pendiente no aparece) · ✔ contacto de DT-7B0C8A1A: "Cliente: María Pérez Soto · +56911112222" · ✔ Avanzar DT-7B0C8A1A → S32 200 (rid c80815c78f2a); mensaje "DT-7B0C8A1A pasó a "En preparación"." · ✔ S12 (como admin): DT-7B0C8A1A queda EN_PREPARACION · ✔ DT-7B0C8A1A sale de la lista de pagados · ✔ orden de despacho de DT-7B0C8A1A → S33 200; se muestra en un iframe con sandbox vacío · ✔ cliente1 ve DT-7B0C8A1A "En preparación" en Mis pedidos
- X-Request-Id principal: c80815c78f2a
- Evidencias (E…): E178, E179, E180, E181, E182, E183, E184
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P24 — Cliente en el panel de despacho
- Criterio(s): CA27
- Resultado esperado (protocolo 1.0): S31 403 y mensaje de CA27 sin pedidos; S32 403; V-API: DT-4 sigue `PAGADO`
- Verificación pedida: V-UI, V-RED, V-LOG, V-API
- Resultado observado: ✔ cliente1 en el panel: S31 → 403; "No tienes permiso para ver esta página."; 0 pedidos listados · ✔ S32 con sesión de cliente → 403 (rid 41f6ea470cdb) · ✔ V-API: DT-0AD18CAF sigue PAGADO
- X-Request-Id principal: 41f6ea470cdb
- Evidencias (E…): E185, E186, E187, E188
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

## Vinculación
- Pedido(s) DT-… / pago(s) PAG-…: DT-3=DT-7B0C8A1A, DT-4=DT-0AD18CAF, DT-5=DT-09494003

## Seguimiento
- Restricciones de interpretación (qué NO permite concluir): ejecución automatizada: el estado se calculó comparando lo observado con el criterio; las capturas son del navegador controlado (la hora está en el índice de evidencias, no en la imagen)
- Enmascaramientos o recortes realizados: no se guardan cabeceras (cookies) ni cuerpos de login, registro y verificación; código de verificación de P28 enmascarado
- ¿Requiere repetición? Sí/No, por qué: No
