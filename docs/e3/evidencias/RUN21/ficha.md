# RUN21 — Bloque F (Transversales y prioridad 2-3) · 1366x768 y 390x844 · ejecución 1

## Contexto
- Prueba(s): P26, P27, P28, P29, P30, P31, P32, P33
- Criterio(s): CA28, CA29, CA30, CA31, CA32, CA33, CA34, CA35
- Versión o commit: `e3-ejecucion-1`
- Protocolo: versión 1.0
- Fecha y hora de inicio (zona): 2026-12-08T23:42:22-03:00
- Ejecutor: Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por el asistente de IA (Claude) desde el PC de Esteban Yanes, a su pedido
- Entorno: Windows-11-10.0.26300-SP0 / Python 3.14.7 / modo local (run_all.py)
- Navegador y versión: Google Chrome 158.0.8127.108 (controlado por Playwright)
- Viewport: 1366x768 y 390x844
- Ejecución n.°: 1 del bloque
- Carpeta de logs: backend/logs/20261208-234215/, backend/logs/20261208-234449/
- Nota del plan: P26 depende de D04 (Docker)

## Preparación
- Estado inicial: EI (`iniciar-windows.bat`, que ejecuta `run_all.py --reset --seed`) + preparación del bloque:
- Salida de `e3 preparar-bloque` (ids DT-…): sin preparación de bloque
- Cuentas usadas (sin claves): admin@dulce.cl, cliente1@ejemplo.cl, despacho@dulce.cl, dueno@dulce.cl
- Condición de las dependencias (activas, detenida X, demora Y ms): todas activas, salvo las órdenes detener/iniciar y la demora registradas en consola-run_all.txt

## Observación
Escribir el resultado observado ANTES de elegir el estado. En Estado dejar una sola palabra: aprobada, fallida, bloqueada o no ejecutada.

### P26 — Secretos desde Vault
- Criterio(s): CA28
- Resultado esperado (protocolo 1.0): el de CA28; la búsqueda de valores no encuentra coincidencias
  - CA28: En modo Docker, cada servicio registra `secreto ref=<x> origen=vault` para los secretos que usa. Ningún valor de secreto aparece en logs, respuestas ni evidencias. Una solicitud directa a un servicio privado sin el secreto interno recibe 403
- Verificación pedida: extracto de logs con las líneas "origen=vault"; resultado de la búsqueda (solo el conteo)
- Resultado observado: modo Docker con Vault (D04): la suite no automatiza `docker compose`; si el equipo tiene Docker, se ejecuta a mano según la ficha; si no, queda bloqueada y RI05 no se declara demostrado
- X-Request-Id principal: —
- Evidencias (E…): —
- Estado: bloqueada
- Motivo (si no aprobó): modo Docker con Vault (D04): la suite no automatiza `docker compose`; si el equipo tiene Docker, se ejecuta a mano según la ficha; si no, queda bloqueada y RI05 no se declara demostrado
- Incidencia (si aplica, INCnn): 

### P27 — Revisión responsiva de todas las páginas
- Criterio(s): CA29
- Resultado esperado (protocolo 1.0): el de CA29
  - CA29: En 1366×768 y en 390×844 (emulado), las 9 páginas y las pantallas nuevas no tienen desplazamiento horizontal; menús, botones y formularios se pueden usar; los mensajes de error se leen sin superponerse
- Verificación pedida: V-UI por página y viewport
- Resultado observado: ✔ 1366x768: el modal de acceso se abre y se puede usar · ✔ 1366x768: el error de validación del checkout se ve junto al campo, sin desborde · ✔ 390x844: el menú ☰ se abre · ✔ 390x844: el modal de acceso se abre y se puede usar · ✔ 390x844: el error de validación del checkout se ve junto al campo, sin desborde · ✔ sin desplazamiento horizontal en las 34 vistas (17 páginas × 2 tamaños) · Notas: revisión automática del ancho (scrollWidth vs clientWidth); la legibilidad se confirma mirando las capturas
- X-Request-Id principal: —
- Evidencias (E…): E189, E190, E191, E192, E193, E194, E195, E196, E197, E198, E199, E200, E201, E202, E203, E204, E205, E206, E207, E208, E209, E210, E211, E212, E213, E214, E215, E216, E217, E218, E219, E220, E221, E222, E223, E224, E225, E226, E227
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P28 — Registro y verificación de correo
- Criterio(s): CA30
- Resultado esperado (protocolo 1.0): a) el campo RUN queda marcado y no se envía S03 (pestaña Red); además, en la consola: `fetch('/api/v1/auth/register',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({run:'12345678-9'})}).then(r=>r.json())` devuelve 400 (`VALIDACION` o `RUN_INVALIDO`); b) 201; c) 200; d) 200; e) 409
- Verificación pedida: V-UI, V-RED (sin la clave), V-OUT (el código se tapa en la captura), V-LOG
- Resultado observado: ✔ a) RUN 12345678-9: el campo queda marcado y no se envía S03 (0 solicitudes) · ✔ a) S03 desde la consola → 400 VALIDACION (rid 0558a9183b37) · ✔ b) S03 → 201 (rid 49beec5568b8); pasa a la verificación de correo · ✔ c) el código llegó a data/outbox (1796784255181210000-nuevo.e3@ejemplo.cl.txt) · ✔ c) S04 → 200 · ✔ d) iniciar sesión con la cuenta nueva → S05 200 · ✔ e) registrar el mismo correo otra vez → S03 409; mensaje "El RUN o el correo ya están registrados (código de seguimien" · ✔ e) V-DB: 1 cliente con ese correo · Notas: la clave nueva se generó al azar y no se guardó; el código de verificación se enmascaró en la evidencia
- X-Request-Id principal: 49beec5568b8
- Evidencias (E…): E228, E229, E230, E231, E232, E233
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P29 — Anulación
- Criterio(s): CA31
- Resultado esperado (protocolo 1.0): el de CA31; V-API muestra el stock repuesto
  - CA31: Anular un pedido `PAGADO` con un motivo de al menos 5 caracteres lo deja `ANULADO`, repone el stock y marca `reembolsoPendiente`. Anular uno `EN_PREPARACION` recibe 409 `NO_ANULABLE`
