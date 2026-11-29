"""Utilidades compartidas: secretos, base de datos, errores, identidad y llamadas entre servicios."""
import os, re, json, time, hmac, uuid, sqlite3, asyncio, hashlib, threading, pathlib, smtplib, contextvars, unicodedata
from datetime import datetime
from contextlib import contextmanager
from email.message import EmailMessage
import httpx
from fastapi import FastAPI, Depends, Request, HTTPException
from fastapi.responses import JSONResponse
from fastapi.exceptions import RequestValidationError
from starlette.exceptions import HTTPException as StarletteHTTPException

ROOT = pathlib.Path(__file__).resolve().parent.parent


def _load_env():
    f = ROOT / ".env"
    if f.exists():
        for l in f.read_text(encoding="utf-8").splitlines():
            if "=" in l and not l.strip().startswith("#"):
                k, v = l.split("=", 1)
                os.environ.setdefault(k.strip(), v.strip())


_load_env()
DATA = pathlib.Path(os.getenv("DATA_DIR", ROOT / "data"))
DATA.mkdir(parents=True, exist_ok=True)
PORTS = {"auth": 9100, "clients": 9101, "inventory": 9102, "orders": 9103, "payments": 9104, "graphql": 9105}
SERVICIO = {"nombre": os.getenv("SERVICE_NAME", "-")}
RID = contextvars.ContextVar("rid", default=None)  # identificador de correlación de la solicitud en curso


def ahora_iso():
    """Fecha y hora local con zona horaria, para registros y evidencias."""
    return datetime.now().astimezone().isoformat(timespec="milliseconds")


def log(mensaje):
    """Una línea de registro: hora con zona, servicio y mensaje. Nunca incluir secretos, cookies ni cuerpos."""
    print(f"{ahora_iso()} {SERVICIO['nombre']} {mensaje}", flush=True)


class SecretProvider:
    """Lee secretos desde Vault (KV v2) y, si no está configurado, desde variables SECRET_<REF>."""
    _cache = {}

    def get(self, ref):
        if ref in self._cache:
            return self._cache[ref]
        valor, addr, tok = None, os.getenv("VAULT_ADDR"), os.getenv("VAULT_TOKEN")
        if addr and tok:
            try:
                r = httpx.get(f"{addr}/v1/secret/data/dulce-tentacion", headers={"X-Vault-Token": tok}, timeout=3)
                valor = r.json()["data"]["data"].get(ref) if r.status_code == 200 else None
            except Exception:
                valor = None
        origen = "vault" if valor else "env"
        valor = valor or os.getenv("SECRET_" + ref.upper())
        if not valor:
            log(f"secreto ref={ref} origen=ninguno (no disponible)")
            raise RuntimeError(f"Secreto '{ref}' no disponible")
        log(f"secreto ref={ref} origen={origen}")  # se registra la referencia y la fuente, nunca el valor
        self._cache[ref] = valor
        return valor


SECRETS = SecretProvider()


class DB:
    def __init__(self, name, schema):
        self.c = sqlite3.connect(DATA / f"{name}.db", check_same_thread=False, isolation_level=None)
        self.c.row_factory = sqlite3.Row
        self.l = threading.RLock()
        self.c.executescript(schema)

    def all(self, sql, a=()):
        with self.l:
            return [dict(r) for r in self.c.execute(sql, a).fetchall()]

    def one(self, sql, a=()):
        r = self.all(sql, a)
        return r[0] if r else None

    def run(self, sql, a=()):
        with self.l:
            return self.c.execute(sql, a).lastrowid

    @contextmanager
    def tx(self):
        with self.l:
            self.c.execute("begin immediate")
            try:
                yield self
            except BaseException:
                self.c.execute("rollback")
                raise
            else:
                self.c.execute("commit")


def err(status, code, msg, **extra):
    raise HTTPException(status, {"error": code, "mensaje": msg, **extra})


class Who:
    def __init__(self, id, name, roles):
        self.id, self.name, self.roles = id, name, roles

    def has(self, *r):
        return any(x in self.roles for x in r)


def get_who(request: Request):
    h = request.headers
    if not h.get("x-user-id"):
        return None
    return Who(h["x-user-id"], h.get("x-user-name", ""), [r for r in h.get("x-user-roles", "").split(",") if r])


def need(w, *roles):
    if not w:
        err(401, "NO_AUTENTICADO", "Se requiere una sesión válida")
    if roles and not w.has(*roles):
        err(403, "SIN_PERMISO", "No tienes permiso para esta operación")
    return w


def norm(t):
    return unicodedata.normalize("NFD", (t or "").lower().strip()).encode("ascii", "ignore").decode()


