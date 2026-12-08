"""Verificación independiente y preparación de datos para las pruebas de la Evaluación 3.

No usa la pantalla que ejecutó la acción: consulta el backend como administrador a través del gateway
y lee la persistencia SQLite en modo solo lectura. Cada llamada imprime su X-Request-Id para enlazar
esta salida con los logs de la misma ejecución. Nunca imprime contraseñas, cookies ni secretos.

Uso (desde backend/, con run_all.py en marcha):
  python scripts/e3_verificar.py producto 1 4
  python scripts/e3_verificar.py pedido DT-1A2B3C4D
  python scripts/e3_verificar.py preparar-stock 4 2
  python scripts/e3_verificar.py preparar-stock 5 20 --no-disponible
  python scripts/e3_verificar.py crear-pedido cliente1@ejemplo.cl 1 2 --pagar
  python scripts/e3_verificar.py preparar-bloque E

Para guardar la salida como evidencia:
  python scripts/e3_verificar.py pedido DT-1A2B3C4D > ..\\docs\\e3\\evidencias\\RUN01\\E05-pedido.txt
"""
import argparse, os, sys, sqlite3, pathlib, uuid
from datetime import datetime

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
import httpx  # noqa: E402
from common.lib import DATA  # noqa: E402  (carga backend/.env)

BASE = os.getenv("E3_BASE_URL", "http://localhost:8000")
ADMIN = "admin@dulce.cl"


def ahora():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def sesion(correo):
    c = httpx.Client(base_url=BASE, timeout=10)
    r = c.post("/api/v1/auth/login", json={"correo": correo, "clave": os.environ["DEMO_PASSWORD"]})
    print(f"# {ahora()} login {correo}: {r.status_code} rid={r.headers.get('x-request-id')}")
    if r.status_code != 200:
        sys.exit("No se pudo iniciar sesión; ¿está run_all.py en marcha y se ejecutó --seed?")
    return c


def get(c, ruta, **params):
    r = c.get(ruta, params=params)
    print(f"# GET {ruta} -> {r.status_code} rid={r.headers.get('x-request-id')}")
    return r


