"""Las 34 fichas del protocolo como pruebas automatizadas con un navegador real.

Cada función recibe el contexto de la RUN (`c`) y devuelve un Resultado con comprobaciones observadas.
El texto de cada comprobación describe lo que se vio (códigos, ids, mensajes), no lo que se esperaba.
"""
import datetime, json, re, time
from e2e_lib import BASE, Resultado, ultima, cuerpo_json, py, rid_de, contar_db, outbox, ahora, ahora_iso

PROD_A, PROD_B, PROD_C = 1, 9, 17
DIR, COMUNA, FUERA = "Av. Siempre Viva 742", "Providencia", "Puente Alto"
CARRITO = "dulceTentacionCarrito"
MSG_CA03 = "No pudimos cargar los productos"


# ------------------------------------------------------------------ utilidades de navegador
def abrir(ctx, ruta, esperar=None):
    pg = ctx.pages[0] if ctx.pages else ctx.new_page()
    pg.goto(BASE + "/" + ruta.lstrip("/"), wait_until="domcontentloaded")
    try:
        pg.wait_for_load_state("networkidle", timeout=15000)
    except Exception:
        pass
    if esperar:
        pg.wait_for_selector(esperar, state="visible", timeout=15000)
    return pg


def api(ctx, metodo, ruta, cuerpo=None):
    r = ctx.request.fetch(BASE + ruta, method=metodo, data=json.dumps(cuerpo) if cuerpo is not None else None,
                          headers={"Content-Type": "application/json"} if cuerpo is not None else None)
    try:
        j = r.json()
    except Exception:
        j = {}
    return r.status, j, r.headers.get("x-request-id", "")


def login_api(ctx, c, correo):
    st, _, _ = api(ctx, "POST", "/api/v1/auth/login", {"correo": correo, "clave": c.clave})
    if st != 200:
        raise RuntimeError(f"login de preparación de {correo} → {st}")


def fetch_js(pg, ruta, metodo="GET", cuerpo=None):
    """Lo mismo que escribir un fetch en la consola de DevTools (lo exigen varias fichas)."""
    return pg.evaluate("""async ([ruta, metodo, cuerpo]) => {
        const o = { method: metodo }; if (cuerpo !== null) { o.headers = {'Content-Type': 'application/json'}; o.body = JSON.stringify(cuerpo); }
        const r = await fetch(ruta, o); const t = await r.text(); let j = null; try { j = JSON.parse(t); } catch (e) {}
        return { status: r.status, rid: r.headers.get('x-request-id'), json: j, texto: t.slice(0, 3000) }; }""", [ruta, metodo, cuerpo])


def abrir_menu(pg):
    t = pg.locator(".navbar-toggler")
    if t.is_visible() and not pg.locator("#iconoCuenta").is_visible():
        t.click()
        pg.wait_for_selector("#iconoCuenta", state="visible", timeout=5000)


def abrir_cuenta(pg):
    if pg.locator("#modalAcceso.show").count() and pg.locator("#modalAcceso").is_visible():
        return
    abrir_menu(pg)
    pg.locator("#iconoCuenta").click()
    pg.wait_for_selector("#modalAcceso.show", timeout=5000)
    time.sleep(0.4)


def login_ui(pg, correo, clave):
    abrir_cuenta(pg)
    pg.fill("#loginEmail", correo)
    pg.fill("#loginPassword", clave)
    with pg.expect_response(lambda r: "/api/v1/auth/login" in r.url, timeout=10000) as info:
        pg.locator("#btnLogin").click()
    time.sleep(1.0)
    return info.value.status


def cerrar_modal(pg):
    """Cierra el modal de la cuenta con su botón ✕ y espera a que desaparezca (también el fondo)."""
    if pg.locator("#modalAcceso").is_visible():
        pg.locator("#modalAcceso .btn-close").click()
        try:
            pg.wait_for_selector("#modalAcceso", state="hidden", timeout=5000)
            pg.wait_for_selector(".modal-backdrop", state="detached", timeout=5000)
        except Exception:
            pg.keyboard.press("Escape")
    time.sleep(0.3)


def carrito(pg):
    return json.loads(pg.evaluate(f"localStorage.getItem('{CARRITO}') || '[]'"))


def vaciar(pg):
    pg.evaluate(f"localStorage.removeItem('{CARRITO}')")


def agregar(ctx, pid, n):
    pg = abrir(ctx, "pide-aqui.html", f'.btn-agregar[data-producto-id="{pid}"]')
    b = pg.locator(f'.btn-agregar[data-producto-id="{pid}"]')
    for _ in range(n):
        b.click()
        time.sleep(0.25)
    return pg


def al_checkout(ctx):
    pg = abrir(ctx, "carrito.html", "#btnContinuarCompra")
    pg.locator("#btnContinuarCompra").click()
    pg.wait_for_url("**/checkout.html*", wait_until="domcontentloaded", timeout=30000)
    esperar_alguno(pg, "#pasoConfirmar", "#requiereSesion")
    return pg


def esperar_alguno(pg, *selectores, segundos=15):
    """Espera a que se vea cualquiera de los elementos (un selector con coma esperaría solo al primero del DOM)."""
    limite = time.time() + segundos
    while time.time() < limite:
        for s in selectores:
            if pg.locator(s).first.is_visible():
                return s
        time.sleep(0.2)
    raise TimeoutError(f"no se hizo visible ninguno de {selectores} en {segundos} s")


def confirmar(pg, comuna=COMUNA, doble=False):
    pg.check("#entregaDespacho")
    pg.fill("#chkDireccion", DIR)
    pg.fill("#chkComuna", comuna)
    with pg.expect_response(lambda r: r.url.endswith("/api/v1/orders") and r.request.method == "POST", timeout=15000) as info:
        if doble:
            pg.locator("#btnConfirmar").dblclick()
        else:
            pg.locator("#btnConfirmar").click()
    time.sleep(1.5)
    return info.value


def productos_admin(c):
    _, j, _ = api(c.ctx("admin", api_admin=True), "GET", "/api/v1/admin/products")
    return {p["id"]: p for p in j.get("items", [])}


def pedidos_cliente(c, quien="c1"):
    _, j, _ = api(c.ctx(quien), "GET", "/api/v1/orders?limit=100")
    return j.get("items", [])


def pedido_admin(c, oid):
    return api(c.ctx("admin", api_admin=True), "GET", f"/api/v1/orders/{oid}")[1]


def vdb(oid):
    return {"ventas": contar_db("orders", "select count(*) from ventas where pedido_id=?", (oid,)),
            "boletas": contar_db("orders", "select count(*) from boletas where pedido_id=?", (oid,)),
            "pagos": contar_db("payments", "select count(*) from pagos where pedido_id=?", (oid,)),
            "eventos": contar_db("payments", "select count(*) from eventos e join pagos p on p.id=e.pago_id where p.pedido_id=?", (oid,))}


def log_tiene(c, servicio, rid, texto=""):
    return any(f"rid={rid}" in l and texto in l for l in c.back.log(servicio).splitlines())


def tarjetas_catalogo(pg):
    return pg.eval_on_selector_all(".tarjeta-producto", """els => els.map(e => ({id: +e.dataset.productoId,
        nombre: (e.querySelector('.nombre')||{}).textContent, precio: (e.querySelector('.precio')||{}).textContent,
        agotado: e.classList.contains('agotado')}))""")


def pesos(n):
    return "$" + f"{n:,}".replace(",", ".")


# ------------------------------------------------------------------ Bloque A
def P01(c):
    R, ctx = Resultado(), c.ctx("anon")
    pg = abrir(ctx, "pide-aqui.html", ".tarjeta-producto")
    s01 = ultima(ctx, "GET", r"^/api/v1/products")
    api01 = cuerpo_json(s01)
    tarj = tarjetas_catalogo(pg)
    items = {p["id"]: p for p in api01.get("items", [])}
    R.rid = s01["x-request-id"] if s01 else ""
    R.check(s01 and s01["status"] == 200, f"S01 → {s01['status'] if s01 else 'sin solicitud'} (rid {R.rid}), total={api01.get('total')}")
    R.check(len(tarj) == api01.get("total"), f"la Carta muestra {len(tarj)} productos; S01 total={api01.get('total')}")
    dist = [t for t in tarj if t["id"] not in items or t["nombre"] != items[t["id"]]["nombre"] or t["precio"] != pesos(items[t["id"]]["precio"])]
    R.check(not dist, "nombres y precios de todas las tarjetas = S01" if not dist else f"distintos de S01: {dist[:3]}")
    cats, tres = set(), []
    for p in api01.get("items", []):
        if p["categoria"] not in cats:
            cats.add(p["categoria"]); tres.append(p["id"])
        if len(tres) == 3:
            break
    adm = productos_admin(c)
    malos = [i for i in tres if adm.get(i, {}).get("nombre") != items[i]["nombre"] or adm.get(i, {}).get("precio") != items[i]["precio"]]
    R.check(not malos, f"productos {tres} (uno por categoría): nombre y precio iguales en S01 y S18" if not malos else f"difieren en S18: {malos}")
    e1 = c.exp.captura(pg, "P01", "CA01", "carta"); e2 = c.exp.captura(pg, "P01", "CA01", "carta-completa", completa=True)
    e3 = c.exp.red("P01", "CA01", "S01", [s01])
    e4, salida = c.exp.log(c.back, "P01", "CA01", R.rid, "S01")
    e5, _ = c.exp.api("P01", "CA01", "tres-productos", "producto", *map(str, tres))
    R.check("gateway.log" in salida and "inventory.log" in salida, "el rid de S01 aparece en gateway.log e inventory.log" if "inventory.log" in salida else "el rid no aparece en ambos logs")
    R.ev(e1, e2, e3, e4, e5)
    return R


def P02(c):
    R, ctx = Resultado(), c.ctx("anon")
    salida = py("scripts/e3_verificar.py", "preparar-stock", str(PROD_C), "20", "--no-disponible")
    rid22 = rid_de(salida, "PUT S22")
    e0 = c.exp.texto("P02", "CA02", "VAPI", "preparacion-S22", salida, ref=rid22)
    pg = abrir(ctx, "pide-aqui.html", f'.tarjeta-producto[data-producto-id="{PROD_C}"]')
    antes = carrito(pg)
    t = pg.locator(f'.tarjeta-producto[data-producto-id="{PROD_C}"]')
    b = t.locator("button")
    clase, deshab, texto = t.get_attribute("class"), b.is_disabled(), (b.text_content() or "").strip()
    R.check("agotado" in clase and deshab and texto == "Agotado", f"tarjeta del producto {PROD_C}: texto \"{texto}\", botón deshabilitado={deshab}")
    b.evaluate("el => el.click()"); time.sleep(0.3)
    R.check(carrito(pg) == antes, "al intentar agregarlo, el carrito no cambia")
    s01 = ultima(ctx, "GET", r"^/api/v1/products")
    it = next((p for p in cuerpo_json(s01).get("items", []) if p["id"] == PROD_C), {})
    R.check(it.get("disponible") is False, f"S01 informa disponible={it.get('disponible')} para el producto {PROD_C}")
    R.rid = rid22
    e1 = c.exp.captura(pg, "P02", "CA02", "agotado", elemento=t)
    e2 = c.exp.captura(pg, "P02", "CA02", "carta")
    e3 = c.exp.red("P02", "CA02", "S01-item17", [dict(s01, respuesta=json.dumps(it, ensure_ascii=False))] if s01 else [])
    e4, _ = c.exp.log(c.back, "P02", "CA02", rid22, "S22-preparacion")
    rest = py("scripts/e3_verificar.py", "preparar-stock", str(PROD_C), "20")
    e5 = c.exp.texto("P02", "CA02", "VAPI", "restauracion", rest, ref=rid_de(rest, "PUT S22"))
    R.ev(e0, e1, e2, e3, e4, e5)
    return R


