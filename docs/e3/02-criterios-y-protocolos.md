# Etapa 2 — Criterios de aceptación y protocolos de prueba

**Versión del protocolo: 1.1** · 1.0 congelada: 2026-12-08 · 1.1: 2026-12-09, cambia solo el modo de la ejecución 2 (§9); ningún criterio cambió · Revisión entre integrantes: hecha el 2026-12-09 (§9)

Este documento fija, **antes de ejecutar**, qué resultado permite aceptar cada integración y cómo se medirá. Pasa a la versión **1.0** cuando se cumplan tres condiciones: (1) la revisión cruzada entre integrantes (§9), (2) la confirmación de D01, que fija los identificadores de los productos de prueba (§3.2) — **cumplida el 2026-12-08**, y (3) el resultado de la verificación del incremento I00 en Windows. Desde la 1.0, todo cambio se registra en §9 con su motivo y las pruebas que deben repetirse.

Muchos criterios describen pantallas que todavía no existen (checkout, pago, Mis pedidos, panel de despacho). Es intencional: la pauta pide definir los criterios antes de integrar, y estos criterios son también la especificación de los incrementos I01–I05.

## 1. Requisitos en alcance

Se conservan los requisitos funcionales de la Evaluación 2 (`RF01`–`RF11`). La consigna de la Evaluación 3 agrega exigencias de integración que no estaban en esa lista; se registran como `RI01`–`RI06` para poder trazarlas y contarlas en los indicadores.

| ID | Requisito | Origen | Prioridad (D02) |
|---|---|---|---|
| RF01 | Armar un pedido con productos disponibles | Informe E2 §0.4 (F1 del caso) | 1 |
| RF02 | Preparar la orden solo después de confirmar el pago | Informe E2 (F2) | 1 |
| RF03 | Anular la compra indicando motivo | Informe E2 (F3) | 2 |
| RF04 | Venta de pedidos de clientes registrados en caja virtual | Informe E2 (F4) | 1 |
| RF05 | Registro de clientes por web o por administrador, con validación real del correo | Informe E2 (F5, F6, F11) | 2 |
| RF06 | Consultar y actualizar la disponibilidad de productos | Informe E2 (F7) | 1 (consulta) · 2 (actualización) |
| RF07 | Boleta digital por venta enviada al correo del cliente | Informe E2 (F8) | 1 |
| RF08 | Reporte de ventas por período para el dueño | Informe E2 (F9) | 2 |
| RF09 | Mantenedores de productos, usuarios y clientes | Informe E2 (F10) | 2 (productos) · 3 (usuarios, clientes) |
| RF10 | Autenticación y acceso según perfil | Informe E2 (F12) | 1 |
| RF11 | Órdenes de despacho para cocina en orden de llegada | Informe E2 (F13) | 1 |
| RI01 | Las pantallas operan con los servicios reales a través del API Gateway, sin datos locales que sustituyan respuestas del backend | Consigna E3 | 1 |
| RI02 | Identidad y permisos se respetan de extremo a extremo: sin sesión, sesión expirada, rol sin permiso y recurso ajeno se rechazan sin modificar datos | Consigna E3, cobertura mínima | 1 |
| RI03 | Ante una dependencia privada indisponible o demorada, la interfaz informa de forma comprensible, no deja estados inconsistentes y se recupera | Consigna E3, cobertura mínima | 1 |
| RI04 | GraphQL agrega al menos dos subsistemas en una pantalla real, respeta la autorización de campos y recursos, trata errores parciales y rechaza consultas que exceden el límite | Consigna E3, Etapa 3 | 1 |
| RI05 | Los componentes obtienen sus secretos del administrador de secretos sin exponer sus valores | Consigna E3, Etapa 3 paso 4 | 1 |
| RI06 | Los recorridos críticos funcionan en escritorio y móvil contra el mismo backend | Consigna E3, cobertura mínima | 1 |

**Servicios condicionales.** Analítica y gRPC no aplican (D06, ADR-001); no tienen criterios ni pruebas y no entran en el denominador de los indicadores.

**Rendimiento.** No se evaluará rendimiento ni carga. No hay umbral, muestra ni entorno representativo que lo justifique, así que el informe no tendrá conclusiones de rendimiento. Se registrará un solo dato de tiempo: la duración de S34 que dejan los logs en P32. Sirve para el criterio de revisión del ADR-001 (S34 bajo 5 s) y no se generalizará. Los 504 por demora controlada (P03) prueban el manejo del error, no el rendimiento.

## 2. Criterios de aceptación

Cada criterio describe tres cosas observables: lo que muestra la **interfaz**, el **contrato** (ruta, código y forma de la respuesta) y el **efecto permitido sobre los datos**. Los mensajes de la interfaz que aparecen entre comillas son el texto mínimo que se espera. Puede variar la redacción, pero no el sentido.

