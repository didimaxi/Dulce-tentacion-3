# Guion de ejecución — Etapa 4

Este guion convierte las fichas del protocolo ([02-criterios-y-protocolos.md](02-criterios-y-protocolos.md), §5) en pasos concretos para Windows. **La ficha del protocolo manda**: si este guion y la ficha difieren, se sigue la ficha y se anota la diferencia en la RUN.

| Archivo | Para qué |
|---|---|
| [plan-ejecuciones.csv](plan-ejecuciones.csv) | Las 21 RUN planificadas: bloque, viewport, ejecución y pruebas |
| `evidencias/RUNnn/ficha.md` | Ficha de cada RUN. La crea `e3 nuevo RUNnn` con los resultados esperados ya copiados del protocolo |
| [planilla-resultados.csv](planilla-resultados.csv) | Una fila por prueba y RUN (97 filas). `e3 cerrar RUNnn` la completa desde la ficha. Es la base de los indicadores de la Etapa 6 |
| [04-ejecuciones.md](04-ejecuciones.md) | Resumen de las RUN. `e3 cerrar` agrega la fila |
| [05-incidencias.md](05-incidencias.md) | Registro de incidencias (INC) para la Etapa 5 |
| `backend\e3.bat` | Atajo para preparar datos, verificar y registrar |

## Ejecución 1: automatizada

La ejecución 1 (RUN01–RUN10 y RUN21) la hace la suite [`pruebas-e2e`](../../pruebas-e2e/README.md). Pasos:

1. Protocolo en **1.0** y commit etiquetado `e3-ejecucion-1` (§1.1).
2. Cerrar cualquier ventana de `run_all`, con `salir`.
3. Doble clic en `ejecutar-suite-e2e.bat`, en la raíz del repositorio, y escribir el nombre de quien la lanza. Dura alrededor de una hora; RUN03 espera 16 minutos a propósito.
4. Al terminar, **mirar las capturas** de cada `evidencias/RUNnn/`, revisar las pruebas que quedaron fallidas o bloqueadas, registrar las incidencias en [05-incidencias.md](05-incidencias.md) y hacer commit de `docs/e3`.

El resto de este guion es para la **ejecución 2**, manual (RUN11–RUN20), en el PC de Maximiliano.

## 0. Reglas que no se negocian

1. **Se anota lo que pasó, no lo que debía pasar.** Primero se escribe el resultado observado y después se elige el estado.
2. **Una prueba fallida es un resultado válido.** Se conserva con sus evidencias y se abre una incidencia. No se repite hasta que salga bien ni se cambia el criterio para que apruebe.
3. **Cada RUN parte del estado inicial (EI)**: una sesión nueva de `run_all` con `--reset --seed` y el navegador sin datos del sitio. No se mezclan evidencias de dos RUN.
4. **Ningún secreto en evidencias:** ni la clave de prueba, ni `session_token`, ni cabeceras `Cookie` o `Set-Cookie`, ni valores de `.env`. `e3 cerrar` revisa los archivos de texto; las capturas las revisa una persona.
5. **Estados posibles:** aprobada, fallida, bloqueada (no se pudo ejecutar por una causa externa, que se anota) y no ejecutada.

## 1. Antes de la primera RUN (una sola vez)

### 1.1 Congelar la versión

- [ ] **Revisión cruzada del protocolo** (§9 de 02): cada integrante lee las fichas de los flujos que **no** implementó y anota toda ficha que no pueda ejecutar sin interpretar. Con eso, el protocolo pasa a **1.0**: cambiar la línea "Versión del protocolo" y agregar la fila 1.0 en §9 con los nombres de quienes revisaron.
- [ ] **Commit y etiqueta** de la versión que se va a ejecutar, desde la carpeta del repositorio:
  ```
  git add -A
  git commit -m "Protocolo 1.0 congelado para la Etapa 4"
  git tag e3-ejecucion-1
  ```
  Todas las RUN deben mostrar `e3-ejecucion-1` en "Versión o commit" (la ficha lo rellena sola). Si aparece `-dirty`, hay cambios sin commit: se hace commit antes de seguir. Si en la Etapa 5 se corrige algo, la revalidación usa una etiqueta nueva (`e3-ejecucion-2`).

