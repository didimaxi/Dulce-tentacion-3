"""Ayudas para las ejecuciones formales de la Etapa 4 (RUN). No ejecutan pruebas: preparan y ordenan el registro.

Uso (desde backend/, normalmente con e3.bat):
  python scripts/e3_run.py nuevo RUN05          crea evidencias/RUN05/ficha.md con el contexto y los resultados esperados
  python scripts/e3_run.py rid 3f2a9c1b7d4e      líneas de log de ese X-Request-Id en la sesión de run_all más reciente
  python scripts/e3_run.py siguiente-e           próximo número de evidencia libre (E001, E002, …)
  python scripts/e3_run.py revisar RUN05         busca cookies, claves y secretos en los archivos de texto del RUN
  python scripts/e3_run.py cerrar RUN05          copia los logs, revisa secretos y pasa los estados a la planilla

Nunca imprime ni guarda valores de .env: solo dice en qué archivo hay una coincidencia y de qué tipo.
"""
import argparse, csv, datetime, os, platform, re, shutil, subprocess, sys, pathlib

BACKEND = pathlib.Path(__file__).resolve().parent.parent
REPO = BACKEND.parent
E3 = REPO / "docs" / "e3"
EVID = E3 / "evidencias"
PLAN = E3 / "plan-ejecuciones.csv"
PLANILLA = E3 / "planilla-resultados.csv"
PROTOCOLO = E3 / "02-criterios-y-protocolos.md"
REGISTRO = E3 / "04-ejecuciones.md"
LOGS = BACKEND / "logs"

# Ensayos de la suite automatizada: con E3_ENSAYO_DIR, fichas, planilla y resumen se escriben en esa carpeta
# (copias), nunca en el expediente. Un ensayo no es evidencia formal.
if os.environ.get("E3_ENSAYO_DIR"):
    _ens = pathlib.Path(os.environ["E3_ENSAYO_DIR"]).resolve()
    _ens.mkdir(parents=True, exist_ok=True)
    for _orig in (PLANILLA, REGISTRO):
        if not (_ens / _orig.name).exists():
            shutil.copy(_orig, _ens / _orig.name)
    EVID, PLANILLA, REGISTRO = _ens / "evidencias", _ens / PLANILLA.name, _ens / REGISTRO.name
ESTADOS = ("aprobada", "fallida", "bloqueada", "no ejecutada")
TEXTO = {".txt", ".json", ".md", ".log", ".csv", ".html", ".har", ".js"}


def ahora():
    return datetime.datetime.now().astimezone().isoformat(timespec="seconds")