def P03(c):
    R = Resultado()
    # Variante b: inventory detenido en la misma sesión
    ctx = c.ctx("anon-p03b", nuevo=True)
    c.back.orden("detener inventory", 3)
    pg = abrir(ctx, "pide-aqui.html", "#catalogoCarta .alert")
    s = ultima(ctx, "GET", r"^/api/v1/products")
    alerta = (pg.locator("#catalogoCarta .alert").text_content() or "").strip()
    R.check(s and s["status"] == 502 and cuerpo_json(s).get("error") == "SERVICIO_NO_DISPONIBLE",
            f"b) inventory detenido: S01 → {s['status']} {cuerpo_json(s).get('error')} (rid {s['x-request-id']})" if s else "b) sin solicitud S01")
    R.check(MSG_CA03 in alerta and pg.locator(".tarjeta-producto").count() == 0, f"b) mensaje \"{alerta[:70]}\" y {pg.locator('.tarjeta-producto').count()} productos visibles")
    e1 = c.exp.captura(pg, "P03", "CA03", "b-inventory-detenido"); e2 = c.exp.red("P03", "CA03", "b-502", [s])
    e3, _ = c.exp.log(c.back, "P03", "CA03", s["x-request-id"] if s else "-", "b-502")
    pg.evaluate("window.__marcaE2E = 1")
    c.back.orden("iniciar inventory", 2); c.back.esperar_salud()
    pg.locator("#catalogoCarta .alert button").click()
    pg.wait_for_selector(".tarjeta-producto", timeout=15000)
    n, marca = pg.locator(".tarjeta-producto").count(), pg.evaluate("window.__marcaE2E")
    R.check(n == 18 and marca == 1, f"b) tras iniciar inventory, Reintentar muestra {n} productos sin recargar la página")
    e4 = c.exp.captura(pg, "P03", "CA03", "b-recuperado")
    R.rid = s["x-request-id"] if s else ""
    # Variante a: inventory demorado 6000 ms (otra sesión de run_all)
    c.back.detener(); c.back.iniciar(["--demorar", "inventory=6000"]); sesion_a = c.back.sesion
    ctx = c.ctx("anon-p03a", nuevo=True)
    t0 = time.time()
    pg = abrir(ctx, "pide-aqui.html", "#catalogoCarta .alert")
    dur = time.time() - t0
    s = ultima(ctx, "GET", r"^/api/v1/products")
    alerta = (pg.locator("#catalogoCarta .alert").text_content() or "").strip()
    R.check(s and s["status"] == 504 and cuerpo_json(s).get("error") == "TIEMPO_AGOTADO" and 4 <= dur <= 9,
            f"a) inventory con 6000 ms de demora: S01 → {s['status']} {cuerpo_json(s).get('error')} tras {dur:.1f} s (rid {s['x-request-id']})" if s else "a) sin solicitud S01")
    R.check(MSG_CA03 in alerta and pg.locator(".tarjeta-producto").count() == 0, f"a) mensaje \"{alerta[:70]}\" sin productos")
    falla = "FALLA CONTROLADA ACTIVA" in c.back.log("inventory")
    R.check(falla, "a) inventory.log de esa sesión registra \"FALLA CONTROLADA ACTIVA\"" if falla else "a) inventory.log no registra la falla controlada")
    e5 = c.exp.captura(pg, "P03", "CA03", "a-inventory-demorado"); e6 = c.exp.red("P03", "CA03", "a-504", [s])
    e7, _ = c.exp.log(c.back, "P03", "CA03", s["x-request-id"] if s else "-", "a-504", sesion=sesion_a)
    pg.evaluate("window.__marcaE2E = 2")
    c.back.detener(); c.back.iniciar()
    pg.locator("#catalogoCarta .alert button").click()
    pg.wait_for_selector(".tarjeta-producto", timeout=15000)
    n, marca = pg.locator(".tarjeta-producto").count(), pg.evaluate("window.__marcaE2E")
    R.check(n == 18 and marca == 2, f"a) reiniciado sin demora, Reintentar muestra {n} productos sin recargar")
    e8 = c.exp.captura(pg, "P03", "CA03", "a-recuperado")
    R.notas.append(f"variante a en la sesión {sesion_a}; recuperación en {c.back.sesion}")
    R.ev(e1, e2, e3, e4, e5, e6, e7, e8)
    return R


def P34(c):
    R, ctx = Resultado(), c.ctx("anon")
    pg = abrir(ctx, "pide-aqui.html", ".tarjeta-producto")
    pg.fill("#buscadorCarta", "zzzz"); time.sleep(0.6)
    vis = pg.locator("#sinResultadosCarta").is_visible()
    texto = (pg.locator("#sinResultadosCarta").text_content() or "").strip()
    R.check(vis and "No encontramos productos" in texto, f"buscar \"zzzz\" muestra: \"{texto[:60]}\"")
    R.ev(c.exp.captura(pg, "P34", "CA04", "sin-resultados"))
    return R


# ------------------------------------------------------------------ Bloque B
def P04(c):
    R, ctx = Resultado(), c.ctx("c1-ui", nuevo=True)
    pg = abrir(ctx, "index.html")
    st = login_ui(pg, "cliente1@ejemplo.cl", c.clave)
    s05 = ultima(ctx, "POST", r"/auth/login$")
    nombre = (pg.locator("#nombreUsuarioSesion").text_content() or "").strip()
    R.rid = s05["x-request-id"] if s05 else ""
    R.check(st == 200 and nombre == "María Pérez Soto", f"S05 → {st} (rid {R.rid}); el panel de la cuenta dice \"{nombre}\"")
    e1 = c.exp.captura(pg, "P04", "CA05", "sesion-iniciada")
    cookie = pg.evaluate("document.cookie"); claves = pg.evaluate("Object.keys(localStorage)")
    R.check("session_token" not in cookie, f"document.cookie no contiene session_token (contiene: \"{cookie}\")")
    R.check(not any(k in ("dulceTentacionUsuarios", "dulceTentacionSesion") for k in claves), f"localStorage sin usuarios ni sesión (claves: {claves})")
    e2 = c.exp.texto("P04", "CA05", "VUI", "consola", f"document.cookie → {cookie!r}\nObject.keys(localStorage) → {claves}\n(evaluado {ahora_iso()})")
    cerrar_modal(pg)
    pg.reload(wait_until="domcontentloaded"); pg.wait_for_load_state("networkidle")
    s06 = ultima(ctx, "GET", r"/auth/me$")
    titulo = pg.locator("#iconoCuenta").get_attribute("title") or ""
    R.check(s06 and s06["status"] == 200 and "María Pérez Soto" in titulo, f"tras recargar: S06 → {s06['status'] if s06 else '-'}; el ícono de cuenta dice \"{titulo}\"")
    abrir_cuenta(pg); e3 = c.exp.captura(pg, "P04", "CA05", "tras-recargar"); cerrar_modal(pg)
    e4 = c.exp.red("P04", "CA05", "S05-S06", [s05, s06])
    e5, _ = c.exp.log(c.back, "P04", "CA05", R.rid, "S05")
    api(ctx, "POST", "/api/v1/auth/logout")
    R.notas.append("en la evidencia de red no se guardan cabeceras: la cookie (Set-Cookie) no queda registrada")
    R.ev(e1, e2, e3, e4, e5)
    return R


def P05(c):
    R, ctx = Resultado(), c.ctx("anon-p05", nuevo=True)
    pg = abrir(ctx, "index.html")
    st = login_ui(pg, "cliente1@ejemplo.cl", "incorrecta-123")
    s05 = ultima(ctx, "POST", r"/auth/login$")
    err = (pg.locator("#loginError").text_content() or "").strip()
    R.rid = s05["x-request-id"] if s05 else ""
    R.check(st == 401 and cuerpo_json(s05).get("error") == "CREDENCIALES", f"S05 con clave incorrecta → {st} {cuerpo_json(s05).get('error')} (rid {R.rid})")
    R.check("Correo o contraseña incorrectos" in err and pg.locator("#loginError").is_visible(), f"mensaje: \"{err}\"")
    e1 = c.exp.captura(pg, "P05", "CA06", "clave-incorrecta")
    s06 = fetch_js(pg, "/api/v1/auth/me")
    R.check(s06["status"] == 401, f"S06 después del intento → {s06['status']} (rid {s06['rid']})")
    e2 = c.exp.red("P05", "CA06", "S05-S06", [s05, ultima(ctx, "GET", r"/auth/me$")])
    e3, _ = c.exp.log(c.back, "P05", "CA06", R.rid, "S05-401")
    R.notas.append("un solo intento fallido (el quinto bloquearía la cuenta)")
    R.ev(e1, e2, e3)
    return R


