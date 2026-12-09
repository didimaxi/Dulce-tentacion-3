# RUN07 — Bloque D (RC3 Mis pedidos (GraphQL)) · 1366x768 · ejecución 1

## Contexto
- Prueba(s): P17, P18, P19, P20, P21, P22
- Criterio(s): CA18, CA19, CA20, CA21, CA22, CA23
- Versión o commit: `e3-ejecucion-1`
- Protocolo: versión 1.0
- Fecha y hora de inicio (zona): 2026-12-08T23:39:04-03:00
- Ejecutor: Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido
- Entorno: Windows-11-10.0.26300-SP0 / Python 3.14.7 / modo local (run_all.py)
- Navegador y versión: Google Chrome 158.0.8127.108 (controlado por Playwright)
- Viewport: 1366x768
- Ejecución n.°: 1 del bloque
- Carpeta de logs: backend/logs/20261208-233857/
- Nota del plan: P22 una vez

## Preparación
- Estado inicial: EI (`iniciar-windows.bat`, que ejecuta `run_all.py --reset --seed`) + preparación del bloque:
- Salida de `e3 preparar-bloque` (ids DT-…): DT-1 = DT-B3D313FA, DT-2 = DT-3CCB2FE7 (detalle en RUN07-preparacion.txt)
- Cuentas usadas (sin claves): admin@dulce.cl, cliente1@ejemplo.cl, cliente2@ejemplo.cl, despacho@dulce.cl
- Condición de las dependencias (activas, detenida X, demora Y ms): todas activas, salvo las órdenes detener/iniciar y la demora registradas en consola-run_all.txt

## Observación
Escribir el resultado observado ANTES de elegir el estado. En Estado dejar una sola palabra: aprobada, fallida, bloqueada o no ejecutada.

### P17 — Historial agregado
- Criterio(s): CA18
- Resultado esperado (protocolo 1.0): una sola G01 `miHistorial`; DT-1 `PAGADO` con pago `APROBADO` y DT-2 `PENDIENTE_PAGO` sin pago (la tarjeta dice "sin pago iniciado" y G01 devuelve `pago: null`); ítems con descripción; totales iguales a V-API
- Verificación pedida: V-UI, V-RED (consulta y respuesta G01), V-LOG (rid de G01 en graphql, orders, inventory `/products/batch` y payments), V-API de DT-1 y DT-2
- Resultado observado: ✔ una sola consulta G01 miHistorial → 200 (rid fdc3e2a20ed8) · ✔ DT-B3D313FA: "Pagado", "Pago: aprobado" · ✔ DT-3CCB2FE7: "Pendiente de pago", "Pago: sin pago iniciado"; en G01 pago=None · ✔ todos los ítems traen descripción desde inventory · ✔ totales en G01 = S12: DT-B3D313FA 37800/37800, DT-3CCB2FE7 18900/18900 · ✔ el rid de G01 aparece en graphql, orders, inventory (/products/batch) y payments
- X-Request-Id principal: fdc3e2a20ed8
- Evidencias (E…): E126, E127, E128, E129, E130
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P18 — Pedido ajeno
- Criterio(s): CA19
- Resultado esperado (protocolo 1.0): G01 `resumenPedido` → `null`; S12 → 404; la interfaz muestra "Pedido no encontrado" sin datos; V-API confirma que DT-1 no cambió
- Verificación pedida: V-UI, V-RED, V-LOG, V-API
- Resultado observado: ✔ cliente2: G01 resumenPedido → None (rid 0e9719098af9) · ✔ la pantalla dice "Pedido no encontrado." sin datos del pedido · ✔ S12 de un pedido ajeno → 404 (rid 431f9efb1710) · ✔ V-API: DT-B3D313FA sigue PAGADO
- X-Request-Id principal: 0e9719098af9
- Evidencias (E…): E131, E132, E133, E134
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P19 — Payments caído en Mis pedidos
- Criterio(s): CA21
- Resultado esperado (protocolo 1.0): el de CA21; tras recargar, el estado del pago vuelve a verse
  - CA21: Con payments detenido, Mis pedidos sigue mostrando los pedidos y sus ítems y muestra el aviso "Estado de pago no disponible" (desde `advertencias`), sin presentar el pago como aprobado ni como pendiente
- Verificación pedida: V-UI (con y sin aviso), V-RED (`advertencias` en la respuesta), V-LOG
- Resultado observado: ✔ payments detenido: DT-B3D313FA visible con "Información incompleta: Estado de pago no disponible. Vuelve a cargar " y sin estado de pago · ✔ G01 (rid 3196ffb3f732) informa advertencias: ['Estado de pago no disponible'] · ✔ con payments de vuelta, al recargar: "Pago: aprobado"
- X-Request-Id principal: 3196ffb3f732
- Evidencias (E…): E135, E136, E137, E138
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P20 — Consulta que excede el límite
- Criterio(s): CA22
- Resultado esperado (protocolo 1.0): el de CA22
  - CA22: Una consulta que excede el límite configurado (profundidad máxima 4) se rechaza con `errors` y sin `data`, y orders no registra ninguna llamada para esa consulta
- Verificación pedida: V-RED, V-LOG (rid de G01 en `graphql.log` y ninguna línea con ese rid en `orders.log`)
- Resultado observado: ✘ consulta de profundidad 6 → HTTP 200, errors=no, data=con contenido (rid 8e78d822f2c4) · ✔ orders no registra llamadas con ese rid
- X-Request-Id principal: 8e78d822f2c4
- Evidencias (E…): E139, E140
- Estado: fallida
- Motivo (si no aprobó): consulta de profundidad 6 → HTTP 200, errors=no, data=con contenido (rid 8e78d822f2c4)
- Incidencia (si aplica, INCnn): 

### P21 — GraphQL sin sesión
- Criterio(s): CA23
- Resultado esperado (protocolo 1.0): G01 401 `NO_AUTENTICADO`; la interfaz lleva a iniciar sesión
- Verificación pedida: V-UI, V-RED, V-LOG
- Resultado observado: ✔ sin sesión, Mis pedidos pide iniciar sesión y no muestra pedidos · ✔ G01 sin sesión → 401 NO_AUTENTICADO (rid ec2fd95eae73)
- X-Request-Id principal: ec2fd95eae73
- Evidencias (E…): E141, E142, E143
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P22 — Campo `cliente` según el rol
- Criterio(s): CA20
- Resultado esperado (protocolo 1.0): cliente1 → `cliente: null`; despacho → nombre y teléfono de María Pérez Soto
- Verificación pedida: V-RED, V-LOG
- Resultado observado: ✔ cliente1 (rid 8b2e989b62f5): cliente=None · ✔ despacho (rid 2ca2f147fa91): cliente.nombreCompleto="María Pérez Soto", teléfono presente · Notas: el teléfono queda en la evidencia de red: es un dato ficticio del seed
- X-Request-Id principal: 2ca2f147fa91
- Evidencias (E…): E144, E145, E146
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

## Vinculación
- Pedido(s) DT-… / pago(s) PAG-…: DT-1=DT-B3D313FA, DT-2=DT-3CCB2FE7

## Seguimiento
- Restricciones de interpretación (qué NO permite concluir): ejecución automatizada: el estado se calculó comparando lo observado con el criterio; las capturas son del navegador controlado (la hora está en el índice de evidencias, no en la imagen)
- Enmascaramientos o recortes realizados: no se guardan cabeceras (cookies) ni cuerpos de login, registro y verificación; código de verificación de P28 enmascarado
- ¿Requiere repetición? Sí/No, por qué: No