| CA | Req. | Flujo | Criterio |
|---|---|---|---|
| CA01 | RF01, RF06, RI01 | F01 | Al abrir la Carta, la interfaz muestra los mismos productos activos que devuelve S01 (`GET /api/v1/products`, 200, `items[]`): misma cantidad, nombres y precios, agrupados por categoría. No se usan productos escritos en el HTML. No se modifica ningún dato |
| CA02 | RF06 | F01 | Un producto con `disponible: false` en S01 se muestra como "Agotado" y su botón Agregar está deshabilitado; no puede llegar al carrito |
| CA03 | RI03 | F01 | Si S01 responde 502, 503 o 504, la Carta muestra "No pudimos cargar los productos" con un botón Reintentar, sin mostrar productos ni precios. Con inventory restablecido, Reintentar carga el catálogo sin recargar la página |
| CA04 | RF01 | F02 | Una búsqueda sin coincidencias muestra "No encontramos productos" y no deja la página vacía sin explicación |
| CA05 | RF10, RI01 | F04 | Con credenciales válidas, S05 responde 200 y deja una cookie `session_token` HttpOnly (no aparece en `document.cookie`). La barra muestra el nombre que devuelve S06 y lo conserva al recargar. `localStorage` no contiene usuarios ni contraseñas |
| CA06 | RF10 | F04 | Con una clave incorrecta, S05 responde 401 `CREDENCIALES` y la interfaz muestra "Correo o contraseña incorrectos", sin indicar cuál de los dos falló. No queda sesión: S06 responde 401 |
| CA07 | RI02 | F04 | Una acción protegida sin sesión o con la sesión vencida (más de 15 min desde el login) recibe 401 `NO_AUTENTICADO`. La interfaz muestra "Tu sesión expiró o no has iniciado sesión", ofrece iniciar sesión y conserva el carrito. Ningún dato cambia |
| CA08 | RF10 | F04 | Cerrar sesión llama a S07 (204). Después, S06 responde 401 y la barra vuelve a "Iniciar sesión" |
| CA09 | RF01, RI01 | F06 | Con PROD-A ×2 y despacho a Providencia, S10 responde 201 con `id` `DT-XXXXXXXX`, `estado` `PENDIENTE_PAGO` y `total` = 2 × el precio del servidor. La interfaz muestra ese id y ese total. En inventory, `reservado` de PROD-A sube en 2 y `stock` no cambia |
| CA10 | RF01 | F06 | Despacho a una comuna fuera de cobertura → 422 `FUERA_COBERTURA`. Una cantidad mayor al stock libre → 409 `SIN_STOCK`. En ambos casos la interfaz muestra el mensaje del servidor, el carrito se conserva y **no** se crea pedido ni reserva: S11 no muestra un pedido nuevo y `reservado` no cambia |
| CA11 | RF02, RF04, RF07, RI01 | F07 | "Pagar" llama a S14 (201, `estado` `INICIADO`) y lleva a `pago.html`, la página del proveedor de prueba, que se identifica como tal. "Aprobar" llama a S16b (200). Resultado: S12 da `PAGADO` con `pagadoEn`; PROD-A baja `stock` en 2 y `reservado` en 2; hay exactamente 1 venta en `CAJA-VIRTUAL-01` y 1 boleta; S17 devuelve la boleta con el total; hay 1 correo con la boleta en `data/outbox`. La interfaz muestra "Pago aprobado" y un enlace a la boleta |
| CA12 | RF02 | F07 | "Rechazar" en el proveedor de prueba deja el pago en `RECHAZADO` (S15). El pedido sigue en `PENDIENTE_PAGO`, la reserva se mantiene y el stock no cambia. La interfaz muestra "El pago fue rechazado" y permite volver a intentarlo |
| CA13 | RF02, RF04 | F07, F16 | Repetir el inicio del pago con la misma `Idempotency-Key` (doble clic en Pagar, o volver atrás y pagar otra vez en el mismo intento) devuelve el mismo `pagoId`. Repetir la aprobación devuelve `duplicado: true`. Al final hay 1 evento aplicado, 1 venta y 1 boleta, y el stock se descontó una sola vez |
| CA14 | RF01 | F06 | Un doble clic en "Confirmar pedido" crea un solo pedido: el botón queda deshabilitado mientras espera la respuesta y S11 muestra un único pedido nuevo |
| CA15 | RF01, RI01 | F07 | El pedido pagado muestra el mismo estado y total al recargar la página y en una sesión nueva (cerrar sesión, volver a entrar o usar una ventana privada) |
| CA16 | RI03 | F07 | Con payments detenido, "Pagar" recibe 502 `SERVICIO_NO_DISPONIBLE` y la interfaz muestra "El servicio de pagos no está disponible. Tu pedido quedó pendiente y puedes pagarlo más tarde desde Mis pedidos". El pedido queda en `PENDIENTE_PAGO` con su reserva. Con payments restablecido, pagar desde Mis pedidos cumple CA11 |
| CA17 | RF02 | F16 | Un aviso del proveedor con firma inválida recibe 401 `FIRMA_INVALIDA`; con firma válida pero monto distinto, 422 `MONTO_NO_COINCIDE`. En ambos casos el pedido no cambia de estado |
| CA18 | RI04, RF07 | F08 | Mis pedidos obtiene, con una sola consulta G01 `miHistorial`, el id, estado, total, ítems con descripción (inventory) y estado del pago (payments) de cada pedido. Esos valores coinciden con S12 y S15 del mismo pedido |
| CA19 | RI02, RI04 | F08 | Con la sesión de cliente2, `resumenPedido(id)` sobre un pedido de cliente1 devuelve `null`, sin ningún dato del pedido, y S12 responde 404. La interfaz muestra "Pedido no encontrado" |
| CA20 | RI04 | F08, F10 | El campo `cliente` de `resumenPedido` es `null` para el rol cliente y trae nombre y teléfono para el rol despacho |
| CA21 | RI03, RI04 | F08 | Con payments detenido, Mis pedidos sigue mostrando los pedidos y sus ítems y muestra el aviso "Estado de pago no disponible" (desde `advertencias`), sin presentar el pago como aprobado ni como pendiente |
| CA22 | RI04 | F08 | Una consulta que excede el límite configurado (profundidad máxima 4) se rechaza con `errors` y sin `data`, y orders no registra ninguna llamada para esa consulta |
| CA23 | RI02 | F08 | G01 sin sesión responde 401 en el gateway; la interfaz lleva a iniciar sesión |
| CA24 | RF11 | F10 | El panel de despacho lista los pedidos `PAGADO` ordenados por `pagadoEn` ascendente (S31 con `orden=llegada`), con nombre y teléfono del cliente |
| CA25 | RF11, RF02 | F10 | "Avanzar" sobre un pedido `PAGADO` llama a S32 (200) y lo deja en `EN_PREPARACION`; el cliente ve ese estado en Mis pedidos. La orden de despacho (S33) responde 200 |
| CA26 | RF02, RF11 | F10 | El salto `PAGADO → LISTO` recibe 409 `TRANSICION_INVALIDA` sin cambiar el estado. La orden de despacho de un pedido `PENDIENTE_PAGO` recibe 409 `NO_PAGADO` |
| CA27 | RI02 | F10 | cliente1 en el panel de despacho: S31 responde 403 `SIN_PERMISO` y la interfaz muestra "No tienes permiso para ver esta página" sin listar pedidos. S32 con sesión de cliente responde 403 y el estado no cambia |
| CA28 | RI05 | Todos | En modo Docker, cada servicio registra `secreto ref=<x> origen=vault` para los secretos que usa. Ningún valor de secreto aparece en logs, respuestas ni evidencias. Una solicitud directa a un servicio privado sin el secreto interno recibe 403 |
| CA29 | RI06 | Todos | En 1366×768 y en 390×844 (emulado), las 9 páginas y las pantallas nuevas no tienen desplazamiento horizontal; menús, botones y formularios se pueden usar; los mensajes de error se leen sin superponerse |
| CA30 | RF05 | F03 | Un registro válido (S03, 201) lleva a la pantalla de verificación; el código llega a `data/outbox`; S04 (200) activa la cuenta y permite iniciar sesión. Un RUN inválido se marca junto al campo sin enviar la solicitud, y si llega al servidor este responde 400 `RUN_INVALIDO`; un correo ya registrado → 409 sin crear otra cuenta |
| CA31 | RF03 | F09 | Anular un pedido `PAGADO` con un motivo de al menos 5 caracteres lo deja `ANULADO`, repone el stock y marca `reembolsoPendiente`. Anular uno `EN_PREPARACION` recibe 409 `NO_ANULABLE` |
| CA32 | RF05 | F11 | Los datos de contacto editados en Mi perfil (S09) se conservan al recargar; RUN y correo no son editables |
| CA33 | RF06, RF09 | F12 | Marcar un producto como no disponible en el panel de productos (S22, 200) hace que la Carta lo muestre "Agotado" (CA02) al recargar |
| CA34 | RF08 | F15 | El reporte por día de un rango devuelve totales iguales a la suma de las ventas `PAGADO` del período. Un rango invertido → 400 `RANGO_INVALIDO` |
| CA35 | RF09 | F13, F14 | Por API, el admin crea un usuario interno (S28) y un cliente (S24); un cliente que lo intenta recibe 403 |

