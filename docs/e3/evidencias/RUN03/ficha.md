# RUN03 — Bloque B (Sesión) · 1366x768 · ejecución 1

## Contexto
- Prueba(s): P04, P05, P06, P07
- Criterio(s): CA05, CA06, CA07, CA08
- Versión o commit: `e3-ejecucion-1`
- Protocolo: versión 1.0
- Fecha y hora de inicio (zona): 2026-12-08T23:13:48-03:00
- Ejecutor: Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido
- Entorno: Windows-11-10.0.26300-SP0 / Python 3.14.7 / modo local (run_all.py)
- Navegador y versión: Google Chrome 158.0.8127.108 (controlado por Playwright)
- Viewport: 1366x768
- Ejecución n.°: 1 del bloque
- Carpeta de logs: backend/logs/20261208-231342/
- Nota del plan: P06 se ejecuta una sola vez (espera de 16 min)

## Preparación
- Estado inicial: EI (`iniciar-windows.bat`, que ejecuta `run_all.py --reset --seed`) + preparación del bloque:
- Salida de `e3 preparar-bloque` (ids DT-…): sin preparación de bloque
- Cuentas usadas (sin claves): cliente1@ejemplo.cl
- Condición de las dependencias (activas, detenida X, demora Y ms): todas activas, salvo las órdenes detener/iniciar y la demora registradas en consola-run_all.txt

## Observación
Escribir el resultado observado ANTES de elegir el estado. En Estado dejar una sola palabra: aprobada, fallida, bloqueada o no ejecutada.

### P04 — Inicio de sesión y persistencia
- Criterio(s): CA05
- Resultado esperado (protocolo 1.0): S05 200; `document.cookie` no contiene `session_token`; `localStorage` no tiene claves de usuarios ni de sesión con datos de usuario; la barra muestra "María Pérez Soto" antes y después de recargar (S06 200)
- Verificación pedida: V-UI, V-RED (S05 y S06 sin cookies en el export), V-LOG
- Resultado observado: ✔ S05 → 200 (rid 0af48c92dcf8); el panel de la cuenta dice "María Pérez Soto" · ✔ document.cookie no contiene session_token (contiene: "") · ✔ localStorage sin usuarios ni sesión (claves: []) · ✔ tras recargar: S06 → 200; el ícono de cuenta dice "Hola, María Pérez Soto" · Notas: en la evidencia de red no se guardan cabeceras: la cookie (Set-Cookie) no queda registrada
- X-Request-Id principal: 0af48c92dcf8
- Evidencias (E…): E040, E041, E042, E043, E044
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P05 — Clave incorrecta
- Criterio(s): CA06
- Resultado esperado (protocolo 1.0): S05 401 `CREDENCIALES`; mensaje "Correo o contraseña incorrectos"; S06 401
- Verificación pedida: V-UI, V-RED, V-LOG
- Resultado observado: ✔ S05 con clave incorrecta → 401 CREDENCIALES (rid d92a6004a5f2) · ✔ mensaje: "Correo o contraseña incorrectos." · ✔ S06 después del intento → 401 (rid 2ad9e72b76b7) · Notas: un solo intento fallido (el quinto bloquearía la cuenta)
- X-Request-Id principal: d92a6004a5f2
- Evidencias (E…): E045, E046, E047
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P06 — Acción protegida sin sesión y con la sesión vencida
- Criterio(s): CA07
- Resultado esperado (protocolo 1.0): a) el checkout no ofrece confirmar: pide iniciar sesión y conserva el carrito; el `fetch` a S10 recibe 401 `NO_AUTENTICADO`. b) S10 401 `NO_AUTENTICADO`, el mensaje de CA07 y el carrito intacto; ningún pedido nuevo para cliente1 (V-API: S11 como cliente1 después de volver a entrar)
- Verificación pedida: V-UI, V-RED (401 con rid), V-LOG (en b, la hora del login y la del 401 separadas por más de 15 min)
- Resultado observado: ✔ a) el checkout sin sesión pide iniciar sesión (S06 401) y conserva el carrito (1 ítem) · ✔ a) S10 sin sesión (fetch de consola) → 401 NO_AUTENTICADO (rid 3f11a556d358) · ✔ b) confirmar 16.0 min después del login → S10 401 NO_AUTENTICADO (rid c94a3d6ee2a0) · ✔ b) aviso "Tu sesión expiró o no has iniciado sesión. Inicia sesión par"; carrito con 1 ítem · ✔ b) al volver a entrar, cliente1 tiene 0 pedidos (ningún pedido nuevo)
- X-Request-Id principal: c94a3d6ee2a0
- Evidencias (E…): E048, E049, E050, E051, E052, E053
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P07 — Cierre de sesión
- Criterio(s): CA08
- Resultado esperado (protocolo 1.0): S07 204; S06 401; la barra muestra "Iniciar sesión"
- Verificación pedida: V-UI, V-RED, V-LOG
- Resultado observado: ✔ S07 → 204 (rid 7a5db9d8af66) · ✔ tras recargar: S06 → 401; el ícono vuelve a "Mi cuenta"
- X-Request-Id principal: 7a5db9d8af66
- Evidencias (E…): E054, E055, E056
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

## Vinculación
- Pedido(s) DT-… / pago(s) PAG-…: —

## Seguimiento
- Restricciones de interpretación (qué NO permite concluir): ejecución automatizada: el estado se calculó comparando lo observado con el criterio; las capturas son del navegador controlado (la hora está en el índice de evidencias, no en la imagen)
- Enmascaramientos o recortes realizados: no se guardan cabeceras (cookies) ni cuerpos de login, registro y verificación; código de verificación de P28 enmascarado
- ¿Requiere repetición? Sí/No, por qué: No