def P06(c):
    R, ctx = Resultado(), c.ctx("anon-p06", nuevo=True)
    # a) sin sesión
    agregar(ctx, PROD_A, 1)
    pg = al_checkout(ctx)
    pide = pg.locator("#requiereSesion").is_visible()
    s06 = ultima(ctx, "GET", r"/auth/me$")
    R.check(pide and len(carrito(pg)) == 1, f"a) el checkout sin sesión pide iniciar sesión (S06 {s06['status'] if s06 else '-'}) y conserva el carrito ({len(carrito(pg))} ítem)")
    e1 = c.exp.captura(pg, "P06", "CA07", "a-sin-sesion")
    r = fetch_js(pg, "/api/v1/orders", "POST", {"tipoEntrega": "retiro", "items": [{"productoId": 1, "cantidad": 1}]})
    R.check(r["status"] == 401 and (r["json"] or {}).get("error") == "NO_AUTENTICADO", f"a) S10 sin sesión (fetch de consola) → {r['status']} {(r['json'] or {}).get('error')} (rid {r['rid']})")
    e2 = c.exp.red("P06", "CA07", "a-S10-401", [ultima(ctx, "POST", r"/orders$")])
    # b) sesión vencida
    if c.omitir_espera:
        R.check(False, "b) NO EJECUTADA en este ensayo (--omitir-espera): exige esperar 16 minutos")
        R.ev(e1, e2)
        return R
    login_ui(pg, "cliente1@ejemplo.cl", c.clave); cerrar_modal(pg)
    pg.wait_for_selector("#pasoConfirmar", state="visible", timeout=15000)
    s05 = ultima(ctx, "POST", r"/auth/login$"); t_login = ahora()
    pg.check("#entregaDespacho"); pg.fill("#chkDireccion", DIR); pg.fill("#chkComuna", COMUNA)
    minutos = c.espera_min
    print(f"    P06 b) sesión iniciada a las {t_login:%H:%M:%S}; esperando {minutos} minutos sin tocar la página…", flush=True)
    for m in range(minutos):
        time.sleep(60)
        print(f"      {m + 1}/{minutos} min", flush=True)
    if minutos != 16:
        R.notas.append(f"ENSAYO con espera de {minutos} min y sesión acortada en la copia de trabajo: no vale como P06 b) formal")
    with pg.expect_response(lambda r: r.url.endswith("/api/v1/orders") and r.request.method == "POST", timeout=15000) as info:
        pg.locator("#btnConfirmar").click()
    time.sleep(1.2)
    t_401 = ahora(); s10 = ultima(ctx, "POST", r"/orders$")
    aviso = (pg.locator("#avisoSesion").text_content() or "").strip()
    R.rid = s10["x-request-id"] if s10 else ""
    R.check(info.value.status == 401 and cuerpo_json(s10).get("error") == "NO_AUTENTICADO",
            f"b) confirmar {(t_401 - t_login).total_seconds() / 60:.1f} min después del login → S10 {info.value.status} {cuerpo_json(s10).get('error')} (rid {R.rid})")
    R.check("Tu sesión expiró o no has iniciado sesión" in aviso and len(carrito(pg)) == 1, f"b) aviso \"{aviso[:60]}\"; carrito con {len(carrito(pg))} ítem")
    e3 = c.exp.captura(pg, "P06", "CA07", "b-sesion-vencida")
    login_api(ctx, c, "cliente1@ejemplo.cl")
    n = len(pedidos_cliente_ctx(ctx))
    R.check(n == 0, f"b) al volver a entrar, cliente1 tiene {n} pedidos (ningún pedido nuevo)")
    e4 = c.exp.red("P06", "CA07", "b-S05-S10-401", [s05, s10])
    e5, _ = c.exp.log(c.back, "P06", "CA07", s05["x-request-id"] if s05 else "-", "b-login")
    e6, _ = c.exp.log(c.back, "P06", "CA07", R.rid, "b-S10-401")
    R.ev(e1, e2, e3, e4, e5, e6)
    return R


def pedidos_cliente_ctx(ctx):
    return api(ctx, "GET", "/api/v1/orders?limit=100")[1].get("items", [])


def P07(c):
    R, ctx = Resultado(), c.ctx("c1-p07", nuevo=True)
    login_api(ctx, c, "cliente1@ejemplo.cl")
    pg = abrir(ctx, "index.html")
    abrir_cuenta(pg)
    with pg.expect_response(lambda r: "/api/v1/auth/logout" in r.url, timeout=10000) as info:
        pg.locator("#btnCerrarSesion").click()
    time.sleep(0.8)
    s07 = ultima(ctx, "POST", r"/auth/logout$")
    cerrar_modal(pg)
    pg.reload(wait_until="domcontentloaded"); pg.wait_for_load_state("networkidle")
    s06 = ultima(ctx, "GET", r"/auth/me$")
    titulo = pg.locator("#iconoCuenta").get_attribute("title") or ""
    R.rid = s07["x-request-id"] if s07 else ""
    R.check(info.value.status == 204, f"S07 → {info.value.status} (rid {R.rid})")
    R.check(s06 and s06["status"] == 401 and titulo == "Mi cuenta", f"tras recargar: S06 → {s06['status'] if s06 else '-'}; el ícono vuelve a \"{titulo}\"")
    abrir_cuenta(pg); e1 = c.exp.captura(pg, "P07", "CA08", "sesion-cerrada"); cerrar_modal(pg)
    e2 = c.exp.red("P07", "CA08", "S07-S06", [s07, s06])
    e3, _ = c.exp.log(c.back, "P07", "CA08", R.rid, "S07")
    R.ev(e1, e2, e3)
    return R


# ------------------------------------------------------------------ Bloque C (sesión de cliente1)
def _carro(c, pid, n):
    ctx = c.ctx("c1")
    pg = abrir(ctx, "pide-aqui.html", ".tarjeta-producto")
    vaciar(pg)
    return agregar(ctx, pid, n)


def P09(c):
    R, ctx = Resultado(), c.ctx("c1")
    e0, _ = c.exp.api("P09", "CA10", "producto-1-antes", "producto", "1")
    antes = productos_admin(c)[PROD_A]["reservado"]; n0 = len(pedidos_cliente(c))
    _carro(c, PROD_A, 2)
    pg = al_checkout(ctx)
    resp = confirmar(pg, FUERA)
    s10 = ultima(ctx, "POST", r"/orders$")
    err = (pg.locator("#errorComuna").text_content() or "").strip()
    R.rid = s10["x-request-id"] if s10 else ""
    R.check(resp.status == 422 and cuerpo_json(s10).get("error") == "FUERA_COBERTURA", f"S10 con comuna \"{FUERA}\" → {resp.status} {cuerpo_json(s10).get('error')} (rid {R.rid})")
    R.check(pg.locator("#chkComuna").get_attribute("class").find("is-invalid") >= 0 and "cobertura" in err, f"mensaje junto a la comuna: \"{err}\"")
    car = carrito(pg)
    R.check(len(car) == 1 and car[0]["cantidad"] == 2, f"el carrito sigue con {car[0]['cantidad'] if car else 0} × producto {PROD_A}")
    despues = productos_admin(c)[PROD_A]["reservado"]; n1 = len(pedidos_cliente(c))
    R.check(despues == antes and n1 == n0, f"reservado de PROD-A {antes} → {despues}; pedidos de cliente1 {n0} → {n1}")
    e1 = c.exp.captura(pg, "P09", "CA10", "fuera-cobertura"); e2 = c.exp.red("P09", "CA10", "S10-422", [s10])
    e3, _ = c.exp.log(c.back, "P09", "CA10", R.rid, "S10-422")
    e4, _ = c.exp.api("P09", "CA10", "producto-1-despues", "producto", "1")
    R.ev(e0, e1, e2, e3, e4)
    return R


def P10(c):
    R, ctx = Resultado(), c.ctx("c1")
    e0, _ = c.exp.api("P10", "CA10", "producto-9-antes", "producto", "9")
    antes = productos_admin(c)[PROD_B]["reservado"]; n0 = len(pedidos_cliente(c))
    _carro(c, PROD_B, 3)
    pg = al_checkout(ctx)
    resp = confirmar(pg)
    s10 = ultima(ctx, "POST", r"/orders$")
    err = (pg.locator("#checkoutError").text_content() or "").strip()
    R.rid = s10["x-request-id"] if s10 else ""
    R.check(resp.status == 409 and cuerpo_json(s10).get("error") == "SIN_STOCK", f"S10 con 3 × producto {PROD_B} (stock 2) → {resp.status} {cuerpo_json(s10).get('error')} (rid {R.rid})")
    R.check("Brownie con nueces" in err, f"mensaje: \"{err[:90]}\"")
    despues = productos_admin(c)[PROD_B]["reservado"]; n1 = len(pedidos_cliente(c))
    R.check(despues == antes == 0 and n1 == n0, f"reservado de PROD-B {antes} → {despues}; pedidos {n0} → {n1}")
    e1 = c.exp.captura(pg, "P10", "CA10", "sin-stock"); e2 = c.exp.red("P10", "CA10", "S10-409", [s10])
    e3, _ = c.exp.log(c.back, "P10", "CA10", R.rid, "S10-409")
    e4, _ = c.exp.api("P10", "CA10", "producto-9-despues", "producto", "9")
    vaciar(pg)
    R.ev(e0, e1, e2, e3, e4)
    return R


def P08(c):
    R, ctx = Resultado(), c.ctx("c1")
    p0 = productos_admin(c)[PROD_A]
    _carro(c, PROD_A, 2)
    pg = al_checkout(ctx)
    resp = confirmar(pg)
    s10 = ultima(ctx, "POST", r"/orders$"); j = cuerpo_json(s10)
    oid = (pg.locator("#pedidoId").text_content() or "").strip(); total_ui = (pg.locator("#pedidoTotal").text_content() or "").strip()
    c.datos["DT_P08"] = oid
    R.rid = s10["x-request-id"] if s10 else ""
    R.check(resp.status == 201 and j.get("estado") == "PENDIENTE_PAGO" and j.get("total") == 2 * p0["precio"],
            f"S10 → {resp.status}: pedido {j.get('id')} {j.get('estado')}, total {j.get('total')} = 2 × {p0['precio']} (rid {R.rid})")
    R.check(oid == j.get("id") and total_ui == pesos(j.get("total", 0)), f"la pantalla muestra el pedido {oid} y el total {total_ui}")
    p1 = productos_admin(c)[PROD_A]
    R.check(p1["reservado"] == p0["reservado"] + 2 and p1["stock"] == p0["stock"], f"PROD-A: reservado {p0['reservado']} → {p1['reservado']}; stock {p0['stock']} → {p1['stock']}")
    e1 = c.exp.captura(pg, "P08", "CA09", "pedido-confirmado"); e2 = c.exp.red("P08", "CA09", "S10-201", [s10])
    e3, sal = c.exp.log(c.back, "P08", "CA09", R.rid, "S10")
    R.check("orders.log" in sal and "/reservations" in sal, "el mismo rid aparece en gateway, orders e inventory (POST /reservations)")
    e4, _ = c.exp.api("P08", "CA09", "pedido", "pedido", oid, ref=oid)
    e5, _ = c.exp.api("P08", "CA09", "producto-1", "producto", "1")
    R.ev(e1, e2, e3, e4, e5)
    return R


def P14(c):
    R, ctx = Resultado(), c.ctx("c1")
    n0 = len(pedidos_cliente(c)); i0 = len(ctx.red)
    _carro(c, PROD_A, 1)
    pg = al_checkout(ctx)
    confirmar(pg, doble=True); time.sleep(2)
    envios = [x for x in ctx.red[i0:] if x["metodo"] == "POST" and x["ruta"].endswith("/orders")]
    lista = pedidos_cliente(c); nuevos = len(lista) - n0
    oid = (pg.locator("#pedidoId").text_content() or "").strip()
    c.datos["DT_P14"] = oid
    R.rid = envios[0]["x-request-id"] if envios else ""
    R.check(len(envios) == 1, f"doble clic en Confirmar: {len(envios)} solicitud(es) S10 en la red")
    R.check(nuevos == 1, f"S11: {nuevos} pedido nuevo ({oid})")
    e1 = c.exp.captura(pg, "P14", "CA14", "doble-envio"); e2 = c.exp.red("P14", "CA14", "S10", envios)
    e3 = c.exp.texto("P14", "CA14", "VAPI", "S11-cliente1", json.dumps([{k: p[k] for k in ("id", "estado", "total", "creado")} for p in lista], ensure_ascii=False, indent=2), "json")
    R.notas.append("mide la protección de la interfaz; S10 no tiene idempotencia en el servidor (A13/C07)")
    R.ev(e1, e2, e3)
    return R