### 1.2 Reparto (propuesta)

| Ejecución | Quién | RUN | Dónde |
|---|---|---|---|
| 1 | Esteban | RUN01–RUN10 y RUN21 | Su PC |
| 2 | Maximiliano | RUN11–RUN20 | **Su propio PC**, partiendo del repositorio clonado de GitHub |

Que la ejecución 2 la haga el otro integrante en otro equipo sirve además como prueba de reproducibilidad del entorno (§8.6 de la línea base). Si no se puede, la misma persona la hace otro día y se anota.

Tiempo aproximado: unas **6 horas por ejecución completa**. El bloque C es el más largo (alrededor de 1 hora por viewport) y RUN03 incluye una espera de 16 minutos.

### 1.3 Navegador

- Usar **Google Chrome** (o Microsoft Edge, que tiene las mismas herramientas). Anotar la versión que aparece en `chrome://version`.
- Usar una **ventana de invitado** o un perfil sin extensiones, para que ningún complemento altere las páginas.
- Para tener **dos sesiones a la vez** (por ejemplo, cliente1 y despacho en P22 o P23), abrir una ventana normal y una de **incógnito**: no comparten cookies.

### 1.4 Herramientas de desarrollo (DevTools)

Abrir con **F12**.

- **Red (Network):** marcar **Conservar registro** (*Preserve log*) y **Inhabilitar caché** (*Disable cache*). Filtrar por **Fetch/XHR**.
- **Consola (Console):** en el engranaje, marcar **Conservar registro**. La página escribe una línea por solicitud con este formato:
  `[api] GET /api/v1/products → 200 (X-Request-Id: 3f2a9c1b7d4e)`.
- **Viewport:** activar la barra de dispositivos con **Ctrl+Shift+M**. Elegir **Dimensiones: Responsive** y escribir el tamaño:
  - escritorio: **1366 × 768**;
  - móvil: **390 × 844**. Opcionalmente, crear el dispositivo "E3 móvil" en *Edit…* con 390 × 844, DPR 3 y tipo *Mobile*.

  En ambos casos se usa la barra de dispositivos, para que el tamaño quede visible en la captura.

### 1.5 La clave de prueba

Las cinco cuentas de prueba (`cliente1@ejemplo.cl`, `cliente2@ejemplo.cl`, `despacho@dulce.cl`, `admin@dulce.cl` y `dueno@dulce.cl`) usan el valor de `DEMO_PASSWORD` que está en `backend\.env`.

- Se escribe **a mano** en el formulario.
- Nunca se copia en la ficha, en un archivo ni en un chat.
- El Bloc de notas con `.env` se cierra antes de capturar.
- En la ejecución 2, el `.env` de Maximiliano es **otro**: lo genera `iniciar-windows.bat` en su equipo. Por eso los `.env` no se comparten.

## 2. Cómo se obtiene cada tipo de evidencia

