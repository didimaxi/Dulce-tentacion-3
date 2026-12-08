# Contratos actualizados (Etapa 3)

**Qué es este documento.** Describe cada ruta pública del sistema **tal como funciona en el código integrado** (`backend/services/*/main.py`, revisado el 2026-12-08), quién la consume en el frontend y con qué criterio se prueba. Donde la integración reveló una diferencia con lo que se suponía (informe E2, frontend anterior o diagnóstico), se registra en §6 con su tratamiento. No reemplaza al código: si difieren, manda el código y este documento se corrige.

## 1. Convenciones comunes

| Tema | Contrato |
|---|---|
| Entrada única | Todo pasa por el gateway: `http://localhost:8000/api/v1/…`. Una ruta que no está en la tabla `RUTAS` del gateway responde 404 `RUTA_NO_ENCONTRADA`. Los servicios internos (puertos 9100–9105) rechazan llamadas sin `X-Internal-Secret` |
| Mismo origen | El gateway sirve también el frontend. En métodos distintos de GET, un `Origin` fuera de `ALLOWED_ORIGINS` recibe 403 `ORIGEN_NO_PERMITIDO` |
| Sesión | Cookie `session_token`: HttpOnly, SameSite=Lax, 900 s, `Secure` si `COOKIE_SECURE=1`. El navegador nunca la lee. El gateway la valida en auth (`/introspect`) y reenvía la identidad como `X-User-Id`, `X-User-Name`, `X-User-Roles`; las cabeceras de identidad que mande el navegador se descartan |
| Roles | `cliente`, `admin`, `despacho`, `dueno`. Sin sesión válida → 401 `NO_AUTENTICADO` (y se borra la cookie); con sesión pero sin el rol → 403 `SIN_PERMISO` |
| Formato de error | `{"error": "<CODIGO>", "mensaje": "<texto>"}` y, según el caso, campos extra: `campos` (400 `VALIDACION`, lista de campos inválidos) o `productos` (409 `SIN_STOCK`, ids sin stock) |
| Validación | Los cuerpos se validan con Pydantic: cualquier campo faltante o fuera de rango → 400 `VALIDACION` con `campos` |
| Trazabilidad | Toda respuesta trae `X-Request-Id` (12 hex). El mismo rid aparece en el log del gateway y de cada servicio que la solicitud tocó (`backend/logs/<sesión>/*.log`) |
| Límite de solicitudes | Por IP: 20/min en S03, S04 y S05; 300/min en el resto → 429 `DEMASIADAS_SOLICITUDES` con `Retry-After: 60` |
| Fallas de dependencias | El gateway espera 5 s: servicio caído → 502 `SERVICIO_NO_DISPONIBLE`; sin respuesta a tiempo → 504 `TIEMPO_AGOTADO`; auth caído al validar la sesión → 503 `AUTH_NO_DISPONIBLE` |
| Paginación | `{"items": [...], "page": n, "total": n}` en las listas (salvo S02, S34 y los arreglos de GraphQL) |
| Fechas | ISO 8601 con zona horaria (`2026-12-08T19:12:03-03:00`) en pedidos y anulaciones; fechas simples `AAAA-MM-DD` en filtros y ventas |
| Montos | Enteros en pesos chilenos (sin decimales) |

## 2. Rutas públicas

Columna **Consume**: archivo del frontend que la llama (o "—" si ninguna pantalla la usa; "script" = `e3_verificar.py` o pruebas). Columna **Prueba**: criterio y ficha del protocolo.

### 2.1 Catálogo y cuentas

