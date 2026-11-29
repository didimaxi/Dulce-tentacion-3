"""Pruebas de integración contra el sistema en ejecución (python scripts/run_all.py y python scripts/seed.py)."""
import os, re, glob, json, hmac, hashlib, pathlib, pytest, httpx
import sys
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))
from common.lib import DATA, SECRETS

GW = "http://127.0.0.1:8000"
API = GW + "/api/v1"
PW = os.environ["DEMO_PASSWORD"]


def sesion(correo, clave=None):
    c = httpx.Client(base_url=API, timeout=10)
    r = c.post("/auth/login", json={"correo": correo, "clave": clave or PW})
    assert r.status_code == 200, r.text
    return c


@pytest.fixture(scope="module")
def c1(): return sesion("cliente1@ejemplo.cl")
@pytest.fixture(scope="module")
def c2(): return sesion("cliente2@ejemplo.cl")
@pytest.fixture(scope="module")
def admin(): return sesion("admin@dulce.cl")
@pytest.fixture(scope="module")
def despacho(): return sesion("despacho@dulce.cl")


def pedido(c, cant=1):
    r = c.post("/orders", json={"tipoEntrega": "despacho", "direccion": "Calle Falsa 123", "comuna": "Providencia",
                                "items": [{"productoId": 1, "cantidad": cant}], "precio": 1, "total": 1})
    assert r.status_code == 201, r.text
    return r.json()


def stock(admin):
    return next(p for p in admin.get("/admin/products").json()["items"] if p["id"] == 1)


def test_catalogo_anonimo():
    r = httpx.get(API + "/products?limit=50")
    assert r.status_code == 200 and r.json()["total"] >= 18
    assert "stock" not in r.json()["items"][0]


def test_operacion_protegida_sin_sesion():
    assert httpx.get(API + "/orders").status_code == 401


def test_admin_desde_cliente_denegado(c1):
    r = c1.post("/admin/products", json={"nombre": "X", "categoria": "tortas", "precio": 1000})
    assert r.status_code == 403


def test_pedido_ajeno_no_visible(c1, c2):
    p = pedido(c1)
    assert c1.get(f"/orders/{p['id']}").status_code == 200
    assert c2.get(f"/orders/{p['id']}").status_code == 404


def test_acceso_directo_al_backend_bloqueado():
    for puerto in (9100, 9101, 9102, 9103, 9104, 9105):
        assert httpx.get(f"http://127.0.0.1:{puerto}/health").status_code == 200
    assert httpx.get("http://127.0.0.1:9103/orders").status_code == 403
    r = httpx.get("http://127.0.0.1:9102/products", headers={"X-Internal-Secret": "inventado"})
    assert r.status_code == 403


def test_headers_de_identidad_falsos_se_ignoran():
    r = httpx.get(API + "/orders", headers={"X-User-Id": "USR-X", "X-User-Roles": "admin"})
    assert r.status_code == 401


def test_precio_del_navegador_se_ignora(c1):
    assert pedido(c1)["total"] == 18900


def test_pago_con_datos_alterados_no_confirma(c1):
    p = pedido(c1)
    pago = c1.post(f"/orders/{p['id']}/payments").json()
    cuerpo = json.dumps({"eventoId": "evt-falso", "pagoId": pago["pagoId"], "estado": "APROBADO", "monto": 18900})
    r = httpx.post(API + "/payments/webhook", content=cuerpo, headers={"X-Provider-Signature": "falsa"})
    assert r.status_code == 401
    firma = hmac.new(SECRETS.get("webhook_hmac").encode(), json.dumps({"eventoId": "e2", "pagoId": pago["pagoId"], "estado": "APROBADO", "monto": 1}).encode(), hashlib.sha256).hexdigest()
    r = httpx.post(API + "/payments/webhook", content=json.dumps({"eventoId": "e2", "pagoId": pago["pagoId"], "estado": "APROBADO", "monto": 1}), headers={"X-Provider-Signature": firma})
    assert r.status_code == 422
    assert c1.get(f"/orders/{p['id']}").json()["estado"] == "PENDIENTE_PAGO"


