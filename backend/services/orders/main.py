"""Orders: pedidos, ciclo de vida, anulaciones, ventas en caja virtual, boletas, despacho y reportes."""
from html import escape as _escape
import os, uuid
from datetime import date, datetime, timedelta
from typing import Literal
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field
from common.lib import *

app = mkapp("orders", "orders_in")
db = DB("orders", """
create table if not exists pedidos(id text primary key, cliente_id text not null, estado text not null,
  tipo_entrega text not null, direccion text, comuna text, total integer not null, creado text not null, pagado_en text);
create table if not exists items(pedido_id text not null, producto_id integer not null, nombre text not null,
  cantidad integer not null, precio_unitario integer not null);
create table if not exists anulaciones(id text primary key, pedido_id text not null, motivo text not null,
  creado text not null, reembolso_pendiente integer not null default 0);
create table if not exists ventas(id integer primary key autoincrement, pedido_id text unique not null,
  total integer not null, fecha text not null, caja text not null);
create table if not exists boletas(folio integer primary key autoincrement, pedido_id text unique not null,
  html text not null default '', enviada integer not null default 0);""")
COBERTURA = {norm(c) for c in os.getenv("COBERTURA_COMUNAS", "Providencia,Santiago,Ñuñoa,Las Condes,Recoleta,Independencia").split(",")}
SIGUIENTE = {"PAGADO": "EN_PREPARACION", "EN_PREPARACION": "LISTO", "LISTO": "EN_DESPACHO", "EN_DESPACHO": "ENTREGADO"}
STAFF = ("admin", "despacho", "dueno")


def ahora():
    # Con zona horaria (p. ej. 2026-11-29T20:40:00-03:00): las evidencias deben indicar la zona.
    # Los primeros 10 caracteres siguen siendo la fecha, que es lo que usan los filtros desde/hasta.
    return datetime.now().astimezone().isoformat(timespec="seconds")


def pedido(oid):
    p = db.one("select * from pedidos where id=?", (oid,))
    if not p:
        return None
    p["items"] = db.all("select producto_id as productoId, nombre, cantidad, precio_unitario as precioUnitario from items where pedido_id=?", (oid,))
    p["anulacion"] = db.one("select id, motivo, creado, reembolso_pendiente as reembolsoPendiente from anulaciones where pedido_id=?", (oid,))
    return p


def vista(p):
    return {"id": p["id"], "clienteId": p["cliente_id"], "estado": p["estado"], "tipoEntrega": p["tipo_entrega"],
            "direccion": p["direccion"], "comuna": p["comuna"], "total": p["total"], "creado": p["creado"],
            "pagadoEn": p["pagado_en"], "items": p["items"], "anulacion": p["anulacion"]}


def visible(oid, w):
    p = pedido(oid)
    if not p or (p["cliente_id"] != w.id and not w.has(*STAFF)):
        err(404, "NO_ENCONTRADO", "Pedido no encontrado")
    return p


class Item(BaseModel):
    productoId: int
    cantidad: int = Field(gt=0, le=50)


class NuevoPedido(BaseModel):
    tipoEntrega: Literal["retiro", "despacho"]
    direccion: str | None = Field(None, max_length=200)
    comuna: str | None = Field(None, max_length=60)
    items: list[Item] = Field(min_length=1, max_length=30)


@app.post("/orders", status_code=201)
def crear(n: NuevoPedido, request: Request):
    w = need(get_who(request), "cliente")
    if n.tipoEntrega == "despacho":
        if not n.direccion or not n.comuna:
            err(422, "DIRECCION_REQUERIDA", "El despacho requiere dirección y comuna")
        if norm(n.comuna) not in COBERTURA:
            err(422, "FUERA_COBERTURA", "Despachamos solo dentro de la zona de cobertura")
    merged = {}
    for i in n.items:
        merged[i.productoId] = merged.get(i.productoId, 0) + i.cantidad
    oid = "DT-" + uuid.uuid4().hex[:8].upper()
    r = call("inventory", "POST", "/reservations", json={"pedidoId": oid, "items": [{"productoId": k, "cantidad": v} for k, v in merged.items()]})
    if r.status_code != 201:
        passthrough(r)
    lineas = r.json()["items"]
    try:
        with db.tx():
            db.run("insert into pedidos values(?,?,?,?,?,?,?,?,null)",
                   (oid, w.id, "PENDIENTE_PAGO", n.tipoEntrega, n.direccion if n.tipoEntrega == "despacho" else None,
                    n.comuna if n.tipoEntrega == "despacho" else None, sum(l["precioUnitario"] * l["cantidad"] for l in lineas), ahora()))
            for l in lineas:
                db.run("insert into items values(?,?,?,?,?)", (oid, l["productoId"], l["nombre"], l["cantidad"], l["precioUnitario"]))
    except Exception:
        call("inventory", "POST", f"/reservations/{oid}/release")
        raise
    return vista(pedido(oid))