| ID | Método y ruta | Roles | Entrada | Respuesta correcta | Errores propios | Consume | Prueba |
|---|---|---|---|---|---|---|---|
| S01 | GET `/products` | anónimo | `category`, `q`, `available`, `page` (≥1), `limit` (1–50, def. 20) | 200 `{items:[{id,nombre,descripcion,categoria,precio,emoji,destacado,disponible}],page,total}`. Solo productos activos. `disponible` = marcado disponible **y** stock libre > 0 | 400 `VALIDACION` (limit > 50) | `catalogo.js` | CA01–CA04 · P01–P03, P34 |
| S02 | GET `/categories` | anónimo | — | 200 `[{id,nombre}]` de categorías con algún producto disponible | — | — | — |
| S03 | POST `/auth/register` | anónimo | `{run,correo,clave,nombreCompleto,direccion,comuna,provincia,region,telefono,fechaNacimiento,sexo}`; clave ≥ 10; sexo `M`/`F`/`O`; teléfono `^\+?[0-9 ]{8,15}$` | 201 `{id,correo,estado:"PENDIENTE_VERIFICACION"}`; envía un código de 6 dígitos (vence en 15 min) a `data/outbox` | 400 `RUN_INVALIDO`, `CORREO_INVALIDO`, `CLAVE_DEBIL`, `VALIDACION`; 409 `CLIENTE_EXISTE` | `registro.js` | CA30 · P28 |
| S04 | POST `/auth/verify-email` | anónimo | `{correo,codigo,clave?}` | 200 `{estado:"ACTIVO"}` | 422 `CODIGO_INVALIDO`; 429 `DEMASIADOS_INTENTOS` (5 códigos errados) | `registro.js` | CA30 · P28 |
| S05 | POST `/auth/login` | anónimo | `{correo,clave}` | 200 `{usuario:{id,nombre,roles},expiraEn:900}` + `Set-Cookie: session_token` | 401 `CREDENCIALES`; 429 `BLOQUEADO` (5 fallos → 5 min) | `main.js` | CA05, CA06 · P04, P05 |
| S06 | GET `/auth/me` | todos | — | 200 `{id,nombre,roles}` (lo responde el gateway) | 401 | `main.js` | CA05, CA08 · P04, P07 |
| S07 | POST `/auth/logout` | todos | — | 204; borra la cookie y la sesión en auth | 401 | `main.js` | CA08 · P07 |
| S08 | GET `/clients/me` | cliente | — | 200 `{id,run,nombreCompleto,direccion,comuna,provincia,region,fechaNacimiento,sexo,correo,telefono,activo}` | 404 | `checkout.js` (precarga la dirección), `mi-perfil.js` | CA32 · P30 |
| S09 | PUT `/clients/me` | cliente | `{nombreCompleto,direccion,comuna,provincia,region,telefono}` (todos obligatorios). RUN, correo, nacimiento y sexo **no** se pueden cambiar | 200 con el perfil completo | 400 `VALIDACION` | `mi-perfil.js` | CA32 · P30 |

### 2.2 Pedidos, pago y boleta

| ID | Método y ruta | Roles | Entrada | Respuesta correcta | Errores propios | Consume | Prueba |
|---|---|---|---|---|---|---|---|
| S10 | POST `/orders` | cliente | `{tipoEntrega:"despacho"\|"retiro",direccion?,comuna?,items:[{productoId,cantidad 1–50}] (1–30)}`. **Precio y total no se aceptan del cliente**: los fija inventory | 201 pedido `{id:"DT-…",clienteId,estado:"PENDIENTE_PAGO",tipoEntrega,direccion,comuna,total,creado,pagadoEn:null,items:[{productoId,nombre,cantidad,precioUnitario}],anulacion:null}`; reserva stock | 422 `DIRECCION_REQUERIDA`, `FUERA_COBERTURA` (6 comunas de `COBERTURA_COMUNAS`); 409 `SIN_STOCK` + `productos` | `checkout.js` | CA07, CA09, CA10, CA14 · P06, P08–P10, P14 |
| S11 | GET `/orders` | cliente | `page`, `limit`, `estado` | 200 lista paginada de los pedidos propios | — | — (Mis pedidos usa G01) | P06, P14 (consola) |
| S12 | GET `/orders/{id}` | todos | — | 200 pedido. Cliente: solo los propios; personal interno: cualquiera | 404 `NO_ENCONTRADO` (no distingue "no existe" de "es ajeno") | `checkout.js` (`?pedido=`), script | CA19 · P18 |
| S13 | POST `/orders/{id}/cancellation` | cliente, admin | `{motivo}` (5–200) | 201 `{anulacionId,pedidoId,estado:"ANULADO"}`; libera la reserva o devuelve el stock; si estaba pagado, `reembolsoPendiente` | 409 `NO_ANULABLE` (solo `PENDIENTE_PAGO` o `PAGADO`); 404 | `mis-pedidos.js` | CA31 · P29 |
| S14 | POST `/orders/{id}/payments` | cliente | cabecera `Idempotency-Key` (recomendada) | 201 `{pagoId:"PAG-…",urlPago:"/pago.html?pagoId=…&pedido=…",estado}`. Con la misma clave devuelve el **mismo** pago | 409 `NO_PAGABLE`; 404 | `checkout.js` | CA11, CA13, CA16 · P11, P13, P15 |
| S15 | GET `/orders/{id}/payments` | cliente, admin | — | 200 `{pagoId,estado}` (el pago más reciente) | 404 | script | CA11 · P11 |
| S16 | POST `/payments/webhook` | anónimo (proveedor) | evento `{eventoId,pagoId,estado:"APROBADO"\|"RECHAZADO",monto}` firmado con HMAC-SHA256 en `X-Provider-Signature` | 200 `{ok:true}`; repetido por `eventoId` → `{ok:true,duplicado:true}` | 401 `FIRMA_INVALIDA`; 422 `MONTO_NO_COINCIDE`; 404 `PAGO_DESCONOCIDO`; 400 `ESTADO_INVALIDO`; 409 `PEDIDO_ANULADO` | pytest | CA17 · P16 |
| S16b | POST `/payments/sandbox/{pagoId}/{aprobar\|rechazar}` | cliente | — | Igual que S16: arma el evento con el monto del pago y lo procesa. Solo con `PAYMENTS_SANDBOX=1` (**doble de prueba** del proveedor) | 404 (pago ajeno, decisión inválida o sandbox apagado) | `pago.js` | CA11–CA13 · P11–P13 |
| S17 | GET `/orders/{id}/receipt` | cliente, admin | — | 200 `text/html` con la boleta (folio, ítems, total) | 409 `NO_PAGADO`; 404 | `pago.js`, `mis-pedidos.js` (enlace) | CA11 · P11 |

