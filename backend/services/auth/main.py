"""Auth Service: credenciales, verificación de correo, sesiones (token opaco) e introspección."""
import time, hmac, uuid, hashlib, secrets
from pydantic import BaseModel, Field
from common.lib import *

app = mkapp("auth", "auth_in")
db = DB("auth", """
create table if not exists usuarios(id text primary key, correo text unique not null, nombre text not null,
  clave_hash text, roles text not null, estado text not null, codigo text, codigo_exp real,
  intentos integer not null default 0, fallos integer not null default 0, bloqueo real);
create table if not exists sesiones(th text primary key, usuario_id text not null, exp real not null);""")
TTL = 900
ROLES = {"ADMIN": "admin", "DESPACHO": "despacho", "DUENO": "dueno"}
INV = {v: k for k, v in ROLES.items()}


def th(t):
    return hashlib.sha256(t.encode()).hexdigest()


def enviar_codigo(uid, correo, nombre):
    c = f"{secrets.randbelow(10**6):06d}"
    db.run("update usuarios set codigo=?, codigo_exp=?, intentos=0 where id=?", (th(c), time.time() + 900, uid))
    send_mail(correo, "Verifica tu correo - Dulce Tentación", f"Hola {nombre}, tu código de verificación es {c}. Vence en 15 minutos.")


def pub(u):
    return {"id": u["id"], "nombreCompleto": u["nombre"], "correo": u["correo"], "rol": INV.get(u["roles"], u["roles"]),
            "activo": u["estado"] != "INACTIVO", "estado": u["estado"]}


class NuevoUsuario(BaseModel):
    correo: str
    nombre: str
    roles: list[str]
    clave: str | None = None
    estado: str = "PENDIENTE_VERIFICACION"


@app.post("/internal/usuarios", status_code=201)
def crear(u: NuevoUsuario):
    if db.one("select 1 from usuarios where correo=?", (u.correo.lower(),)):
        err(409, "CORREO_EXISTE", "El correo ya está registrado")
    if u.clave and len(u.clave) < 10:
        err(400, "CLAVE_DEBIL", "La clave debe tener al menos 10 caracteres")
    uid = "USR-" + uuid.uuid4().hex[:8].upper()
    db.run("insert into usuarios(id,correo,nombre,clave_hash,roles,estado) values(?,?,?,?,?,?)",
           (uid, u.correo.lower(), u.nombre, hash_clave(u.clave) if u.clave else None, ",".join(u.roles), u.estado))
    if u.estado == "PENDIENTE_VERIFICACION":
        enviar_codigo(uid, u.correo, u.nombre)
    return {"id": uid}


class Estado(BaseModel):
    estado: str


@app.put("/internal/usuarios/{uid}")
def cambiar_estado(uid: str, e: Estado):
    db.run("update usuarios set estado=? where id=?", (e.estado, uid))
    if e.estado == "INACTIVO":
        db.run("delete from sesiones where usuario_id=?", (uid,))
    return {"id": uid, "estado": e.estado}


class Verif(BaseModel):
    correo: str
    codigo: str
    clave: str | None = None


@app.post("/verificar")
def verificar(v: Verif):
    u = db.one("select * from usuarios where correo=?", (v.correo.lower(),))
    if not u or u["estado"] != "PENDIENTE_VERIFICACION":
        err(422, "CODIGO_INVALIDO", "Código inválido o vencido")
    if u["intentos"] >= 5:
        err(429, "DEMASIADOS_INTENTOS", "Demasiados intentos. Solicita un nuevo registro")
    if not u["codigo"] or time.time() > u["codigo_exp"] or not hmac.compare_digest(th(v.codigo), u["codigo"]):
        db.run("update usuarios set intentos=intentos+1 where id=?", (u["id"],))
        err(422, "CODIGO_INVALIDO", "Código inválido o vencido")
    h = u["clave_hash"]
    if not h:
        if not v.clave or len(v.clave) < 10:
            err(400, "CLAVE_REQUERIDA", "Define una clave de al menos 10 caracteres")
        h = hash_clave(v.clave)
    db.run("update usuarios set estado='ACTIVO', clave_hash=?, codigo=null where id=?", (h, u["id"]))
    return {"estado": "ACTIVO"}


class Login(BaseModel):
    correo: str
    clave: str


