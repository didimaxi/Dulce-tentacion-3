"""Levanta los servicios en local (sin Docker) y deja registros por sesión para las evidencias.

Uso básico:              python scripts/run_all.py
Estado inicial limpio:   python scripts/run_all.py --reset --seed
Dependencia caída:       python scripts/run_all.py --excluir payments
Respuesta demorada:      python scripts/run_all.py --demorar inventory=6000

Mientras corre, escribir en esta ventana:
  estado              lista los servicios y si están activos
  detener <servicio>  detiene uno solo (falla controlada); el resto sigue
  iniciar <servicio>  lo vuelve a levantar (recuperación)
  salir               detiene todo (también Ctrl+C)

Cada sesión crea logs/AAAAMMDD-HHMMSS/ con un .log por servicio, seed.log y entorno.txt
(versión, commit y paquetes; nunca valores de secretos).
"""
import argparse, os, sys, time, shutil, socket, platform, threading, subprocess, pathlib, urllib.request
from datetime import datetime

ROOT = pathlib.Path(__file__).resolve().parent.parent
SERVICIOS = {"auth": 9100, "clients": 9101, "inventory": 9102, "orders": 9103, "payments": 9104, "graphql": 9105, "gateway": 8000}
procs, detenidos, avisados, lock, fin = {}, set(), set(), threading.Lock(), threading.Event()


def ahora():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def aviso(msg):
    print(f"[run_all {datetime.now().strftime('%H:%M:%S')}] {msg}", flush=True)


def puerto_ocupado(p):
    with socket.socket() as s:
        s.settimeout(0.3)
        return s.connect_ex(("127.0.0.1", p)) == 0


def leer_env_local():
    """Lee backend/.env solo para conocer DATA_DIR; no imprime ni guarda ningún valor."""
    f, d = ROOT / ".env", {}
    if f.exists():
        for l in f.read_text(encoding="utf-8").splitlines():
            if "=" in l and not l.strip().startswith("#"):
                k, v = l.split("=", 1)
                d[k.strip()] = v.strip()
    return d


def comando(args):
    try:
        return subprocess.run(args, cwd=ROOT, capture_output=True, text=True, timeout=60).stdout.strip() or "(sin información)"
    except Exception as e:
        return f"(no disponible: {type(e).__name__})"


def paquetes():
    """Lista nombre==versión de los paquetes instalados en el intérprete que ejecuta los servicios.
    Se usa importlib.metadata (no pip) para que funcione también en entornos creados sin pip."""
    from importlib import metadata
    nombres = sorted({f"{d.metadata['Name']}=={d.version}" for d in metadata.distributions() if d.metadata["Name"]},
                     key=str.lower)
    return "\n".join(nombres) or "(sin información)"


def escribir_entorno(carpeta, opciones):
    lineas = [
        f"fecha_inicio: {ahora()}",
        f"sistema: {platform.platform()}",
        f"python: {sys.version.split()[0]} ({sys.executable})",
        f"commit: {comando(['git', 'rev-parse', 'HEAD'])}",
        f"version: {comando(['git', 'describe', '--tags', '--always', '--dirty'])}",
        f"opciones: {' '.join(opciones) or '(ninguna)'}",
        f"vault: {'configurado (VAULT_ADDR definido)' if os.getenv('VAULT_ADDR') or leer_env_local().get('VAULT_ADDR') else 'no configurado: secretos desde .env'}",
        "",
        "paquetes:",
        paquetes(),
    ]
    (carpeta / "entorno.txt").write_text("\n".join(lineas) + "\n", encoding="utf-8")


def iniciar(nombre, carpeta, demoras):
    env = {**os.environ, "SERVICE_NAME": nombre, "PYTHONUNBUFFERED": "1", "PYTHONIOENCODING": "utf-8"}
    env.pop("SIMULAR_DEMORA_MS", None)
    if nombre in demoras:
        env["SIMULAR_DEMORA_MS"] = str(demoras[nombre])
    log = open(carpeta / f"{nombre}.log", "a", encoding="utf-8")
    log.write(f"# {ahora()} inicio de {nombre}{' con demora ' + str(demoras[nombre]) + ' ms' if nombre in demoras else ''}\n")
    log.flush()
    p = subprocess.Popen([sys.executable, "-m", "uvicorn", f"services.{nombre}.main:app", "--host", "127.0.0.1",
                          "--port", str(SERVICIOS[nombre]), "--log-level", "warning"],
                         cwd=ROOT, env=env, stdout=log, stderr=subprocess.STDOUT)
    with lock:
        procs[nombre] = p
        detenidos.discard(nombre)
        avisados.discard(nombre)


def detener(nombre):
    with lock:
        p = procs.get(nombre)
        detenidos.add(nombre)
    if p and p.poll() is None:
        p.terminate()
        try:
            p.wait(5)
        except subprocess.TimeoutExpired:
            p.kill()


def esperar_salud(nombres, segundos=30):
    limite = time.time() + segundos
    pendientes = set(nombres)
    while pendientes and time.time() < limite:
        for n in list(pendientes):
            try:
                with urllib.request.urlopen(f"http://127.0.0.1:{SERVICIOS[n]}/health", timeout=1) as r:
                    if r.status == 200:
                        pendientes.discard(n)
            except Exception:
                pass
        time.sleep(0.5)
    return pendientes


