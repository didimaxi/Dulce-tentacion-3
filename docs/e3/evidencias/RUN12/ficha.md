# RUN12 — Bloque A (RC1 Catálogo) · 390x844 (emulado) · ejecución 2

## Contexto
- Prueba(s): P01, P02, P03
- Criterio(s): CA01, CA02, CA03
- Versión o commit: `e3-ejecucion-2`
- Protocolo: versión 1.1
- Fecha y hora de inicio (zona): 2026-12-09T01:31:46-03:00
- Ejecutor: Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido
- Entorno: Windows-11-10.0.26300-SP0 / Python 3.14.7 / modo local (run_all.py)
- Navegador y versión: Google Chrome 158.0.8127.108 (controlado por Playwright)
- Viewport: 390x844 (emulado)
- Ejecución n.°: 2 del bloque
- Carpeta de logs: backend/logs/20261209-013140/, backend/logs/20261209-013212/, backend/logs/20261209-013309/
- Nota del plan: ejecución automatizada (suite pruebas-e2e), cambio 1.1 del protocolo

## Preparación
- Estado inicial: EI (`iniciar-windows.bat`, que ejecuta `run_all.py --reset --seed`) + preparación del bloque:
- Salida de `e3 preparar-bloque` (ids DT-…): sin preparación de bloque
- Cuentas usadas (sin claves): admin@dulce.cl
- Condición de las dependencias (activas, detenida X, demora Y ms): todas activas, salvo las órdenes detener/iniciar y la demora registradas en consola-run_all.txt

## Observación
Escribir el resultado observado ANTES de elegir el estado. En Estado dejar una sola palabra: aprobada, fallida, bloqueada o no ejecutada.

### P01 — El catálogo coincide con el backend
- Criterio(s): CA01
- Resultado esperado (protocolo 1.1): S01 responde 200; la cantidad mostrada es igual a `total` de S01; nombres y precios coinciden con S01 y con S18; ningún producto del HTML original queda visible si no viene de S01
- Verificación pedida: V-UI (Carta completa), V-RED (S01 con `X-Request-Id`), V-LOG (ese rid en `gateway.log` e `inventory.log`), V-API (tres productos)
- Resultado observado: ✔ S01 → 200 (rid 97db0ea291a9), total=18 · ✔ la Carta muestra 18 productos; S01 total=18 · ✔ nombres y precios de todas las tarjetas = S01 · ✔ productos [1, 9, 11] (uno por categoría): nombre y precio iguales en S01 y S18 · ✔ el rid de S01 aparece en gateway.log e inventory.log
- X-Request-Id principal: 97db0ea291a9
- Evidencias (E…): E464, E465, E466, E467, E468
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P02 — Producto agotado no se puede agregar
- Criterio(s): CA02
- Resultado esperado (protocolo 1.1): PROD-C aparece "Agotado", con el botón deshabilitado; el carrito no cambia; S01 informa `disponible: false` para PROD-C
- Verificación pedida: V-UI, V-RED (el ítem de PROD-C en S01), V-LOG (rid de la preparación S22)
- Resultado observado: ✔ tarjeta del producto 17: texto "Agotado", botón deshabilitado=True · ✔ al intentar agregarlo, el carrito no cambia · ✔ S01 informa disponible=False para el producto 17
- X-Request-Id principal: 8662dca58007
- Evidencias (E…): E469, E470, E471, E472, E473, E474
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P03 — Inventory demorado o caído y recuperación
- Criterio(s): CA03
- Resultado esperado (protocolo 1.1): a → 504 `TIEMPO_AGOTADO` a los 5 s aproximadamente; b → 502 `SERVICIO_NO_DISPONIBLE`. En ambos casos el mensaje de CA03, sin productos visibles. Tras la recuperación, Reintentar muestra el catálogo
- Verificación pedida: V-UI (mensaje y catálogo recuperado), V-RED (502 o 504 con rid), V-LOG (en a, `inventory.log` con "FALLA CONTROLADA ACTIVA"; en b, la orden `detener` en la consola de `run_all`)
- Resultado observado: ✔ b) inventory detenido: S01 → 502 SERVICIO_NO_DISPONIBLE (rid 2e55ab580a5a) · ✔ b) mensaje "No pudimos cargar los productos.El servicio no está disponible en este" y 0 productos visibles · ✔ b) tras iniciar inventory, Reintentar muestra 18 productos sin recargar la página · ✔ a) inventory con 6000 ms de demora: S01 → 504 TIEMPO_AGOTADO tras 5.8 s (rid d64692f764d7) · ✔ a) mensaje "No pudimos cargar los productos.El servicio tardó demasiado en respond" sin productos · ✔ a) inventory.log de esa sesión registra "FALLA CONTROLADA ACTIVA" · ✔ a) reiniciado sin demora, Reintentar muestra 18 productos sin recargar · Notas: variante a en la sesión 20261209-013212; recuperación en 20261209-013309
- X-Request-Id principal: 2e55ab580a5a
- Evidencias (E…): E475, E476, E477, E478, E479, E480, E481, E482
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

## Vinculación
- Pedido(s) DT-… / pago(s) PAG-…: —

## Seguimiento
- Restricciones de interpretación (qué NO permite concluir): ejecución automatizada: el estado se calculó comparando lo observado con el criterio; las capturas son del navegador controlado (la hora está en el índice de evidencias, no en la imagen)
- Enmascaramientos o recortes realizados: no se guardan cabeceras (cookies) ni cuerpos de login, registro y verificación; código de verificación de P28 enmascarado
- ¿Requiere repetición? Sí/No, por qué: No
