"""Inventory: catálogo, disponibilidad, stock y reservas. Autoridad sobre productos y stock."""
import json
from fastapi import Query
from pydantic import BaseModel, Field
from common.lib import *

app = mkapp("inventory", "inventory_in")
db = DB("inventory", """
create table if not exists productos(id integer primary key autoincrement, nombre text not null,
  descripcion text not null default '', categoria text not null, precio integer not null, stock integer not null default 0,
  reservado integer not null default 0, disponible integer not null default 1, activo integer not null default 1,
  emoji text not null default '', destacado integer not null default 0);
create table if not exists reservas(id integer primary key autoincrement, pedido_id text not null,
  producto_id integer not null, cantidad integer not null, estado text not null);""")

if not db.one("select 1 from productos"):
    f = ROOT / "seed" / "productos.json"
    if f.exists():
        for p in json.loads(f.read_text(encoding="utf-8")):
            db.run("insert into productos(nombre,descripcion,categoria,precio,stock,emoji,destacado) values(?,?,?,?,?,?,?)",
                   (p["nombre"], p["descripcion"], p["categoria"], p["precio"], 20, p["emoji"], int(p["destacado"])))


def libre(p):
    return p["stock"] - p["reservado"]


def pub(p):
    return {"id": p["id"], "nombre": p["nombre"], "descripcion": p["descripcion"], "categoria": p["categoria"],
            "precio": p["precio"], "emoji": p["emoji"], "destacado": bool(p["destacado"]),
            "disponible": bool(p["disponible"] and p["activo"] and libre(p) > 0)}


def full(p):
    return {**pub(p), "stock": p["stock"], "reservado": p["reservado"], "activo": bool(p["activo"])}


@app.get("/products")
def listar(category: str | None = None, q: str | None = None, available: bool | None = None,
           page: int = Query(1, ge=1), limit: int = Query(20, ge=1, le=50)):
    rows = [pub(p) for p in db.all("select * from productos where activo=1 order by id")]
    if category:
        rows = [p for p in rows if p["categoria"] == category]
    if q:
        rows = [p for p in rows if norm(q) in norm(p["nombre"])]
    if available is not None:
        rows = [p for p in rows if p["disponible"] == available]
    return {"items": rows[(page - 1) * limit: page * limit], "page": page, "total": len(rows)}


@app.get("/categories")
def categorias():
    cats = sorted({p["categoria"] for p in db.all("select * from productos where activo=1") if pub(p)["disponible"]})
    return [{"id": c, "nombre": c} for c in cats]


@app.get("/products/batch")
def batch(ids: str):
    try:
        n = [int(i) for i in ids.split(",") if i][:50]
    except ValueError:
        err(400, "IDS_INVALIDOS", "ids inválidos")
    return [pub(p) for p in db.all(f"select * from productos where id in ({','.join('?' * len(n))})", n)] if n else []


# --- Administración (S18 a S22) ---
class ProductoPut(BaseModel):
    nombre: str = Field(min_length=2, max_length=100)
    descripcion: str = Field("", max_length=300)
    categoria: str = Field(min_length=2, max_length=40)
    precio: int = Field(gt=0, le=10_000_000)
    emoji: str = Field("", max_length=8)
    destacado: bool = False


class ProductoNuevo(ProductoPut):
    stock: int = Field(0, ge=0, le=100000)


class Disp(BaseModel):
    disponible: bool
    stock: int = Field(ge=0, le=100000)


def staff(request):
    return need(get_who(request), "admin", "dueno")


def existe(pid):
    p = db.one("select * from productos where id=?", (pid,))
    if not p:
        err(404, "NO_ENCONTRADO", "Producto no encontrado")
    return p


@app.get("/admin/products")
def admin_listar(request: Request, categoria: str | None = None, disponible: bool | None = None, page: int = Query(1, ge=1)):
    staff(request)
    rows = [full(p) for p in db.all("select * from productos order by id")]
    rows = [p for p in rows if (not categoria or p["categoria"] == categoria) and (disponible is None or p["disponible"] == disponible)]
    return {"items": rows[(page - 1) * 50: page * 50], "page": page, "total": len(rows)}


