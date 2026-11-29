"""Clients: perfil y datos personales de los clientes. La credencial vive en el Auth Service."""
import re
from datetime import date
from typing import Literal
from pydantic import BaseModel, Field
from common.lib import *

app = mkapp("clients", "clients_in")
db = DB("clients", """create table if not exists clientes(id text primary key, run text unique not null,
  nombre_completo text not null, direccion text not null, comuna text not null, provincia text not null,
  region text not null, fecha_nacimiento text not null, sexo text not null, correo text unique not null,
  telefono text not null, activo integer not null default 1);""")
EMAIL = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


class Perfil(BaseModel):
    nombreCompleto: str = Field(min_length=3, max_length=120)
    direccion: str = Field(min_length=3, max_length=200)
    comuna: str = Field(min_length=2, max_length=60)
    provincia: str = Field(min_length=2, max_length=60)
    region: str = Field(min_length=2, max_length=60)
    telefono: str = Field(pattern=r"^\+?[0-9 ]{8,15}$")


class ClienteAdmin(Perfil):
    fechaNacimiento: date
    sexo: Literal["M", "F", "O"]


class NuevoCliente(ClienteAdmin):
    run: str
    correo: str
    clave: str | None = None


class SeedCliente(NuevoCliente):
    id: str


def out(c):
    return {"id": c["id"], "run": c["run"], "nombreCompleto": c["nombre_completo"], "direccion": c["direccion"],
            "comuna": c["comuna"], "provincia": c["provincia"], "region": c["region"],
            "fechaNacimiento": c["fecha_nacimiento"], "sexo": c["sexo"], "correo": c["correo"],
            "telefono": c["telefono"], "activo": bool(c["activo"])}


def insertar(uid, c, run, correo):
    db.run("insert into clientes values(?,?,?,?,?,?,?,?,?,?,?,1)",
           (uid, run, c.nombreCompleto, c.direccion, c.comuna, c.provincia, c.region, c.fechaNacimiento.isoformat(),
            c.sexo, correo, c.telefono))


def crear(c: NuevoCliente, con_clave: bool):
    if not valid_run(c.run):
        err(400, "RUN_INVALIDO", "El RUN no es válido")
    if not EMAIL.match(c.correo):
        err(400, "CORREO_INVALIDO", "El correo no es válido")
    if con_clave and (not c.clave or len(c.clave) < 10):
        err(400, "CLAVE_DEBIL", "La clave debe tener al menos 10 caracteres")
    run, correo = norm_run(c.run), c.correo.lower()
    if db.one("select 1 from clientes where run=? or correo=?", (run, correo)):
        err(409, "CLIENTE_EXISTE", "El RUN o el correo ya están registrados")
    r = call("auth", "POST", "/internal/usuarios",
             json={"correo": correo, "nombre": c.nombreCompleto, "roles": ["cliente"], "clave": c.clave if con_clave else None})
    if r.status_code != 201:
        passthrough(r)
    uid = r.json()["id"]
    insertar(uid, c, run, correo)
    return {"id": uid, "correo": correo, "estado": "PENDIENTE_VERIFICACION"}


@app.post("/clients/register", status_code=201)
def register(c: NuevoCliente):
    return crear(c, True)


@app.post("/clients/admin-register", status_code=201)
def admin_register(c: NuevoCliente, request: Request):
    need(get_who(request), "admin")
    return crear(c, False)


@app.post("/internal/clients", status_code=201)
def semilla(c: SeedCliente):
    if not db.one("select 1 from clientes where id=?", (c.id,)):
        insertar(c.id, c, norm_run(c.run), c.correo.lower())
    return {"id": c.id}


@app.get("/internal/clients/{cid}")
def interno(cid: str):
    c = db.one("select * from clientes where id=?", (cid,))
    if not c:
        err(404, "NO_ENCONTRADO", "Cliente no encontrado")
    return {"id": cid, "nombreCompleto": c["nombre_completo"], "correo": c["correo"], "telefono": c["telefono"]}


def propio(cid, request):
    w = need(get_who(request))
    c = db.one("select * from clientes where id=?", (cid,))
    if not c or (w.id != cid and not w.has("admin")):
        err(404, "NO_ENCONTRADO", "Cliente no encontrado")
    return c


@app.get("/clients/{cid}")
def ver(cid: str, request: Request):
    return out(propio(cid, request))


@app.put("/clients/{cid}")
def editar(cid: str, p: Perfil, request: Request):
    propio(cid, request)
    db.run("update clientes set nombre_completo=?, direccion=?, comuna=?, provincia=?, region=?, telefono=? where id=?",
           (p.nombreCompleto, p.direccion, p.comuna, p.provincia, p.region, p.telefono, cid))
    return out(db.one("select * from clientes where id=?", (cid,)))


@app.get("/admin/clients")
def listar(request: Request, q: str | None = None, estado: str | None = None, page: int = 1):
    need(get_who(request), "admin")
    rows = [out(c) for c in db.all("select * from clientes order by nombre_completo")]
    if q:
        rows = [c for c in rows if norm(q) in norm(c["run"] + " " + c["nombreCompleto"])]
    if estado:
        rows = [c for c in rows if c["activo"] == (estado == "ACTIVO")]
    return {"items": rows[(page - 1) * 20: page * 20], "page": page, "total": len(rows)}


@app.put("/admin/clients/{cid}")
def admin_editar(cid: str, p: ClienteAdmin, request: Request):
    need(get_who(request), "admin")
    if not db.one("select 1 from clientes where id=?", (cid,)):
        err(404, "NO_ENCONTRADO", "Cliente no encontrado")
    db.run("update clientes set nombre_completo=?, direccion=?, comuna=?, provincia=?, region=?, telefono=?, fecha_nacimiento=?, sexo=? where id=?",
           (p.nombreCompleto, p.direccion, p.comuna, p.provincia, p.region, p.telefono, p.fechaNacimiento.isoformat(), p.sexo, cid))
    return out(db.one("select * from clientes where id=?", (cid,)))


@app.delete("/admin/clients/{cid}")
def desactivar(cid: str, request: Request):
    need(get_who(request), "admin")
    if not db.one("select 1 from clientes where id=?", (cid,)):
        err(404, "NO_ENCONTRADO", "Cliente no encontrado")
    db.run("update clientes set activo=0 where id=?", (cid,))
    call("auth", "PUT", f"/internal/usuarios/{cid}", json={"estado": "INACTIVO"})
    return {"id": cid, "estado": "INACTIVO"}