@app.get("/orders")
def mis_pedidos(request: Request, page: int = 1, limit: int = 20, estado: str | None = None):
    w = need(get_who(request), "cliente")
    rows = db.all("select id from pedidos where cliente_id=? order by creado desc", (w.id,))
    ps = [vista(pedido(r["id"])) for r in rows]
    ps = [p for p in ps if not estado or p["estado"] == estado]
    return {"items": ps[(page - 1) * limit: page * limit], "page": page, "total": len(ps)}


@app.get("/orders/{oid}")
def detalle(oid: str, request: Request):
    return vista(visible(oid, need(get_who(request))))


class Anular(BaseModel):
    motivo: str = Field(min_length=5, max_length=200)


@app.post("/orders/{oid}/cancellation", status_code=201)
def anular(oid: str, a: Anular, request: Request):
    w = need(get_who(request), "cliente", "admin")
    with db.tx():
        p = db.one("select * from pedidos where id=?", (oid,))
        if not p or (p["cliente_id"] != w.id and not w.has("admin")):
            err(404, "NO_ENCONTRADO", "Pedido no encontrado")
        if p["estado"] not in ("PENDIENTE_PAGO", "PAGADO"):
            err(409, "NO_ANULABLE", "El pedido ya no puede anularse")
        r = call("inventory", "POST", f"/reservations/{oid}/release")
        if r.status_code != 200:
            passthrough(r)
        aid = "ANU-" + uuid.uuid4().hex[:6].upper()
        db.run("insert into anulaciones values(?,?,?,?,?)", (aid, oid, a.motivo, ahora(), int(p["estado"] == "PAGADO")))
        db.run("update pedidos set estado='ANULADO' where id=?", (oid,))
    return {"anulacionId": aid, "pedidoId": oid, "estado": "ANULADO"}


# --- Uso interno de payments ---
@app.get("/internal/orders/{oid}")
def interno(oid: str):
    p = pedido(oid)
    if not p:
        err(404, "NO_ENCONTRADO", "Pedido no encontrado")
    return {"id": oid, "cliente_id": p["cliente_id"], "estado": p["estado"], "total": p["total"]}


def esc(v):
    return _escape("" if v is None else str(v), quote=True)


def clp(n):
    return f"${n:,}".replace(",", ".")


def boleta_html(p, folio):
    # Los textos que vienen de datos (nombres de producto) se escapan: C12 / A27.
    filas = "".join(f"<tr><td>{esc(i['nombre'])}</td><td>{int(i['cantidad'])}</td><td>{clp(i['precioUnitario'])}</td></tr>" for i in p["items"])
    return (f"<h1>Dulce Tentación</h1><h2>Boleta N° {int(folio)}</h2><p>Pedido {esc(p['id'])} · {esc(ahora())}</p>"
            f"<table border='1' cellpadding='6'><tr><th>Producto</th><th>Cant.</th><th>Precio</th></tr>{filas}</table>"
            f"<h3>Total: {clp(p['total'])}</h3>")


@app.post("/internal/orders/{oid}/payment-approved")
def pagado(oid: str):
    with db.tx():
        p = pedido(oid)
        if not p:
            err(404, "NO_ENCONTRADO", "Pedido no encontrado")
        if p["estado"] == "ANULADO":
            err(409, "PEDIDO_ANULADO", "El pedido fue anulado; el pago requiere reembolso")
        if p["estado"] != "PENDIENTE_PAGO":
            return {"ok": True, "duplicado": True}
        r = call("inventory", "POST", f"/reservations/{oid}/commit")
        if r.status_code != 200:
            passthrough(r)
        db.run("update pedidos set estado='PAGADO', pagado_en=? where id=?", (ahora(), oid))
        db.run("insert into ventas(pedido_id,total,fecha,caja) values(?,?,?,?)", (oid, p["total"], date.today().isoformat(), "CAJA-VIRTUAL-01"))
        folio = db.run("insert into boletas(pedido_id) values(?)", (oid,))
        html = boleta_html(p, folio)
        db.run("update boletas set html=? where folio=?", (html, folio))
    try:
        c = call("clients", "GET", f"/internal/clients/{p['cliente_id']}").json()
        send_mail(c["correo"], f"Boleta N° {folio} - Dulce Tentación", html)
        db.run("update boletas set enviada=1 where folio=?", (folio,))
    except Exception:
        pass
    return {"ok": True}


