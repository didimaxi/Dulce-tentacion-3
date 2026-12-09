"""Infraestructura de la suite E2E: backend (run_all), navegador real (Playwright), evidencias y fichas RUN.

Principios (los mismos del guion de ejecución):
- Cada RUN parte de EI: run_all.py --reset --seed.
- Se registra lo observado; el estado se decide comparando con el criterio, nunca se fija de antemano.
- Ningún secreto en las evidencias: no se guardan cabeceras (salvo x-request-id y content-type), ni cuerpos de
  solicitud de login, registro o verificación, ni la clave de prueba (se lee de backend/.env y solo se teclea).
"""
import datetime, json, os, pathlib, re, shutil, sqlite3, subprocess, sys, threading, time, traceback
import urllib.request

RAIZ = pathlib.Path(__file__).resolve().parent.parent
BACKEND = RAIZ / "backend"
E3 = RAIZ / "docs" / "e3"
BASE = "http://localhost:8000"
SIN_CUERPO = ("/api/v1/auth/login", "/api/v1/auth/register", "/api/v1/auth/verify-email")
ES_WIN = os.name == "nt"


def ahora():
    return datetime.datetime.now().astimezone()


def ahora_iso():
    return ahora().isoformat(timespec="seconds")


def python():
    if os.environ.get("E2E_PYTHON"):
        return os.environ["E2E_PYTHON"]
    venv = BACKEND / (".venv/Scripts/python.exe" if ES_WIN else ".venv/bin/python")
    return str(venv) if venv.exists() else sys.executable


def leer_env():
    """Valores de backend/.env (solo en memoria; nunca se imprimen ni se escriben)."""
    d = {}
    f = BACKEND / ".env"
    if f.exists():
        for linea in f.read_text(encoding="utf-8").splitlines():
            if "=" in linea and not linea.lstrip().startswith("#"):
                k, v = linea.split("=", 1)
                d[k.strip()] = v.strip().strip('"')
    return d


def entorno_py():
    return {**os.environ, "PYTHONUTF8": "1", "PYTHONIOENCODING": "utf-8"}


def py(*args, timeout=120):
    """Ejecuta un script de backend/scripts y devuelve su salida (stdout + stderr)."""
    r = subprocess.run([python(), *args], cwd=BACKEND, capture_output=True, text=True, encoding="utf-8",
                       errors="replace", timeout=timeout, env=entorno_py())
    return (r.stdout or "") + (r.stderr or "")


def rid_de(salida, patron):
    """Primer rid de una línea de salida de e3_verificar que contenga el patrón."""
    for linea in salida.splitlines():
        if patron in linea and "rid=" in linea:
            return linea.split("rid=")[1].split()[0]
    return ""