def _pagar_desde(pg, ctx):
    """Pulsa Pagar en checkout y espera pago.html. Devuelve la respuesta S14."""
    with pg.expect_response(lambda r: re.search(r"/orders/[^/]+/payments$", r.url) and r.request.method == "POST", timeout=15000) as info:
        pg.locator("#btnPagar").click()
    return info.value


def P11(c):
    R, ctx = Resultado(), c.ctx("c1")
    oid = c.datos["DT_P08"]
    p0 = productos_admin(c)[PROD_A]
    # Mismo destino que el botón "Pagar" de Mis pedidos: el checkout del pedido de P08, pendiente de pago
    pg = abrir(ctx, f"checkout.html?pedido={oid}", "#btnPagar")
    r14 = _pagar_desde(pg, ctx)
    pg.wait_for_url("**/pago.html*", wait_until="domcontentloaded", timeout=30000); pg.wait_for_selector("#btnAprobar", state="visible", timeout=15000)
    s14 = ultima(ctx, "POST", r"/orders/[^/]+/payments$"); pago = cuerpo_json(s14).get("pagoId", "")
    c.datos["PAG_P11"] = pago
    prueba_txt = pg.locator("body").text_content() or ""
    R.check(r14.status == 201 and cuerpo_json(s14).get("estado") == "INICIADO" and "prueba" in prueba_txt.lower(),
            f"Pagar → S14 {r14.status} {cuerpo_json(s14).get('estado')} ({pago}); pago.html se identifica como proveedor de prueba")
    e1 = c.exp.captura(pg, "P11", "CA11", "proveedor-de-prueba")
    with pg.expect_response(lambda r: "/payments/sandbox/" in r.url, timeout=15000) as info:
        pg.locator("#btnAprobar").click()
    pg.wait_for_selector("#pagoResultado", state="visible", timeout=15000)
    s16b = ultima(ctx, "POST", r"/payments/sandbox/"); res = (pg.locator("#cajaResultado").text_content() or "").strip()
    R.rid = s16b["x-request-id"] if s16b else ""
    R.check(info.value.status == 200 and "Pago aprobado" in res and pg.locator("#btnBoleta").is_visible(), f"Aprobar → S16b {info.value.status} (rid {R.rid}); \"{res[:50]}\" y enlace a la boleta")
    e2 = c.exp.captura(pg, "P11", "CA11", "pago-aprobado")
    href = pg.locator("#btnBoleta").get_attribute("href")
    bol = ctx.new_page(); r17 = bol.goto(BASE + href if href.startswith("/") else BASE + "/" + href); time.sleep(0.5)
    texto_bol = bol.locator("body").text_content() or ""
    R.check(r17.status == 200 and "Boleta N°" in texto_bol and pesos(2 * p0["precio"]).replace("$", "") in texto_bol, f"S17 → {r17.status}: boleta con el total {pesos(2 * p0['precio'])}")
    e3 = c.exp.captura(bol, "P11", "CA11", "boleta"); bol.close()
    ped = pedido_admin(c, oid); p1 = productos_admin(c)[PROD_A]; db = vdb(oid)
    R.check(ped.get("estado") == "PAGADO" and ped.get("pagadoEn"), f"S12 (como admin): {ped.get('estado')}, pagadoEn {ped.get('pagadoEn')}")
    R.check(p1["stock"] == p0["stock"] - 2 and p1["reservado"] == p0["reservado"] - 2, f"PROD-A: stock {p0['stock']} → {p1['stock']}; reservado {p0['reservado']} → {p1['reservado']}")
    R.check(db["ventas"] == 1 and db["boletas"] == 1 and db["eventos"] == 1, f"V-DB: {db['ventas']} venta, {db['boletas']} boleta, {db['eventos']} evento")
    caja = contar_db("orders", "select caja from ventas where pedido_id=?", (oid,))
    R.check(caja == "CAJA-VIRTUAL-01", f"la venta está en {caja}")
    correos = [f for f in outbox() if oid in f.read_text(encoding="utf-8", errors="replace")]
    R.check(len(correos) == 1, f"{len(correos)} correo con la boleta en data/outbox ({correos[0].name if correos else '-'})")
    e6 = c.exp.texto("P11", "CA11", "VOUT", "correo-boleta", correos[0].read_text(encoding="utf-8", errors="replace") if correos else "(sin correo)", ref=oid)
    # CA15: recargar, cerrar sesión, volver a entrar
    pg.reload(wait_until="domcontentloaded"); pg.wait_for_load_state("networkidle")
    e7 = c.exp.captura(pg, "P11", "CA15", "pago-recargado")
    abrir_cuenta(pg)
    with pg.expect_response(lambda r: "/api/v1/auth/logout" in r.url, timeout=10000):
        pg.locator("#btnCerrarSesion").click()
    time.sleep(0.8); cerrar_modal(pg)
    login_ui(pg, "cliente1@ejemplo.cl", c.clave); cerrar_modal(pg)
    mp = abrir(ctx, "mis-pedidos.html", f'[data-pedido-id="{oid}"]')
    est = (mp.locator(f'[data-pedido-id="{oid}"] .estado-pedido').text_content() or "").strip()
    tarj = mp.locator(f'[data-pedido-id="{oid}"]').text_content() or ""
    R.check(est == "Pagado" and pesos(ped.get("total", 0)) in tarj, f"en una sesión nueva, Mis pedidos muestra {oid} \"{est}\" con total {pesos(ped.get('total', 0))}")
    e8 = c.exp.captura(mp, "P11", "CA15", "mis-pedidos-sesion-nueva")
    e9 = c.exp.red("P11", "CA11", "S14-S16b-S17", [s14, s16b])
    e10, sal = c.exp.log(c.back, "P11", "CA11", R.rid, "S16b")
    R.check(all(x in sal for x in ("payments.log", "orders.log", "inventory.log", "clients.log")), "el rid de S16b aparece en gateway, payments, orders, inventory (commit) y clients")
    e11, _ = c.exp.api("P11", "CA11", "pedido-pagado", "pedido", oid, ref=oid)
    R.ev(e1, e2, e3, e6, e7, e8, e9, e10, e11)
    return R


def P13(c):
    R, ctx = Resultado(), c.ctx("c1")
    oid = c.datos["DT_P14"]; i0 = len(ctx.red)
    stock0 = productos_admin(c)[PROD_A]["stock"]
    pg = abrir(ctx, f"checkout.html?pedido={oid}", "#btnPagar")
    with pg.expect_response(lambda r: re.search(r"/payments$", r.url) and r.request.method == "POST", timeout=15000):
        pg.locator("#btnPagar").dblclick()
    pg.wait_for_url("**/pago.html*", wait_until="domcontentloaded", timeout=30000); time.sleep(1)
    pg.go_back(wait_until="domcontentloaded"); pg.wait_for_selector("#btnPagar", state="visible", timeout=15000)
    _pagar_desde(pg, ctx)
    pg.wait_for_url("**/pago.html*", wait_until="domcontentloaded", timeout=30000); pg.wait_for_selector("#btnAprobar", state="visible", timeout=15000)
    pg.locator("#btnAprobar").click(); pg.wait_for_selector("#pagoResultado", state="visible", timeout=15000)
    s14s = [x for x in ctx.red[i0:] if x["metodo"] == "POST" and re.search(r"/payments$", x["ruta"])]
    ids = {cuerpo_json(x).get("pagoId") for x in s14s}
    db = vdb(oid)
    R.check(len(s14s) >= 2 and len(ids) == 1 and db["pagos"] == 1, f"a) {len(s14s)} solicitudes S14 (doble clic y volver atrás) → pagoId {ids}; V-DB: {db['pagos']} pago")
    e1 = c.exp.captura(pg, "P13", "CA13", "a-pagado")
    r = fetch_js(pg, f"/api/v1/payments/sandbox/{c.datos['PAG_P11']}/aprobar", "POST")
    R.rid = r["rid"]
    R.check(r["status"] == 200 and (r["json"] or {}).get("duplicado") is True, f"b) aprobar otra vez {c.datos['PAG_P11']} → {r['status']} duplicado={(r['json'] or {}).get('duplicado')} (rid {r['rid']})")
    d11 = vdb(c.datos["DT_P08"])
    R.check(d11["ventas"] == 1 and d11["boletas"] == 1 and d11["eventos"] == 1, f"b) el pedido de P11 sigue con {d11['ventas']} venta, {d11['boletas']} boleta y {d11['eventos']} evento")
    stock1 = productos_admin(c)[PROD_A]["stock"]
    R.check(stock1 == stock0 - 1, f"stock de PROD-A {stock0} → {stock1} (solo la unidad pagada en a)")
    e2 = c.exp.red("P13", "CA13", "S14-repetidos-y-S16b", s14s + [ultima(ctx, "POST", r"/sandbox/.*/aprobar$")])
    e3, _ = c.exp.log(c.back, "P13", "CA13", r["rid"], "b-duplicado")
    e4, _ = c.exp.api("P13", "CA13", "pedido-a", "pedido", oid, ref=oid)
    e5, _ = c.exp.api("P13", "CA13", "pedido-P11", "pedido", c.datos["DT_P08"], ref=c.datos["DT_P08"])
    R.ev(e1, e2, e3, e4, e5)
    return R


def _pedido_nuevo(c):
    _carro(c, PROD_A, 1)
    pg = al_checkout(c.ctx("c1"))
    confirmar(pg)
    return pg, (pg.locator("#pedidoId").text_content() or "").strip()