- Verificación pedida: V-UI, V-RED, V-API + V-DB
- Resultado observado: ✔ anular DT-5B1926D1 (pagado) → S13 201; S12 ANULADO; la tarjeta dice "Anulado" · ✔ motivo guardado; reembolsoPendiente=1 · ✔ stock de PROD-A 18 → 19 (repuesto) · ✔ DT-23717B94 en preparación: sin botón Anular; por API → 409 NO_ANULABLE
- X-Request-Id principal: 77aa6289296e
- Evidencias (E…): E234, E235, E236, E237, E238, E239
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P30 — Mi perfil
- Criterio(s): CA32
- Resultado esperado (protocolo 1.0): S09 200; el teléfono se mantiene; RUN y correo aparecen solo como lectura
- Verificación pedida: V-UI, V-RED, V-LOG
- Resultado observado: ✔ Guardar → S09 200 (rid bdb0f2d9a6d7) · ✔ al recargar, el teléfono es +56933334444 · ✔ RUN y correo se muestran como solo lectura
- X-Request-Id principal: bdb0f2d9a6d7
- Evidencias (E…): E240, E241, E242, E243
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P31 — Disponibilidad desde el panel de productos
- Criterio(s): CA33
- Resultado esperado (protocolo 1.0): S22 200; PROD-C aparece "Agotado"
- Verificación pedida: V-UI (ambas pantallas), V-RED, V-API
- Resultado observado: ✔ desmarcar "Disponible" y guardar → S22 200 (rid a01671f8737b); el panel muestra "Agotado" · ✔ la Carta, sin sesión, muestra el producto "Agotado"
- X-Request-Id principal: a01671f8737b
- Evidencias (E…): E244, E245, E246, E247, E248
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P32 — Reporte de ventas
- Criterio(s): CA34
- Resultado esperado (protocolo 1.0): el total del día = suma de los totales de los tres pedidos (V-API); el rango invertido da 400 `RANGO_INVALIDO`. Se anota la duración de S34 que dejan los logs (dato del ADR, §1)
- Verificación pedida: V-UI, V-RED, V-LOG, V-API
- Resultado observado: ✔ dueña, reporte por día: S34 200 (rid 9e2abf690d4e); total $29.300 = 18900 + 5000 + 5400 = $29.300 · ✔ desde posterior a hasta → S34 400 RANGO_INVALIDO; mensaje "El rango debe ser válido y no superar 366 días (código de se" · Notas: duración de S34 en el gateway: 11 ms (dato para el ADR); P32 se ejecutó tras volver a EI en la sesión 20261208-234449
- X-Request-Id principal: 9e2abf690d4e
- Evidencias (E…): E249, E250, E251, E252, E253
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

### P33 — Mantenedores por API
- Criterio(s): CA35
- Resultado esperado (protocolo 1.0): la prueba pasa: un cliente que llama a una ruta de administración recibe 403
- Verificación pedida: reporte de pytest
- Resultado observado: ✔ pytest: ======================== 1 passed, 1 warning in 0.52s ========================= · Notas: CA35 queda parcial: la creación por S24 y S28 no tiene prueba automatizada (declarado en E2)
- X-Request-Id principal: —
- Evidencias (E…): E254
- Estado: aprobada
- Motivo (si no aprobó): —
- Incidencia (si aplica, INCnn): 

## Vinculación
- Pedido(s) DT-… / pago(s) PAG-…: —

## Seguimiento
- Restricciones de interpretación (qué NO permite concluir): ejecución automatizada: el estado se calculó comparando lo observado con el criterio; las capturas son del navegador controlado (la hora está en el índice de evidencias, no en la imagen)
- Enmascaramientos o recortes realizados: no se guardan cabeceras (cookies) ni cuerpos de login, registro y verificación; código de verificación de P28 enmascarado
- ¿Requiere repetición? Sí/No, por qué: Sí, las pruebas bloqueadas por error de la suite