## 3. Condiciones comunes

### 3.1 Estado inicial controlado (EI)

Todas las pruebas parten de **EI**: la versión etiquetada que indique la ejecución, `backend/.env` generado con `gen_env.py` y el comando `python scripts/run_all.py --reset --seed`. Eso deja `data/` vacío, el catálogo cargado desde `seed/productos.json` con stock 20 por producto y las cinco cuentas de prueba. La carpeta `logs/AAAAMMDD-HHMMSS/` de esa sesión pertenece a la ejecución.

Las pruebas se ejecutan **por bloques** (§6). Cada bloque parte de EI; dentro de un bloque las pruebas se corren en el orden indicado.

### 3.2 Datos de prueba

Datos ficticios. Las contraseñas no se escriben: todas las cuentas usan `DEMO_PASSWORD` de `backend/.env`.

| Dato | Valor |
|---|---|
| cliente1 | `cliente1@ejemplo.cl` (María Pérez Soto, Providencia) |
| cliente2 | `cliente2@ejemplo.cl` (Juan Rojas Díaz) |
| despacho, admin, dueño | `despacho@dulce.cl`, `admin@dulce.cl`, `dueno@dulce.cl` |
| PROD-A | id 1, Torta tres leches, $18.900, stock 20 |
| PROD-B | id 9, Brownie con nueces, $2.500; la preparación lo deja con stock 2: `e3_verificar.py preparar-stock 9 2` |
| PROD-C | id 17, Galletas chips de chocolate, $1.800; la preparación lo deja no disponible: `e3_verificar.py preparar-stock 17 20 --no-disponible` |
| Dirección | `Av. Siempre Viva 742` |
| Comuna dentro de cobertura | `Providencia` |
| Comuna fuera de cobertura | `Puente Alto` |
| Motivo de anulación | `Cliente cambió de opinión` |
| Registro nuevo (P28) | RUN `7654321-6`, correo `nuevo.e3@ejemplo.cl`, resto de campos en la ficha |
| RUN inválido (P28) | `12345678-9` |

### 3.3 Verificación independiente de los datos

La pantalla que ejecuta una acción no basta para comprobarla (Etapa 2, paso 4). Cada prueba indica cuál de estas fuentes usa:

| Fuente | Cómo se obtiene | Qué comprueba |
|---|---|---|
| **V-API** | `python scripts/e3_verificar.py pedido <id>` o `producto <id…>`: consulta S12, S15 y S18 como admin a través del gateway | Estado, total, ítems, pago, stock y reservado desde una cuenta distinta a la que actuó |
| **V-DB** | La misma salida de `e3_verificar.py pedido`: lee `orders.db` y `payments.db` en modo solo lectura | Que haya exactamente una venta, una boleta, un evento y la cantidad esperada de pagos |
| **V-LOG** | Buscar el `X-Request-Id` de la respuesta en `logs/<sesión>/*.log` | Que la acción pasó por el gateway y llegó a los servicios esperados, con el código esperado |
| **V-RED** | DevTools → Red: solicitud y respuesta (ruta, código, cuerpo, cabecera `X-Request-Id`), exportada sin cookies | El contrato |
| **V-UI** | Captura de pantalla con el viewport y la hora visibles | Lo que vio el usuario |
| **V-OUT** | Archivo del pedido en `data/outbox` (doble de prueba del correo); `e3_verificar.py pedido` lo lista | Que se generó el correo esperado |

**Enlace de la cadena.** El `X-Request-Id` de la respuesta, el id del pedido (`DT-…`) y el del pago (`PAG-…`) conectan la captura, la solicitud, la línea de log y la lectura de persistencia de **la misma** ejecución. No se mezclan fuentes de ejecuciones distintas.

**Protección.** Los exports de red se guardan sin cookies ni la cabecera `Set-Cookie`: se copia la solicitud y la respuesta, no el HAR completo. Si hay que enmascarar algo, se anota en la ficha de la ejecución.

### 3.4 Clasificación del resultado

Aprobada, fallida, bloqueada o no ejecutada (Etapa 4). Un rechazo previsto (403, 404, 409, 422) **aprueba** si ocurre como dice el criterio. Se anota el resultado observado **antes** de clasificar.

## 4. Escenarios de los recorridos críticos y por qué representan riesgos del caso

| Recorrido | Escenario exitoso | Rechazo o fallo | Límite o recuperación | Por qué estos escenarios |
|---|---|---|---|---|
| RC1 Catálogo (lectura) | P01 | P03 (inventory demorado o caído) | P02 (producto agotado) | Si la vitrina muestra precios o disponibilidad que el backend no respalda, el cliente arma pedidos que luego se rechazan o se cobran distinto. Es el problema A02 de la línea base |
| RC2 Compra y pago (cambio persistente) | P08 + P11 | P09 (fuera de cobertura), P12 (pago rechazado), P15 (payments caído) | P10 (stock insuficiente), P13 (pago repetido), P14 (doble envío) | Es la única operación que mueve dinero y stock. Los riesgos del negocio son cobrar dos veces, vender sin stock o perder un pago aprobado |
| RC3 Mis pedidos (acceso protegido + GraphQL) | P17 | P18 (pedido ajeno), P21 (sin sesión) | P19 (payments caído), P20 (consulta sobre el límite), P22 (campo restringido) | Expone pedidos con dirección de entrega. Mostrar datos ajenos o un pago incompleto como si estuviera completo afecta la privacidad y la confianza |
| RC4 Despacho (rol interno) | P23 | P24 (cliente sin permiso) | P25 (transición inválida, orden sin pago) | Preparar un pedido no pagado o saltarse estados rompe RF02 y RF11; un cliente con acceso al panel vería datos de contacto de otros |