Nombre de archivo: `E<nnn>-P<nn>-<fuente>-<descripción>.<ext>`. El número lo da `e3 siguiente-e` y no se reutiliza. Todo se guarda en `docs\e3\evidencias\RUNnn\`.

| Fuente | Cómo | Cuidado |
|---|---|---|
| **V-UI** (captura) | **Win+Shift+S → pantalla completa**: debe verse el reloj de Windows y la barra de dispositivos con el tamaño. Guardar como `.png` | Que no aparezca la clave ni `.env` |
| **V-RED** (solicitud) | En Red, clic en la solicitud → pestaña **Headers**. **Contraer "Request Headers"**, porque ahí va la cookie. Capturar "General" y "Response Headers", donde está `x-request-id`. Para el cuerpo: pestaña **Response**, seleccionar todo, copiar y pegar en el Bloc de notas, y guardar como `.json` | En **S05 (login)** la respuesta trae `set-cookie` con el token: taparlo antes de guardar (Paint) y anotarlo en "Enmascaramientos" de la ficha |
| **V-LOG** (log) | `e3 rid <X-Request-Id> > ..\docs\e3\evidencias\RUNnn\E0xx-Pnn-VLOG-<desc>.txt` | Debe ser un rid de **esta** RUN |
| **V-API / V-DB** | `e3 pedido DT-… > …\E0xx-Pnn-VAPI-<desc>.txt` o `e3 producto 1 9 17 > …` | — |
| **V-OUT** (correo de prueba) | `e3 pedido DT-…` lista los correos; abrir el archivo de `backend\data\outbox` y capturarlo | En P28, tapar el código de verificación en la captura |
| **PYTEST** | `.venv\Scripts\python -m pytest "<prueba>" -v > …\E0xx-Pnn-PYTEST.txt` | — |

Los comandos `e3` se escriben en una **segunda ventana** de consola (cmd) abierta en `backend` (la primera ventana es la de `run_all`). Los fetch de consola que piden las fichas se escriben en la consola de DevTools, con la sesión indicada.

## 3. Rutina de cada RUN

**Inicio**
1. Si hay una sesión de `run_all` abierta, escribir `salir` en esa ventana.
2. Abrir `backend\iniciar-windows.bat`, con doble clic o desde cmd para pasarle argumentos. Esperar a que diga que los servicios están activos y que el seed terminó. Eso es el **EI**.
3. En la segunda ventana (cmd en `backend`): `e3 nuevo RUNnn`. Crea `evidencias\RUNnn\ficha.md` con el contexto y los resultados esperados.
4. Solo en los bloques C, D y E: `e3 preparar-bloque C` (o `D`, o `E`). Anotar en la ficha los `DT-…` que imprime.
5. En el navegador, abrir `http://localhost:8000`, y luego F12 → **Application → Storage → Clear site data**. Esto borra el carrito y los datos que dejó la RUN anterior. Fijar el viewport de la RUN.
6. Completar en la ficha "Ejecutor", "Navegador y versión", "Cuentas usadas" y "Condición de las dependencias".

**Durante:** seguir las pruebas del bloque **en el orden del plan**. En cada prueba se completan en la ficha el resultado observado, el X-Request-Id principal, las evidencias y el estado.

**Cierre**
1. Escribir `salir` en la ventana de `run_all`.
2. Ejecutar `e3 cerrar RUNnn`. Copia los logs de la sesión a la carpeta del RUN, revisa que no haya secretos, completa la planilla y agrega la fila al resumen. Si la RUN usó más de una sesión de `run_all` (P03), se indican todas: `e3 cerrar RUN01 --sesion 20261210-101500 20261210-103200`.
3. Si informa hallazgos, corregir esos archivos (tapar o recortar) y anotarlo en la ficha.
4. Revisar las capturas a ojo. Al final del día: `git add docs/e3` y `git commit -m "Etapa 4: RUNnn–RUNmm"`.
5. Toda prueba fallida se registra como incidencia en [05-incidencias.md](05-incidencias.md) y su número va en la ficha.

## 4. Bloques

Abreviaturas: **PROD-A** = id 1 Torta tres leches ($18.900); **PROD-B** = id 9 Brownie con nueces; **PROD-C** = id 17 Galletas chips de chocolate. "Iniciar sesión" = ícono de persona arriba a la derecha → Correo y Contraseña → Entrar. En móvil, el ícono está dentro del menú ☰.

### Bloque A — RC1 Catálogo (RUN01, 02, 11 y 12)

**P01 — Catálogo = backend.**
1. Sin sesión, abrir `http://localhost:8000/pide-aqui.html` con Red abierta.
2. Contar las tarjetas. Si no caben en una captura, se toman varias.
3. En Red, abrir `GET /api/v1/products` y anotar `total` y `x-request-id`.
4. Elegir un producto de cada categoría (por ejemplo 1, 9 y 17) y ejecutar `e3 producto 1 9 17 > …VAPI-tres-productos.txt`.
5. `e3 rid <rid de S01> > …VLOG-S01.txt`: debe aparecer en `gateway.log` y en `inventory.log`.

