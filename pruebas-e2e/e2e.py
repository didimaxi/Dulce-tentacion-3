"""Suite E2E de la Etapa 4: ejecuta las RUN del plan con un navegador real y deja fichas, evidencias y planilla.

Uso (desde la raíz del repositorio; en Windows, con ejecutar-suite-e2e.bat):
  python pruebas-e2e/e2e.py ejecucion1          RUN01–RUN10 y RUN21 (la ejecución 1 del plan)
  python pruebas-e2e/e2e.py revalidacion        RUN23–RUN28 (revalidación de la Etapa 5)
  python pruebas-e2e/e2e.py ejecucion2          RUN11–RUN20 (ejecución 2, desde el protocolo 1.1)
  python pruebas-e2e/e2e.py RUN05 RUN06         RUN sueltas
  python pruebas-e2e/e2e.py RUN03 --ensayo      ensayo: escribe en ensayos-e2e/ y NO toca el expediente
Opciones solo para ensayos: --pruebas P01,P02 (subconjunto) y --omitir-espera (salta la espera de 16 min de P06 b).

Una corrida formal exige el protocolo en versión 1.0 (criterios congelados antes de ejecutar).
"""
import argparse, os, pathlib, re, shutil, sys, time, traceback

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
from e2e_lib import (RAIZ, BACKEND, E3, Backend, Navegador, Expediente, completar_ficha, completar_contexto,
                     py, ahora, ahora_iso, leer_env)

CORREOS = {"c1": "cliente1@ejemplo.cl", "c2": "cliente2@ejemplo.cl", "desp": "despacho@dulce.cl",
           "admin": "admin@dulce.cl", "dueno": "dueno@dulce.cl"}
def ejecucion1():
    """RUN de la ejecución 1 según el plan (incluye repeticiones declaradas, como RUN22)."""
    sys.path.insert(0, str(BACKEND / "scripts"))
    import e3_run
    return [f["RUN"] for f in e3_run.leer_csv(e3_run.PLAN) if f["Ejecucion"] == "1"]


def ejecucion2():
    """RUN de la ejecución 2 según el plan (automatizada desde el protocolo 1.1)."""
    sys.path.insert(0, str(BACKEND / "scripts"))
    import e3_run
    return [f["RUN"] for f in e3_run.leer_csv(e3_run.PLAN) if f["Ejecucion"] == "2"]


def revalidacion():
    """RUN de revalidación de la Etapa 5 (las que el plan marca como revalidación)."""
    sys.path.insert(0, str(BACKEND / "scripts"))
    import e3_run
    return [f["RUN"] for f in e3_run.leer_csv(e3_run.PLAN) if "revalidación" in (f.get("Notas") or "")]


class ContextoRun:
    def __init__(self, run, fila, nav, back, exp, clave, omitir_espera):
        self.run, self.fila, self.nav, self.back, self.exp, self.clave = run, fila, nav, back, exp, clave
        self.omitir_espera, self.datos, self.pag, self._ctx, self.cuentas = omitir_espera, {}, {}, {}, set()
        self.vp = fila["Viewport"] if fila["Viewport"] in ("1366x768", "390x844 (emulado)") else "1366x768"

    def ctx(self, nombre, nuevo=False, api_admin=False, vp=None):
        if nuevo or nombre not in self._ctx:
            if nombre in self._ctx:
                self._ctx[nombre].close()
            ctx = self.nav.contexto(vp or self.vp, nombre)
            base = nombre.split("-")[0]
            if base in CORREOS and not nombre.endswith("-ui"):
                from e2e_bloques import login_api
                login_api(ctx, self, CORREOS[base])
                self.cuentas.add(CORREOS[base])
            self._ctx[nombre] = ctx
        return self._ctx[nombre]

    def reiniciar_contextos(self):
        for c in self._ctx.values():
            try:
                c.close()
            except Exception:
                pass
        self._ctx, self.pag = {}, {}