## 5. Fichas de prueba

Formato de cada ficha: **Identificación**, **Precondiciones**, **Procedimiento**, **Resultado esperado**, **Verificación** y **Restauración**. El resultado observado no va aquí: se registra en cada ejecución (RUN).

**Mensajes.** Un mensaje entre comillas en un resultado esperado se comprueba por contenido: la pantalla puede agregar puntuación final o el código de seguimiento (`X-Request-Id`) sin que la prueba falle. Lo que no puede cambiar es el sentido del mensaje.

**Modo de ejecución (desde 0.5).** La ejecución 1 (RUN01–RUN10 y RUN21) la hace la suite automatizada [`pruebas-e2e`](../../pruebas-e2e/README.md) en el PC de un integrante, con Chrome o Edge reales controlados por Playwright y lanzada por ese integrante. La ejecución 2 (RUN11–RUN20) la hace otro integrante a mano, en su propio PC, siguiendo el [guion](guion-ejecucion.md). Las fichas son las mismas en ambos casos. **Desde 1.1**, también la ejecución 2 (RUN11–RUN20) la hace la suite, sobre la versión corregida y desde el estado inicial, en lugar de hacerse a mano (ver §9).

En las precondiciones, "versión" es siempre la etiqueta o commit que declare la RUN, y "entorno" es Windows con `run_all.py` en modo local, salvo P26 (Docker). Todas las pruebas de prioridad 1 se ejecutan en escritorio (1366×768) y en móvil emulado (390×844), en dos ejecuciones independientes desde EI.

### Bloque A — RC1 Catálogo

**P01 — El catálogo coincide con el backend**
- Identificación: F01 · RF01, RF06, RI01 · CA01 · RC1 éxito
- Precondiciones: EI; sin sesión; todos los servicios activos
- Procedimiento: 1) Abrir DevTools → Red. 2) Abrir `http://localhost:8000/pide-aqui.html`. 3) Contar los productos mostrados y anotar nombre y precio de tres de ellos, uno por categoría. 4) Ejecutar `e3_verificar.py producto <ids de esos tres>`
- Resultado esperado: S01 responde 200; la cantidad mostrada es igual a `total` de S01; nombres y precios coinciden con S01 y con S18; ningún producto del HTML original queda visible si no viene de S01
- Verificación: V-UI (Carta completa), V-RED (S01 con `X-Request-Id`), V-LOG (ese rid en `gateway.log` e `inventory.log`), V-API (tres productos)
- Restauración: ninguna (solo lectura)

**P02 — Producto agotado no se puede agregar**
- Identificación: F01 · RF06 · CA02 · RC1 límite
- Precondiciones: EI; `e3_verificar.py preparar-stock 17 20 --no-disponible`
- Procedimiento: 1) Abrir la Carta. 2) Ubicar PROD-C. 3) Intentar agregarlo
- Resultado esperado: PROD-C aparece "Agotado", con el botón deshabilitado; el carrito no cambia; S01 informa `disponible: false` para PROD-C
- Verificación: V-UI, V-RED (el ítem de PROD-C en S01), V-LOG (rid de la preparación S22)
- Restauración: `e3_verificar.py preparar-stock 17 20`

**P03 — Inventory demorado o caído y recuperación**
- Identificación: F01 · RI03 · CA03 · RC1 fallo
- Precondiciones: EI. Variante a: `run_all.py --reset --seed --demorar inventory=6000`. Variante b: EI normal y luego `detener inventory` en la consola de `run_all.py`
- Procedimiento: 1) Abrir la Carta. 2) Observar el mensaje. 3) a: salir y reiniciar sin demora / b: `iniciar inventory`. 4) Pulsar Reintentar
- Resultado esperado: a → 504 `TIEMPO_AGOTADO` a los 5 s aproximadamente; b → 502 `SERVICIO_NO_DISPONIBLE`. En ambos casos el mensaje de CA03, sin productos visibles. Tras la recuperación, Reintentar muestra el catálogo
- Verificación: V-UI (mensaje y catálogo recuperado), V-RED (502 o 504 con rid), V-LOG (en a, `inventory.log` con "FALLA CONTROLADA ACTIVA"; en b, la orden `detener` en la consola de `run_all`)
- Restauración: EI

**P34 — Búsqueda sin resultados** (prioridad 2)
- Identificación: F02 · RF01 · CA04
- Precondiciones: EI
- Procedimiento: escribir `zzzz` en el buscador de la Carta
- Resultado esperado: "No encontramos productos"
- Verificación: V-UI
- Restauración: ninguna

### Bloque B — Sesión (parte de RC2–RC4)

**P04 — Inicio de sesión y persistencia**
- Identificación: F04 · RF10, RI01 · CA05
- Precondiciones: EI; sin sesión
- Procedimiento: 1) Iniciar sesión como cliente1. 2) En la consola: `document.cookie` y `Object.keys(localStorage)`. 3) Recargar la página
- Resultado esperado: S05 200; `document.cookie` no contiene `session_token`; `localStorage` no tiene claves de usuarios ni de sesión con datos de usuario; la barra muestra "María Pérez Soto" antes y después de recargar (S06 200)
- Verificación: V-UI, V-RED (S05 y S06 sin cookies en el export), V-LOG
- Restauración: cerrar sesión

**P05 — Clave incorrecta**
- Identificación: F04 · RF10 · CA06
- Precondiciones: EI; sin sesión
- Procedimiento: iniciar sesión como cliente1 con la clave `incorrecta-123`
- Resultado esperado: S05 401 `CREDENCIALES`; mensaje "Correo o contraseña incorrectos"; S06 401
- Verificación: V-UI, V-RED, V-LOG
- Restauración: ninguna. No repetir más de 4 veces seguidas: el quinto fallo bloquea la cuenta 5 minutos y los intentos siguientes reciben 429 `BLOQUEADO`, incluso con la clave correcta

**P06 — Acción protegida sin sesión y con la sesión vencida**
- Identificación: F04 · RI02 · CA07
- Precondiciones: EI; carrito con PROD-A ×1
- Procedimiento: a) Sin sesión, ir al checkout; luego, en la consola: `fetch('/api/v1/orders',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({tipoEntrega:'retiro',items:[{productoId:1,cantidad:1}]})}).then(r=>r.json()).then(console.log)`. b) Iniciar sesión como cliente1, abrir el checkout, anotar la hora, esperar 16 minutos sin cerrar sesión y confirmar el pedido
- Resultado esperado: a) el checkout no ofrece confirmar: pide iniciar sesión y conserva el carrito; el `fetch` a S10 recibe 401 `NO_AUTENTICADO`. b) S10 401 `NO_AUTENTICADO`, el mensaje de CA07 y el carrito intacto; ningún pedido nuevo para cliente1 (V-API: S11 como cliente1 después de volver a entrar)
- Verificación: V-UI, V-RED (401 con rid), V-LOG (en b, la hora del login y la del 401 separadas por más de 15 min)
- Restauración: ninguna