Evidencias: VUI de la Carta, VRED de S01, VLOG y VAPI.

**P02 — Agotado.**
1. `e3 preparar-stock 17 20 --no-disponible`. Anotar su rid.
2. Recargar la Carta y buscar "Galletas chips de chocolate": debe decir "Agotado" con el botón deshabilitado. Intentar agregarlo y revisar que el contador del carrito no cambie.
3. En la respuesta de S01, ubicar el producto 17 con `disponible: false`.
4. Restaurar: `e3 preparar-stock 17 20`.

Evidencias: VUI, VRED (ítem 17), VLOG del rid de la preparación.

**P03 — Inventory caído o demorado.** Hacer primero la **variante b**, que usa la misma sesión:
1. En la ventana de `run_all`, escribir `detener inventory`.
2. Recargar la Carta. Debe aparecer el mensaje "No pudimos cargar los productos", el botón Reintentar y ningún producto. En Red, 502 `SERVICIO_NO_DISPONIBLE`.
3. Escribir `iniciar inventory`, esperar unos 5 s y pulsar **Reintentar**: vuelve el catálogo sin recargar la página.

Luego la **variante a**:
1. Escribir `salir`.
2. Desde cmd: `iniciar-windows.bat --demorar inventory=6000`.
3. Abrir la Carta y esperar: a los 5 s aproximadamente, 504 `TIEMPO_AGOTADO` y el mismo mensaje.
4. Escribir `salir`, abrir `iniciar-windows.bat` sin argumentos y pulsar Reintentar en la misma pestaña.
5. `e3 rid` del 504 en la **sesión con demora**: `e3 rid <rid> --sesion <carpeta de esa sesión>`. En `inventory.log` de esa sesión debe aparecer "FALLA CONTROLADA ACTIVA".

Al cerrar, indicar las tres sesiones en `e3 cerrar … --sesion …`.

Evidencias: VUI del mensaje y de la recuperación, en ambas variantes; VRED 502 y 504; VLOG.

**P34 — Búsqueda** (solo RUN01): escribir `zzzz` en el buscador de la Carta y capturar "No encontramos productos".

### Bloque B — Sesión (RUN03, 04, 13 y 14)

**P04 — Login y persistencia.**
1. Iniciar sesión como cliente1.
2. En la consola de DevTools, escribir `document.cookie` (no debe contener `session_token`) y `Object.keys(localStorage)` (no deben aparecer claves de usuarios ni de sesión).
3. Recargar: debe seguir "María Pérez Soto".

Evidencias: VUI antes y después de recargar, VUI de la consola, VRED de S05 **con set-cookie tapado** y de S06, VLOG.

**P05 — Clave incorrecta.** Entrar como cliente1 con la clave `incorrecta-123`. Debe aparecer "Correo o contraseña incorrectos" y S05 debe responder 401 `CREDENCIALES`. **Máximo 4 intentos fallidos seguidos**, porque al quinto la cuenta se bloquea por 5 minutos.

**P06 — Sin sesión y sesión vencida** (solo RUN03).
- a) Sin sesión: agregar PROD-A, ir al carrito → "Continuar con la compra". El checkout no muestra el formulario: dice "Para confirmar tu pedido necesitas iniciar sesión. Tu carrito se conserva." (en Red, S06 401). Luego, en la consola: `fetch('/api/v1/orders',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({tipoEntrega:'retiro',items:[{productoId:1,cantidad:1}]})}).then(r=>r.json()).then(console.log)` → 401 `NO_AUTENTICADO`. El carrito queda intacto.
- b) Iniciar sesión como cliente1, abrir el checkout con el formulario completo y **anotar la hora**. Esperar **16 minutos** sin tocar nada y luego Confirmar pedido. S10 debe responder 401 `NO_AUTENTICADO`, aparecer "Tu sesión expiró o no has iniciado sesión" y el carrito quedar intacto.
- Verificar que no se creó un pedido: volver a entrar y abrir Mis pedidos (vacío), o usar `fetch('/api/v1/orders').then(r=>r.json()).then(console.log)`.