def leer_csv(ruta):
    with open(ruta, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def escribir_csv(ruta, filas, campos):
    with open(ruta, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=campos, delimiter=";")
        w.writeheader()
        w.writerows(filas)


def plan(run):
    run = run.upper()
    for f in leer_csv(PLAN):
        if f["RUN"] == run:
            return f
    sys.exit(f"{run} no está en {PLAN.name}. Los RUN planificados son RUN01 a RUN21.")


def protocolo():
    """Devuelve la versión del protocolo, las fichas P y el texto de cada CA, leídos del documento."""
    texto = PROTOCOLO.read_text(encoding="utf-8")
    m = re.search(r"Versión del protocolo: ([^*]+)\*\*", texto)
    version = m.group(1).strip() if m else "(no encontrada)"
    ca = {x.group(1): x.group(2).strip() for x in re.finditer(r"^\| (CA\d\d) \|[^|]*\|[^|]*\| (.+?) \|\s*$", texto, re.M)}
    fichas = {}
    for bloque in re.split(r"\n(?=\*\*P\d\d — )", texto):
        cab = re.match(r"\*\*(P\d\d) — (.+?)\*\*", bloque)
        if not cab:
            continue
        datos = {"titulo": cab.group(2).strip()}
        for campo in ("Identificación", "Precondiciones", "Procedimiento", "Resultado esperado", "Verificación"):
            x = re.search(rf"^- {campo}: (.+)$", bloque, re.M)
            datos[campo] = x.group(1).strip() if x else ""
        datos["CA"] = re.findall(r"CA\d\d", datos["Identificación"])
        fichas[cab.group(1)] = datos
    return version, fichas, ca


def esperado(p, fichas, ca):
    f = fichas[p]
    texto = f["Resultado esperado"]
    citados = re.findall(r"CA\d\d", texto) if re.search(r"\bel de CA\d\d", texto) else []
    for c in citados:
        texto += f"\n  - {c}: {ca.get(c, '(texto no encontrado)')}"
    return texto


def git_describe():
    """Versión del código. "-dirty" solo si cambió algo fuera de docs/e3: las fichas, la planilla y los índices
    que escriben las propias RUN no alteran el código que se está probando."""
    try:
        v = subprocess.run(["git", "describe", "--tags", "--always"], cwd=REPO, capture_output=True,
                           text=True, timeout=10).stdout.strip() or "(anotar a mano)"
        sucio = subprocess.run(["git", "diff", "--quiet", "HEAD", "--", ".", ":(exclude)docs/e3"], cwd=REPO,
                               capture_output=True, timeout=10).returncode != 0
        return v + ("-dirty" if sucio else "")
    except Exception:
        return "(git no disponible: anotar a mano)"


def sesion_reciente():
    if not LOGS.exists():
        return None
    s = sorted(d for d in LOGS.iterdir() if d.is_dir())
    return s[-1] if s else None


def cmd_nuevo(a):
    f = plan(a.run)
    run = f["RUN"]
    carpeta = EVID / run
    ficha = carpeta / "ficha.md"
    if ficha.exists():
        sys.exit(f"{ficha} ya existe; no se sobrescribe una ficha registrada.")
    version, fichas, ca = protocolo()
    pruebas = f["Pruebas"].split(",")
    sesion = sesion_reciente()
    if not sesion:
        print("AVISO: no hay carpeta en backend/logs. ¿Está run_all.py en marcha? Anota la carpeta a mano en la ficha.")
    lineas = [
        f"# {run} — Bloque {f['Bloque']} ({f['Nombre del bloque']}) · {f['Viewport']} · ejecución {f['Ejecucion']}", "",
        "## Contexto",
        f"- Prueba(s): {', '.join(pruebas)}",
        f"- Criterio(s): {', '.join(sorted({c for p in pruebas for c in fichas[p]['CA']}))}",
        f"- Versión o commit: `{git_describe()}`",
        f"- Protocolo: versión {version}",
        f"- Fecha y hora de inicio (zona): {ahora()}",
        "- Ejecutor: ",
        f"- Entorno: {platform.platform()} / Python {platform.python_version()} / modo local (run_all.py)",
        "- Navegador y versión: ",
        f"- Viewport: {f['Viewport']}",
        f"- Ejecución n.°: {f['Ejecucion']} del bloque",
        f"- Carpeta de logs: backend/logs/{sesion.name if sesion else '__________'}/",
        *( [f"- Nota del plan: {f['Notas']}"] if f["Notas"] else [] ), "",
        "## Preparación",
        "- Estado inicial: EI (`iniciar-windows.bat`, que ejecuta `run_all.py --reset --seed`) + preparación del bloque:",
        "- Salida de `e3 preparar-bloque` (ids DT-…): ",
        "- Cuentas usadas (sin claves): ",
        "- Condición de las dependencias (activas, detenida X, demora Y ms): ", "",
        "## Observación",
        "Escribir el resultado observado ANTES de elegir el estado. En Estado dejar una sola palabra: aprobada, fallida, bloqueada o no ejecutada.", "",
    ]
    for p in pruebas:
        d = fichas[p]
        lineas += [
            f"### {p} — {d['titulo']}",
            f"- Criterio(s): {', '.join(d['CA'])}",
            f"- Resultado esperado (protocolo {version}): {esperado(p, fichas, ca)}",
            f"- Verificación pedida: {d['Verificación']}",
            "- Resultado observado: ",
            "- X-Request-Id principal: ",
            "- Evidencias (E…): ",
            "- Estado: aprobada | fallida | bloqueada | no ejecutada",
            "- Motivo (si no aprobó): ",
            "- Incidencia (si aplica, INCnn): ", "",
        ]
    lineas += [
        "## Vinculación",
        "- Pedido(s) DT-… / pago(s) PAG-…: ", "",
        "## Seguimiento",
        "- Restricciones de interpretación (qué NO permite concluir): ",
        "- Enmascaramientos o recortes realizados: ",
        "- ¿Requiere repetición? Sí/No, por qué: ", "",
    ]
    carpeta.mkdir(parents=True, exist_ok=True)
    ficha.write_text("\n".join(lineas), encoding="utf-8")
    print(f"Ficha creada: {ficha}")
    print(f"Pruebas del {run}: {', '.join(pruebas)}. Sigue el guion: docs/e3/guion-ejecucion.md, bloque {f['Bloque']}.")


def cmd_rid(a):
    sesion = LOGS / a.sesion if a.sesion else sesion_reciente()
    if not sesion or not sesion.exists():
        sys.exit("No encontré la carpeta de logs.")
    patron = re.compile(rf"\brid={re.escape(a.rid)}\b")
    n = 0
    print(f"# rid {a.rid} en backend/logs/{sesion.name}/ (consultado {ahora()})")
    for log in sorted(sesion.glob("*.log")):
        for linea in log.read_text(encoding="utf-8", errors="replace").splitlines():
            if patron.search(linea):
                print(f"{log.name}: {linea}")
                n += 1
    if not n:
        print("Sin coincidencias. Revisa que el rid sea de esta sesión de run_all (cada RUN tiene su carpeta).")


def numeros_e():
    return sorted(int(m.group(1)) for x in EVID.rglob("E*") if (m := re.match(r"E(\d{3})-", x.name)))


def cmd_siguiente(a):
    usados = numeros_e()
    sig = (usados[-1] + 1) if usados else 1
    print(f"E{sig:03d}")
    repetidos = sorted({n for n in usados if usados.count(n) > 1})
    if repetidos:
        print("AVISO: números repetidos: " + ", ".join(f"E{n:03d}" for n in repetidos))


def valores_secretos():
    """Valores de .env que no deben aparecer en evidencias. Se usan solo para comparar; nunca se imprimen."""
    vals = {}
    env = BACKEND / ".env"
    if env.exists():
        for linea in env.read_text(encoding="utf-8", errors="replace").splitlines():
            if "=" in linea and not linea.lstrip().startswith("#"):
                k, v = linea.split("=", 1)
                k, v = k.strip(), v.strip().strip('"')
                if len(v) >= 6 and re.search(r"SECRET|PASSWORD|TOKEN|KEY|HMAC", k, re.I):
                    vals[k] = v
    return vals


PATRONES = [(re.compile(r"session_token\s*="), "cookie de sesión (session_token=…)"),
            (re.compile(r"^\s*set-cookie\s*:", re.I | re.M), "cabecera Set-Cookie"),
            (re.compile(r"^\s*cookie\s*:", re.I | re.M), "cabecera Cookie"),
            (re.compile(r"\"clave\"\s*:\s*\"[^\"]+\""), "campo \"clave\" con valor"),
            (re.compile(r"\b(DEMO_PASSWORD|SECRET_[A-Z_]+|VAULT_TOKEN)\s*="), "asignación de variable secreta")]


def revisar(carpeta):
    vals = valores_secretos()
    hallazgos, imagenes = [], 0
    for archivo in sorted(x for x in carpeta.rglob("*") if x.is_file()):
        if archivo.suffix.lower() in {".png", ".jpg", ".jpeg", ".gif", ".webp"}:
            imagenes += 1
            continue
        if archivo.suffix.lower() not in TEXTO:
            continue
        t = archivo.read_text(encoding="utf-8", errors="replace")
        for patron, tipo in PATRONES:
            if patron.search(t):
                hallazgos.append((archivo, tipo))
        for k, v in vals.items():
            if v in t:
                hallazgos.append((archivo, f"valor de {k}"))
    for archivo, tipo in hallazgos:
        print(f"REVISAR {archivo.relative_to(REPO)}: {tipo}")
    print(f"{len(hallazgos)} hallazgo(s) en archivos de texto. {imagenes} imagen(es): revisarlas a mano (cookies, clave, códigos).")
    return not hallazgos


def cmd_revisar(a):
    carpeta = EVID if a.run.lower() == "todo" else EVID / a.run.upper()
    if not carpeta.exists():
        sys.exit(f"No existe {carpeta}")
    sys.exit(0 if revisar(carpeta) else 1)


def leer_ficha(ficha):
    """Estado, resultado observado, rid, evidencias e incidencia de cada prueba de la ficha."""
    res = {}
    for sec in re.split(r"\n(?=### P\d\d)", ficha.read_text(encoding="utf-8")):
        m = re.match(r"### (P\d\d)", sec)
        if not m:
            continue
        campo = lambda n: (re.search(rf"^- {n}: ?(.*)$", sec, re.M) or [None, ""])[1].strip()
        estado = campo("Estado").lower()
        res[m.group(1)] = {"Estado": estado if estado in ESTADOS else "", "Observado": campo("Resultado observado"),
                           "rid": campo("X-Request-Id principal"), "Evidencias": campo(r"Evidencias \(E…\)"),
                           "Incidencia": campo(r"Incidencia \(si aplica, INCnn\)")}
    return res


def cmd_cerrar(a):
    f = plan(a.run)
    run = f["RUN"]
    carpeta = EVID / run
    ficha = carpeta / "ficha.md"
    if not ficha.exists():
        sys.exit(f"No existe {ficha}; créala con: e3 nuevo {run}")
    datos = leer_ficha(ficha)
    pruebas = f["Pruebas"].split(",")
    sin_estado = [p for p in pruebas if not datos.get(p, {}).get("Estado")]
    if sin_estado and not a.forzar:
        sys.exit(f"Faltan estados en la ficha para: {', '.join(sin_estado)}. Escribe una sola palabra en '- Estado:' "
                 f"({', '.join(ESTADOS)}) o usa --forzar para cerrar dejándolas como 'no ejecutada'.")
    for p in sin_estado:
        datos.setdefault(p, {"Observado": "", "rid": "", "Evidencias": "", "Incidencia": ""})["Estado"] = "no ejecutada"

    sesiones = [LOGS / s for s in a.sesion] if a.sesion else ([sesion_reciente()] if sesion_reciente() else [])
    for s in sesiones:
        destino = carpeta / f"logs-{s.name}"
        if s.exists() and not destino.exists():
            shutil.copytree(s, destino)
            print(f"Logs copiados: {destino.relative_to(REPO)}")
    limpio = revisar(carpeta)

    filas = leer_csv(PLANILLA)
    campos = list(filas[0].keys())
    for fila in filas:
        if fila["RUN"] == run and fila["Prueba"] in datos:
            d = datos[fila["Prueba"]]
            fila.update({"Estado": d["Estado"], "Resultado observado (resumen)": d["Observado"][:300],
                         "X-Request-Id principal": d["rid"], "Evidencias": d["Evidencias"], "Incidencia": d["Incidencia"],
                         "Fecha de cierre": ahora()})
    escribir_csv(PLANILLA, filas, campos)

    cuenta = {e: sum(1 for p in pruebas if datos[p]["Estado"] == e) for e in ESTADOS}
    texto = REGISTRO.read_text(encoding="utf-8")
    ficha_txt = ficha.read_text(encoding="utf-8")
    g = lambda n: (re.search(rf"^- {n}: ?(.*)$", ficha_txt, re.M) or [None, ""])[1].strip()
    inicio, ejecutor, version = g(r"Fecha y hora de inicio \(zona\)"), g("Ejecutor") or "(completar)", g("Versión o commit")
    carpetas_logs = ", ".join(s.name for s in sesiones)
    fila_md = (f"| {run} | {inicio} | {ejecutor} | {version} | "
               f"{f['Bloque']} | {f['Viewport']} | {f['Ejecucion']} | {', '.join(pruebas)} | {cuenta['aprobada']} | "
               f"{cuenta['fallida']} | {cuenta['bloqueada']} | {cuenta['no ejecutada']} | {carpetas_logs} |")
    if f"| {run} |" not in texto:
        cab = "|---|---|---|---|---|---|---|---|---|---|---|---|---|\n"
        i = texto.index(cab) + len(cab)
        while texto[i:i + 2] == "| ":
            i = texto.index("\n", i) + 1
        REGISTRO.write_text(texto[:i] + fila_md + "\n" + texto[i:], encoding="utf-8")
        print(f"Fila agregada al resumen de {REGISTRO.name}.")
    else:
        print(f"{run} ya estaba en el resumen de {REGISTRO.name}; no se modificó.")
    print(f"{run}: {cuenta['aprobada']} aprobada(s), {cuenta['fallida']} fallida(s), {cuenta['bloqueada']} bloqueada(s), "
          f"{cuenta['no ejecutada']} no ejecutada(s). Planilla actualizada.")
    if not limpio:
        print("ATENCIÓN: hay hallazgos de secretos; corrige esos archivos antes de compartir o hacer commit.")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    s = sub.add_parser("nuevo"); s.add_argument("run"); s.set_defaults(f=cmd_nuevo)
    s = sub.add_parser("rid"); s.add_argument("rid"); s.add_argument("--sesion"); s.set_defaults(f=cmd_rid)
    s = sub.add_parser("siguiente-e"); s.set_defaults(f=cmd_siguiente)
    s = sub.add_parser("revisar"); s.add_argument("run", help="RUNnn o 'todo'"); s.set_defaults(f=cmd_revisar)
    s = sub.add_parser("cerrar"); s.add_argument("run"); s.add_argument("--sesion", nargs="*", help="carpetas de logs (por defecto la más reciente)")
    s.add_argument("--forzar", action="store_true"); s.set_defaults(f=cmd_cerrar)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