@app.post("/login")
def login(l: Login):
    u = db.one("select * from usuarios where correo=?", (l.correo.lower(),))
    if u and u["bloqueo"] and time.time() < u["bloqueo"]:
        err(429, "BLOQUEADO", "Demasiados intentos fallidos. Intenta en unos minutos")
    if not (u and u["estado"] == "ACTIVO" and u["clave_hash"] and check_clave(l.clave, u["clave_hash"])):
        if u:
            f = u["fallos"] + 1
            db.run("update usuarios set fallos=?, bloqueo=? where id=?", (0 if f >= 5 else f, time.time() + 300 if f >= 5 else None, u["id"]))
        err(401, "CREDENCIALES", "Correo o contraseña incorrectos")
    token = secrets.token_urlsafe(32)
    db.run("insert into sesiones values(?,?,?)", (th(token), u["id"], time.time() + TTL))
    db.run("update usuarios set fallos=0, bloqueo=null where id=?", (u["id"],))
    return {"access_token": token, "expires_in": TTL,
            "usuario": {"id": u["id"], "nombre": u["nombre"], "roles": u["roles"].split(",")}}


class Tok(BaseModel):
    token: str


@app.post("/introspect")
def introspect(t: Tok):
    s = db.one("select s.exp, u.id, u.nombre, u.roles, u.estado from sesiones s join usuarios u on u.id=s.usuario_id where s.th=?", (th(t.token),))
    if not s or s["exp"] < time.time() or s["estado"] != "ACTIVO":
        return {"active": False}
    return {"active": True, "user_id": s["id"], "username": s["nombre"], "roles": s["roles"].split(",")}


@app.post("/logout")
def logout(t: Tok):
    db.run("delete from sesiones where th=?", (th(t.token),))
    return {"ok": True}


# --- Mantenedor de usuarios internos (S27 a S30) ---
class UsuarioNuevo(BaseModel):
    nombreCompleto: str = Field(min_length=3, max_length=120)
    correo: str = Field(pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    rol: str = Field(pattern="^(ADMIN|DESPACHO|DUENO)$")


class UsuarioEdit(BaseModel):
    nombreCompleto: str = Field(min_length=3, max_length=120)
    rol: str = Field(pattern="^(ADMIN|DESPACHO|DUENO)$")
    activo: bool


def interno(uid):
    u = db.one("select * from usuarios where id=? and roles!='cliente'", (uid,))
    if not u:
        err(404, "NO_ENCONTRADO", "Usuario no encontrado")
    return u


@app.get("/admin/users")
def listar(request: Request, rol: str | None = None, activo: bool | None = None, page: int = 1):
    need(get_who(request), "admin")
    rows = [pub(u) for u in db.all("select * from usuarios where roles!='cliente' order by correo")]
    rows = [u for u in rows if (not rol or u["rol"] == rol) and (activo is None or u["activo"] == activo)]
    return {"items": rows[(page - 1) * 20: page * 20], "page": page, "total": len(rows)}


@app.post("/admin/users", status_code=201)
def crear_interno(u: UsuarioNuevo, request: Request):
    need(get_who(request), "admin")
    r = crear(NuevoUsuario(correo=u.correo, nombre=u.nombreCompleto, roles=[ROLES[u.rol]]))
    return {"id": r["id"], "correo": u.correo.lower(), "rol": u.rol, "estado": "PENDIENTE_VERIFICACION"}


@app.put("/admin/users/{uid}")
def editar(uid: str, u: UsuarioEdit, request: Request):
    w = need(get_who(request), "admin")
    interno(uid)
    if uid == w.id and (u.rol != "ADMIN" or not u.activo):
        err(409, "AUTO_CAMBIO", "No puedes quitarte tu propio rol de administrador ni desactivarte")
    db.run("update usuarios set nombre=?, roles=? where id=?", (u.nombreCompleto, ROLES[u.rol], uid))
    if not u.activo:
        cambiar_estado(uid, Estado(estado="INACTIVO"))
    return pub(interno(uid))


@app.delete("/admin/users/{uid}")
def desactivar(uid: str, request: Request):
    w = need(get_who(request), "admin")
    interno(uid)
    if uid == w.id:
        err(409, "AUTO_CAMBIO", "No puedes desactivarte a ti mismo")
    cambiar_estado(uid, Estado(estado="INACTIVO"))
    return {"id": uid, "estado": "INACTIVO"}