**P07 — Cierre de sesión.** Ícono de persona → Cerrar sesión → recargar. S07 debe responder 204, S06 401, y la barra debe mostrar el ícono sin sesión.

### Bloque C — RC2 Compra y pago (RUN05, 06, 15 y 16)

Preparación: `e3 preparar-bloque C` (deja PROD-B con stock 2). Antes de empezar, guardar `e3 producto 1 9 > …VAPI-productos-inicio.txt`. Sesión: cliente1. **Orden obligatorio:** P09 → P10 → P08 → P14 → P11 → P13 → P12 → P15 → P16.

**P09 — Fuera de cobertura.**
1. Carrito con PROD-A ×2 (botón **+** en el carrito) → Continuar con la compra → Despacho.
2. Dirección `Av. Siempre Viva 742`. En Comuna, **escribir** `Puente Alto`: la lista solo sugiere y deja escribir otra.
3. Confirmar pedido. Debe responder 422 `FUERA_COBERTURA`, con el mensaje junto a la comuna y el carrito igual.
4. `e3 producto 1`: `reservado` no cambia.

**P10 — Sin stock.** Vaciar el carrito y armar uno con PROD-B ×3. Despacho a Providencia → Confirmar. Debe responder 409 `SIN_STOCK` con el nombre del producto. `e3 producto 9`: `reservado` = 0. Al terminar, vaciar el carrito.

**P08 — Confirmar pedido.**
1. Carrito con PROD-A ×2, despacho a `Av. Siempre Viva 742`, Providencia → Confirmar. Debe responder S10 201 y la pantalla debe mostrar el `DT-…` y el total ($37.800). **Anotar el DT-.**
2. `e3 pedido DT-…` y `e3 producto 1`: `reservado` +2 y `stock` sin cambio.
3. `e3 rid <rid de S10>`: el mismo rid en gateway, orders e inventory (`/reservations`).

**P14 — Doble envío.** Carrito con PROD-A ×1 → Confirmar con **doble clic rápido**. En Red debe haber un solo `POST /api/v1/orders`. Verificar en Mis pedidos o con `fetch('/api/v1/orders')` que hay **un** pedido nuevo. Este pedido queda pendiente; anotar su DT- en "Vinculación".

**P11 — Pago aprobado** (con el pedido de P08).
1. Ir a Mis pedidos → **Pagar** en ese pedido (o el botón Pagar que quedó en el checkout).
2. En la página del proveedor de prueba: **Aprobar pago** → "Pago aprobado" → abrir la boleta.
3. Recargar. Cerrar sesión, volver a entrar y abrir Mis pedidos: debe aparecer "Pagado".
4. `e3 pedido DT-… > …VAPI-VDB-pedido-pagado.txt`: PAGADO, 1 venta, 1 boleta, 1 evento y el correo.
5. `e3 rid` de S16b: debe pasar por gateway, payments, orders, inventory y clients.
6. Capturar el correo de `data\outbox`.

**P13 — Duplicados.**
- a) Usar el pedido pendiente de P14 (o crear otro con PROD-A ×1). Desde Mis pedidos → Pagar: en el checkout, **doble clic en Pagar**. En la página del proveedor, usar la flecha **Atrás** del navegador y pulsar Pagar otra vez; después Aprobar. Todas las respuestas de S14 deben traer el **mismo `pagoId`**, y `e3 pedido DT-…` debe mostrar 1 pago.
- b) En la consola, con la sesión de cliente1:
  `fetch('/api/v1/payments/sandbox/<PAG-… de P11>/aprobar',{method:'POST'}).then(r=>r.json()).then(console.log)`.
  Debe responder 200 con `duplicado: true`. `e3 pedido <DT de P11>` debe seguir con 1 venta, 1 boleta y 1 evento.

**P12 — Pago rechazado.** Crear un pedido con PROD-A ×1 → Pagar → **Rechazar pago**. Debe aparecer el mensaje de rechazo con la opción de reintentar. `e3 pedido DT-…`: pago RECHAZADO y 0 ventas.