def P12(c):
    R, ctx = Resultado(), c.ctx("c1")
    pg, oid = _pedido_nuevo(c)
    stock0 = productos_admin(c)[PROD_A]
    _pagar_desde(pg, ctx)
    pg.wait_for_url("**/pago.html*", wait_until="domcontentloaded", timeout=30000); pg.wait_for_selector("#btnRechazar", state="visible", timeout=15000)
    with pg.expect_response(lambda r: "/sandbox/" in r.url, timeout=15000) as info:
        pg.locator("#btnRechazar").click()
    pg.wait_for_selector("#pagoResultado", state="visible", timeout=15000)
    res = (pg.locator("#cajaResultado").text_content() or "").strip()
    s16b = ultima(ctx, "POST", r"/sandbox/.*/rechazar$"); R.rid = s16b["x-request-id"] if s16b else ""
    ped = pedido_admin(c, oid); st15 = api(c.ctx("admin", api_admin=True), "GET", f"/api/v1/orders/{oid}/payments")[1]
    p1 = productos_admin(c)[PROD_A]; db = vdb(oid)
    R.check(info.value.status == 200 and "El pago fue rechazado" in res and pg.locator("#btnReintentar").is_visible(), f"Rechazar → S16b {info.value.status}; \"{res[:50]}\" con opción de reintentar")
    R.check(st15.get("estado") == "RECHAZADO" and ped.get("estado") == "PENDIENTE_PAGO", f"S15: pago {st15.get('estado')}; S12: pedido {ped.get('estado')}")
    R.check(p1["stock"] == stock0["stock"] and p1["reservado"] == stock0["reservado"] and db["ventas"] == 0, f"stock {stock0['stock']} → {p1['stock']}, reservado {stock0['reservado']} → {p1['reservado']}; {db['ventas']} ventas")
    e1 = c.exp.captura(pg, "P12", "CA12", "pago-rechazado"); e2 = c.exp.red("P12", "CA12", "S16b-rechazo", [s16b])
    e3, _ = c.exp.log(c.back, "P12", "CA12", R.rid, "S16b-rechazo"); e4, _ = c.exp.api("P12", "CA12", "pedido", "pedido", oid, ref=oid)
    R.ev(e1, e2, e3, e4)
    return R


def P15(c):
    R, ctx = Resultado(), c.ctx("c1")
    pg, oid = _pedido_nuevo(c)
    c.back.orden("detener payments", 3)
    r14 = _pagar_desde(pg, ctx); time.sleep(1)
    err = (pg.locator("#pagoError").text_content() or "").strip()
    s14 = ultima(ctx, "POST", r"/payments$"); R.rid = s14["x-request-id"] if s14 else ""
    R.check(r14.status == 502 and cuerpo_json(s14).get("error") == "SERVICIO_NO_DISPONIBLE", f"payments detenido: S14 → {r14.status} {cuerpo_json(s14).get('error')} (rid {R.rid})")
    R.check("El servicio de pagos no está disponible" in err and "Mis pedidos" in err, f"mensaje: \"{err[:110]}\"")
    ped = pedido_admin(c, oid)
    R.check(ped.get("estado") == "PENDIENTE_PAGO", f"el pedido {oid} queda {ped.get('estado')}")
    e1 = c.exp.captura(pg, "P15", "CA16", "payments-detenido"); e2 = c.exp.red("P15", "CA16", "S14-502", [s14])
    e3, _ = c.exp.log(c.back, "P15", "CA16", R.rid, "S14-502")
    c.back.orden("iniciar payments", 2); c.back.esperar_salud()
    time.sleep(2)
    mp = abrir(ctx, "mis-pedidos.html", f'[data-pedido-id="{oid}"]')
    mp.locator(f'[data-pedido-id="{oid}"] a:has-text("Pagar")').click()
    mp.wait_for_url("**/checkout.html?pedido=*", wait_until="domcontentloaded", timeout=30000); mp.wait_for_selector("#btnPagar", state="visible", timeout=15000)
    r2 = _pagar_desde(mp, ctx)
    mp.wait_for_url("**/pago.html*", wait_until="domcontentloaded", timeout=30000); mp.wait_for_selector("#btnAprobar", state="visible", timeout=15000)
    mp.locator("#btnAprobar").click(); mp.wait_for_selector("#pagoResultado", state="visible", timeout=15000)
    ped = pedido_admin(c, oid); db = vdb(oid)
    R.check(r2.status in (200, 201) and ped.get("estado") == "PAGADO" and db["ventas"] == 1, f"con payments de vuelta, desde Mis pedidos: S14 {r2.status}, pedido {ped.get('estado')}, {db['ventas']} venta")
    e4 = c.exp.captura(mp, "P15", "CA16", "recuperado"); e5, _ = c.exp.api("P15", "CA16", "pedido", "pedido", oid, ref=oid)
    R.ev(e1, e2, e3, e4, e5)
    return R


def P16(c):
    R = Resultado()
    salida = py("-m", "pytest", "tests/test_stack.py::test_pago_con_datos_alterados_no_confirma", "-v", "-p", "no:cacheprovider", timeout=180)
    R.check(re.search(r"\b1 passed\b", salida) is not None, "pytest: " + (salida.strip().splitlines() or ["(sin salida)"])[-1])
    e1 = c.exp.texto("P16", "CA17", "PYTEST", "webhook-alterado", salida)
    lineas = [l for l in c.back.log("gateway").splitlines() if " S16 " in l]
    e2 = c.exp.texto("P16", "CA17", "VLOG", "S16-gateway", "\n".join(lineas[-6:]) or "(sin líneas S16)")
    R.check(any(" 401 " in l for l in lineas) and any(" 422 " in l for l in lineas), "gateway.log registra S16 con 401 (firma falsa) y 422 (monto alterado)")
    R.ev(e1, e2)
    return R


# ------------------------------------------------------------------ Bloque D (GraphQL)
def P17(c):
    R, ctx = Resultado(), c.ctx("c1")
    d1, d2 = c.datos["DT-1"], c.datos["DT-2"]; i0 = len(ctx.red)
    pg = abrir(ctx, "mis-pedidos.html", f'[data-pedido-id="{d1}"]')
    g = [x for x in ctx.red[i0:] if x["ruta"].startswith("/api/v1/graphql")]
    R.rid = g[0]["x-request-id"] if g else ""
    R.check(len(g) == 1 and g[0]["status"] == 200 and "miHistorial" in (g[0]["solicitud"] or ""), f"una sola consulta G01 miHistorial → {g[0]['status'] if g else '-'} (rid {R.rid})")
    t1, t2 = pg.locator(f'[data-pedido-id="{d1}"]'), pg.locator(f'[data-pedido-id="{d2}"]')
    e1t = (t1.locator(".estado-pedido").text_content() or "").strip(); p1 = (t1.locator(".estado-pago").text_content() or "").strip()
    e2t = (t2.locator(".estado-pedido").text_content() or "").strip(); p2 = (t2.locator(".estado-pago").text_content() or "").strip()
    data = (cuerpo_json(g[0]).get("data") or {}).get("miHistorial", []) if g else []
    pago2 = next((p.get("pago") for p in data if p["id"] == d2), "ausente")
    R.check(e1t == "Pagado" and "aprobado" in p1, f"{d1}: \"{e1t}\", \"{p1}\"")
    R.check(e2t == "Pendiente de pago" and "sin pago iniciado" in p2 and pago2 is None, f"{d2}: \"{e2t}\", \"{p2}\"; en G01 pago={pago2}")
    sin_desc = [i["nombre"] for p in data for i in p["items"] if not i.get("descripcion")]
    R.check(data and not sin_desc, "todos los ítems traen descripción desde inventory" if not sin_desc else f"ítems sin descripción: {sin_desc}")
    a1, a2 = pedido_admin(c, d1), pedido_admin(c, d2)
    tot = {p["id"]: p["total"] for p in data}
    R.check(tot.get(d1) == a1.get("total") and tot.get(d2) == a2.get("total"), f"totales en G01 = S12: {d1} {tot.get(d1)}/{a1.get('total')}, {d2} {tot.get(d2)}/{a2.get('total')}")
    e1 = c.exp.captura(pg, "P17", "CA18", "mis-pedidos"); e2 = c.exp.red("P17", "CA18", "G01-miHistorial", g)
    e3, sal = c.exp.log(c.back, "P17", "CA18", R.rid, "G01")
    R.check(all(x in sal for x in ("graphql.log", "orders.log", "payments.log")) and "/products/batch" in sal, "el rid de G01 aparece en graphql, orders, inventory (/products/batch) y payments")
    e4, _ = c.exp.api("P17", "CA18", "DT-1", "pedido", d1, ref=d1); e5, _ = c.exp.api("P17", "CA18", "DT-2", "pedido", d2, ref=d2)
    R.ev(e1, e2, e3, e4, e5)
    return R


def P18(c):
    R, ctx = Resultado(), c.ctx("c2")
    d1 = c.datos["DT-1"]
    pg = abrir(ctx, f"mis-pedidos.html?id={d1}", "#listaPedidos .alert")
    msg = (pg.locator("#listaPedidos").text_content() or "").strip()
    g = ultima(ctx, "POST", r"^/api/v1/graphql"); data = (cuerpo_json(g).get("data") or {})
    R.rid = g["x-request-id"] if g else ""
    R.check(g and g["status"] == 200 and data.get("resumenPedido") is None, f"cliente2: G01 resumenPedido → {data.get('resumenPedido')} (rid {R.rid})")
    R.check(msg == "Pedido no encontrado." and d1 not in (pg.locator("main").text_content() or "").replace(f"?id={d1}", ""), f"la pantalla dice \"{msg}\" sin datos del pedido")
    r = fetch_js(pg, f"/api/v1/orders/{d1}")
    R.check(r["status"] == 404, f"S12 de un pedido ajeno → {r['status']} (rid {r['rid']})")
    R.check(pedido_admin(c, d1).get("estado") == "PAGADO", f"V-API: {d1} sigue PAGADO")
    e1 = c.exp.captura(pg, "P18", "CA19", "pedido-ajeno"); e2 = c.exp.red("P18", "CA19", "G01-y-S12", [g, ultima(ctx, "GET", rf"/orders/{d1}$")])
    e3, _ = c.exp.log(c.back, "P18", "CA19", R.rid, "G01"); e4, _ = c.exp.api("P18", "CA19", "DT-1", "pedido", d1, ref=d1)
    R.ev(e1, e2, e3, e4)
    return R


def P19(c):
    R, ctx = Resultado(), c.ctx("c1")
    d1 = c.datos["DT-1"]
    c.back.orden("detener payments", 3)
    pg = abrir(ctx, "mis-pedidos.html", f'[data-pedido-id="{d1}"]')
    t1 = pg.locator(f'[data-pedido-id="{d1}"]')
    adv = (t1.locator(".advertencias").text_content() or "").strip() if t1.locator(".advertencias").count() else ""
    pago_vis = t1.locator(".estado-pago").count() and t1.locator(".estado-pago").is_visible()
    g = ultima(ctx, "POST", r"^/api/v1/graphql"); R.rid = g["x-request-id"] if g else ""
    advs = [a for p in ((cuerpo_json(g).get("data") or {}).get("miHistorial") or []) for a in p.get("advertencias", [])]
    R.check(t1.count() and "Estado de pago no disponible" in adv and not pago_vis, f"payments detenido: {d1} visible con \"{adv[:70]}\" y sin estado de pago")
    R.check("Estado de pago no disponible" in advs, f"G01 (rid {R.rid}) informa advertencias: {sorted(set(advs))}")
    e1 = c.exp.captura(pg, "P19", "CA21", "payments-detenido"); e2 = c.exp.red("P19", "CA21", "G01-advertencias", [g])
    e3, _ = c.exp.log(c.back, "P19", "CA21", R.rid, "G01")
    c.back.orden("iniciar payments", 2); c.back.esperar_salud(); time.sleep(2)
    pg.reload(wait_until="domcontentloaded"); pg.wait_for_selector(f'[data-pedido-id="{d1}"] .estado-pago', state="visible", timeout=15000)
    p1 = (pg.locator(f'[data-pedido-id="{d1}"] .estado-pago').text_content() or "").strip()
    R.check("aprobado" in p1, f"con payments de vuelta, al recargar: \"{p1}\"")
    e4 = c.exp.captura(pg, "P19", "CA21", "recuperado")
    R.ev(e1, e2, e3, e4)
    return R


