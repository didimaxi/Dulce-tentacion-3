"""API Gateway: única entrada pública. Valida sesión, autoriza por ruta, propaga identidad y enruta."""
import os, re, time, uuid, pathlib
from collections import defaultdict, deque
import httpx
from fastapi import FastAPI, Request, Response
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from common.lib import SECRETS, url, ROOT, SERVICIO, log

SERVICIO["nombre"] = "gateway"

app = FastAPI(docs_url=None, redoc_url=None, openapi_url=None)
client = httpx.AsyncClient(timeout=5)
ALL = ("cliente", "admin", "despacho", "dueno")
ST = ("admin", "dueno")
ORIGINS = os.getenv("ALLOWED_ORIGINS", "http://localhost:8000,http://127.0.0.1:8000").split(",")

# id, verbo, ruta externa, roles ("anon" o tupla), sistema, ruta interna. Todo lo que no está aquí devuelve 404.
RUTAS = [
    ("S01", "GET", "/api/v1/products", "anon", "inventory", "/products"),
    ("S02", "GET", "/api/v1/categories", "anon", "inventory", "/categories"),
    ("S03", "POST", "/api/v1/auth/register", "anon", "clients", "/clients/register"),
    ("S04", "POST", "/api/v1/auth/verify-email", "anon", "auth", "/verificar"),
    ("S05", "POST", "/api/v1/auth/login", "anon", "auth", "/login"),
    ("S06", "GET", "/api/v1/auth/me", ALL, None, None),
    ("S07", "POST", "/api/v1/auth/logout", ALL, None, None),
    ("S08", "GET", "/api/v1/clients/me", ("cliente",), "clients", "/clients/{uid}"),
    ("S09", "PUT", "/api/v1/clients/me", ("cliente",), "clients", "/clients/{uid}"),
    ("S10", "POST", "/api/v1/orders", ("cliente",), "orders", "/orders"),
    ("S11", "GET", "/api/v1/orders", ("cliente",), "orders", "/orders"),
    ("S12", "GET", "/api/v1/orders/{id}", ALL, "orders", "/orders/{id}"),
    ("S13", "POST", "/api/v1/orders/{id}/cancellation", ("cliente", "admin"), "orders", "/orders/{id}/cancellation"),
    ("S14", "POST", "/api/v1/orders/{id}/payments", ("cliente",), "payments", "/orders/{id}/payments"),
    ("S15", "GET", "/api/v1/orders/{id}/payments", ("cliente", "admin"), "payments", "/orders/{id}/payments"),
    ("S16", "POST", "/api/v1/payments/webhook", "anon", "payments", "/webhook"),
    ("S16b", "POST", "/api/v1/payments/sandbox/{pago}/{decision}", ("cliente",), "payments", "/sandbox/{pago}/{decision}"),
    ("S17", "GET", "/api/v1/orders/{id}/receipt", ("cliente", "admin"), "orders", "/orders/{id}/receipt"),
    ("S18", "GET", "/api/v1/admin/products", ST, "inventory", "/admin/products"),
    ("S19", "POST", "/api/v1/admin/products", ST, "inventory", "/admin/products"),
    ("S20", "PUT", "/api/v1/admin/products/{id}", ST, "inventory", "/admin/products/{id}"),
    ("S21", "DELETE", "/api/v1/admin/products/{id}", ST, "inventory", "/admin/products/{id}"),
    ("S22", "PUT", "/api/v1/admin/products/{id}/availability", ST, "inventory", "/admin/products/{id}/availability"),
    ("S23", "GET", "/api/v1/admin/clients", ("admin",), "clients", "/admin/clients"),
    ("S24", "POST", "/api/v1/admin/clients", ("admin",), "clients", "/clients/admin-register"),
    ("S25", "PUT", "/api/v1/admin/clients/{id}", ("admin",), "clients", "/admin/clients/{id}"),
    ("S26", "DELETE", "/api/v1/admin/clients/{id}", ("admin",), "clients", "/admin/clients/{id}"),
    ("S27", "GET", "/api/v1/admin/users", ("admin",), "auth", "/admin/users"),
    ("S28", "POST", "/api/v1/admin/users", ("admin",), "auth", "/admin/users"),
    ("S29", "PUT", "/api/v1/admin/users/{id}", ("admin",), "auth", "/admin/users/{id}"),
    ("S30", "DELETE", "/api/v1/admin/users/{id}", ("admin",), "auth", "/admin/users/{id}"),
    ("S31", "GET", "/api/v1/admin/orders", ("admin", "despacho", "dueno"), "orders", "/admin/orders"),
    ("S32", "PUT", "/api/v1/admin/orders/{id}/status", ("admin", "despacho"), "orders", "/admin/orders/{id}/status"),
    ("S33", "GET", "/api/v1/admin/orders/{id}/dispatch-order", ("admin", "despacho"), "orders", "/admin/orders/{id}/dispatch-order"),
    ("S34", "GET", "/api/v1/admin/reports/sales", ST, "orders", "/admin/reports/sales"),
    ("G01", "POST", "/api/v1/graphql", ALL, "graphql", "/graphql"),
]
COMPILADAS = [(r, re.compile("^" + re.sub(r"\{(\w+)\}", r"(?P<\1>[^/]+)", r[2]) + "$")) for r in RUTAS]
VENTANAS = defaultdict(deque)
REENVIAR = ("content-type", "idempotency-key", "x-provider-signature")
ESTRICTAS = ("S03", "S04", "S05")  # registro, verificación y login: 20 por minuto por IP; el resto 300


def error(status, code, msg, **h):
    return JSONResponse({"error": code, "mensaje": msg}, status, headers=h or None)


