# RUN14 — Bloque B (Sesión) · 390x844 (emulado) · ejecución 2

## Contexto
- Prueba(s): P04, P05, P07
- Criterio(s): CA05, CA06, CA08
- Versión o commit: `e3-ejecucion-2`
- Protocolo: versión 1.1
- Fecha y hora de inicio (zona): 2026-12-09T01:33:48-03:00
- Ejecutor: Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido
- Entorno: Windows-11-10.0.26300-SP0 / Python 3.14.7 / modo local (run_all.py)
- Navegador y versión: Google Chrome 158.0.8127.108 (controlado por Playwright)
- Viewport: 390x844 (emulado)
- Ejecución n.°: 2 del bloque
- Carpeta de logs: backend/logs/20261209-013342/
- Nota del plan: ejecución automatizada (suite pruebas-e2e), cambio 1.1 del protocolo

## Preparación
- Estado inicial: EI (`iniciar-windows.bat`, que ejecuta `run_all.py --reset --seed`) + preparación del bloque:
- Salida de `e3 preparar-bloque` (ids DT-…): sin preparación de bloque
- Cuentas usadas (sin claves): cliente1@ejemplo.cl
- Condición de las dependencias (activas, detenida X, demora Y ms): todas activas, salvo las órdenes detener/iniciar y la demora registradas en consola-run_all.txt

## Observación
Escribir el resultado observado ANTES de elegir el estado. En Estado dejar una sola palabra: aprobada, fallida, bloqueada o no ejecutada.

### P04 — Inicio de sesión y persistencia
- Criterio(s): CA05
- Resultado esperado (protocolo 1.1): S05 200; `document.cookie` no contiene `session_token`; `localStorage` no tiene claves de usuarios ni de sesión con datos de usuario; la barra muestra "María Pérez Soto" antes y después de recargar (S06 200)
- Verificación pedida: V-UI, V-RED (S05 y S06 sin cookies en el export), V-LOG
- Resultado observado: ✔ S05 → 200 (rid e2e9d0007e4a); el panel de la cuenta dice "María Pérez Soto" · ✔ document.cookie no contiene session_token (contiene: "") · ✔ localStorage sin usuarios ni sesión (claves: []) · ✔ tras recargar: S06 → 200; el ícono de cuenta dice "Hola, María Pérez Soto" · Notas: en la evidencia de red no se guardan cabeceras: la cookie (Set-Cookie) no queda registrada
- X-Request-Id principal: e2e9d0007e4a
- Evidencias (E…): E494, E495, E496, E497, E498
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P05 — Clave incorrecta
- Criterio(s): CA06
- Resultado esperado (protocolo 1.1): S05 401 `CREDENCIALES`; mensaje "Correo o contraseña incorrectos"; S06 401
- Verificación pedida: V-UI, V-RED, V-LOG
- Resultado observado: ✔ S05 con clave incorrecta → 401 CREDENCIALES (rid b681c5b09c80) · ✔ mensaje: "Correo o contraseña incorrectos." · ✔ S06 después del intento → 401 (rid 83a46e271c14) · Notas: un solo intento fallido (el quinto bloquearía la cuenta)
- X-Request-Id principal: b681c5b09c80
- Evidencias (E…): E499, E500, E501
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P07 — Cierre de sesión
- Criterio(s): CA08
- Resultado esperado (protocolo 1.1): S07 204; S06 401; la barra muestra "Iniciar sesión"
- Verificación pedida: V-UI, V-RED, V-LOG
- Resultado observado: ✔ S07 → 204 (rid 61b400bb24a3) · ✔ tras recargar: S06 → 401; el ícono vuelve a "Mi cuenta"
- X-Request-Id principal: 61b400bb24a3
- Evidencias (E…): E502, E503, E504
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

## Vinculación
- Pedido(s) DT-… / pago(s) PAG-…: —

## Seguimiento
- Restricciones de interpretación (qué NO permite concluir): ejecución automatizada: el estado se calculó comparando lo observado con el criterio; las capturas son del navegador controlado (la hora está en el índice de evidencias, no en la imagen)
- Enmascaramientos o recortes realizados: no se guardan cabeceras (cookies) ni cuerpos de login, registro y verificación; código de verificación de P28 enmascarado
- ¿Requiere repetición? Sí/No, por qué: No