# ---------------------------------------------------------------- Backend
class Backend:
    """Controla run_all.py como subproceso: inicio en EI, órdenes de consola (detener/iniciar) y salida."""

    def __init__(self, carpeta_run):
        self.proc, self.lineas, self.sesiones = None, [], []
        self.consola = carpeta_run / "consola-run_all.txt"

    def _lector(self):
        for linea in self.proc.stdout:
            self.lineas.append(linea.rstrip("\n"))
            with open(self.consola, "a", encoding="utf-8") as f:
                f.write(linea)

    def iniciar(self, extra=()):
        logs = BACKEND / "logs"
        antes = {d.name for d in logs.iterdir()} if logs.exists() else set()
        n0 = len(self.lineas)
        with open(self.consola, "a", encoding="utf-8") as f:
            f.write(f"\n# {ahora_iso()} suite: run_all.py --reset --seed {' '.join(extra)}\n")
        self.proc = subprocess.Popen([python(), "scripts/run_all.py", "--reset", "--seed", *extra], cwd=BACKEND,
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                     encoding="utf-8", errors="replace", bufsize=1, env=entorno_py())
        threading.Thread(target=self._lector, daemon=True).start()
        limite = time.time() + 180
        while time.time() < limite:
            if any("seed terminado" in l for l in self.lineas[n0:]):
                break
            if self.proc.poll() is not None:
                raise RuntimeError("run_all terminó al iniciar (¿hay otra ventana de run_all abierta en el puerto 8000?):\n"
                                   + "\n".join(self.lineas[n0:][-15:]))
            time.sleep(0.5)
        else:
            raise RuntimeError("run_all no terminó el seed en 180 s")
        nuevas = sorted(d.name for d in logs.iterdir() if d.is_dir() and d.name not in antes)
        if nuevas:
            self.sesiones.append(nuevas[-1])
        self.esperar_salud()

    def esperar_salud(self, ruta="/api/v1/products?limit=1", segundos=40):
        limite = time.time() + segundos
        while time.time() < limite:
            try:
                with urllib.request.urlopen(BASE + ruta, timeout=3) as r:
                    if r.status == 200:
                        return True
            except Exception:
                pass
            time.sleep(0.5)
        return False

    def orden(self, texto, espera=3.0):
        with open(self.consola, "a", encoding="utf-8") as f:
            f.write(f"# {ahora_iso()} suite escribe en la consola: {texto}\n")
        self.proc.stdin.write(texto + "\n")
        self.proc.stdin.flush()
        time.sleep(espera)

    def detener(self):
        if self.proc and self.proc.poll() is None:
            try:
                self.orden("salir", 0)
                self.proc.wait(timeout=30)
            except Exception:
                self.proc.terminate()
        self.proc = None

    @property
    def sesion(self):
        return self.sesiones[-1] if self.sesiones else ""

    def log(self, servicio):
        f = BACKEND / "logs" / self.sesion / f"{servicio}.log"
        return f.read_text(encoding="utf-8", errors="replace") if f.exists() else ""


def contar_db(nombre, sql, args=()):
    """Lectura directa de SQLite en modo solo lectura (V-DB)."""
    sys.path.insert(0, str(BACKEND))
    from common.lib import DATA  # noqa: E402
    f = pathlib.Path(DATA) / f"{nombre}.db"
    con = sqlite3.connect(f"file:{f}?mode=ro", uri=True)
    try:
        fila = con.execute(sql, args).fetchone()
        return fila[0] if fila else None
    finally:
        con.close()


def outbox():
    sys.path.insert(0, str(BACKEND))
    from common.lib import DATA  # noqa: E402
    d = pathlib.Path(DATA) / "outbox"
    return sorted(d.glob("*.txt"), key=lambda f: f.stat().st_mtime) if d.exists() else []


# ---------------------------------------------------------------- Navegador
VIEWPORTS = {"1366x768": dict(viewport={"width": 1366, "height": 768}),
             "390x844 (emulado)": dict(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=3)}