**P07 — Cierre de sesión**
- Identificación: F04 · RF10 · CA08
- Precondiciones: sesión de cliente1
- Procedimiento: cerrar sesión; recargar
- Resultado esperado: S07 204; S06 401; la barra muestra "Iniciar sesión"
- Verificación: V-UI, V-RED, V-LOG
- Restauración: ninguna

### Bloque C — RC2 Compra y pago

Orden: P09 → P10 → P08 → P14 → P11 → P13 → P12 → P15 → P16. Preparación al inicio del bloque: `preparar-stock 9 2`.

**P09 — Comuna fuera de cobertura**
- Identificación: F06 · RF01 · CA10 · RC2 rechazo
- Precondiciones: EI + preparación; sesión de cliente1; carrito con PROD-A ×2; anotar `producto 1`
- Procedimiento: checkout → despacho → `Av. Siempre Viva 742`, `Puente Alto` → Confirmar
- Resultado esperado: 422 `FUERA_COBERTURA`; mensaje junto a la comuna; el carrito sigue igual; `reservado` de PROD-A sin cambio; S11 sin pedidos nuevos
- Verificación: V-UI, V-RED, V-LOG, V-API (producto antes y después)
- Restauración: ninguna (no hubo efecto)

**P10 — Cantidad mayor al stock**
- Identificación: F06 · RF01 · CA10 · RC2 límite
- Precondiciones: las de P09; carrito con PROD-B ×3 (stock 2)
- Procedimiento: checkout → despacho a Providencia → Confirmar
- Resultado esperado: 409 `SIN_STOCK`; mensaje que identifica el producto; `reservado` de PROD-B sigue en 0; sin pedido nuevo
- Verificación: V-UI, V-RED, V-LOG, V-API
- Restauración: vaciar el carrito

**P08 — Confirmar pedido**
- Identificación: F06 · RF01, RI01 · CA09 · RC2 éxito (parte 1)
- Precondiciones: sesión de cliente1; carrito con PROD-A ×2
- Procedimiento: checkout → despacho → `Av. Siempre Viva 742`, `Providencia` → Confirmar; anotar el `DT-…` mostrado
- Resultado esperado: S10 201 con `PENDIENTE_PAGO` y total = 2 × el precio de S01; la interfaz muestra id y total; `reservado` de PROD-A +2 y `stock` sin cambio
- Verificación: V-UI, V-RED, V-LOG (el mismo rid en gateway, orders e inventory `POST /reservations`), V-API (`pedido DT-…` y `producto 1`)
- Restauración: continúa en P11

**P14 — Doble envío del pedido**
- Identificación: F06 · RF01 · CA14 · RC2 límite
- Precondiciones: sesión de cliente1; carrito con PROD-A ×1
- Procedimiento: en el checkout, doble clic rápido en Confirmar
- Resultado esperado: un solo S10 en la pestaña Red (o un segundo bloqueado por el botón deshabilitado); S11 muestra un único pedido nuevo
- Verificación: V-UI, V-RED, V-API (S11 como cliente1)
- Restauración: anular ese pedido o dejarlo (se registra en la RUN)
- Nota: el backend no tiene idempotencia en S10 (A13). Esta prueba mide la protección de la interfaz, no la del servidor; la conclusión debe decirlo

**P11 — Pago aprobado, boleta y persistencia**
- Identificación: F07 · RF02, RF04, RF07, RI01 · CA11, CA15 · RC2 éxito (parte 2)
- Precondiciones: el pedido de P08 en `PENDIENTE_PAGO`
- Procedimiento: 1) Pagar (botón "Pagar" del checkout del pedido, que es también el destino del enlace "Pagar" de Mis pedidos). 2) En `pago.html`, Aprobar. 3) Abrir la boleta. 4) Recargar. 5) Cerrar sesión, volver a entrar y abrir Mis pedidos
- Resultado esperado: el de CA11 y CA15
- Verificación: V-UI (pago aprobado, boleta, estado tras la nueva sesión), V-RED (S14, S16b, S17), V-LOG (rid de S16b en gateway, payments, orders, inventory `commit` y clients), V-API + V-DB (`pedido DT-…`: `PAGADO`, 1 venta, 1 boleta, 1 evento), V-OUT
- Restauración: continúa en P13

**P13 — Pago repetido y aprobación duplicada**
- Identificación: F07, F16 · RF02, RF04 · CA13 · RC2 límite (duplicados)
- Precondiciones: a) un pedido nuevo de cliente1 con PROD-A ×1 en `PENDIENTE_PAGO`; b) el pedido pagado de P11
- Procedimiento: a) Doble clic en Pagar; volver atrás desde `pago.html` y pulsar Pagar otra vez; aprobar. b) En la consola del navegador, con la sesión de cliente1: `fetch('/api/v1/payments/sandbox/<PAG-… de P11>/aprobar',{method:'POST'}).then(r=>r.json()).then(console.log)`
- Resultado esperado: a) todas las respuestas de S14 traen el mismo `pagoId` y `pedido` lo muestra con un solo pago. b) 200 con `duplicado: true`. En V-DB, P11 sigue con 1 venta, 1 boleta y 1 evento, y el stock de PROD-A bajó solo por las cantidades pagadas
- Verificación: V-RED, V-LOG, V-API + V-DB de ambos pedidos
- Restauración: ninguna

**P12 — Pago rechazado**
- Identificación: F07 · RF02 · CA12 · RC2 rechazo
- Precondiciones: un pedido nuevo de cliente1 con PROD-A ×1 en `PENDIENTE_PAGO`
- Procedimiento: Pagar → Rechazar en `pago.html`
- Resultado esperado: el de CA12
- Verificación: V-UI, V-RED, V-LOG, V-API + V-DB (pago `RECHAZADO`, 0 ventas)
- Restauración: ninguna

**P15 — Payments caído al pagar y recuperación**
- Identificación: F07 · RI03 · CA16 · RC2 fallo
- Precondiciones: un pedido nuevo de cliente1 en `PENDIENTE_PAGO`
- Procedimiento: 1) `detener payments` en la consola de `run_all`. 2) Pagar. 3) `iniciar payments`. 4) Desde Mis pedidos, pagar y aprobar
- Resultado esperado: el de CA16; tras la recuperación, el pedido queda `PAGADO` con 1 venta
- Verificación: V-UI (mensaje y pago posterior), V-RED (502 con rid), V-LOG (orden `detener` y el 502 en `gateway.log`), V-API + V-DB
- Restauración: EI al terminar el bloque