Efectos de un pago aprobado (S16/S16b → orders): pedido `PAGADO` con `pagadoEn`; inventory confirma la reserva (baja `stock` y `reservado`); 1 venta en `CAJA-VIRTUAL-01`; 1 boleta; 1 correo a `data/outbox` (**doble de prueba** del correo).

### 2.3 Administración, despacho y reportes

| ID | Método y ruta | Roles | Entrada | Respuesta correcta | Errores propios | Consume | Prueba |
|---|---|---|---|---|---|---|---|
| S18 | GET `/admin/products` | admin, dueño | `categoria`, `disponible`, `page` (50 por página) | 200 lista con `stock`, `reservado` y `activo` además de los campos de S01 (incluye inactivos) | `admin-productos.js`, script | CA33 · P31 |
| S19 | POST `/admin/products` | admin, dueño | `{nombre 2–100,descripcion ≤300,categoria 2–40,precio 1–10.000.000,emoji ≤8,destacado,stock ≥0}` | 201 producto completo | 400 `VALIDACION` | `admin-productos.js` | CA33 (I06) |
| S20 | PUT `/admin/products/{id}` | admin, dueño | igual que S19 sin `stock` | 200 producto completo | 404 | `admin-productos.js` | CA33 (I06) |
| S21 | DELETE `/admin/products/{id}` | admin, dueño | — | 200 `{id,activo:false}` (baja lógica); deja de aparecer en S01 | 404 | `admin-productos.js` | CA33 (I06) |
| S22 | PUT `/admin/products/{id}/availability` | admin, dueño | `{disponible,stock ≥0}` | 200 `{id,disponible,stock}` | 409 `STOCK_MENOR_A_RESERVADO`; 404 | `admin-productos.js`, script | CA02, CA33 · P02, P31 |
| S23 | GET `/admin/clients` | admin | `q` (RUN o nombre), `estado`, `page` (20) | 200 lista de clientes | — | — | — |
| S24 | POST `/admin/clients` | admin | como S03, sin clave | 201 (el cliente define su clave al verificar con S04) | como S03 | — | CA35 (parcial) |
| S25 | PUT `/admin/clients/{id}` | admin | perfil + `fechaNacimiento`, `sexo` | 200 | 404 | — | — |
| S26 | DELETE `/admin/clients/{id}` | admin | — | 200 `{id,estado:"INACTIVO"}`; también desactiva la cuenta en auth | 404 | — | — |
| S27 | GET `/admin/users` | admin | `rol`, `activo`, `page` | 200 lista `{id,nombreCompleto,correo,rol,activo,estado}` | — | — | — |
| S28 | POST `/admin/users` | admin | `{nombreCompleto,correo,rol:"ADMIN"\|"DESPACHO"\|"DUENO"}` | 201 `{id,correo,rol,estado:"PENDIENTE_VERIFICACION"}` | 409 `CORREO_EXISTE` | — | CA35 (parcial) |
| S29 | PUT `/admin/users/{id}` | admin | `{nombreCompleto,rol}` | 200 | 409 `AUTO_CAMBIO` (quitarse el rol admin) | — | — |
| S30 | DELETE `/admin/users/{id}` | admin | — | 200 `{id,estado:"INACTIVO"}` | 409 `AUTO_CAMBIO` | — | — |
| S31 | GET `/admin/orders` | admin, despacho, dueño | `estado`, `desde`, `hasta` (AAAA-MM-DD sobre `creado`), `orden=llegada` (por `pagadoEn` ascendente; si no, más nuevo primero), `page` (50) | 200 lista paginada de pedidos (sin datos del cliente) | — | `panel-despacho.js` | CA24, CA27 · P23, P24 |
| S32 | PUT `/admin/orders/{id}/status` | admin, despacho | `{estado}` | 200 `{id,estado}`. Solo el paso siguiente: `PAGADO → EN_PREPARACION → LISTO → EN_DESPACHO → ENTREGADO`; un retiro puede pasar de `LISTO` a `ENTREGADO` | 409 `TRANSICION_INVALIDA`; 404 | `panel-despacho.js` | CA25, CA26 · P23, P25 |
| S33 | GET `/admin/orders/{id}/dispatch-order` | admin, despacho | — | 200 `text/html` con cliente, teléfono, dirección e ítems | 409 `NO_PAGADO` (pendiente o anulado); 404 | `panel-despacho.js` (en iframe con `sandbox`) | CA25, CA26 · P23, P25 |
| S34 | GET `/admin/reports/sales` | admin, dueño | `desde`, `hasta` (def. últimos 30 días), `agruparPor=dia\|producto` | 200 `[{periodo,ventas,unidades}]` ordenado por periodo; se calcula desde la tabla de ventas | 400 `FECHA_INVALIDA`; 400 `RANGO_INVALIDO` (desde > hasta, > 366 días o agrupación desconocida) | `reporte-ventas.js` | CA34 · P32 |