class Navegador:
    def __init__(self, pw):
        self.pw, self.browser, self.descripcion = pw, None, ""

    def abrir(self):
        exe = os.environ.get("E2E_CHROMIUM")
        if exe:
            self.browser = self.pw.chromium.launch(executable_path=exe, args=["--no-sandbox"])
            self.descripcion = f"Chromium {self.browser.version} sin ventana (VM de ensayo)"
            return
        for canal, nombre in (("chrome", "Google Chrome"), ("msedge", "Microsoft Edge")):
            try:
                self.browser = self.pw.chromium.launch(channel=canal, headless=os.environ.get("E2E_VER") != "1")
                self.descripcion = f"{nombre} {self.browser.version} (controlado por Playwright)"
                return
            except Exception:
                continue
        raise RuntimeError("No encontré Google Chrome ni Microsoft Edge instalados")

    def contexto(self, viewport, etiqueta):
        opciones = dict(VIEWPORTS[viewport] if viewport in VIEWPORTS else VIEWPORTS["1366x768"])
        ctx = self.browser.new_context(locale="es-CL", timezone_id="America/Santiago", **opciones)
        ctx.etiqueta, ctx.red = etiqueta, []
        def registrar(r, cuerpo, ruta_api):
            ruta_sin_q = ruta_api.split("?")[0]
            try:
                solicitud = None if ruta_sin_q in SIN_CUERPO else r.request.post_data
            except Exception:
                solicitud = None
            ctx.red.append({"momento": ahora_iso(), "metodo": r.request.method, "ruta": ruta_api, "status": r.status,
                            "x-request-id": r.headers.get("x-request-id", ""), "content-type": r.headers.get("content-type", ""),
                            "solicitud": "(omitido: contiene la clave)" if ruta_sin_q in SIN_CUERPO and r.request.method == "POST" else solicitud,
                            "respuesta": cuerpo[:6000]})

        class _Resp:  # adapta la respuesta obtenida con route.fetch() a lo que espera registrar()
            def __init__(self, req, resp):
                self.request, self.status, self.headers = req, resp.status, resp.headers

        def antes_de_navegar(route):
            """S14 (Pagar) lleva a pago.html enseguida y el navegador descarta su cuerpo: se reenvía, se guarda la
            respuesta y se entrega a la página sin cambios. Solo esta ruta; el resto se observa sin intervenir."""
            if route.request.method != "POST":
                return route.fallback()
            resp = route.fetch()
            registrar(_Resp(route.request, resp), resp.text(), "/api/v1/" + route.request.url.split("/api/v1/", 1)[1])
            route.fulfill(response=resp)
        ctx.route(re.compile(r".*/api/v1/orders/[^/]+/payments$"), antes_de_navegar)

        local = os.environ.get("E2E_CDN_LOCAL")  # solo en la VM de ensayo: la red no permite el CDN
        if local:
            mapas = [(re.compile(r"^https://cdn\.jsdelivr\.net/npm/bootstrap@5\.3\.8/(.*)$"), pathlib.Path(local) / "bootstrap"),
                     (re.compile(r"^https://cdn\.jsdelivr\.net/npm/bootstrap-icons@1\.11\.3/(.*)$"), pathlib.Path(local) / "bootstrap-icons")]
            tipos = {".css": "text/css", ".js": "application/javascript", ".woff2": "font/woff2", ".woff": "font/woff"}

            def ruta(route):
                u = route.request.url.split("?")[0]
                for rx, base in mapas:
                    m = rx.match(u)
                    if m:
                        f = base / m.group(1)
                        return route.fulfill(status=200, body=f.read_bytes(), content_type=tipos.get(f.suffix, "application/octet-stream"))
                if u.startswith(BASE):
                    return route.fallback()
                return route.abort()
            ctx.route("**/*", ruta)

        def respuesta(r):
            u = r.url
            if "/api/v1/" not in u:
                return
            if r.request.method == "POST" and re.search(r"/api/v1/orders/[^/]+/payments$", u):
                return  # ya registrada por antes_de_navegar()
            try:
                cuerpo = r.text()
            except Exception:
                cuerpo = "(cuerpo no disponible)"
            registrar(r, cuerpo, "/api/v1/" + u.split("/api/v1/", 1)[1])
        ctx.on("response", respuesta)
        return ctx

    def cerrar(self):
        if self.browser:
            self.browser.close()


def ultima(ctx, metodo, patron, desde=0):
    """Último intercambio registrado de la API que coincide con método y ruta (regex)."""
    for x in reversed(ctx.red[desde:]):
        if x["metodo"] == metodo and re.search(patron, x["ruta"]):
            return x
    return None


def cuerpo_json(x):
    try:
        return json.loads(x["respuesta"])
    except Exception:
        return {}