def P20(c):
    R, ctx = Resultado(), c.ctx("c1")
    pg = abrir(ctx, "index.html")
    q = "{__schema{types{fields{type{ofType{name}}}}}}"
    r = fetch_js(pg, "/api/v1/graphql", "POST", {"query": q})
    j = r["json"] or {}; R.rid = r["rid"]
    tiene_data = bool(j.get("data")); tiene_err = bool(j.get("errors"))
    R.check(tiene_err and not tiene_data, f"consulta de profundidad 6 → HTTP {r['status']}, errors={'sí' if tiene_err else 'no'}, data={'con contenido' if tiene_data else 'vacía'} (rid {r['rid']})")
    en_orders = log_tiene(c, "orders", r["rid"])
    R.check(not en_orders, "orders no registra llamadas con ese rid" if not en_orders else "orders registró llamadas con ese rid")
    e1 = c.exp.red("P20", "CA22", "G01-profundidad-6", [ultima(ctx, "POST", r"^/api/v1/graphql")])
    e2, _ = c.exp.log(c.back, "P20", "CA22", r["rid"], "G01")
    R.ev(e1, e2)
    return R


def P21(c):
    R, ctx = Resultado(), c.ctx("anon-p21", nuevo=True)
    pg = abrir(ctx, "mis-pedidos.html", "#pedidosRequiereSesion")
    r = fetch_js(pg, "/api/v1/graphql", "POST", {"query": "{ miHistorial { id } }"})
    R.rid = r["rid"]
    R.check(pg.locator("#pedidosRequiereSesion").is_visible() and pg.locator("[data-pedido-id]").count() == 0, "sin sesión, Mis pedidos pide iniciar sesión y no muestra pedidos")
    R.check(r["status"] == 401 and (r["json"] or {}).get("error") == "NO_AUTENTICADO", f"G01 sin sesión → {r['status']} {(r['json'] or {}).get('error')} (rid {r['rid']})")
    e1 = c.exp.captura(pg, "P21", "CA23", "sin-sesion"); e2 = c.exp.red("P21", "CA23", "G01-401", [ultima(ctx, "POST", r"^/api/v1/graphql")])
    e3, _ = c.exp.log(c.back, "P21", "CA23", r["rid"], "G01-401")
    R.ev(e1, e2, e3)
    return R


def P22(c):
    R = Resultado(); d1 = c.datos["DT-1"]
    q = {"query": '{ resumenPedido(id:"%s"){ id cliente{ nombreCompleto telefono } } }' % d1}
    rs = {}
    for quien in ("c1", "desp"):
        pg = abrir(c.ctx(quien), "index.html")
        rs[quien] = fetch_js(pg, "/api/v1/graphql", "POST", q)
    cli = ((rs["c1"]["json"] or {}).get("data") or {}).get("resumenPedido") or {}
    des = ((rs["desp"]["json"] or {}).get("data") or {}).get("resumenPedido") or {}
    R.rid = rs["desp"]["rid"]
    R.check(cli.get("id") == d1 and cli.get("cliente") is None, f"cliente1 (rid {rs['c1']['rid']}): cliente={cli.get('cliente')}")
    dc = des.get("cliente") or {}
    R.check(dc.get("nombreCompleto") == "María Pérez Soto" and bool(dc.get("telefono")), f"despacho (rid {rs['desp']['rid']}): cliente.nombreCompleto=\"{dc.get('nombreCompleto')}\", teléfono {'presente' if dc.get('telefono') else 'ausente'}")
    red = [ultima(c.ctx("c1"), "POST", r"^/api/v1/graphql"), ultima(c.ctx("desp"), "POST", r"^/api/v1/graphql")]
    e1 = c.exp.red("P22", "CA20", "G01-por-rol", red)
    e2, _ = c.exp.log(c.back, "P22", "CA20", rs["c1"]["rid"], "G01-cliente"); e3, _ = c.exp.log(c.back, "P22", "CA20", rs["desp"]["rid"], "G01-despacho")
    R.notas.append("el teléfono queda en la evidencia de red: es un dato ficticio del seed")
    R.ev(e1, e2, e3)
    return R


# ------------------------------------------------------------------ Bloque E (despacho)
def P23(c):
    R, ctx = Resultado(), c.ctx("desp")
    d3, d4, d5 = c.datos["DT-3"], c.datos["DT-4"], c.datos["DT-5"]
    pg = abrir(ctx, "index.html"); abrir_cuenta(pg)
    enlace = pg.locator("#enlacePanelDespacho").is_visible(); cerrar_modal(pg)
    pg = abrir(ctx, "panel-despacho.html", "[data-pedido-id]")
    i_red = len(ctx.red)
    ids = pg.eval_on_selector_all("#listaPanel [data-pedido-id]", "els => els.map(e => e.dataset.pedidoId)")
    s31 = ultima(ctx, "GET", r"^/api/v1/admin/orders\?")
    contacto = (pg.locator(f'[data-pedido-id="{d3}"] .contacto-cliente').text_content() or "").strip()
    R.check(enlace, "el menú de la cuenta de despacho ofrece \"Panel de despacho\"")
    R.check(s31 and s31["status"] == 200 and d3 in ids and d4 in ids and ids.index(d3) < ids.index(d4) and d5 not in ids,
            f"S31 → {s31['status'] if s31 else '-'}; orden mostrado: {', '.join(ids)} ({d5} pendiente no aparece)")
    R.check("María Pérez Soto" in contacto, f"contacto de {d3}: \"{contacto}\"")
    e1 = c.exp.captura(pg, "P23", "CA24", "panel-por-llegada")
    with pg.expect_response(lambda r: "/status" in r.url and r.request.method == "PUT", timeout=15000) as info:
        pg.locator(f'[data-pedido-id="{d3}"] .btn-avanzar').click()
    time.sleep(1.5)
    s32 = ultima(ctx, "PUT", r"/status$"); R.rid = s32["x-request-id"] if s32 else ""
    ok_msg = (pg.locator("#panelOk").text_content() or "").strip()
    estado3 = pedido_admin(c, d3).get("estado")
    for _ in range(30):  # la pantalla recarga la lista tras S32 (S31 + G01): se espera hasta 6 s
        sigue = pg.locator(f'#listaPanel [data-pedido-id="{d3}"]').count()
        if sigue == 0:
            break
        time.sleep(0.2)
    recargas = [x for x in ctx.red[i_red:] if x["metodo"] == "GET" and x["ruta"].startswith("/api/v1/admin/orders?")]
    if sigue:
        R.notas.append(f"tras S32 hubo {len(recargas) - 1} recarga(s) S31; la última lista: {[p['id'] for p in cuerpo_json(recargas[-1]).get('items', [])] if recargas else '-'}")
    R.check(info.value.status == 200, f"Avanzar {d3} → S32 {info.value.status} (rid {R.rid}); mensaje \"{ok_msg}\"")
    R.check(estado3 == "EN_PREPARACION", f"S12 (como admin): {d3} queda {estado3}")
    R.check(sigue == 0, f"{d3} sale de la lista de pagados" if sigue == 0 else f"{d3} sigue en la lista de pagados ({sigue} tarjeta)")
    e2 = c.exp.captura(pg, "P23", "CA25", "avanzado")
    pg.select_option("#filtroEstado", "EN_PREPARACION"); pg.wait_for_selector(f'[data-pedido-id="{d3}"]', timeout=15000)
    with pg.expect_response(lambda r: "/dispatch-order" in r.url, timeout=15000) as info33:
        pg.locator(f'[data-pedido-id="{d3}"] .btn-orden').click()
    pg.wait_for_selector("#modalOrden.show", timeout=10000); time.sleep(0.6)
    sandbox = pg.locator("#marcoOrden").get_attribute("sandbox")
    R.check(info33.value.status == 200 and sandbox == "", f"orden de despacho de {d3} → S33 {info33.value.status}; se muestra en un iframe con sandbox vacío")
    e3 = c.exp.captura(pg, "P23", "CA25", "orden-de-despacho")
    mp = abrir(c.ctx("c1"), "mis-pedidos.html", f'[data-pedido-id="{d3}"]')
    est = (mp.locator(f'[data-pedido-id="{d3}"] .estado-pedido').text_content() or "").strip()
    R.check(est == "En preparación", f"cliente1 ve {d3} \"{est}\" en Mis pedidos")
    e4 = c.exp.captura(mp, "P23", "CA25", "vista-cliente")
    e5 = c.exp.red("P23", "CA24", "S31-S32-S33", [s31, s32, ultima(ctx, "GET", r"/dispatch-order$")])
    e6, _ = c.exp.log(c.back, "P23", "CA25", R.rid, "S32"); e7, _ = c.exp.api("P23", "CA25", "DT-3", "pedido", d3, ref=d3)
    R.ev(e1, e2, e3, e4, e5, e6, e7)
    return R


def P24(c):
    R, ctx = Resultado(), c.ctx("c1")
    d4 = c.datos["DT-4"]
    pg = abrir(ctx, "panel-despacho.html", "#panelSinPermiso")
    s31 = ultima(ctx, "GET", r"^/api/v1/admin/orders\?"); txt = (pg.locator("#panelSinPermiso").text_content() or "").strip()
    R.check(s31 and s31["status"] == 403 and txt == "No tienes permiso para ver esta página." and pg.locator("#listaPanel [data-pedido-id]").count() == 0,
            f"cliente1 en el panel: S31 → {s31['status'] if s31 else '-'}; \"{txt}\"; 0 pedidos listados")
    r = fetch_js(pg, f"/api/v1/admin/orders/{d4}/status", "PUT", {"estado": "EN_PREPARACION"})
    R.rid = r["rid"]
    R.check(r["status"] == 403, f"S32 con sesión de cliente → {r['status']} (rid {r['rid']})")
    R.check(pedido_admin(c, d4).get("estado") == "PAGADO", f"V-API: {d4} sigue PAGADO")
    e1 = c.exp.captura(pg, "P24", "CA27", "sin-permiso"); e2 = c.exp.red("P24", "CA27", "S31-S32-403", [s31, ultima(ctx, "PUT", r"/status$")])
    e3, _ = c.exp.log(c.back, "P24", "CA27", r["rid"], "S32-403"); e4, _ = c.exp.api("P24", "CA27", "DT-4", "pedido", d4, ref=d4)
    R.ev(e1, e2, e3, e4)
    return R