def test_flujo_pago_idempotente_boleta_y_anulacion(c1, admin, despacho):
    antes = stock(admin)["stock"]
    p = pedido(c1, 2)
    pago = c1.post(f"/orders/{p['id']}/payments").json()
    assert c1.post(f"/payments/sandbox/{pago['pagoId']}/aprobar").status_code == 200
    assert c1.post(f"/payments/sandbox/{pago['pagoId']}/aprobar").json().get("duplicado") is True
    assert c1.get(f"/orders/{p['id']}").json()["estado"] == "PAGADO"
    assert stock(admin)["stock"] == antes - 2
    assert "Boleta" in c1.get(f"/orders/{p['id']}/receipt").text
    assert any("Boleta" in open(f, encoding="utf-8").read() for f in glob.glob(str(DATA / "outbox" / "*cliente1@ejemplo.cl.txt")))
    assert despacho.put(f"/admin/orders/{p['id']}/status", json={"estado": "LISTO"}).status_code == 409
    assert despacho.put(f"/admin/orders/{p['id']}/status", json={"estado": "EN_PREPARACION"}).status_code == 200
    assert "Orden de despacho" in despacho.get(f"/admin/orders/{p['id']}/dispatch-order").text
    assert c1.post(f"/orders/{p['id']}/cancellation", json={"motivo": "Cambio de planes"}).status_code == 409


def test_anulacion_libera_stock(c1, admin):
    antes = stock(admin)["reservado"]
    p = pedido(c1, 3)
    assert stock(admin)["reservado"] == antes + 3
    assert c1.post(f"/orders/{p['id']}/cancellation", json={"motivo": "Me equivoqué"}).status_code == 201
    assert stock(admin)["reservado"] == antes


def test_registro_con_verificacion_de_correo():
    d = {"run": "7654321-6", "nombreCompleto": "Test Nuevo Usuario", "direccion": "Av 1", "comuna": "Santiago", "provincia": "Santiago",
         "region": "Metropolitana", "fechaNacimiento": "2000-01-01", "sexo": "M", "correo": "nuevo@ejemplo.cl", "telefono": "+56922223333", "clave": "ClaveSegura123"}
    r = httpx.post(API + "/auth/register", json={**d, "run": "1-9"})
    assert r.status_code == 400
    r = httpx.post(API + "/auth/register", json=d)
    assert r.status_code in (201, 409)
    if r.status_code == 201:
        assert httpx.post(API + "/auth/login", json={"correo": d["correo"], "clave": d["clave"]}).status_code == 401
        txt = open(sorted(glob.glob(str(DATA / "outbox" / "*nuevo@ejemplo.cl.txt")))[-1], encoding="utf-8").read()
        codigo = re.search(r"es (\d{6})", txt).group(1)
        assert httpx.post(API + "/auth/verify-email", json={"correo": d["correo"], "codigo": codigo}).status_code == 200
    assert httpx.post(API + "/auth/login", json={"correo": d["correo"], "clave": d["clave"]}).status_code == 200


def test_graphql_agregacion_y_campos_por_rol(c1, c2, admin):
    p = pedido(c1)
    q = {"query": "{ resumenPedido(id: \"%s\") { id estado total items { nombre descripcion cantidad } pago { estado } cliente { nombreCompleto } advertencias } }" % p["id"]}
    d = c1.post("/graphql", json=q).json()["data"]["resumenPedido"]
    assert d["items"][0]["descripcion"] and d["cliente"] is None
    assert c2.post("/graphql", json=q).json()["data"]["resumenPedido"] is None
    assert admin.post("/graphql", json=q).json()["data"]["resumenPedido"]["cliente"]["nombreCompleto"]
    profundo = {"query": "{ resumenPedido(id: \"x\") { items { nombre } } }"}
    assert httpx.post(API + "/graphql", json=profundo).status_code == 401


def test_logout_revoca_la_sesion():
    c = sesion("cliente2@ejemplo.cl")
    assert c.get("/auth/me").status_code == 200
    token = c.cookies.get("session_token")
    assert c.post("/auth/logout").status_code == 204
    assert httpx.get(API + "/auth/me", cookies={"session_token": token}).status_code == 401