**P15 — Payments caído.**
1. Crear un pedido con PROD-A ×1 y **no** pagarlo todavía.
2. En `run_all`, escribir `detener payments`.
3. Pulsar Pagar: debe aparecer un mensaje que indica que el pedido quedó pendiente y que se puede pagar desde Mis pedidos (502 en Red).
4. Escribir `iniciar payments`, esperar unos 5 s y, desde Mis pedidos → Pagar → Aprobar, completar el pago.
5. `e3 pedido DT-…`: PAGADO con 1 venta.

**P16 — Aviso del proveedor alterado** (solo escritorio). Ejecutar
`.venv\Scripts\python -m pytest "tests/test_stack.py::test_pago_con_datos_alterados_no_confirma" -v > …PYTEST.txt`.
Necesita los servicios en marcha: hacerla **antes de `salir`**, como último paso del bloque.

### Bloque D — RC3 Mis pedidos con GraphQL (RUN07, 08, 17 y 18)

Preparación: `e3 preparar-bloque D` → anotar **DT-1** (pagado) y **DT-2** (pendiente).

**P17 — Historial.** cliente1 → Mis pedidos. En Red debe haber **un solo** `POST /api/v1/graphql`; capturar la consulta (pestaña Payload) y la respuesta. DT-1 debe aparecer "Pagado" con pago aprobado y DT-2 "Pendiente de pago". `e3 pedido` de ambos. `e3 rid` de G01: debe pasar por graphql, orders, inventory (`/products/batch`) y payments.

**P18 — Pedido ajeno.** En **incógnito**, como cliente2, abrir `http://localhost:8000/mis-pedidos.html?id=<DT-1>`: debe decir "Pedido no encontrado". En la consola: `fetch('/api/v1/orders/<DT-1>').then(r=>r.status)` → 404.

**P19 — Payments caído.** Con cliente1: `detener payments` → recargar Mis pedidos. Debe aparecer el aviso "Información incompleta", sin mostrar el pago como aprobado. Luego `iniciar payments`, esperar unos 5 s y recargar: el estado del pago vuelve.

**P20 — Consulta sobre el límite** (solo escritorio). En la consola de cliente1:
`fetch('/api/v1/graphql',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({query:'{__schema{types{fields{type{ofType{name}}}}}}'})}).then(r=>r.json()).then(console.log)`.
Anotar **exactamente** lo que responde. La pre-verificación indica que hoy **será aceptada** (problema A10): en ese caso la prueba queda **fallida** y se abre la incidencia. No se cambia el criterio.

**P21 — Sin sesión.** Cerrar sesión y abrir Mis pedidos: debe pedir iniciar sesión, y G01 debe responder 401 `NO_AUTENTICADO`.

**P22 — Campo `cliente`** (solo RUN07). En la consola de cliente1 (ventana normal) y de despacho (incógnito):
`fetch('/api/v1/graphql',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({query:'{ resumenPedido(id:"<DT-1>"){ id cliente{ nombreCompleto telefono } } }'})}).then(r=>r.json()).then(console.log)`.
Para cliente1, `cliente` debe ser `null`; para despacho, el nombre y teléfono de María Pérez Soto.

### Bloque E — RC4 Despacho (RUN09, 10, 19 y 20)

Preparación: `e3 preparar-bloque E` → anotar **DT-3** (pagado primero), **DT-4** (pagado después, cliente2) y **DT-5** (pendiente).

**P23 — Panel y avance.**
1. En incógnito, iniciar sesión como despacho → ícono de persona → **Panel de despacho**. DT-3 debe aparecer antes que DT-4, y DT-5 no debe aparecer. Debe verse el nombre y teléfono del cliente.
2. **Avanzar a En preparación** en DT-3. S32 debe responder 200, aparecer el mensaje verde y DT-3 salir de la lista de pagados.
3. Cambiar el filtro a **En preparación** → en DT-3, **Orden de despacho**. S33 debe responder 200 y la orden se ve en la ventana.
4. En la ventana normal, como cliente1, abrir Mis pedidos: DT-3 debe decir "En preparación".
5. `e3 pedido <DT-3>`.