def P25(c):
    R, ctx = Resultado(), c.ctx("desp")
    d4, d5 = c.datos["DT-4"], c.datos["DT-5"]
    pg = abrir(ctx, "index.html")
    r1 = fetch_js(pg, f"/api/v1/admin/orders/{d4}/status", "PUT", {"estado": "LISTO"})
    r2 = fetch_js(pg, f"/api/v1/admin/orders/{d5}/dispatch-order")
    R.rid = r1["rid"]
    R.check(r1["status"] == 409 and (r1["json"] or {}).get("error") == "TRANSICION_INVALIDA", f"PAGADO → LISTO → {r1['status']} {(r1['json'] or {}).get('error')} (rid {r1['rid']})")
    R.check(pedido_admin(c, d4).get("estado") == "PAGADO", f"{d4} sigue PAGADO")
    R.check(r2["status"] == 409 and (r2["json"] or {}).get("error") == "NO_PAGADO", f"orden de despacho de {d5} (pendiente) → {r2['status']} {(r2['json'] or {}).get('error')} (rid {r2['rid']})")
    e1 = c.exp.red("P25", "CA26", "S32-S33-409", [ultima(ctx, "PUT", r"/status$"), ultima(ctx, "GET", r"/dispatch-order$")])
    e2, _ = c.exp.log(c.back, "P25", "CA26", r1["rid"], "S32-409"); e3, _ = c.exp.log(c.back, "P25", "CA26", r2["rid"], "S33-409")
    e4, _ = c.exp.api("P25", "CA26", "DT-4", "pedido", d4, ref=d4)
    R.ev(e1, e2, e3, e4)
    return R


# ------------------------------------------------------------------ Bloque F (transversales)
def P26(c):
    R = Resultado()
    R.bloqueada = ("modo Docker con Vault (D04): la suite no automatiza `docker compose`; si el equipo tiene Docker, "
                   "se ejecuta a mano según la ficha; si no, queda bloqueada y RI05 no se declara demostrado")
    return R


PAGINAS = ["index.html", "tortas.html", "pide-aqui.html", "carrito.html", "checkout.html", "pago.html", "mis-pedidos.html",
           "registro.html", "despacho.html", "ubicacion.html", "nosotros.html", "terminos-y-condiciones.html",
           "politica-privacidad.html", "mi-perfil.html", "panel-despacho.html", "admin-productos.html", "reporte-ventas.html"]
SESION_PAGINA = {"checkout.html": "c1", "mis-pedidos.html": "c1", "mi-perfil.html": "c1", "panel-despacho.html": "admin",
                 "admin-productos.html": "admin", "reporte-ventas.html": "admin"}


def desborde(pg):
    return pg.evaluate("document.documentElement.scrollWidth - document.documentElement.clientWidth")


def P27(c):
    R = Resultado(); evid, problemas, total = [], [], 0
    for vp in ("1366x768", "390x844 (emulado)"):
        corto = vp.split(" ")[0]
        ctxs = {"anon": c.ctx(f"anon-{corto}", nuevo=True, vp=vp), "c1": c.ctx(f"c1-{corto}", nuevo=True, vp=vp), "admin": c.ctx(f"admin-{corto}", nuevo=True, vp=vp)}
        login_api(ctxs["c1"], c, "cliente1@ejemplo.cl"); login_api(ctxs["admin"], c, "admin@dulce.cl")
        agregar(ctxs["c1"], PROD_A, 1)
        for pagina in PAGINAS:
            pg = abrir(ctxs[SESION_PAGINA.get(pagina, "anon")], pagina); time.sleep(0.5)
            d = desborde(pg); total += 1
            if d > 1:
                problemas.append(f"{pagina} {corto}: {d}px")
            evid.append(c.exp.captura(pg, "P27", "CA29", f"{corto}-{pagina.replace('.html', '')}", completa=True))
        pg = abrir(ctxs["anon"], "index.html")
        if corto.startswith("390"):
            pg.locator(".navbar-toggler").click(); time.sleep(0.6)
            R.check(pg.locator("#menuPrincipal").is_visible(), f"{corto}: el menú ☰ se abre")
            evid.append(c.exp.captura(pg, "P27", "CA29", f"{corto}-menu-abierto"))
        abrir_cuenta(pg)
        R.check(pg.locator("#loginEmail").is_visible() and desborde(pg) <= 1, f"{corto}: el modal de acceso se abre y se puede usar")
        evid.append(c.exp.captura(pg, "P27", "CA29", f"{corto}-modal-acceso")); cerrar_modal(pg)
        pg = abrir(ctxs["c1"], "checkout.html", "#pasoConfirmar")
        pg.check("#entregaDespacho"); pg.fill("#chkDireccion", ""); pg.locator("#btnConfirmar").click(); time.sleep(0.6)
        inval = "is-invalid" in (pg.locator("#chkDireccion").get_attribute("class") or "")
        R.check(inval and pg.locator("#errorDireccion").is_visible() and desborde(pg) <= 1, f"{corto}: el error de validación del checkout se ve junto al campo, sin desborde")
        evid.append(c.exp.captura(pg, "P27", "CA29", f"{corto}-error-validacion"))
    R.check(not problemas, f"sin desplazamiento horizontal en las {total} vistas (17 páginas × 2 tamaños)" if not problemas else f"con desplazamiento horizontal: {problemas}")
    R.notas.append("revisión automática del ancho (scrollWidth vs clientWidth); la legibilidad se confirma mirando las capturas")
    R.ev(*evid)
    return R


def P28(c):
    import secrets, string
    R, ctx = Resultado(), c.ctx("anon-p28", nuevo=True)
    clave_nueva = "".join(secrets.choice(string.ascii_letters + string.digits) for _ in range(12))  # no se anota en ningún lado
    datos = {"#regNombre": "Prueba Evaluación Tres", "#regCorreo": "nuevo.e3@ejemplo.cl", "#regTelefono": "+56911112222",
             "#regNacimiento": "1999-05-10", "#regDireccion": DIR, "#regComuna": COMUNA, "#regProvincia": "Santiago"}

    def llenar(pg, run):
        pg.fill("#regRun", run)
        for sel, v in datos.items():
            pg.fill(sel, v)
        pg.select_option("#regRegion", label="Metropolitana"); pg.select_option("#regSexo", "O")
        pg.fill("#regClave", clave_nueva); pg.fill("#regClave2", clave_nueva)
    pg = abrir(ctx, "registro.html", "#formRegistroCompleto")
    i0 = len(ctx.red); llenar(pg, "12345678-9"); pg.locator("#btnRegistrar").click(); time.sleep(1)
    enviados = [x for x in ctx.red[i0:] if x["ruta"].startswith("/api/v1/auth/register")]
    R.check("is-invalid" in (pg.locator("#regRun").get_attribute("class") or "") and not enviados, f"a) RUN 12345678-9: el campo queda marcado y no se envía S03 ({len(enviados)} solicitudes)")
    e1 = c.exp.captura(pg, "P28", "CA30", "a-run-invalido")
    r = fetch_js(pg, "/api/v1/auth/register", "POST", {"run": "12345678-9"})
    R.check(r["status"] == 400 and (r["json"] or {}).get("error") in ("VALIDACION", "RUN_INVALIDO"), f"a) S03 desde la consola → {r['status']} {(r['json'] or {}).get('error')} (rid {r['rid']})")
    pg.reload(wait_until="domcontentloaded"); pg.wait_for_selector("#formRegistroCompleto", state="visible")
    llenar(pg, "7654321-6")
    with pg.expect_response(lambda x: "/auth/register" in x.url, timeout=15000) as info:
        pg.locator("#btnRegistrar").click()
    pg.wait_for_selector("#pasoVerificar", state="visible", timeout=10000)
    R.rid = info.value.headers.get("x-request-id", "")
    R.check(info.value.status == 201, f"b) S03 → {info.value.status} (rid {R.rid}); pasa a la verificación de correo")
    e2 = c.exp.captura(pg, "P28", "CA30", "b-verificar")
    correo = next((f for f in reversed(outbox()) if "nuevo.e3@ejemplo.cl" in f.read_text(encoding="utf-8", errors="replace") or "Prueba Evaluación Tres" in f.read_text(encoding="utf-8", errors="replace")), None)
    contenido = correo.read_text(encoding="utf-8", errors="replace") if correo else ""
    codigo = (re.search(r"\b(\d{6})\b", contenido) or [None, ""])[1]
    R.check(bool(codigo), f"c) el código llegó a data/outbox ({correo.name if correo else 'sin correo'})")
    e3 = c.exp.texto("P28", "CA30", "VOUT", "codigo-enmascarado", contenido.replace(codigo, "******") if codigo else "(sin correo)")
    if pg.locator("#verCorreo").is_editable():
        pg.fill("#verCorreo", "nuevo.e3@ejemplo.cl")
    pg.fill("#verCodigo", codigo)
    with pg.expect_response(lambda x: "/verify-email" in x.url, timeout=15000) as info4:
        pg.locator("#btnVerificar").click()
    pg.wait_for_selector("#pasoListo", state="visible", timeout=10000)
    R.check(info4.value.status == 200, f"c) S04 → {info4.value.status}")
    e4 = c.exp.captura(pg, "P28", "CA30", "c-cuenta-activa")
    pg2 = abrir(ctx, "index.html"); st = login_ui(pg2, "nuevo.e3@ejemplo.cl", clave_nueva); cerrar_modal(pg2)
    R.check(st == 200, f"d) iniciar sesión con la cuenta nueva → S05 {st}")
    api(ctx, "POST", "/api/v1/auth/logout")
    ctx2 = c.ctx("anon-p28b", nuevo=True); pg3 = abrir(ctx2, "registro.html", "#formRegistroCompleto"); llenar(pg3, "7654321-6")
    with pg3.expect_response(lambda x: "/auth/register" in x.url, timeout=15000) as info5:
        pg3.locator("#btnRegistrar").click()
    time.sleep(1)
    msg = (pg3.locator("#registroError").text_content() or "").strip()
    R.check(info5.value.status == 409, f"e) registrar el mismo correo otra vez → S03 {info5.value.status}; mensaje \"{msg[:60]}\"")
    clientes = contar_db("clients", "select count(*) from clientes where correo=?", ("nuevo.e3@ejemplo.cl",))
    R.check(clientes == 1, f"e) V-DB: {clientes} cliente con ese correo")
    e5 = c.exp.captura(pg3, "P28", "CA30", "e-correo-repetido")
    e6 = c.exp.red("P28", "CA30", "S03-S04", [x for x in ctx.red + ctx2.red if re.search(r"/auth/(register|verify-email)", x["ruta"])])
    R.notas.append("la clave nueva se generó al azar y no se guardó; el código de verificación se enmascaró en la evidencia")
    R.ev(e1, e2, e3, e4, e5, e6)
    return R