**P16 — Aviso del proveedor con firma o monto inválidos** (por API)
- Identificación: F16 · RF02 · CA17
- Precondiciones: EI
- Procedimiento: `python -m pytest "tests/test_stack.py::test_pago_con_datos_alterados_no_confirma" -v`
- Resultado esperado: la prueba pasa: un aviso con firma falsa recibe 401, uno firmado con monto 1 recibe 422, y el pedido sigue en `PENDIENTE_PAGO`
- Verificación: reporte de pytest guardado como evidencia; V-LOG
- Restauración: EI

### Bloque D — RC3 Mis pedidos (GraphQL)

Preparación al inicio del bloque: `e3_verificar.py crear-pedido cliente1@ejemplo.cl 1 2 --pagar` (anotar `DT-1`) y `crear-pedido cliente1@ejemplo.cl 1 1` (anotar `DT-2`, pendiente).

**P17 — Historial agregado**
- Identificación: F08 · RI04, RF07 · CA18 · RC3 éxito
- Precondiciones: sesión de cliente1
- Procedimiento: abrir Mis pedidos; en Red, ubicar la solicitud G01
- Resultado esperado: una sola G01 `miHistorial`; DT-1 `PAGADO` con pago `APROBADO` y DT-2 `PENDIENTE_PAGO` sin pago (la tarjeta dice "sin pago iniciado" y G01 devuelve `pago: null`); ítems con descripción; totales iguales a V-API
- Verificación: V-UI, V-RED (consulta y respuesta G01), V-LOG (rid de G01 en graphql, orders, inventory `/products/batch` y payments), V-API de DT-1 y DT-2
- Restauración: ninguna

**P18 — Pedido ajeno**
- Identificación: F08 · RI02, RI04 · CA19 · RC3 rechazo
- Precondiciones: sesión de cliente2
- Procedimiento: abrir `mis-pedidos.html?id=<DT-1>`. En la consola: `fetch('/api/v1/orders/<DT-1>').then(r=>r.status)`
- Resultado esperado: G01 `resumenPedido` → `null`; S12 → 404; la interfaz muestra "Pedido no encontrado" sin datos; V-API confirma que DT-1 no cambió
- Verificación: V-UI, V-RED, V-LOG, V-API
- Restauración: ninguna

**P19 — Payments caído en Mis pedidos**
- Identificación: F08 · RI03, RI04 · CA21 · RC3 recuperación
- Precondiciones: sesión de cliente1; `detener payments`
- Procedimiento: abrir Mis pedidos; luego `iniciar payments` y recargar
- Resultado esperado: el de CA21; tras recargar, el estado del pago vuelve a verse
- Verificación: V-UI (con y sin aviso), V-RED (`advertencias` en la respuesta), V-LOG
- Restauración: `iniciar payments`

**P20 — Consulta que excede el límite**
- Identificación: F08 · RI04 · CA22 · RC3 límite
- Precondiciones: sesión de cliente1
- Procedimiento: en la consola, enviar a G01 una consulta de introspección de profundidad 6: `fetch('/api/v1/graphql',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({query:'{__schema{types{fields{type{ofType{name}}}}}}'})}).then(r=>r.json()).then(console.log)`
- Resultado esperado: el de CA22
- Verificación: V-RED, V-LOG (rid de G01 en `graphql.log` y ninguna línea con ese rid en `orders.log`)
- Restauración: ninguna
- Nota: el diagnóstico (A10) anticipa que el esquema actual no permite exceder la profundidad 4 con campos normales y que la introspección podría no contar. Si el resultado observado difiere, se registra como incidencia; **no** se cambia este criterio para que la prueba apruebe

**P21 — GraphQL sin sesión**
- Identificación: F08 · RI02 · CA23
- Precondiciones: sin sesión
- Procedimiento: abrir Mis pedidos
- Resultado esperado: G01 401 `NO_AUTENTICADO`; la interfaz lleva a iniciar sesión
- Verificación: V-UI, V-RED, V-LOG
- Restauración: ninguna

**P22 — Campo `cliente` según el rol**
- Identificación: F08, F10 · RI04 · CA20
- Precondiciones: DT-1; sesiones de cliente1 y de despacho en ventanas distintas
- Procedimiento: en cada consola, `resumenPedido(id:"<DT-1>"){ id cliente{ nombreCompleto telefono } }` mediante `fetch` a G01
- Resultado esperado: cliente1 → `cliente: null`; despacho → nombre y teléfono de María Pérez Soto
- Verificación: V-RED, V-LOG
- Restauración: ninguna

### Bloque E — RC4 Despacho

Preparación al inicio del bloque: `crear-pedido cliente1@ejemplo.cl 1 1 --pagar` (DT-3), luego `crear-pedido cliente2@ejemplo.cl 1 1 --pagar` (DT-4), luego `crear-pedido cliente1@ejemplo.cl 1 1` (DT-5, pendiente).

**P23 — Panel por orden de llegada y avance de estado**
- Identificación: F10 · RF11, RF02 · CA24, CA25 · RC4 éxito
- Precondiciones: sesión de despacho
- Procedimiento: 1) Abrir el panel. 2) Avanzar DT-3. 3) Con el filtro "En preparación", abrir la orden de despacho de DT-3. 4) Con la sesión de cliente1, abrir Mis pedidos
- Resultado esperado: el panel lista DT-3 antes que DT-4 y no ofrece preparar DT-5; DT-3 queda `EN_PREPARACION` (S32 200); S33 200; cliente1 ve `EN_PREPARACION`
- Verificación: V-UI (panel y vista del cliente), V-RED, V-LOG, V-API
- Restauración: ninguna

**P24 — Cliente en el panel de despacho**
- Identificación: F10 · RI02 · CA27 · RC4 rechazo
- Precondiciones: sesión de cliente1
- Procedimiento: abrir la URL del panel; en la consola: `fetch('/api/v1/admin/orders/<DT-4>/status',{method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify({estado:'EN_PREPARACION'})}).then(r=>r.status)`
- Resultado esperado: S31 403 y mensaje de CA27 sin pedidos; S32 403; V-API: DT-4 sigue `PAGADO`
- Verificación: V-UI, V-RED, V-LOG, V-API
- Restauración: ninguna

