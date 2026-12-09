# RUN26 — Bloque D (RC3 Mis pedidos (GraphQL)) · 390x844 (emulado) · ejecución 1

## Contexto
- Prueba(s): P17, P18, P19, P21
- Criterio(s): CA18, CA19, CA21, CA23
- Versión o commit: `e3-correccion-1`
- Protocolo: versión 1.0
- Fecha y hora de inicio (zona): 2026-12-09T00:21:10-03:00
- Ejecutor: Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido
- Entorno: Windows-11-10.0.26300-SP0 / Python 3.14.7 / modo local (run_all.py)
- Navegador y versión: Google Chrome 158.0.8127.108 (controlado por Playwright)
- Viewport: 390x844 (emulado)
- Ejecución n.°: 1 del bloque
- Carpeta de logs: backend/logs/20261209-002104/
- Nota del plan: regresión de GraphQL · revalidación de la Etapa 5 sobre e3-correccion-1 · ejecución automatizada (suite pruebas-e2e)

## Preparación
- Estado inicial: EI (`iniciar-windows.bat`, que ejecuta `run_all.py --reset --seed`) + preparación del bloque:
- Salida de `e3 preparar-bloque` (ids DT-…): DT-1 = DT-395AA5AE, DT-2 = DT-4E5D2E22 (detalle en RUN26-preparacion.txt)
- Cuentas usadas (sin claves): admin@dulce.cl, cliente1@ejemplo.cl, cliente2@ejemplo.cl
- Condición de las dependencias (activas, detenida X, demora Y ms): todas activas, salvo las órdenes detener/iniciar y la demora registradas en consola-run_all.txt

## Observación
Escribir el resultado observado ANTES de elegir el estado. En Estado dejar una sola palabra: aprobada, fallida, bloqueada o no ejecutada.

### P17 — Historial agregado
- Criterio(s): CA18
- Resultado esperado (protocolo 1.0): una sola G01 `miHistorial`; DT-1 `PAGADO` con pago `APROBADO` y DT-2 `PENDIENTE_PAGO` sin pago (la tarjeta dice "sin pago iniciado" y G01 devuelve `pago: null`); ítems con descripción; totales iguales a V-API
- Verificación pedida: V-UI, V-RED (consulta y respuesta G01), V-LOG (rid de G01 en graphql, orders, inventory `/products/batch` y payments), V-API de DT-1 y DT-2
- Resultado observado: ✔ una sola consulta G01 miHistorial → 200 (rid 950f5984da61) · ✔ DT-395AA5AE: "Pagado", "Pago: aprobado" · ✔ DT-4E5D2E22: "Pendiente de pago", "Pago: sin pago iniciado"; en G01 pago=None · ✔ todos los ítems traen descripción desde inventory · ✔ totales en G01 = S12: DT-395AA5AE 37800/37800, DT-4E5D2E22 18900/18900 · ✔ el rid de G01 aparece en graphql, orders, inventory (/products/batch) y payments
- X-Request-Id principal: 950f5984da61
- Evidencias (E…): E403, E404, E405, E406, E407
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P18 — Pedido ajeno
- Criterio(s): CA19
- Resultado esperado (protocolo 1.0): G01 `resumenPedido` → `null`; S12 → 404; la interfaz muestra "Pedido no encontrado" sin datos; V-API confirma que DT-1 no cambió
- Verificación pedida: V-UI, V-RED, V-LOG, V-API
- Resultado observado: ✔ cliente2: G01 resumenPedido → None (rid 230772cf2e71) · ✔ la pantalla dice "Pedido no encontrado." sin datos del pedido · ✔ S12 de un pedido ajeno → 404 (rid 4b5061c2aba5) · ✔ V-API: DT-395AA5AE sigue PAGADO
- X-Request-Id principal: 230772cf2e71
- Evidencias (E…): E408, E409, E410, E411
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P19 — Payments caído en Mis pedidos
- Criterio(s): CA21
- Resultado esperado (protocolo 1.0): el de CA21; tras recargar, el estado del pago vuelve a verse
  - CA21: Con payments detenido, Mis pedidos sigue mostrando los pedidos y sus ítems y muestra el aviso "Estado de pago no disponible" (desde `advertencias`), sin presentar el pago como aprobado ni como pendiente
- Verificación pedida: V-UI (con y sin aviso), V-RED (`advertencias` en la respuesta), V-LOG
- Resultado observado: ✔ payments detenido: DT-395AA5AE visible con "Información incompleta: Estado de pago no disponible. Vuelve a cargar " y sin estado de pago · ✔ G01 (rid af634e68ab7d) informa advertencias: ['Estado de pago no disponible'] · ✔ con payments de vuelta, al recargar: "Pago: aprobado"
- X-Request-Id principal: af634e68ab7d
- Evidencias (E…): E412, E413, E414, E415
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P21 — GraphQL sin sesión
- Criterio(s): CA23
- Resultado esperado (protocolo 1.0): G01 401 `NO_AUTENTICADO`; la interfaz lleva a iniciar sesión
- Verificación pedida: V-UI, V-RED, V-LOG
- Resultado observado: ✔ sin sesión, Mis pedidos pide iniciar sesión y no muestra pedidos · ✔ G01 sin sesión → 401 NO_AUTENTICADO (rid a654cf152db4)
- X-Request-Id principal: a654cf152db4
- Evidencias (E…): E416, E417, E418
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

## Vinculación
- Pedido(s) DT-… / pago(s) PAG-…: DT-1=DT-395AA5AE, DT-2=DT-4E5D2E22

## Seguimiento
- Restricciones de interpretación (qué NO permite concluir): ejecución automatizada: el estado se calculó comparando lo observado con el criterio; las capturas son del navegador controlado (la hora está en el índice de evidencias, no en la imagen)
- Enmascaramientos o recortes realizados: no se guardan cabeceras (cookies) ni cuerpos de login, registro y verificación; código de verificación de P28 enmascarado
- ¿Requiere repetición? Sí/No, por qué: No
