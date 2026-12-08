# I04 — Mis pedidos con GraphQL (RC3): qué cambió y por qué

## Qué hace la pantalla

`mis-pedidos.html` envía **una** consulta a G01 (`POST /api/v1/graphql`):

```graphql
query Historial($first: Int!, $offset: Int!) {
  miHistorial(first: $first, offset: $offset) {
    id estado total creado
    entrega { tipo direccion comuna }
    items { nombre descripcion cantidad precioUnitario }
    pago { estado }
    advertencias
  }
}
```

El servicio graphql junta los datos de tres subsistemas: **orders** (el pedido, sus ítems y la entrega), **inventory** (la descripción de cada producto, en una sola llamada por lote) y **payments** (el estado del pago). Sin GraphQL, la pantalla tendría que hacer 1 + 2 × N llamadas REST. Esto cumple el requisito de "GraphQL con al menos dos subsistemas y una pantalla real" (RI04).

## Seguridad y errores

- **Sin sesión:** el gateway responde 401 antes de llegar a graphql (CA23).
- **Pedido ajeno:** `resumenPedido` devuelve `null`, igual que si no existiera, y la pantalla dice "Pedido no encontrado" sin mostrar nada del pedido (CA19).
- **Campo restringido:** `cliente` (nombre y teléfono) es `null` para el rol cliente y solo lo ve el personal interno (CA20). Lo decide el servidor, no la pantalla.
- **Error parcial:** si payments no responde, graphql entrega igual el pedido y agrega "Estado de pago no disponible" en `advertencias`. La pantalla muestra el aviso y oculta el estado del pago: no lo presenta como aprobado ni como pendiente (CA21).
- **Límite de consultas:** está configurado `QueryDepthLimiter(max_depth=4)`, pero la pre-verificación mostró que una consulta de introspección de profundidad 6 **es aceptada**. El esquema propio no pasa de 3 niveles y la librería no cuenta los campos `__` de introspección. Es el problema A10 y queda como defecto a corregir y revalidar (CA22).

## Otras acciones

- **Pagar** un pedido pendiente: lleva a `checkout.html?pedido=…` (I03).
- **Ver boleta** de un pedido pagado: S17.
- **Anular** con motivo (S13, RF03): solo en `PENDIENTE_PAGO` o `PAGADO`. Un pedido pagado queda con reembolso pendiente y su stock se repone. Desde `EN_PREPARACION` ya no se ofrece, y el backend responde 409 `NO_ANULABLE`.

## Preguntas probables

- **¿Por qué GraphQL aquí y no en todo el sitio?** Porque es la única pantalla que necesita combinar varios servicios en una vista. Para crear o modificar se usa REST (pedido, pago, anulación). Agregar GraphQL en otras pantallas no aportaría nada.
- **¿Por qué no hay gRPC ni servicio de analítica?** Por el ADR-001 de la Unidad 2: las llamadas son pocas, unarias y de baja frecuencia, y el reporte de ventas lo calcula orders.