def ejecutar_run(run, args, pw, evid_raiz, ensayo):
    import e2e_bloques as B
    sys.path.insert(0, str(BACKEND / "scripts"))
    import e3_run
    fila = e3_run.plan(run)
    pruebas = fila["Pruebas"].split(",")
    if args.pruebas:
        pruebas = [p for p in pruebas if p in args.pruebas.split(",")]
    carpeta = evid_raiz / run
    if (carpeta / "ficha.md").exists():
        print(f"  {run}: ya tiene ficha en {carpeta}; no se repite (una RUN registrada no se sobrescribe).")
        return None
    carpeta.mkdir(parents=True, exist_ok=True)
    print(f"\n=== {run} · bloque {fila['Bloque']} · {fila['Viewport']} · ejecución {fila['Ejecucion']} · {', '.join(pruebas)}", flush=True)
    back = Backend(carpeta)
    back.iniciar()
    print("  " + py("scripts/e3_run.py", "nuevo", run).strip().splitlines()[0], flush=True)
    ficha = carpeta / "ficha.md"
    exp = Expediente(run, evid_raiz)
    prep = ""
    if fila["Bloque"] in "CDE":
        prep = py("scripts/e3_verificar.py", "preparar-bloque", fila["Bloque"])
        (carpeta / f"{run}-preparacion.txt").write_text(prep, encoding="utf-8")
    nav = Navegador(pw); nav.abrir()
    c = ContextoRun(run, fila, nav, back, exp, leer_env().get("DEMO_PASSWORD", ""), args.omitir_espera)
    c.espera_min = args.espera_min
    for m in re.finditer(r"^\s+(DT-\d) \([^)]*\): (DT-\w+)", prep, re.M):
        c.datos[m.group(1)] = m.group(2)
    resumen = []
    for p in pruebas:
        t0 = time.time()
        print(f"  {p} …", end=" ", flush=True)
        try:
            R = B.PRUEBAS[p](c)
            if getattr(R, "bloqueada", None):
                estado, obs, motivo = "bloqueada", R.bloqueada, R.bloqueada
            else:
                estado, obs, motivo = R.estado, R.observado(), R.motivo()
            campos = {"Resultado observado": obs, "X-Request-Id principal": R.rid or "—", "Evidencias (E…)": ", ".join(R.evidencias) or "—",
                      "Estado": estado, "Motivo (si no aprobó)": motivo or "—"}
        except Exception as e:
            estado = "bloqueada"
            detalle = f"{type(e).__name__}: {str(e).splitlines()[0][:300] if str(e) else ''}"
            (carpeta / f"{run}-{p}-error-de-la-suite.txt").write_text(traceback.format_exc(), encoding="utf-8")
            for i, (nombre, cx) in enumerate(list(c._ctx.items())):
                for j, pagina in enumerate(cx.pages):
                    try:
                        pagina.screenshot(path=str(carpeta / f"{run}-{p}-error-{nombre}-{j}.png"))
                    except Exception:
                        pass
            campos = {"Resultado observado": f"la suite no pudo completar la prueba ({detalle}); traza en {run}-{p}-error-de-la-suite.txt",
                      "X-Request-Id principal": "—", "Evidencias (E…)": "—", "Estado": "bloqueada",
                      "Motivo (si no aprobó)": "error de la suite, no un resultado del sistema: revisar y repetir a mano"}
        completar_ficha(ficha, p, campos)
        resumen.append((p, estado))
        print(f"{estado} ({time.time() - t0:.0f} s)", flush=True)
    ejecutor = ("ENSAYO del asistente en la VM de pruebas — NO es evidencia formal" if ensayo else
                f"Suite automatizada pruebas-e2e (escrita con asistencia de IA), lanzada por {os.environ.get('E2E_EJECUTOR') or '(sin nombre)'}")
    completar_contexto(ficha, {
        "Ejecutor": ejecutor, "Navegador y versión": nav.descripcion,
        "Carpeta de logs": ", ".join(f"backend/logs/{s}/" for s in back.sesiones),
        "Salida de `e3 preparar-bloque` (ids DT-…)": (", ".join(f"{k} = {v}" for k, v in c.datos.items() if k.startswith("DT-")) + f" (detalle en {run}-preparacion.txt)") if prep else "sin preparación de bloque",
        "Cuentas usadas (sin claves)": ", ".join(sorted(c.cuentas)) or "sin sesión",
        "Condición de las dependencias (activas, detenida X, demora Y ms)": "todas activas, salvo las órdenes detener/iniciar y la demora registradas en consola-run_all.txt",
        "Pedido(s) DT-… / pago(s) PAG-…": ", ".join(f"{k}={v}" for k, v in c.datos.items()) or "—",
        "Restricciones de interpretación (qué NO permite concluir)": "ejecución automatizada: el estado se calculó comparando lo observado con el criterio; las capturas son del navegador controlado (la hora está en el índice de evidencias, no en la imagen)"
            + ("; ensayo en VM: Bootstrap 5.3.8 servido desde npm por restricción de red, sin fuentes de Google ni fotos de Unsplash" if ensayo else ""),
        "Enmascaramientos o recortes realizados": "no se guardan cabeceras (cookies) ni cuerpos de login, registro y verificación; código de verificación de P28 enmascarado",
        "¿Requiere repetición? Sí/No, por qué": "Sí, las pruebas bloqueadas por error de la suite" if any(e == "bloqueada" for _, e in resumen) else "No",
    })
    c.reiniciar_contextos(); nav.cerrar(); back.detener()
    salida = py("scripts/e3_run.py", "cerrar", run, "--sesion", *back.sesiones, *(["--forzar"] if args.pruebas else []))
    print("  " + "\n  ".join(salida.strip().splitlines()[-3:]), flush=True)
    return resumen


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("runs", nargs="*", default=["ejecucion1"])
    ap.add_argument("--ensayo", action="store_true")
    ap.add_argument("--pruebas", help="solo en ensayos: P01,P02")
    ap.add_argument("--omitir-espera", action="store_true", help="solo en ensayos")
    ap.add_argument("--espera-min", type=int, default=16, help="solo en ensayos: minutos de espera de P06 b) (formal: 16)")
    args = ap.parse_args()
    grupos = {"ejecucion1": ejecucion1, "ejecucion2": ejecucion2, "revalidacion": revalidacion}
    runs = [r for x in args.runs for r in (grupos[x.lower()]() if x.lower() in grupos else [x.upper()])]
    if (args.pruebas or args.omitir_espera or args.espera_min != 16) and not args.ensayo:
        sys.exit("--pruebas y --omitir-espera solo se permiten con --ensayo: una RUN formal ejecuta todas sus pruebas.")
    if args.ensayo:
        ens = RAIZ / "ensayos-e2e" / ahora().strftime("%Y%m%d-%H%M%S")
        os.environ["E3_ENSAYO_DIR"] = str(ens)
        (ens / "evidencias").mkdir(parents=True, exist_ok=True)
        shutil.copy(E3 / "evidencias" / "README.md", ens / "evidencias" / "README.md")
        evid_raiz = ens / "evidencias"
        print(f"ENSAYO: todo se escribe en {ens} (no es evidencia formal).")
    else:
        texto = (E3 / "02-criterios-y-protocolos.md").read_text(encoding="utf-8")
        version = (re.search(r"Versión del protocolo: ([^*]+)\*\*", texto) or [None, "?"])[1].strip()
        if not version.startswith("1."):
            sys.exit(f"El protocolo está en la versión {version}. Las corridas formales empiezan con la 1.0 "
                     "(revisión cruzada: docs/e3/revision-cruzada.md). Para probar la suite, use --ensayo.")
        evid_raiz = E3 / "evidencias"
    if not leer_env().get("DEMO_PASSWORD"):
        sys.exit("No encontré backend/.env: ejecute primero backend/iniciar-windows.bat una vez.")
    from playwright.sync_api import sync_playwright
    inicio, total = ahora(), {}
    with sync_playwright() as pw:
        for run in runs:
            r = ejecutar_run(run, args, pw, evid_raiz, args.ensayo)
            if r:
                total[run] = r
    print(f"\n=== Resumen ({inicio:%H:%M} → {ahora():%H:%M})")
    for run, r in total.items():
        print(f"  {run}: " + ", ".join(f"{p} {e}" for p, e in r))
    if not args.ensayo and total:
        print("\n" + py("scripts/e3_indicadores.py"))


if __name__ == "__main__":
    main()
