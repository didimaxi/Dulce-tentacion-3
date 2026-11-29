"""GraphQL Gateway privado: agrega orders, inventory, payments y clients. No accede a bases de datos ajenas."""
import strawberry
from strawberry.extensions import QueryDepthLimiter
from strawberry.fastapi import GraphQLRouter
from fastapi import HTTPException
from common.lib import *

app = mkapp("graphql", "graphql_in")
STAFF = ("admin", "despacho", "dueno")


@strawberry.type
class ItemPedido:
    nombre: str
    descripcion: str | None
    cantidad: int
    precio_unitario: int


@strawberry.type
class Pago:
    estado: str


@strawberry.type
class Entrega:
    tipo: str
    direccion: str | None
    comuna: str | None


@strawberry.type
class ClienteResumen:
    nombre_completo: str
    telefono: str


@strawberry.type
class ResumenPedido:
    id: str
    estado: str
    total: int
    creado: str
    items: list[ItemPedido]
    entrega: Entrega
    pago: Pago | None
    cliente: ClienteResumen | None
    advertencias: list[str]


def ctx(request: Request):
    return {"who": get_who(request), "rid": request.headers.get("x-request-id")}


def resumen(p, who, rid):
    adv, desc, pago, cliente = [], {}, None, None
    ids = ",".join(str(i["productoId"]) for i in p["items"])
    try:  # una sola llamada por lote evita consultar inventory por cada ítem
        r = call("inventory", "GET", "/products/batch", params={"ids": ids}, rid=rid)
        desc = {x["id"]: x["descripcion"] for x in r.json()} if r.status_code == 200 else {}
        if r.status_code != 200:
            adv.append("Descripciones no disponibles")
    except HTTPException:
        adv.append("Descripciones no disponibles")
    try:
        r = call("payments", "GET", f"/orders/{p['id']}/payments", who=who, rid=rid)
        pago = Pago(estado=r.json()["estado"]) if r.status_code == 200 else None
    except HTTPException:
        adv.append("Estado de pago no disponible")
    if who.has(*STAFF):  # campo restringido: solo personal interno
        try:
            r = call("clients", "GET", f"/internal/clients/{p['clienteId']}", rid=rid)
            cliente = ClienteResumen(nombre_completo=r.json()["nombreCompleto"], telefono=r.json()["telefono"]) if r.status_code == 200 else None
        except HTTPException:
            adv.append("Datos del cliente no disponibles")
    return ResumenPedido(
        id=p["id"], estado=p["estado"], total=p["total"], creado=p["creado"],
        items=[ItemPedido(nombre=i["nombre"], descripcion=desc.get(i["productoId"]), cantidad=i["cantidad"], precio_unitario=i["precioUnitario"]) for i in p["items"]],
        entrega=Entrega(tipo=p["tipoEntrega"], direccion=p["direccion"], comuna=p["comuna"]),
        pago=pago, cliente=cliente, advertencias=adv)


@strawberry.type
class Query:
    @strawberry.field
    def resumen_pedido(self, info: strawberry.Info, id: str) -> ResumenPedido | None:
        who = need(info.context["who"])
        r = call("orders", "GET", f"/orders/{id}", who=who, rid=info.context["rid"])
        if r.status_code == 404:
            return None
        if r.status_code != 200:
            raise Exception("No se pudo consultar el pedido")
        return resumen(r.json(), who, info.context["rid"])

    @strawberry.field
    def mi_historial(self, info: strawberry.Info, first: int = 10, offset: int = 0) -> list[ResumenPedido]:
        who = need(info.context["who"], "cliente")
        first = max(1, min(first, 20))
        r = call("orders", "GET", "/orders", who=who, params={"limit": 100}, rid=info.context["rid"])
        if r.status_code != 200:
            raise Exception("No se pudo consultar el historial")
        return [resumen(p, who, info.context["rid"]) for p in r.json()["items"][offset: offset + first]]


schema = strawberry.Schema(Query, extensions=[QueryDepthLimiter(max_depth=4)])
app.include_router(GraphQLRouter(schema, path="/graphql", context_getter=ctx, graphql_ide=None))