**P24 — Cliente en el panel.**
1. Como cliente1, abrir `http://localhost:8000/panel-despacho.html`: debe decir "No tienes permiso para ver esta página", sin pedidos, y S31 debe responder 403.
2. En la consola: `fetch('/api/v1/admin/orders/<DT-4>/status',{method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify({estado:'EN_PREPARACION'})}).then(r=>r.status)` → 403.
3. `e3 pedido <DT-4>`: sigue PAGADO.

**P25 — Transición inválida y orden sin pago** (solo escritorio). En la consola de despacho:
- `fetch('/api/v1/admin/orders/<DT-4>/status',{method:'PUT',headers:{'Content-Type':'application/json'},body:JSON.stringify({estado:'LISTO'})}).then(r=>r.json()).then(console.log)` → 409 `TRANSICION_INVALIDA`.
- `fetch('/api/v1/admin/orders/<DT-5>/dispatch-order').then(r=>r.json()).then(console.log)` → 409 `NO_PAGADO`.
- `e3 pedido <DT-4>`: sigue PAGADO.

### Bloque F — Transversales (RUN21)

| Prueba | Cómo | Nota |
|---|---|---|
| P26 Vault | Solo si alguien tiene Docker (D04). Seguir la ficha | Sin Docker: **bloqueada**, con el motivo "D04 sin resolver"; RI05 no se declara demostrado |
| P27 Responsivo | Recorrer las 17 páginas en 1366×768 y en 390×844: menú ☰, modal de acceso, carrito, checkout con un error de validación (confirmar sin dirección), Mis pedidos y panel. Una captura por página y viewport | Buscar barra de desplazamiento horizontal y textos que se tapan |
| P28 Registro | Seguir la ficha. El código llega a `backend\data\outbox`; **taparlo** en la captura | La clave nueva no se anota |
| P29 Anulación | Preparación: `e3 crear-pedido cliente1@ejemplo.cl 1 1 --pagar` dos veces. Avanzar uno a "En preparación" desde el panel. En Mis pedidos, anular el otro con el motivo `Cliente cambió de opinión` | En el que está en preparación no aparece "Anular pedido" |
| P30 Mi perfil | Como cliente1: ícono de persona → **Mi perfil** → teléfono `+56933334444` → Guardar cambios → recargar. RUN y correo aparecen como texto, no como campos editables | S09 200 en Red |
| P31 Productos | Como admin (incógnito): ícono de persona → **Productos y stock** → en Galletas chips de chocolate, desactivar "Disponible para la venta" → **Guardar disponibilidad**. En la ventana normal, sin sesión, recargar la Carta: "Agotado" | S22 200 en Red |
| P32 Reporte | Preparación: `e3 crear-pedido cliente1@ejemplo.cl 1 1 --pagar`, `e3 crear-pedido cliente2@ejemplo.cl 9 2 --pagar` y `e3 crear-pedido cliente1@ejemplo.cl 17 3 --pagar`; anotar los totales. Como dueña: **Reporte de ventas** → Consultar (por día). Luego Desde `2026-12-31`, Hasta `2026-12-01` → Consultar | Total del día = suma de los tres totales; rango invertido → 400 `RANGO_INVALIDO` con el mensaje |
| P33 | `.venv\Scripts\python -m pytest "tests/test_stack.py::test_admin_desde_cliente_denegado" -v` | Con run_all en marcha, al final de la RUN |

## 5. Al terminar las 21 RUN

- `e3 revisar todo`: revisión final de secretos en todo el expediente.
- `e3 indicadores`: calcula los 4 indicadores de la pauta en `06-resultados-calculo.md` y regenera la matriz de trazabilidad (`trazabilidad.xlsx`). Se puede ejecutar después de cada RUN para ver el avance.
- La planilla queda lista para la Etapa 6. Las incidencias abiertas pasan a la Etapa 5 (corrección y revalidación con una etiqueta nueva).