**P25 — Transición inválida y orden sin pago**
- Identificación: F10 · RF02, RF11 · CA26 · RC4 límite
- Precondiciones: sesión de despacho
- Procedimiento: en la consola, S32 sobre DT-4 con `{estado:'LISTO'}`; abrir la orden de despacho de DT-5
- Resultado esperado: 409 `TRANSICION_INVALIDA` (DT-4 sigue `PAGADO`) y 409 `NO_PAGADO`
- Verificación: V-RED, V-LOG, V-API
- Restauración: EI

### Bloque F — Transversales y prioridad 2–3

**P26 — Secretos desde Vault** (modo Docker; depende de D04)
- Identificación: todos los flujos · RI05 · CA28
- Precondiciones: `docker compose up --build` con el `.env` de compose; frontend accesible
- Procedimiento: ejecutar P01 y P08; `docker compose logs > logs-docker.txt`; buscar "secreto ref="; buscar en ese archivo los valores de `.env` (`Select-String`) sin copiarlos a la evidencia; pedir la salud de un servicio privado desde otro contenedor sin secreto
- Resultado esperado: el de CA28; la búsqueda de valores no encuentra coincidencias
- Verificación: extracto de logs con las líneas "origen=vault"; resultado de la búsqueda (solo el conteo)
- Restauración: `docker compose down -v`
- Nota: si D04 no se resuelve, P26 queda **bloqueada** con ese motivo y RI05 no se declara demostrado

**P27 — Revisión responsiva de todas las páginas**
- Identificación: F18 y pantallas nuevas · RI06 · CA29
- Precondiciones: EI; DevTools en 1366×768 y en 390×844
- Procedimiento: recorrer las 17 páginas (las 9 originales y las 8 nuevas, listadas en el guion); abrir el menú, el modal de acceso, el carrito y el checkout; provocar un error de validación en el checkout
- Resultado esperado: el de CA29
- Verificación: V-UI por página y viewport
- Restauración: ninguna

**P28 — Registro y verificación de correo** (prioridad 2)
- Identificación: F03 · RF05 · CA30
- Precondiciones: EI; sin sesión
- Procedimiento: a) registrar con el RUN inválido `12345678-9`; b) registrar con RUN `7654321-6`, nombre `Prueba Evaluación Tres`, dirección `Av. Siempre Viva 742`, comuna `Providencia`, provincia `Santiago`, región `Metropolitana`, nacimiento `1999-05-10`, sexo `O`, correo `nuevo.e3@ejemplo.cl`, teléfono `+56911112222` y una clave nueva de 12 caracteres (no se anota); c) copiar el código de `data/outbox` y verificar; d) iniciar sesión; e) registrar de nuevo el mismo correo
- Resultado esperado: a) el campo RUN queda marcado y no se envía S03 (pestaña Red); además, en la consola: `fetch('/api/v1/auth/register',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({run:'12345678-9'})}).then(r=>r.json())` devuelve 400 (`VALIDACION` o `RUN_INVALIDO`); b) 201; c) 200; d) 200; e) 409
- Verificación: V-UI, V-RED (sin la clave), V-OUT (el código se tapa en la captura), V-LOG
- Restauración: EI

**P29 — Anulación** (prioridad 2)
- Identificación: F09 · RF03 · CA31
- Precondiciones: un pedido pagado y otro `EN_PREPARACION` (preparación con `crear-pedido --pagar` y avance a `EN_PREPARACION` con la cuenta de despacho, desde el panel o con S32)
- Procedimiento: anular el pagado con `Cliente cambió de opinión`; intentar anular el que está en preparación
- Resultado esperado: el de CA31; V-API muestra el stock repuesto
- Verificación: V-UI, V-RED, V-API + V-DB
- Restauración: EI

**P30 — Mi perfil** (prioridad 2)
- Identificación: F11 · RF05 · CA32
- Precondiciones: sesión de cliente1
- Procedimiento: cambiar el teléfono a `+56933334444`; recargar
- Resultado esperado: S09 200; el teléfono se mantiene; RUN y correo aparecen solo como lectura
- Verificación: V-UI, V-RED, V-LOG
- Restauración: EI

**P31 — Disponibilidad desde el panel de productos** (prioridad 2)
- Identificación: F12 · RF06, RF09 · CA33
- Precondiciones: sesión de admin
- Procedimiento: en "Productos y stock" (`admin-productos.html`), desactivar "Disponible para la venta" de PROD-C y pulsar "Guardar disponibilidad"; abrir la Carta en otra ventana sin sesión
- Resultado esperado: S22 200; PROD-C aparece "Agotado"
- Verificación: V-UI (ambas pantallas), V-RED, V-API
- Restauración: EI

**P32 — Reporte de ventas** (prioridad 2)
- Identificación: F15 · RF08 · CA34
- Precondiciones: desde EI, sin otras ventas del día, tres pedidos pagados (preparación con `crear-pedido --pagar`); sesión de dueño
- Procedimiento: pedir el reporte por día de hoy; luego con `desde` posterior a `hasta`
- Resultado esperado: el total del día = suma de los totales de los tres pedidos (V-API); el rango invertido da 400 `RANGO_INVALIDO`. Se anota la duración de S34 que dejan los logs (dato del ADR, §1)
- Verificación: V-UI, V-RED, V-LOG, V-API
- Restauración: EI

**P33 — Mantenedores por API** (prioridad 3)
- Identificación: F13, F14 · RF09 · CA35
- Precondiciones: EI
- Procedimiento: `python -m pytest "tests/test_stack.py::test_admin_desde_cliente_denegado" -v`
- Resultado esperado: la prueba pasa: un cliente que llama a una ruta de administración recibe 403
- Verificación: reporte de pytest
- Restauración: EI
- Nota: la creación por S24 y S28 no tiene prueba automatizada (declarado en E2); hasta que exista, CA35 queda parcialmente cubierto

## 6. Plan de ejecución

| Bloque | Pruebas | Desde EI | Escritorio y móvil | Dos ejecuciones |
|---|---|---|---|---|
| A — RC1 | P01, P02, P03, P34 | Sí | P01–P03 | P01–P03 |
| B — Sesión | P04, P05, P06, P07 | Sí | P04–P07 | P04, P05, P07 (P06 una vez, por la espera de 16 min) |
| C — RC2 | P09, P10, P08, P14, P11, P13, P12, P15, P16 | Sí | Todas menos P16 | Todas |
| D — RC3 | P17–P22 | Sí | P17–P19, P21 | P17–P21 |
| E — RC4 | P23, P24, P25 | Sí | P23, P24 | Todas |
| F — Transversales | P26–P33 | Sí | P27 por definición | No (prioridad 2–3) |

