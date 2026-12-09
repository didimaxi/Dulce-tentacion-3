# RUN01 — Bloque A (RC1 Catálogo) · 1366x768 · ejecución 1

## Contexto
- Prueba(s): P01, P02, P03, P34
- Criterio(s): CA01, CA02, CA03, CA04
- Versión o commit: `e3-ejecucion-1`
- Protocolo: versión 1.0
- Fecha y hora de inicio (zona): 2026-12-08T23:10:29-03:00
- Ejecutor: Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido
- Entorno: Windows-11-10.0.26300-SP0 / Python 3.14.7 / modo local (run_all.py)
- Navegador y versión: Google Chrome 158.0.8127.108 (controlado por Playwright)
- Viewport: 1366x768
- Ejecución n.°: 1 del bloque
- Carpeta de logs: backend/logs/20261208-231022/, backend/logs/20261208-231053/, backend/logs/20261208-231151/
- Nota del plan: P34 es prioridad 2: una vez

## Preparación
- Estado inicial: EI (`iniciar-windows.bat`, que ejecuta `run_all.py --reset --seed`) + preparación del bloque:
- Salida de `e3 preparar-bloque` (ids DT-…): sin preparación de bloque
- Cuentas usadas (sin claves): admin@dulce.cl
- Condición de las dependencias (activas, detenida X, demora Y ms): todas activas, salvo las órdenes detener/iniciar y la demora registradas en consola-run_all.txt

## Observación
Escribir el resultado observado ANTES de elegir el estado. En Estado dejar una sola palabra: aprobada, fallida, bloqueada o no ejecutada.

### P01 — El catálogo coincide con el backend
- Criterio(s): CA01
- Resultado esperado (protocolo 1.0): S01 responde 200; la cantidad mostrada es igual a `total` de S01; nombres y precios coinciden con S01 y con S18; ningún producto del HTML original queda visible si no viene de S01
- Verificación pedida: V-UI (Carta completa), V-RED (S01 con `X-Request-Id`), V-LOG (ese rid en `gateway.log` e `inventory.log`), V-API (tres productos)
- Resultado observado: ✔ S01 → 200 (rid 1bba34b7119f), total=18 · ✔ la Carta muestra 18 productos; S01 total=18 · ✔ nombres y precios de todas las tarjetas = S01 · ✔ productos [1, 9, 11] (uno por categoría): nombre y precio iguales en S01 y S18 · ✔ el rid de S01 aparece en gateway.log e inventory.log
- X-Request-Id principal: 1bba34b7119f
- Evidencias (E…): E001, E002, E003, E004, E005
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P02 — Producto agotado no se puede agregar
- Criterio(s): CA02
- Resultado esperado (protocolo 1.0): PROD-C aparece "Agotado", con el botón deshabilitado; el carrito no cambia; S01 informa `disponible: false` para PROD-C
- Verificación pedida: V-UI, V-RED (el ítem de PROD-C en S01), V-LOG (rid de la preparación S22)
- Resultado observado: ✔ tarjeta del producto 17: texto "Agotado", botón deshabilitado=True · ✔ al intentar agregarlo, el carrito no cambia · ✔ S01 informa disponible=False para el producto 17
- X-Request-Id principal: 4aae297c9884
- Evidencias (E…): E006, E007, E008, E009, E010, E011
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P03 — Inventory demorado o caído y recuperación
- Criterio(s): CA03
- Resultado esperado (protocolo 1.0): a → 504 `TIEMPO_AGOTADO` a los 5 s aproximadamente; b → 502 `SERVICIO_NO_DISPONIBLE`. En ambos casos el mensaje de CA03, sin productos visibles. Tras la recuperación, Reintentar muestra el catálogo
- Verificación pedida: V-UI (mensaje y catálogo recuperado), V-RED (502 o 504 con rid), V-LOG (en a, `inventory.log` con "FALLA CONTROLADA ACTIVA"; en b, la orden `detener` en la consola de `run_all`)
- Resultado observado: ✔ b) inventory detenido: S01 → 502 SERVICIO_NO_DISPONIBLE (rid 54174e9b1240) · ✔ b) mensaje "No pudimos cargar los productos.El servicio no está disponible en este" y 0 productos visibles · ✔ b) tras iniciar inventory, Reintentar muestra 18 productos sin recargar la página · ✔ a) inventory con 6000 ms de demora: S01 → 504 TIEMPO_AGOTADO tras 6.3 s (rid 53f85320a430) · ✔ a) mensaje "No pudimos cargar los productos.El servicio tardó demasiado en respond" sin productos · ✔ a) inventory.log de esa sesión registra "FALLA CONTROLADA ACTIVA" · ✔ a) reiniciado sin demora, Reintentar muestra 18 productos sin recargar · Notas: variante a en la sesión 20261208-231053; recuperación en 20261208-231151
- X-Request-Id principal: 54174e9b1240
- Evidencias (E…): E012, E013, E014, E015, E016, E017, E018, E019
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P34 — Búsqueda sin resultados
- Criterio(s): CA04
- Resultado esperado (protocolo 1.0): "No encontramos productos"
- Verificación pedida: V-UI
- Resultado observado: ✔ buscar "zzzz" muestra: "No encontramos productos que coincidan con tu búsqueda."
- X-Request-Id principal: —
- Evidencias (E…): E020
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

## Vinculación
- Pedido(s) DT-… / pago(s) PAG-…: —

## Seguimiento
- Restricciones de interpretación (qué NO permite concluir): ejecución automatizada: el estado se calculó comparando lo observado con el criterio; las capturas son del navegador controlado (la hora está en el índice de evidencias, no en la imagen)
- Enmascaramientos o recortes realizados: no se guardan cabeceras (cookies) ni cuerpos de login, registro y verificación; código de verificación de P28 enmascarado
- ¿Requiere repetición? Sí/No, por qué: No