## 3. GraphQL (G01)

`POST /api/v1/graphql` · roles: todos los autenticados · `{"query": "...", "variables": {...}}`. Sin sesión, el gateway responde 401 antes de llegar a graphql. GraphQL responde 200 aunque haya errores: el cliente debe revisar `errors`.

```graphql
type Query {
  miHistorial(first: Int = 10, offset: Int = 0): [ResumenPedido!]!   # solo rol cliente; first se limita a 1..20
  resumenPedido(id: String!): ResumenPedido                           # null si no existe o no es visible (CA19)
}
type ResumenPedido {
  id: String!  estado: String!  total: Int!  creado: String!
  entrega: Entrega!          # orders: { tipo direccion comuna }
  items: [ItemPedido!]!      # orders + inventory: { nombre descripcion cantidad precioUnitario }
  pago: Pago                 # payments: { estado } — null si no hay pago o payments no responde
  cliente: ClienteResumen    # clients: { nombreCompleto telefono } — SOLO personal interno; null para clientes (CA20)
  advertencias: [String!]!   # p. ej. "Estado de pago no disponible" cuando un subsistema falla (CA21)
}
```

- Límite configurado: `QueryDepthLimiter(max_depth=4)`. **No es efectivo para consultas de introspección** (problema A10, observado en la pre-verificación; se confirma o descarta en P20).
- Consumidores: `mis-pedidos.js` (`miHistorial`, `resumenPedido`) y `panel-despacho.js` (`resumenPedido.cliente` de varios pedidos en una consulta con alias).

## 4. Contratos internos (servicio a servicio)

No se exponen al navegador; todos exigen `X-Internal-Secret` del servicio destino y propagan `X-Request-Id`.