def consola(carpeta, demoras):
    for linea in sys.stdin:
        partes = linea.strip().split()
        if not partes:
            continue
        orden, arg = partes[0].lower(), (partes[1] if len(partes) > 1 else "")
        if orden == "estado":
            for n in SERVICIOS:
                p = procs.get(n)
                estado = "activo" if p and p.poll() is None else ("detenido a propósito" if n in detenidos else "no activo")
                print(f"  {n:<10} :{SERVICIOS[n]}  {estado}")
        elif orden in ("detener", "iniciar") and arg in SERVICIOS:
            if orden == "detener":
                detener(arg)
                aviso(f"{arg} detenido a propósito ({ahora()})")
            else:
                iniciar(arg, carpeta, demoras)
                faltan = esperar_salud([arg], 15)
                aviso(f"{arg} {'iniciado' if not faltan else 'no respondió /health'} ({ahora()})")
        elif orden == "salir":
            fin.set()
            return
        else:
            print("  órdenes: estado | detener <servicio> | iniciar <servicio> | salir")


def main():
    ap = argparse.ArgumentParser(description="Levanta los servicios de Dulce Tentación en local")
    ap.add_argument("--reset", action="store_true", help="borra la carpeta de datos antes de iniciar (estado inicial)")
    ap.add_argument("--seed", action="store_true", help="crea las cuentas de prueba cuando los servicios respondan")
    ap.add_argument("--excluir", default="", help="servicios que no se inician, separados por coma (p. ej. payments)")
    ap.add_argument("--demorar", action="append", default=[], help="servicio=ms: demora controlada en ese servicio")
    a = ap.parse_args()

    excluir = {x.strip() for x in a.excluir.split(",") if x.strip()}
    demoras = {}
    for d in a.demorar:
        n, _, ms = d.partition("=")
        if n not in SERVICIOS or not ms.isdigit():
            ap.error(f"--demorar espera servicio=ms, recibido: {d}")
        demoras[n] = int(ms)
    desconocidos = excluir - set(SERVICIOS)
    if desconocidos:
        ap.error(f"servicios desconocidos en --excluir: {', '.join(sorted(desconocidos))}")

    ocupados = [f"{n}:{p}" for n, p in SERVICIOS.items() if puerto_ocupado(p)]
    if ocupados:
        sys.exit(f"Hay puertos en uso ({', '.join(ocupados)}). Detén la otra instancia antes de continuar.")

    if a.reset:
        data = pathlib.Path(os.getenv("DATA_DIR") or leer_env_local().get("DATA_DIR") or ROOT / "data")
        if data.exists():
            shutil.rmtree(data)
        aviso(f"datos borrados: {data} (estado inicial: catálogo desde seed/productos.json al iniciar inventory)")

    carpeta = ROOT / "logs" / datetime.now().strftime("%Y%m%d-%H%M%S")
    carpeta.mkdir(parents=True, exist_ok=True)
    escribir_entorno(carpeta, sys.argv[1:])

    activos = [n for n in SERVICIOS if n not in excluir]
    for n in activos:
        iniciar(n, carpeta, demoras)
    faltan = esperar_salud(activos)
    aviso(f"registros de esta sesión: {carpeta}")
    if excluir:
        aviso(f"FALLA CONTROLADA: no se iniciaron {', '.join(sorted(excluir))}")
    for n, ms in demoras.items():
        aviso(f"FALLA CONTROLADA: {n} responde con {ms} ms de demora")
    if faltan:
        aviso(f"no respondieron /health: {', '.join(sorted(faltan))} (revisar sus .log)")
    else:
        aviso("servicios activos. Abre http://localhost:8000")

    if a.seed:
        if {"auth", "clients"} & excluir or faltan & {"auth", "clients"}:
            aviso("seed omitido: auth y clients deben estar activos")
        else:
            r = subprocess.run([sys.executable, "scripts/seed.py"], cwd=ROOT, capture_output=True, text=True,
                               env={**os.environ, "PYTHONIOENCODING": "utf-8"})
            (carpeta / "seed.log").write_text(f"# {ahora()}\n{r.stdout}{r.stderr}", encoding="utf-8")
            aviso(f"seed terminado con código {r.returncode} (detalle en seed.log)")

    print("Órdenes: estado | detener <servicio> | iniciar <servicio> | salir  (Ctrl+C también detiene todo)")
    threading.Thread(target=consola, args=(carpeta, demoras), daemon=True).start()
    try:
        while not fin.is_set():
            time.sleep(1)
            with lock:
                for n, p in procs.items():
                    if p.poll() is not None and n not in detenidos and n not in avisados:
                        avisados.add(n)
                        aviso(f"{n} terminó inesperadamente (código {p.returncode}); el resto sigue. Ver {n}.log")
    except (KeyboardInterrupt, SystemExit):
        pass
    finally:
        for n in list(procs):
            detener(n)
        aviso("todos los servicios detenidos")


if __name__ == "__main__":
    main()