@app.get("/orders/{oid}/receipt")
def boleta(oid: str, request: Request):
    w = need(get_who(request))
    p = visible(oid, w)
    if p["cliente_id"] != w.id and not w.has("admin"):
        err(404, "NO_ENCONTRADO", "Pedido no encontrado")
    b = db.one("select html from boletas where pedido_id=?", (oid,))
    if not b:
        err(409, "NO_PAGADO", "El pedido aún no tiene boleta")
    return HTMLResponse(b["html"])


# --- Despacho y reportes (S31 a S34) ---
@app.get("/admin/orders")
def admin_pedidos(request: Request, estado: str | None = None, desde: str | None = None, hasta: str | None = None,
                  orden: str | None = None, page: int = 1):
    need(get_who(request), *STAFF)
    rows = [vista(pedido(r["id"])) for r in db.all("select id from pedidos order by creado")]
    rows = [p for p in rows if (not estado or p["estado"] == estado) and (not desde or p["creado"][:10] >= desde) and (not hasta or p["creado"][:10] <= hasta)]
    if orden == "llegada":
        rows.sort(key=lambda p: p["pagadoEn"] or p["creado"])
    else:
        rows.reverse()
    return {"items": rows[(page - 1) * 50: page * 50], "page": page, "total": len(rows)}


class NuevoEstado(BaseModel):
    estado: str


@app.put("/admin/orders/{oid}/status")
def cambiar(oid: str, e: NuevoEstado, request: Request):
    need(get_who(request), "admin", "despacho")
    with db.tx():
        p = db.one("select * from pedidos where id=?", (oid,))
        if not p:
            err(404, "NO_ENCONTRADO", "Pedido no encontrado")
        ok = SIGUIENTE.get(p["estado"]) == e.estado or (p["tipo_entrega"] == "retiro" and p["estado"] == "LISTO" and e.estado == "ENTREGADO")
        if not ok:
            err(409, "TRANSICION_INVALIDA", f"No se puede pasar de {p['estado']} a {e.estado}")
        db.run("update pedidos set estado=? where id=?", (e.estado, oid))
    return {"id": oid, "estado": e.estado}


@app.get("/admin/orders/{oid}/dispatch-order")
def orden_despacho(oid: str, request: Request):
    need(get_who(request), "admin", "despacho")
    p = pedido(oid)
    if not p:
        err(404, "NO_ENCONTRADO", "Pedido no encontrado")
    if p["estado"] in ("PENDIENTE_PAGO", "ANULADO"):
        err(409, "NO_PAGADO", "Solo se imprimen órdenes de pedidos pagados")
    try:
        c = call("clients", "GET", f"/internal/clients/{p['cliente_id']}").json()
    except HTTPException:
        c = {"nombreCompleto": "(no disponible)", "telefono": ""}
    # Nombre, teléfono, dirección y productos los escribe el cliente o el administrador: se escapan (C11 / A27).
    filas = "".join(f"<li>{int(i['cantidad'])} × {esc(i['nombre'])}</li>" for i in p["items"])
    return HTMLResponse(f"<h1>Orden de despacho {esc(p['id'])}</h1><p>Pagado: {esc(p['pagado_en'])}</p>"
                        f"<p>Cliente: {esc(c.get('nombreCompleto'))} · {esc(c.get('telefono'))}</p>"
                        f"<p>Entrega: {esc(p['tipo_entrega'])} {esc(p['direccion'] or '')} {esc(p['comuna'] or '')}</p><ul>{filas}</ul>")


@app.get("/admin/reports/sales")
def reporte(request: Request, desde: str | None = None, hasta: str | None = None, agruparPor: str = "dia"):
    need(get_who(request), "admin", "dueno")
    try:
        h = date.fromisoformat(hasta) if hasta else date.today()
        d = date.fromisoformat(desde) if desde else h - timedelta(days=30)
    except ValueError:
        err(400, "FECHA_INVALIDA", "Fechas inválidas (use AAAA-MM-DD)")
    if d > h or (h - d).days > 366 or agruparPor not in ("dia", "producto"):
        err(400, "RANGO_INVALIDO", "El rango debe ser válido y no superar 366 días")
    vs = db.all("select pedido_id, total, fecha from ventas where fecha between ? and ?", (d.isoformat(), h.isoformat()))
    res = {}
    for v in vs:
        for i in db.all("select nombre, cantidad, precio_unitario from items where pedido_id=?", (v["pedido_id"],)):
            k = v["fecha"] if agruparPor == "dia" else i["nombre"]
            r = res.setdefault(k, {"periodo": k, "ventas": 0, "unidades": 0})
            r["ventas"] += i["cantidad"] * i["precio_unitario"]
            r["unidades"] += i["cantidad"]
    return sorted(res.values(), key=lambda r: r["periodo"])
