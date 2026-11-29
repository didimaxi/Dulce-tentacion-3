"""Demuestra los flujos principales y los controles de seguridad (con el sistema en marcha). Uso: python scripts/demo.py"""
import os, sys, pathlib, httpx
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from common.lib import DATA  # carga .env

API, PW, n, fallos = "http://127.0.0.1:8000/api/v1", os.environ["DEMO_PASSWORD"], 0, 0


def paso(titulo, r, esperado, extra=""):
    global n, fallos
    n += 1
    ok = r.status_code == esperado
    fallos += not ok
    print(f"{n:02d}. {titulo}: HTTP {r.status_code} (esperado {esperado}) {'OK' if ok else 'FALLO'} {extra}".rstrip())
    return r


def login(correo):
    c = httpx.Client(base_url=API, timeout=10)
    paso(f"Login de {correo}", c.post("/auth/login", json={"correo": correo, "clave": PW}), 200)
    return c


paso("Catálogo anónimo", httpx.get(API + "/products?limit=3"), 200)
paso("Consultar pedidos sin sesión", httpx.get(API + "/orders"), 401)
paso("Cabeceras de identidad falsas desde el navegador", httpx.get(API + "/orders", headers={"X-User-Id": "USR-X", "X-User-Roles": "admin"}), 401)
paso("Acceso directo a orders sin secreto interno", httpx.get("http://127.0.0.1:9103/orders"), 403)
c1, c2, adm, des = login("cliente1@ejemplo.cl"), login("cliente2@ejemplo.cl"), login("admin@dulce.cl"), login("despacho@dulce.cl")
paso("Cliente intenta crear un producto (administración)", c1.post("/admin/products", json={"nombre": "X", "categoria": "tortas", "precio": 1000}), 403)
r = paso("Crear pedido enviando precio y total falsos", c1.post("/orders", json={"tipoEntrega": "despacho", "direccion": "Calle Falsa 123", "comuna": "Providencia",
         "items": [{"productoId": 1, "cantidad": 1}], "precio": 1, "total": 1}), 201)
oid = r.json()["id"]
print(f"    total calculado por el servidor: {r.json()['total']}")
paso("Otro cliente consulta el pedido ajeno", c2.get(f"/orders/{oid}"), 404)
pago = paso("Iniciar pago", c1.post(f"/orders/{oid}/payments"), 201).json()["pagoId"]
paso("Aviso de pago con firma inválida", httpx.post(API + "/payments/webhook", content='{"eventoId":"x","pagoId":"%s","estado":"APROBADO","monto":1}' % pago,
     headers={"X-Provider-Signature": "falsa"}), 401)
paso("Aprobación desde el proveedor de prueba", c1.post(f"/payments/sandbox/{pago}/aprobar"), 200)
r = paso("Mismo aviso repetido (idempotente)", c1.post(f"/payments/sandbox/{pago}/aprobar"), 200)
print(f"    duplicado: {r.json().get('duplicado')}")
r = paso("Estado del pedido", c1.get(f"/orders/{oid}"), 200)
print(f"    estado: {r.json()['estado']}")
paso("Boleta digital", c1.get(f"/orders/{oid}/receipt"), 200)
paso("Despacho intenta saltar de PAGADO a LISTO", des.put(f"/admin/orders/{oid}/status", json={"estado": "LISTO"}), 409)
paso("Despacho avanza a EN_PREPARACION", des.put(f"/admin/orders/{oid}/status", json={"estado": "EN_PREPARACION"}), 200)
q = {"query": '{ resumenPedido(id: "%s") { estado total items { nombre descripcion } pago { estado } cliente { nombreCompleto } } }' % oid}
r = paso("GraphQL como cliente (cliente oculto)", c1.post("/graphql", json=q), 200)
print(f"    {r.json()['data']['resumenPedido']}")
r = paso("GraphQL como administrador (cliente visible)", adm.post("/graphql", json=q), 200)
print(f"    {r.json()['data']['resumenPedido']['cliente']}")
paso("Anular un pedido ya en preparación", c1.post(f"/orders/{oid}/cancellation", json={"motivo": "Cambio de planes"}), 409)
token = c2.cookies.get("session_token")
paso("Cerrar sesión", c2.post("/auth/logout"), 204)
paso("Usar el token revocado", httpx.get(API + "/auth/me", cookies={"session_token": token}), 401)
print(f"\n{n - fallos}/{n} pasos correctos")
sys.exit(1 if fallos else 0)
