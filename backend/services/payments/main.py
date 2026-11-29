"""Payments: inicio de pagos, aviso firmado del proveedor (idempotente) y adaptador de proveedor de prueba."""
import os, json, uuid, hmac, hashlib, threading
from starlette.concurrency import run_in_threadpool
from common.lib import *

app = mkapp("payments", "payments_in")
db = DB("payments", """
create table if not exists pagos(id text primary key, pedido_id text not null, cliente_id text not null,
  monto integer not null, estado text not null, idem text unique, creado real not null);
create table if not exists eventos(evento_id text primary key, pago_id text not null);""")
LOCK = threading.Lock()
SANDBOX = os.getenv("PAYMENTS_SANDBOX", "1") == "1"


def pedido_de(oid):
    r = call("orders", "GET", f"/internal/orders/{oid}")
    if r.status_code != 200:
        passthrough(r)
    return r.json()


@app.post("/orders/{oid}/payments", status_code=201)
def iniciar(oid: str, request: Request):
    w = need(get_who(request), "cliente")
    p = pedido_de(oid)
    if p["cliente_id"] != w.id:
        err(404, "NO_ENCONTRADO", "Pedido no encontrado")
    if p["estado"] != "PENDIENTE_PAGO":
        err(409, "NO_PAGABLE", "El pedido no está pendiente de pago")
    idem = request.headers.get("idempotency-key")
    if idem:
        previo = db.one("select * from pagos where idem=?", (idem,))
        if previo:
            return {"pagoId": previo["id"], "urlPago": f"/pago.html?pagoId={previo['id']}&pedido={oid}", "estado": previo["estado"]}
    pid = "PAG-" + uuid.uuid4().hex[:8].upper()
    db.run("insert into pagos values(?,?,?,?,?,?,?)", (pid, oid, w.id, p["total"], "INICIADO", idem, time.time()))
    return {"pagoId": pid, "urlPago": f"/pago.html?pagoId={pid}&pedido={oid}", "estado": "INICIADO"}


@app.get("/orders/{oid}/payments")
def estado(oid: str, request: Request):
    w = need(get_who(request), "cliente", "admin")
    p = db.one("select * from pagos where pedido_id=? order by creado desc", (oid,))
    if not p or (p["cliente_id"] != w.id and not w.has("admin")):
        err(404, "NO_ENCONTRADO", "Pago no encontrado")
    return {"pagoId": p["id"], "estado": p["estado"]}


def procesar(ev):
    """Aplica un evento del proveedor. Idempotente por eventoId; el monto debe coincidir con el pedido."""
    with LOCK:
        if db.one("select 1 from eventos where evento_id=?", (ev.get("eventoId"),)):
            return {"ok": True, "duplicado": True}
        pago = db.one("select * from pagos where id=?", (ev.get("pagoId"),))
        if not pago:
            err(404, "PAGO_DESCONOCIDO", "Pago desconocido")
        if ev.get("monto") != pago["monto"]:
            err(422, "MONTO_NO_COINCIDE", "El monto informado no coincide con el pedido")
        if ev.get("estado") not in ("APROBADO", "RECHAZADO"):
            err(400, "ESTADO_INVALIDO", "Estado de pago inválido")
        if ev["estado"] == "APROBADO":
            r = call("orders", "POST", f"/internal/orders/{pago['pedido_id']}/payment-approved")
            if r.status_code != 200:
                passthrough(r)
        db.run("update pagos set estado=? where id=?", (ev["estado"], pago["id"]))
        db.run("insert into eventos values(?,?)", (ev["eventoId"], pago["id"]))
        return {"ok": True}


@app.post("/webhook")
async def webhook(request: Request):
    raw = await request.body()
    esperada = hmac.new(SECRETS.get("webhook_hmac").encode(), raw, hashlib.sha256).hexdigest()
    if not hmac.compare_digest(request.headers.get("x-provider-signature", ""), esperada):
        err(401, "FIRMA_INVALIDA", "Firma inválida")
    try:
        ev = json.loads(raw)
    except ValueError:
        err(400, "JSON_INVALIDO", "Cuerpo inválido")
    return await run_in_threadpool(procesar, ev)


@app.post("/sandbox/{pago_id}/{decision}")
def sandbox(pago_id: str, decision: str, request: Request):
    """Simula al proveedor: genera el evento y lo procesa como si llegara firmado por el webhook."""
    w = need(get_who(request), "cliente")
    if not SANDBOX:
        err(404, "NO_ENCONTRADO", "No disponible")
    pago = db.one("select * from pagos where id=?", (pago_id,))
    if not pago or pago["cliente_id"] != w.id or decision not in ("aprobar", "rechazar"):
        err(404, "NO_ENCONTRADO", "Pago no encontrado")
    return procesar({"eventoId": f"evt-{pago_id}-{decision}", "pagoId": pago_id,
                     "estado": "APROBADO" if decision == "aprobar" else "RECHAZADO", "monto": pago["monto"]})