Cada combinación de bloque, viewport y número de ejecución recibe su propio RUN. Las dos ejecuciones son independientes: cada una parte de EI, en sesiones de `run_all` distintas y con sus propios logs.

## 7. Matriz de requisitos, criterios y pruebas

Versión editable: [`matriz-requisitos-ca-pruebas.csv`](matriz-requisitos-ca-pruebas.csv).

| Requisito | Criterios | Pruebas |
|---|---|---|
| RF01 | CA01, CA04, CA09, CA10, CA14, CA15 | P01, P34, P08, P09, P10, P14, P11 |
| RF02 | CA11, CA12, CA13, CA17, CA25, CA26 | P11, P12, P13, P16, P23, P25 |
| RF03 | CA31 | P29 |
| RF04 | CA11, CA13 | P11, P13 |
| RF05 | CA30, CA32 | P28, P30 |
| RF06 | CA01, CA02, CA33 | P01, P02, P31 |
| RF07 | CA11, CA18 | P11, P17 |
| RF08 | CA34 | P32 |
| RF09 | CA33, CA35 | P31, P33 |
| RF10 | CA05, CA06, CA08 | P04, P05, P07 |
| RF11 | CA24, CA25, CA26 | P23, P25 |
| RI01 | CA01, CA05, CA09, CA11, CA15 | P01, P04, P08, P11 |
| RI02 | CA07, CA19, CA23, CA27 | P06, P18, P21, P24 |
| RI03 | CA03, CA16, CA21 | P03, P15, P19 |
| RI04 | CA18, CA19, CA20, CA21, CA22 | P17, P18, P22, P19, P20 |
| RI05 | CA28 | P26 |
| RI06 | CA29 | P27 y la ejecución móvil de las pruebas de prioridad 1 |

Con este diseño, los 17 requisitos en alcance tienen criterios y pruebas definidos. La cobertura del diseño (Etapa 6) se calculará sobre la versión 1.0 del protocolo, no sobre este borrador.

## 8. Lo que este protocolo no prueba

- Interoperabilidad con un proveedor de pagos real ni entrega real de correos (son dobles de prueba).
- Rendimiento, carga, disponibilidad o confiabilidad de producción.
- Dispositivos móviles físicos (solo emulación).
- Idempotencia del servidor en S10 (A13): P14 mide la protección de la interfaz.
- Configuración de producción de Vault (modo desarrollo).

## 9. Revisión y registro de cambios

| Versión | Fecha | Autor o revisor | Cambio y motivo | Pruebas a repetir |
|---|---|---|---|---|
| 0.1 | 2026-12-07 | Borrador preparado con asistencia de IA para revisión del equipo | Versión inicial | — |
| 0.2 | 2026-12-08 | Asistente, por decisión del equipo | D01 confirmada (catálogo de 18 productos del informe E2): PROD-A = 1, PROD-B = 9, PROD-C = 17 | — (aún no hay ejecuciones) |
| 0.3 | 2026-12-08 | Asistente | CA30 y P28 a): el I02 valida el RUN en el navegador, así que un RUN inválido ya no llega al servidor desde la pantalla; la respuesta 400 del servidor se comprueba aparte desde la consola | — (aún no hay ejecuciones formales) |
| 0.4 | 2026-12-08 | Asistente, al preparar el guion de ejecución | P06 a): desde el I03 el checkout sin sesión no muestra el botón Confirmar (pide iniciar sesión antes), así que S10 no se llama desde la pantalla; el 401 de S10 sin sesión se comprueba desde la consola. CA07 no cambia. P18: la ruta de detalle quedó definida por el I04 (`mis-pedidos.html?id=`). P23: la orden de DT-3 se abre con el filtro "En preparación", porque tras avanzar sale de la lista de pagados | — (aún no hay ejecuciones formales) |
| 0.5 | 2026-12-08 | Asistente, por decisión del equipo (ejecución mixta) | Ejecución 1 automatizada con la suite `pruebas-e2e` y ejecución 2 manual por otro integrante en otro equipo. En la ejecución 1: las capturas son del navegador controlado (la hora queda en el índice de evidencias, no en la imagen); V-RED es un JSON sin cabeceras; P27 mide automáticamente el desplazamiento horizontal y guarda las capturas; P26 queda bloqueada si no se automatiza Docker; P32 vuelve a EI antes de su preparación, como exige su precondición. Criterios sin cambios | — (aún no hay ejecuciones formales) |
| 1.0 | 2026-12-08 | **Revisión técnica: asistente de IA**, por delegación de Esteban Yanes por razones de tiempo; congelada con su aprobación. **No es la revisión entre integrantes que pide la pauta** (Etapa 2, paso 6): esa se hizo el 2026-12-09 (fila siguiente). Si un integrante revisa después y encuentra un problema, se registra como cambio posterior a la 1.0, con las pruebas a repetir. Detalle ficha por ficha en [revision-cruzada.csv](revision-cruzada.csv) | Sin cambios de criterios. Redacción: comparación de mensajes por contenido (§5); P11 (dónde está "Pagar"); P17 ("sin pago" en pantalla y en G01); P27 (17 páginas); P29 (cómo se avanza el pedido); P31 (nombre de la pantalla y del interruptor); P32 (parte de EI). Puntos a decidir resueltos en el CSV. Condiciones previas: D01 confirmada; I00 pre-verificado y probado en Windows (ensayo de la suite del 2026-12-08) | — (aún no hay ejecuciones formales) |
| 1.0 (revisión entre integrantes) | 2026-12-09 | **Esteban Yanes y Maximiliano Corrotea** revisaron las fichas del protocolo y llegaron a las mismas conclusiones que la revisión técnica de la 1.0; no registraron discrepancias. Se hizo después de la ejecución 1, así que ratifica el protocolo congelado y no cambia ningún resultado | Sin cambios | — |
| 1.1 | 2026-12-09 | **Cambio de modo de la ejecución 2**: pasa de manual a la suite automatizada `pruebas-e2e`, por tiempo de entrega. La pauta exige dos ejecuciones independientes desde un estado inicial controlado, en escritorio y móvil, pero no que la segunda sea manual. Se mantienen las mismas fichas, criterios, RUN y viewports. **Amenaza a la validez que se declara:** ambas ejecuciones usan la misma herramienta, así que un error de la suite podría repetirse en las dos | Sin cambios de criterios ni de fichas | RUN11–RUN20 (no se habían ejecutado) |

Criterio de la revisión cruzada (Etapa 2): quien revisa debe poder ejecutar cada ficha y decidir si aprueba sin interpretar. Anotar aquí cada ficha que no cumpla eso y su corrección.