| Llamador → destino | Ruta | Para qué |
|---|---|---|
| gateway → auth | POST `/introspect`, `/logout` | Validar y cerrar sesiones |
| clients → auth | POST `/internal/usuarios`, PUT `/internal/usuarios/{id}` | Crear la credencial al registrar; desactivar |
| orders → inventory | POST `/reservations`, `/reservations/{pedido}/commit`, `/reservations/{pedido}/release` | Reservar al crear, confirmar al pagar, liberar o devolver al anular |
| payments → orders | GET `/internal/orders/{id}`, POST `/internal/orders/{id}/payment-approved` | Validar dueño y monto; aplicar el pago (idempotente: si ya estaba pagado responde `duplicado`) |
| orders, graphql → clients | GET `/internal/clients/{id}` | Correo para la boleta; nombre y teléfono para despacho |
| graphql → orders, inventory, payments | GET `/orders`, `/orders/{id}`, `/products/batch?ids=`, `/orders/{id}/payments` | Armar `ResumenPedido` con la identidad del usuario |

## 5. Dobles de prueba y simulaciones declaradas

| Componente | Qué hay en su lugar | Dónde se activa |
|---|---|---|
| Proveedor de pago | `pago.html` + S16b: el cliente decide aprobar o rechazar; el evento se procesa por el mismo camino que un webhook firmado | `PAYMENTS_SANDBOX=1` (por defecto, A24) |
| Correo | Archivos en `backend/data/outbox` | Siempre en modo local |
| Vault | En modo local los secretos salen de `.env` (`origen=env` en el log); Vault solo en Docker (P26, D04) | `VAULT_ADDR` |

## 6. Diferencias encontradas al integrar y su tratamiento

| N.° | Diferencia | Dónde apareció | Tratamiento |
|---|---|---|---|
| C01 | El frontend tenía 28 productos fijos en el HTML; el backend sirve 18 desde el seed | I01 (A02) | La vitrina consume S01 (D01) |
| C02 | El carrito identificaba productos por nombre; S10 exige `productoId` | I01 | Carrito por `productoId`; ítems antiguos se descartan |
| C03 | El registro del frontend enviaba 3 campos y clave ≥ 4; S03 exige 11 campos, clave ≥ 10 y verificación por correo (S04) | I02 (A04) | `registro.html` con los 11 campos y el paso de verificación |
| C04 | Sesión simulada en `localStorage` con contraseñas en texto plano | I02 (A01) | Sesión real por cookie HttpOnly (S05–S07); limpieza de las claves antiguas |
| C05 | S14 devolvía `urlPago` a una página que no existía | I03 (A03) | `pago.html` como página del proveedor de prueba |
| C06 | Textos de despacho: "toda la RM con costo fijo" frente a 6 comunas sin costo en el backend | I03 (A18) | Textos alineados al backend |
| C07 | S10 no tiene idempotencia: dos envíos crean dos pedidos | Diagnóstico (A13) | Mitigado en la interfaz (botón bloqueado, P14). Pendiente en el backend |
| C08 | El tipo `Pago` de GraphQL no trae `pagoId` | I04 | Se paga por `checkout.html?pedido=` (S14 con clave de idempotencia por pedido) |
| C09 | `reembolsoPendiente` llega como `1`/`0`, no como booleano | I04 | Sin efecto en la interfaz; se interpreta como booleano |
| C10 | S31 no trae nombre ni teléfono del cliente | I05 | Se obtienen con G01 `resumenPedido.cliente` |
| C11 | S33 arma HTML con nombre, teléfono y dirección del cliente **sin escapar** | I05 (A27) | Se muestra en un iframe con `sandbox` vacío; corrección en el backend en la Etapa 5 |
| C12 | S17 (boleta) también arma HTML sin escapar los nombres de producto. Riesgo menor que C11: los nombres solo los escriben admin y dueño (S19, S20) | Revisión para este documento | Se registra; se corrige junto con C11 |
| C13 | S34 suma ventas desde la tabla de ventas, que **no** se descuenta al anular un pedido pagado: un pedido pagado y luego anulado sigue contando en el reporte | Revisión para este documento | Se registra como observación. P32 usa pedidos pagados sin anular, así que no la ejercita; decidir en la revisión cruzada si se agrega una ficha |
| C15 | S18 entrega `disponible` ya calculado (marcado disponible **y** con stock libre); no hay un campo con solo la marca que pone el admin. Con stock libre 0 no se sabe si está marcado o no | I06 (pantalla de productos) | La pantalla muestra el interruptor activado cuando no hay stock libre y lo explica junto al producto; agregar el campo en S18 queda como mejora |
| C14 | Profundidad de GraphQL: el límite de 4 no se aplica a la introspección | Pre-verificación I04 (A10) | Se confirma o descarta en P20; corrección en la Etapa 5 |