# ---------------------------------------------------------------- Evidencias y ficha
class Expediente:
    def __init__(self, run, evid_raiz):
        self.run, self.raiz = run, evid_raiz
        self.carpeta = evid_raiz / run
        self.carpeta.mkdir(parents=True, exist_ok=True)
        self.indice = evid_raiz / "README.md"

    def _siguiente(self):
        usados = [int(m.group(1)) for x in self.raiz.rglob("E*") if (m := re.match(r"E(\d{3})-", x.name))]
        return (max(usados) + 1) if usados else 1

    def _registrar(self, nombre, prueba, criterios, fuente, ref):
        if self.indice.exists():
            with open(self.indice, "a", encoding="utf-8") as f:
                f.write(f"| {nombre.split('-')[0]} | {self.run} | {prueba} | {criterios} | {fuente} | {self.run}/{nombre} | {ref} |\n")

    def texto(self, prueba, criterios, fuente, desc, contenido, ext="txt", ref=""):
        nombre = f"E{self._siguiente():03d}-{prueba}-{fuente}-{desc}.{ext}"
        (self.carpeta / nombre).write_text(contenido, encoding="utf-8")
        self._registrar(nombre, prueba, criterios, fuente, ref)
        return nombre.split("-")[0]

    def red(self, prueba, criterios, desc, intercambios, ref=""):
        datos = [x for x in intercambios if x]
        return self.texto(prueba, criterios, "VRED", desc, json.dumps(datos, ensure_ascii=False, indent=2), "json",
                          ref or ", ".join(x["x-request-id"] for x in datos))

    def captura(self, pagina, prueba, criterios, desc, completa=False, ref="", elemento=None):
        nombre = f"E{self._siguiente():03d}-{prueba}-VUI-{desc}.png"
        (elemento or pagina).screenshot(path=str(self.carpeta / nombre), **({} if elemento else {"full_page": completa}))
        self._registrar(nombre, prueba, criterios, "VUI", ref or f"{ahora_iso()} · {pagina.viewport_size['width']}×{pagina.viewport_size['height']}")
        return nombre.split("-")[0]

    def log(self, backend, prueba, criterios, rid, desc="log", sesion=None):
        salida = py("scripts/e3_run.py", "rid", rid, "--sesion", sesion or backend.sesion)
        return self.texto(prueba, criterios, "VLOG", desc, salida, "txt", rid), salida

    def api(self, prueba, criterios, desc, *args, ref=""):
        salida = py("scripts/e3_verificar.py", *args)
        return self.texto(prueba, criterios, "VAPI", desc, salida, "txt", ref), salida


def completar_ficha(ficha, prueba, campos):
    """Escribe en la sección de la prueba: observado, rid, evidencias, estado, motivo, incidencia."""
    s = ficha.read_text(encoding="utf-8")
    i = s.index(f"### {prueba} ")
    fines = [x for x in (s.find("\n### ", i + 5), s.find("\n## ", i + 5)) if x > 0]
    j = min(fines) if fines else len(s)
    sec = s[i:j]
    for clave, valor in campos.items():
        sec = re.sub(rf"^- {re.escape(clave)}:.*$", lambda m: f"- {clave}: {valor}", sec, count=1, flags=re.M)
    ficha.write_text(s[:i] + sec + s[j:], encoding="utf-8")


def completar_contexto(ficha, campos):
    s = ficha.read_text(encoding="utf-8")
    for clave, valor in campos.items():
        s = re.sub(rf"^- {re.escape(clave)}:.*$", lambda m: f"- {clave}: {valor}", s, count=1, flags=re.M)
    ficha.write_text(s, encoding="utf-8")


class Resultado:
    """Comprobaciones de una prueba. El estado sale de ellas: todas OK → aprobada; alguna no → fallida."""

    def __init__(self):
        self.items, self.evidencias, self.rid, self.notas = [], [], "", []

    def check(self, ok, texto):
        self.items.append((bool(ok), texto))
        return bool(ok)

    def ev(self, *ids):
        self.evidencias += [i for i in ids if i]

    @property
    def estado(self):
        return "aprobada" if self.items and all(ok for ok, _ in self.items) else "fallida"

    def observado(self):
        return " · ".join(("✔ " if ok else "✘ ") + t for ok, t in self.items) + ((" · Notas: " + "; ".join(self.notas)) if self.notas else "")

    def motivo(self):
        return "; ".join(t for ok, t in self.items if not ok)
