# Arquitectura y decisiones (Módulos 2 a 10)

## Módulo 3 – Sistemas
| Sistema | Autoridad sobre | Dependencias | Identidad requerida | Ante fallos |
|---|---|---|---|---|
| inventory | Productos, stock, reservas | ninguna | `inventory_in` | orders no crea el pedido (503) |
| orders | Estado oficial del pedido, venta, boleta | inventory, clients | `orders_in` | Sin inventory no hay pedido; sin clients la boleta queda sin enviar |
| clients | Datos personales | auth | `clients_in` | El registro falla sin crear la cuenta (503) |
| payments | Estado del pago | orders | `payments_in` + firma HMAC | Si orders no responde, el aviso devuelve error y el proveedor reintenta |
| auth | Credenciales y sesiones | ninguna | `auth_in` | El gateway responde 503 |

Estados del pedido: `PENDIENTE_PAGO → PAGADO → EN_PREPARACION → LISTO → EN_DESPACHO → ENTREGADO`; `ANULADO` desde PENDIENTE_PAGO o PAGADO. Solo orders decide las transiciones y solo payments, vía aviso firmado, hace pasar a PAGADO.
Reserva de stock: al crear el pedido se reserva; al pagarse se confirma (descuenta stock); al anular se libera. Un aviso duplicado no se procesa dos veces (`eventoId` único).

## Módulo 4 – Permisos (el gateway filtra por ruta y cada servicio vuelve a verificar)
| Rol | Puede |
|---|---|
| Visitante | S01, S02, S03, S04, S05 |
| Cliente | S06 a S17 y GraphQL; solo sobre sus propios pedidos y pagos (404 si son ajenos) |
| Administrador | Todo lo administrativo (S18 a S34), anular pedidos y ver boletas |
| Dueño | Productos, listado de pedidos, reportes |
| Encargado de despacho | Listar pedidos, avanzar estado, orden de despacho |
| Proveedor de pagos | Solo S16, con firma HMAC válida |
Sin permisos operativos: el dueño no modifica pedidos ni clientes; los clientes reciben la boleta por correo.

## Módulo 5 y 6 – Gateway, rutas y fronteras de confianza
- Un solo gateway (`services/gateway/main.py`): el sistema tiene un único tipo de cliente externo. Políticas: ruta permitida, sesión por introspección, roles, límite de solicitudes (20/min en `/auth`, 300/min el resto), verificación de `Origin`, tiempo de espera de 5 s, errores controlados y logs con `rid` sin secretos.
- Frontera pública/privada: solo el gateway es público. El gateway descarta cabeceras `X-User-*` del navegador y agrega las verificadas. Cada servicio exige su `X-Internal-Secret` (403 si falta) y revalida roles y propiedad.
- Solicitud autorizada: cookie → introspección en auth → rol permitido → servicio con secreto e identidad → respuesta. Denegada: sin cookie 401; rol insuficiente 403; recurso ajeno 404 desde el servicio.

## Módulo 7 – Datos
| Dato | Clasificación | Custodio | Protección |
|---|---|---|---|
| Catálogo | Público | inventory | Solo campos públicos; sin stock exacto |
| RUN, dirección, fecha de nacimiento, sexo, teléfono, correo | Personal | clients | Solo el dueño y el administrador; nunca en logs ni en el catálogo |
| Clave | Credencial | auth | scrypt con sal; nunca se devuelve |
| Token de sesión | Credencial | auth guarda su hash SHA-256 | Cookie HttpOnly SameSite=Lax; vence en 15 min; logout lo revoca |
| Secretos de integración | Secreto | Vault o `.env` | Fuera del código y del navegador |
Secretos del cliente: **no** se custodian claves ni datos de tarjeta de clientes. El pago ocurre en la plataforma del proveedor; aquí solo se guarda el estado.
Eliminación: clientes, usuarios, productos y pedidos tienen baja lógica para conservar el historial; los datos personales se conservan mientras existan pedidos.

## Módulo 8 – GraphQL privado (`services/graphql/main.py`)
`resumenPedido(id)` combina orders (estado y líneas), inventory (descripciones en una sola llamada por lote), payments (estado del pago) y clients (campo `cliente`, solo personal interno). `miHistorial(first, offset)` limita a 20. Profundidad máxima 4. Si inventory o payments fallan, la respuesta llega con `advertencias`. La propiedad la decide orders con la identidad propagada: un pedido ajeno devuelve `null`.

## Módulo 9 – ADR: analítica y gRPC
- **Contexto:** pastelería con decenas de pedidos diarios; el reporte de ventas agrupa por día o producto en un rango de hasta 366 días.
- **Alternativas:** servicio de analítica con big data; comunicación gRPC; reporte directo en orders.
- **Decisión:** no implementar servicio de analítica ni gRPC. El reporte se calcula en orders sobre la tabla de ventas; REST con timeouts basta para llamadas unarias de baja frecuencia y no hay streaming.
- **Consecuencias:** si el volumen creciera (proyección: más de 100.000 ventas por rango), se separaría la analítica en un servicio propio con réplica de lectura. Sin medición de carga todavía: es una proyección, no una medición.

## Módulo 10 – Pruebas ejecutadas (`tests/test_stack.py`, 13 pruebas)
| Caso | Prueba |
|---|---|
| Catálogo anónimo | `test_catalogo_anonimo` |
| Operación protegida sin sesión | `test_operacion_protegida_sin_sesion` |
| Administración desde cliente | `test_admin_desde_cliente_denegado` |
| Pedido ajeno | `test_pedido_ajeno_no_visible` |
| Acceso directo al backend | `test_acceso_directo_al_backend_bloqueado`, `test_headers_de_identidad_falsos_se_ignoran` |
| Pago con datos alterados | `test_pago_con_datos_alterados_no_confirma`, `test_precio_del_navegador_se_ignora` |
| Pago duplicado, boleta, despacho | `test_flujo_pago_idempotente_boleta_y_anulacion` |
| Recuperación de stock | `test_anulacion_libera_stock` |
| Registro y verificación de correo | `test_registro_con_verificacion_de_correo` |
| GraphQL y campos por rol | `test_graphql_agregacion_y_campos_por_rol` |
| Logout | `test_logout_revoca_la_sesion` |