def consulta_db(nombre, sql, args=()):
    archivo = DATA / f"{nombre}.db"
    if not archivo.exists():
        return None
    con = sqlite3.connect(f"file:{archivo}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        return [dict(x) for x in con.execute(sql, args).fetchall()]
    finally:
        con.close()


def cmd_producto(a):
    c = sesion(ADMIN)
    r = get(c, "/api/v1/admin/products")
    por_id = {p["id"]: p for p in r.json().get("items", [])}
    print("id | nombre | precio | stock | reservado | libre | disponible_publico | activo")
    for i in a.ids:
        p = por_id.get(i)
        if not p:
            print(f"{i} | (no encontrado en S18)")
            continue
        print(f"{p['id']} | {p['nombre']} | {p['precio']} | {p['stock']} | {p['reservado']} | "
              f"{p['stock'] - p['reservado']} | {p['disponible']} | {p['activo']}")


def cmd_pedido(a):
    c = sesion(ADMIN)
    r = get(c, f"/api/v1/orders/{a.id}")
    if r.status_code == 200:
        p = r.json()
        print(f"pedido {p['id']} | estado {p['estado']} | total {p['total']} | creado {p['creado']} | pagadoEn {p['pagadoEn']}")
        print(f"entrega {p['tipoEntrega']} | comuna {p['comuna']} | anulacion {p['anulacion']}")
        for i in p["items"]:
            print(f"  item productoId={i['productoId']} {i['nombre']} x{i['cantidad']} a {i['precioUnitario']}")
    else:
        print(r.text)
    r = get(c, f"/api/v1/orders/{a.id}/payments")
    print(f"ultimo pago (S15): {r.json() if r.status_code == 200 else r.status_code}")
    print("persistencia (lectura directa, solo lectura):")
    print(f"  orders.ventas   = {consulta_db('orders', 'select count(*) n, sum(total) total, caja from ventas where pedido_id=?', (a.id,))}")
    print(f"  orders.boletas  = {consulta_db('orders', 'select folio, enviada from boletas where pedido_id=?', (a.id,))}")
    print(f"  payments.pagos  = {consulta_db('payments', 'select id, estado, monto, idem is not null as con_clave from pagos where pedido_id=? order by creado', (a.id,))}")
    print(f"  payments.eventos= {consulta_db('payments', 'select e.evento_id from eventos e join pagos p on p.id=e.pago_id where p.pedido_id=?', (a.id,))}")
    correos = [f.name for f in (DATA / "outbox").glob("*.txt") if a.id in f.read_text(encoding="utf-8")] \
        if (DATA / "outbox").exists() else []
    print(f"  correos del pedido en data/outbox (doble de prueba): {correos}")


def cmd_preparar_stock(a):
    c = sesion(ADMIN)
    r = c.put(f"/api/v1/admin/products/{a.id}/availability", json={"disponible": not a.no_disponible, "stock": a.stock})
    print(f"# PUT S22 producto {a.id} stock={a.stock} disponible={not a.no_disponible} -> {r.status_code} "
          f"rid={r.headers.get('x-request-id')}")
    if r.status_code != 200:
        print(r.text)


def cmd_crear_pedido(a):
    c = sesion(a.correo)
    cuerpo = {"tipoEntrega": "despacho", "direccion": "Av. Siempre Viva 742", "comuna": "Providencia",
              "items": [{"productoId": a.producto, "cantidad": a.cantidad}]}
    r = c.post("/api/v1/orders", json=cuerpo)
    print(f"# POST S10 -> {r.status_code} rid={r.headers.get('x-request-id')}")
    if r.status_code != 201:
        sys.exit(r.text)
    oid = r.json()["id"]
    print(f"pedido creado: {oid} total {r.json()['total']}")
    if a.pagar:
        r = c.post(f"/api/v1/orders/{oid}/payments", headers={"Idempotency-Key": uuid.uuid4().hex})
        print(f"# POST S14 -> {r.status_code} rid={r.headers.get('x-request-id')}")
        pago = r.json()["pagoId"]
        r = c.post(f"/api/v1/payments/sandbox/{pago}/aprobar")
        print(f"# POST S16b aprobar {pago} -> {r.status_code} rid={r.headers.get('x-request-id')}")
    print(f"listo: {oid}")
    return oid


def cmd_preparar_bloque(a):
    """Preparación de datos de cada bloque, tal como la indica el protocolo (§5). Imprime los ids a anotar en la ficha."""
    import time
    b = a.bloque.upper()
    pedido = lambda correo, prod, cant, pagar: cmd_crear_pedido(argparse.Namespace(correo=correo, producto=prod, cantidad=cant, pagar=pagar))
    ids = {}
    if b == "C":
        cmd_preparar_stock(argparse.Namespace(id=9, stock=2, no_disponible=False))
    elif b == "D":
        ids["DT-1 (pagado, cliente1, PROD-A x2)"] = pedido("cliente1@ejemplo.cl", 1, 2, True)
        ids["DT-2 (pendiente, cliente1, PROD-A x1)"] = pedido("cliente1@ejemplo.cl", 1, 1, False)
    elif b == "E":
        ids["DT-3 (pagado primero, cliente1)"] = pedido("cliente1@ejemplo.cl", 1, 1, True)
        time.sleep(1.2)  # pagadoEn tiene resolución de segundos: así DT-3 y DT-4 no empatan en el orden de llegada
        ids["DT-4 (pagado después, cliente2)"] = pedido("cliente2@ejemplo.cl", 1, 1, True)
        ids["DT-5 (pendiente, cliente1)"] = pedido("cliente1@ejemplo.cl", 1, 1, False)
    else:
        sys.exit("Los bloques A, B y F no tienen preparación al inicio: siguen el guion (P02 usa preparar-stock dentro del bloque).")
    print(f"\n== Preparación del bloque {b} terminada {ahora()}")
    for k, v in ids.items():
        print(f"   {k}: {v}")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("producto", help="stock, reservado y disponibilidad de productos (S18)")
    s.add_argument("ids", type=int, nargs="+")
    s.set_defaults(f=cmd_producto)
    s = sub.add_parser("pedido", help="estado, pago, venta, boleta y eventos de un pedido")
    s.add_argument("id")
    s.set_defaults(f=cmd_pedido)
    s = sub.add_parser("preparar-stock", help="fija stock y disponibilidad de un producto (S22, como admin)")
    s.add_argument("id", type=int)
    s.add_argument("stock", type=int)
    s.add_argument("--no-disponible", action="store_true")
    s.set_defaults(f=cmd_preparar_stock)
    s = sub.add_parser("crear-pedido", help="crea un pedido de despacho a Providencia (y lo paga con --pagar)")
    s.add_argument("correo")
    s.add_argument("producto", type=int)
    s.add_argument("cantidad", type=int)
    s.add_argument("--pagar", action="store_true")
    s.set_defaults(f=cmd_crear_pedido)
    s = sub.add_parser("preparar-bloque", help="prepara los datos del bloque C, D o E del protocolo")
    s.add_argument("bloque", choices=["C", "D", "E", "c", "d", "e"])
    s.set_defaults(f=cmd_preparar_bloque)
    a = ap.parse_args()
    print(f"# e3_verificar {a.cmd} {ahora()} base={BASE}")
    a.f(a)


if __name__ == "__main__":
    main()