def url(svc):
    return os.getenv(svc.upper() + "_URL", f"http://127.0.0.1:{PORTS[svc]}")


def call(svc, method, path, *, who=None, json=None, params=None, content=None, headers=None, rid=None):
    h = {"X-Internal-Secret": SECRETS.get(svc + "_in"), "X-Request-Id": rid or RID.get() or uuid.uuid4().hex[:12]}
    if who:
        h.update({"X-User-Id": who.id, "X-User-Name": who.name, "X-User-Roles": ",".join(who.roles)})
    h.update(headers or {})
    try:
        return httpx.request(method, url(svc) + path, headers=h, json=json, params=params, content=content, timeout=4)
    except httpx.HTTPError:
        err(503, "SERVICIO_NO_DISPONIBLE", f"El servicio {svc} no responde")


def passthrough(r):
    try:
        raise HTTPException(r.status_code, r.json())
    except ValueError:
        err(502, "RESPUESTA_INVALIDA", "Respuesta inválida del servicio interno")


def hash_clave(c):
    salt = os.urandom(16)
    return salt.hex() + ":" + hashlib.scrypt(c.encode(), salt=salt, n=2**14, r=8, p=1, dklen=32).hex()


def check_clave(c, stored):
    salt, h = stored.split(":")
    return hmac.compare_digest(hashlib.scrypt(c.encode(), salt=bytes.fromhex(salt), n=2**14, r=8, p=1, dklen=32).hex(), h)


def norm_run(r):
    r = re.sub(r"[.\-\s]", "", r).upper()
    return r[:-1] + "-" + r[-1]


def valid_run(r):
    r = re.sub(r"[.\-\s]", "", r).upper()
    if not re.fullmatch(r"\d{7,8}[0-9K]", r):
        return False
    s, m = 0, 2
    for ch in reversed(r[:-1]):
        s += int(ch) * m
        m = 2 if m == 7 else m + 1
    d = 11 - s % 11
    return r[-1] == ("0" if d == 11 else "K" if d == 10 else str(d))


def send_mail(to, subject, body):
    """Con SMTP_HOST usa SMTP real; si no, deja el correo en data/outbox (adaptador de prueba)."""
    host = os.getenv("SMTP_HOST")
    if host:
        m = EmailMessage()
        m["From"], m["To"], m["Subject"] = os.getenv("SMTP_FROM", "no-responder@dulcetentacion.cl"), to, subject
        m.set_content(body)
        with smtplib.SMTP(host, int(os.getenv("SMTP_PORT", "25"))) as s:
            s.send_message(m)
    else:
        out = DATA / "outbox"
        out.mkdir(exist_ok=True)
        (out / f"{time.time_ns()}-{to}.txt").write_text(f"To: {to}\nSubject: {subject}\n\n{body}", encoding="utf-8")


def mkapp(name, ref):
    SERVICIO["nombre"] = name
    app = FastAPI(title=name, docs_url=None, redoc_url=None, openapi_url=None,
                  dependencies=[Depends(_inbound(ref))])
    demora = int(os.getenv("SIMULAR_DEMORA_MS", "0") or 0)
    if demora:
        log(f"FALLA CONTROLADA ACTIVA: cada solicitud se demora {demora} ms (SIMULAR_DEMORA_MS)")

    @app.middleware("http")
    async def mw(request: Request, call_next):
        if request.url.path == "/health":
            return JSONResponse({"status": "ok", "service": name})
        rid = request.headers.get("x-request-id", "-")
        token = RID.set(rid if rid != "-" else None)  # call() reutiliza este rid al llamar a otros servicios
        t0 = time.perf_counter()
        try:
            if demora:
                await asyncio.sleep(demora / 1000)
            resp = await call_next(request)
        finally:
            RID.reset(token)
        log(f"rid={rid} {request.method} {request.url.path} {resp.status_code} {int((time.perf_counter() - t0) * 1000)}ms")
        return resp

    @app.exception_handler(StarletteHTTPException)
    async def _http(request, exc):
        d = exc.detail if isinstance(exc.detail, dict) else {"error": "ERROR", "mensaje": str(exc.detail)}
        return JSONResponse(d, exc.status_code)

    @app.exception_handler(RequestValidationError)
    async def _val(request, exc):
        campos = [".".join(str(x) for x in e["loc"][1:]) for e in exc.errors()]
        return JSONResponse({"error": "VALIDACION", "mensaje": "Datos inválidos: " + ", ".join(campos), "campos": campos}, 400)

    return app


def _inbound(ref):
    def dep(request: Request):
        s = request.headers.get("x-internal-secret", "")
        if not hmac.compare_digest(s, SECRETS.get(ref)):
            err(403, "ACCESO_DIRECTO", "Acceso directo no permitido")
    return dep