def P29(c):
    R = Resultado()
    a = py("scripts/e3_verificar.py", "crear-pedido", "cliente1@ejemplo.cl", "1", "1", "--pagar")
    b = py("scripts/e3_verificar.py", "crear-pedido", "cliente1@ejemplo.cl", "1", "1", "--pagar")
    da, db_ = [re.search(r"^listo: (\S+)", x, re.M).group(1) for x in (a, b)]
    st, _, ridp = api(c.ctx("desp"), "PUT", f"/api/v1/admin/orders/{db_}/status", {"estado": "EN_PREPARACION"})
    e0 = c.exp.texto("P29", "CA31", "VAPI", "preparacion", a + "\n" + b + f"\n# PUT S32 {db_} EN_PREPARACION -> {st} rid={ridp}\n")
    stock0 = productos_admin(c)[PROD_A]["stock"]
    ctx = c.ctx("c1"); pg = abrir(ctx, "mis-pedidos.html", f'[data-pedido-id="{da}"]')
    ta = pg.locator(f'[data-pedido-id="{da}"]')
    ta.locator("button:has-text('Anular pedido')").click(); ta.locator("form.anulacion input").fill("Cliente cambió de opinión")
    with pg.expect_response(lambda r: "/cancellation" in r.url, timeout=15000) as info:
        ta.locator("button:has-text('Confirmar anulación')").click()
    time.sleep(1.5)
    s13 = ultima(ctx, "POST", r"/cancellation$"); R.rid = s13["x-request-id"] if s13 else ""
    ped = pedido_admin(c, da); an = ped.get("anulacion") or {}
    est = (pg.locator(f'[data-pedido-id="{da}"] .estado-pedido').text_content() or "").strip()
    R.check(info.value.status == 201 and ped.get("estado") == "ANULADO" and est == "Anulado", f"anular {da} (pagado) → S13 {info.value.status}; S12 {ped.get('estado')}; la tarjeta dice \"{est}\"")
    R.check(an.get("motivo") == "Cliente cambió de opinión" and bool(an.get("reembolsoPendiente")), f"motivo guardado; reembolsoPendiente={an.get('reembolsoPendiente')}")
    stock1 = productos_admin(c)[PROD_A]["stock"]
    R.check(stock1 == stock0 + 1, f"stock de PROD-A {stock0} → {stock1} (repuesto)")
    sin_boton = pg.locator(f'[data-pedido-id="{db_}"] button:has-text("Anular pedido")').count() == 0
    r = fetch_js(pg, f"/api/v1/orders/{db_}/cancellation", "POST", {"motivo": "Cliente cambió de opinión"})
    R.check(sin_boton and r["status"] == 409 and (r["json"] or {}).get("error") == "NO_ANULABLE", f"{db_} en preparación: sin botón Anular; por API → {r['status']} {(r['json'] or {}).get('error')}")
    e1 = c.exp.captura(pg, "P29", "CA31", "anulado"); e2 = c.exp.red("P29", "CA31", "S13", [s13, ultima(ctx, "POST", rf"/orders/{db_}/cancellation$")])
    e3, _ = c.exp.log(c.back, "P29", "CA31", R.rid, "S13"); e4, _ = c.exp.api("P29", "CA31", "pedido-anulado", "pedido", da, ref=da)
    e5, _ = c.exp.api("P29", "CA31", "producto-1", "producto", "1")
    R.ev(e0, e1, e2, e3, e4, e5)
    return R


def P30(c):
    R, ctx = Resultado(), c.ctx("c1")
    pg = abrir(ctx, "mi-perfil.html", "#formPerfil")
    pg.fill("#perfil_telefono", "+56933334444")
    with pg.expect_response(lambda r: r.url.endswith("/api/v1/clients/me") and r.request.method == "PUT", timeout=15000) as info:
        pg.locator("#btnGuardarPerfil").click()
    time.sleep(0.8)
    s09 = ultima(ctx, "PUT", r"/clients/me$"); R.rid = s09["x-request-id"] if s09 else ""
    R.check(info.value.status == 200 and pg.locator("#perfilOk").is_visible(), f"Guardar → S09 {info.value.status} (rid {R.rid})")
    e1 = c.exp.captura(pg, "P30", "CA32", "guardado")
    pg.reload(wait_until="domcontentloaded"); pg.wait_for_selector("#formPerfil", state="visible", timeout=15000)
    tel = pg.input_value("#perfil_telefono")
    ro = pg.locator("#perfil_run").get_attribute("readonly") is not None and pg.locator("#perfil_correo").get_attribute("readonly") is not None
    R.check(tel == "+56933334444", f"al recargar, el teléfono es {tel}")
    R.check(ro, "RUN y correo se muestran como solo lectura")
    e2 = c.exp.captura(pg, "P30", "CA32", "recargado"); e3 = c.exp.red("P30", "CA32", "S09", [s09])
    e4, _ = c.exp.log(c.back, "P30", "CA32", R.rid, "S09")
    R.ev(e1, e2, e3, e4)
    return R


def P31(c):
    R, ctx = Resultado(), c.ctx("admin")
    pg = abrir(ctx, "admin-productos.html", f'[data-producto-id="{PROD_C}"]')
    t = pg.locator(f'#listaProductosAdm [data-producto-id="{PROD_C}"]')
    t.locator(".chk-disponible").uncheck()
    with pg.expect_response(lambda r: "/availability" in r.url, timeout=15000) as info:
        t.locator(".btn-guardar-disp").click()
    time.sleep(1.5)
    s22 = ultima(ctx, "PUT", r"/availability$"); R.rid = s22["x-request-id"] if s22 else ""
    est = (pg.locator(f'#listaProductosAdm [data-producto-id="{PROD_C}"] .estado-venta').text_content() or "").strip()
    R.check(info.value.status == 200 and est == "Agotado", f"desmarcar \"Disponible\" y guardar → S22 {info.value.status} (rid {R.rid}); el panel muestra \"{est}\"")
    e1 = c.exp.captura(pg, "P31", "CA33", "panel-productos")
    pa = abrir(c.ctx("anon"), "pide-aqui.html", f'.tarjeta-producto[data-producto-id="{PROD_C}"]')
    tc = pa.locator(f'.tarjeta-producto[data-producto-id="{PROD_C}"]')
    R.check("agotado" in (tc.get_attribute("class") or "") and (tc.locator("button").text_content() or "").strip() == "Agotado", "la Carta, sin sesión, muestra el producto \"Agotado\"")
    e2 = c.exp.captura(pa, "P31", "CA33", "carta", elemento=tc); e3 = c.exp.red("P31", "CA33", "S22", [s22])
    e4, _ = c.exp.api("P31", "CA33", "producto-17", "producto", str(PROD_C))
    rest = py("scripts/e3_verificar.py", "preparar-stock", str(PROD_C), "20")
    e5 = c.exp.texto("P31", "CA33", "VAPI", "restauracion", rest)
    R.ev(e1, e2, e3, e4, e5)
    return R


def P32(c):
    R = Resultado()
    # La ficha exige solo tres pedidos pagados del día: se vuelve a EI (otra sesión de run_all) antes de prepararlos.
    c.back.detener(); c.back.iniciar(); c.reiniciar_contextos()
    salidas, totales = [], []
    for args in (("cliente1@ejemplo.cl", "1", "1"), ("cliente2@ejemplo.cl", "9", "2"), ("cliente1@ejemplo.cl", "17", "3")):
        s = py("scripts/e3_verificar.py", "crear-pedido", *args, "--pagar"); salidas.append(s)
        totales.append(int(re.search(r"pedido creado: \S+ total (\d+)", s).group(1)))
    e0 = c.exp.texto("P32", "CA34", "VAPI", "preparacion-tres-pedidos", "\n".join(salidas))
    esperado = sum(totales)
    ctx = c.ctx("dueno"); pg = abrir(ctx, "reporte-ventas.html", "#repTabla")
    s34 = ultima(ctx, "GET", r"/reports/sales"); R.rid = s34["x-request-id"] if s34 else ""
    tot = (pg.locator("#repTotalVentas").text_content() or "").strip()
    R.check(s34 and s34["status"] == 200 and tot == pesos(esperado), f"dueña, reporte por día: S34 {s34['status'] if s34 else '-'} (rid {R.rid}); total {tot} = {' + '.join(map(str, totales))} = {pesos(esperado)}")
    linea = next((l for l in c.back.log("gateway").splitlines() if R.rid and f"rid={R.rid}" in l), "")
    dur = (re.search(r"(\d+)ms\s*$", linea) or [None, "?"])[1]
    R.notas.append(f"duración de S34 en el gateway: {dur} ms (dato para el ADR)")
    e1 = c.exp.captura(pg, "P32", "CA34", "reporte-dia")
    hoy = datetime.date.today()
    pg.fill("#repDesde", hoy.isoformat()); pg.fill("#repHasta", (hoy - datetime.timedelta(days=30)).isoformat())
    with pg.expect_response(lambda r: "/reports/sales" in r.url, timeout=15000) as info:
        pg.locator("#btnConsultar").click()
    time.sleep(0.8)
    s34b = ultima(ctx, "GET", r"/reports/sales"); msg = (pg.locator("#repError").text_content() or "").strip()
    R.check(info.value.status == 400 and cuerpo_json(s34b).get("error") == "RANGO_INVALIDO" and pg.locator("#repError").is_visible(),
            f"desde posterior a hasta → S34 {info.value.status} {cuerpo_json(s34b).get('error')}; mensaje \"{msg[:60]}\"")
    e2 = c.exp.captura(pg, "P32", "CA34", "rango-invertido"); e3 = c.exp.red("P32", "CA34", "S34", [s34, s34b])
    e4, _ = c.exp.log(c.back, "P32", "CA34", R.rid, "S34")
    R.notas.append(f"P32 se ejecutó tras volver a EI en la sesión {c.back.sesion}")
    R.ev(e0, e1, e2, e3, e4)
    return R


def P33(c):
    R = Resultado()
    salida = py("-m", "pytest", "tests/test_stack.py::test_admin_desde_cliente_denegado", "-v", "-p", "no:cacheprovider", timeout=180)
    R.check(re.search(r"\b1 passed\b", salida) is not None, "pytest: " + (salida.strip().splitlines() or ["(sin salida)"])[-1])
    R.ev(c.exp.texto("P33", "CA35", "PYTEST", "admin-desde-cliente", salida))
    R.notas.append("CA35 queda parcial: la creación por S24 y S28 no tiene prueba automatizada (declarado en E2)")
    return R


PRUEBAS = {k: v for k, v in globals().items() if re.match(r"^P\d\d$", k)}