@app.post("/admin/products", status_code=201)
def crear(p: ProductoNuevo, request: Request):
    staff(request)
    i = db.run("insert into productos(nombre,descripcion,categoria,precio,stock,emoji,destacado) values(?,?,?,?,?,?,?)",
               (p.nombre, p.descripcion, p.categoria, p.precio, p.stock, p.emoji, int(p.destacado)))
    return full(existe(i))


@app.put("/admin/products/{pid}")
def editar(pid: int, p: ProductoPut, request: Request):
    staff(request)
    existe(pid)
    db.run("update productos set nombre=?, descripcion=?, categoria=?, precio=?, emoji=?, destacado=? where id=?",
           (p.nombre, p.descripcion, p.categoria, p.precio, p.emoji, int(p.destacado), pid))
    return full(existe(pid))


@app.delete("/admin/products/{pid}")
def retirar(pid: int, request: Request):
    staff(request)
    existe(pid)
    db.run("update productos set activo=0 where id=?", (pid,))
    return {"id": pid, "activo": False}


@app.put("/admin/products/{pid}/availability")
def disponibilidad(pid: int, d: Disp, request: Request):
    staff(request)
    p = existe(pid)
    if d.stock < p["reservado"]:
        err(409, "STOCK_MENOR_A_RESERVADO", "El stock no puede ser menor que las unidades reservadas")
    db.run("update productos set stock=?, disponible=? where id=?", (d.stock, int(d.disponible), pid))
    return {"id": pid, "disponible": d.disponible, "stock": d.stock}


# --- Reservas (uso interno de orders) ---
class Item(BaseModel):
    productoId: int
    cantidad: int = Field(gt=0, le=100)


class Reserva(BaseModel):
    pedidoId: str
    items: list[Item] = Field(min_length=1)


@app.post("/reservations", status_code=201)
def reservar(r: Reserva):
    with db.tx():
        faltan, lineas = [], []
        for it in r.items:
            p = db.one("select * from productos where id=?", (it.productoId,))
            if not p or not p["activo"] or not p["disponible"] or libre(p) < it.cantidad:
                faltan.append(it.productoId)
            else:
                lineas.append((p, it.cantidad))
        if faltan:
            err(409, "SIN_STOCK", "No hay stock suficiente", productos=faltan)
        for p, c in lineas:
            db.run("update productos set reservado=reservado+? where id=?", (c, p["id"]))
            db.run("insert into reservas(pedido_id,producto_id,cantidad,estado) values(?,?,?,'RESERVADA')", (r.pedidoId, p["id"], c))
    return {"items": [{"productoId": p["id"], "nombre": p["nombre"], "precioUnitario": p["precio"], "cantidad": c} for p, c in lineas]}


@app.post("/reservations/{pedido}/commit")
def confirmar(pedido: str):
    with db.tx():
        for rv in db.all("select * from reservas where pedido_id=? and estado='RESERVADA'", (pedido,)):
            db.run("update productos set stock=stock-?, reservado=reservado-? where id=?", (rv["cantidad"], rv["cantidad"], rv["producto_id"]))
            db.run("update reservas set estado='CONFIRMADA' where id=?", (rv["id"],))
    return {"ok": True}


@app.post("/reservations/{pedido}/release")
def liberar(pedido: str):
    with db.tx():
        for rv in db.all("select * from reservas where pedido_id=? and estado in ('RESERVADA','CONFIRMADA')", (pedido,)):
            if rv["estado"] == "RESERVADA":
                db.run("update productos set reservado=reservado-? where id=?", (rv["cantidad"], rv["producto_id"]))
            else:
                db.run("update productos set stock=stock+? where id=?", (rv["cantidad"], rv["producto_id"]))
            db.run("update reservas set estado='LIBERADA' where id=?", (rv["id"],))
    return {"ok": True}
