# RUN20 — Bloque E (RC4 Despacho) · 390x844 (emulado) · ejecución 2

## Contexto
- Prueba(s): P23, P24
- Criterio(s): CA24, CA25, CA27
- Versión o commit: `e3-ejecucion-2`
- Protocolo: versión 1.1
- Fecha y hora de inicio (zona): 2026-12-09T01:39:25-03:00
- Ejecutor: Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido
- Entorno: Windows-11-10.0.26300-SP0 / Python 3.14.7 / modo local (run_all.py)
- Navegador y versión: Google Chrome 158.0.8127.108 (controlado por Playwright)
- Viewport: 390x844 (emulado)
- Ejecución n.°: 2 del bloque
- Carpeta de logs: backend/logs/20261209-013919/
- Nota del plan: ejecución automatizada (suite pruebas-e2e), cambio 1.1 del protocolo

## Preparación
- Estado inicial: EI (`iniciar-windows.bat`, que ejecuta `run_all.py --reset --seed`) + preparación del bloque:
- Salida de `e3 preparar-bloque` (ids DT-…): DT-3 = DT-591C1E7B, DT-4 = DT-B8928982, DT-5 = DT-3410191F (detalle en RUN20-preparacion.txt)
- Cuentas usadas (sin claves): admin@dulce.cl, cliente1@ejemplo.cl, despacho@dulce.cl
- Condición de las dependencias (activas, detenida X, demora Y ms): todas activas, salvo las órdenes detener/iniciar y la demora registradas en consola-run_all.txt

## Observación
Escribir el resultado observado ANTES de elegir el estado. En Estado dejar una sola palabra: aprobada, fallida, bloqueada o no ejecutada.

### P23 — Panel por orden de llegada y avance de estado
- Criterio(s): CA24, CA25
- Resultado esperado (protocolo 1.1): el panel lista DT-3 antes que DT-4 y no ofrece preparar DT-5; DT-3 queda `EN_PREPARACION` (S32 200); S33 200; cliente1 ve `EN_PREPARACION`
- Verificación pedida: V-UI (panel y vista del cliente), V-RED, V-LOG, V-API
- Resultado observado: ✔ el menú de la cuenta de despacho ofrece "Panel de despacho" · ✔ S31 → 200; orden mostrado: DT-591C1E7B, DT-B8928982 (DT-3410191F pendiente no aparece) · ✔ contacto de DT-591C1E7B: "Cliente: María Pérez Soto · +56911112222" · ✔ Avanzar DT-591C1E7B → S32 200 (rid 93e97de77df1); mensaje "DT-591C1E7B pasó a "En preparación"." · ✔ S12 (como admin): DT-591C1E7B queda EN_PREPARACION · ✔ DT-591C1E7B sale de la lista de pagados · ✔ orden de despacho de DT-591C1E7B → S33 200; se muestra en un iframe con sandbox vacío · ✔ cliente1 ve DT-591C1E7B "En preparación" en Mis pedidos
- X-Request-Id principal: 93e97de77df1
- Evidencias (E…): E638, E639, E640, E641, E642, E643, E644
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P24 — Cliente en el panel de despacho
- Criterio(s): CA27
- Resultado esperado (protocolo 1.1): S31 403 y mensaje de CA27 sin pedidos; S32 403; V-API: DT-4 sigue `PAGADO`
- Verificación pedida: V-UI, V-RED, V-LOG, V-API
- Resultado observado: ✔ cliente1 en el panel: S31 → 403; "No tienes permiso para ver esta página."; 0 pedidos listados · ✔ S32 con sesión de cliente → 403 (rid 47756ecec230) · ✔ V-API: DT-B8928982 sigue PAGADO
- X-Request-Id principal: 47756ecec230
- Evidencias (E…): E645, E646, E647, E648
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

## Vinculación
- Pedido(s) DT-… / pago(s) PAG-…: DT-3=DT-591C1E7B, DT-4=DT-B8928982, DT-5=DT-3410191F

## Seguimiento
- Restricciones de interpretación (qué NO permite concluir): ejecución automatizada: el estado se calculó comparando lo observado con el criterio; las capturas son del navegador controlado (la hora está en el índice de evidencias, no en la imagen)
- Enmascaramientos o recortes realizados: no se guardan cabeceras (cookies) ni cuerpos de login, registro y verificación; código de verificación de P28 enmascarado
- ¿Requiere repetición? Sí/No, por qué: No