def limitado(clave, maximo):
    v, ahora = VENTANAS[clave], time.time()
    while v and v[0] < ahora - 60:
        v.popleft()
    if len(v) >= maximo:
        return True
    v.append(ahora)
    return False


@app.get("/health")
def health():
    return {"status": "ok", "service": "gateway"}


@app.api_route("/api/v1/{resto:path}", methods=["GET", "POST", "PUT", "DELETE"])
async def api(request: Request, resto: str):
    """Envuelve cada solicitud: genera el rid, lo devuelve al navegador en X-Request-Id y registra
    toda respuesta, incluidas las denegaciones (401, 403, 404, 429) que antes no dejaban registro."""
    rid, info, t0 = uuid.uuid4().hex[:12], {"sid": "-", "svc": "-"}, time.perf_counter()
    try:
        resp = await _atender(request, resto, rid, info)
    except Exception as e:  # p. ej. secreto no disponible: respuesta controlada en vez de un 500 sin cuerpo
        log(f"rid={rid} error interno {type(e).__name__}")
        resp = error(500, "ERROR_INTERNO", "Error interno del gateway")
    resp.headers["X-Request-Id"] = rid
    log(f"rid={rid} {info['sid']} {request.method} /api/v1/{resto} -> {info['svc']} {resp.status_code} "
        f"{int((time.perf_counter() - t0) * 1000)}ms")
    return resp


async def _atender(request: Request, resto: str, rid: str, info: dict):
    path, ip = "/api/v1/" + resto, request.client.host
    ruta = None
    for r, rx in COMPILADAS:
        m = rx.match(path) if r[1] == request.method else None
        if m:
            ruta, params = r, m.groupdict()
            break
    if not ruta:
        return error(404, "RUTA_NO_ENCONTRADA", "Ruta no encontrada")
    info["sid"] = ruta[0]
    estricta = ruta[0] in ESTRICTAS
    if limitado((ip, "auth" if estricta else "all"), 20 if estricta else 300):
        return error(429, "DEMASIADAS_SOLICITUDES", "Demasiadas solicitudes. Intenta más tarde", **{"Retry-After": "60"})
    origen = request.headers.get("origin")
    if request.method != "GET" and origen and origen not in ORIGINS:
        return error(403, "ORIGEN_NO_PERMITIDO", "Origen no permitido")
    sid, _, _, roles, svc, destino = ruta
    info["svc"] = svc or "gateway"
    quien, token = None, request.cookies.get("session_token")
    if roles != "anon":
        if token:
            try:
                r = await client.post(url("auth") + "/introspect", json={"token": token},
                                      headers={"X-Internal-Secret": SECRETS.get("auth_in"), "X-Request-Id": rid})
                quien = r.json() if r.status_code == 200 and r.json().get("active") else None
            except httpx.HTTPError:
                return error(503, "AUTH_NO_DISPONIBLE", "El servicio de autenticación no responde")
        if not quien:
            resp = error(401, "NO_AUTENTICADO", "Se requiere una sesión válida")
            resp.delete_cookie("session_token", path="/")
            return resp
        if not set(quien["roles"]) & set(roles):
            return error(403, "SIN_PERMISO", "No tienes permiso para esta operación")
    if sid == "S06":
        return JSONResponse({"id": quien["user_id"], "nombre": quien["username"], "roles": quien["roles"]})
    if sid == "S07":
        await client.post(url("auth") + "/logout", json={"token": token}, headers={"X-Internal-Secret": SECRETS.get("auth_in"), "X-Request-Id": rid})
        resp = Response(status_code=204)
        resp.delete_cookie("session_token", path="/")
        return resp
    # Se descartan cabeceras de identidad del navegador y se agregan solo las verificadas.
    h = {k: v for k, v in request.headers.items() if k.lower() in REENVIAR}
    h.update({"X-Internal-Secret": SECRETS.get(svc + "_in"), "X-Request-Id": rid})
    if quien:
        h.update({"X-User-Id": quien["user_id"], "X-User-Name": quien["username"].encode("ascii", "ignore").decode() or "usuario",
                  "X-User-Roles": ",".join(quien["roles"])})
    try:
        r = await client.request(request.method, url(svc) + destino.format(uid=quien["user_id"] if quien else "", **params),
                                 params=request.query_params, content=await request.body(), headers=h)
    except httpx.TimeoutException:
        return error(504, "TIEMPO_AGOTADO", "El servicio tardó demasiado en responder")
    except httpx.HTTPError:
        return error(502, "SERVICIO_NO_DISPONIBLE", "El servicio no responde")
    if sid == "S05" and r.status_code == 200:
        d = r.json()
        resp = JSONResponse({"usuario": d["usuario"], "expiraEn": d["expires_in"]})
        resp.set_cookie("session_token", d["access_token"], httponly=True, samesite="lax", max_age=d["expires_in"],
                        secure=os.getenv("COOKIE_SECURE") == "1", path="/")
        return resp
    return Response(r.content, r.status_code, media_type=r.headers.get("content-type"))


# El gateway sirve el frontend en el mismo origen (la cookie de sesión y la verificación de Origin lo exigen).
# Orden de búsqueda: FRONTEND_DIR, backend/Frontend (estructura de la Evaluación 2) y ../frontend/dulceTentacion
# (estructura del repositorio de la Evaluación 3).
_CANDIDATAS = [os.getenv("FRONTEND_DIR"), ROOT / "Frontend", ROOT.parent / "frontend" / "dulceTentacion"]
FRONT = next((pathlib.Path(c) for c in _CANDIDATAS if c and pathlib.Path(c).is_dir()), None)
if FRONT:
    log(f"frontend servido desde {FRONT}")
    app.mount("/", StaticFiles(directory=FRONT, html=True), name="web")
else:
    log("frontend no encontrado: solo se atiende /api/v1")
