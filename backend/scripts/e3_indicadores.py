"""Etapa 6 y 7: calcula los 4 indicadores de la pauta y genera la matriz de trazabilidad.

Uso (desde backend/, con e3.bat):  e3 indicadores
Lee (no modifica):  docs/e3/02-criterios-y-protocolos.md (requisitos en alcance), matriz-requisitos-ca-pruebas.csv,
                    inventario-flujos.csv, plan-ejecuciones.csv y planilla-resultados.csv (la completa `e3 cerrar`).
Escribe:            docs/e3/06-resultados-calculo.md (se regenera completo: no editar a mano)
                    docs/e3/trazabilidad.csv y docs/e3/trazabilidad.xlsx (si openpyxl está instalado)

Definiciones (pauta, Etapa 6), en porcentaje; si el denominador es 0 → "no calculable" con la razón:
  Cobertura del diseño = requisitos con criterios y pruebas definidos / requisitos en alcance
  Ejecución del plan   = pruebas distintas con resultado aprobado o fallido / pruebas planificadas
  Aprobación observada = pruebas distintas aprobadas / pruebas distintas ejecutadas (aprobadas + fallidas)
  Logro demostrado     = requisitos cuyos criterios se cumplen con evidencia suficiente / requisitos en alcance
"""
import csv, datetime, re, subprocess, sys, pathlib
from collections import defaultdict, OrderedDict

BACKEND = pathlib.Path(__file__).resolve().parent.parent
REPO = BACKEND.parent
E3 = REPO / "docs" / "e3"
SALIDA = E3 / "06-resultados-calculo.md"

REGLA = ("Consolidación de repeticiones (por prueba distinta): **fallida** si al menos una ejecución falló; "
         "**aprobada** si al menos una aprobó y ninguna falló; **bloqueada** si ninguna aprobó ni falló y al menos una "
         "quedó bloqueada; **no ejecutada** en otro caso. Una prueba aprobada es **completa** solo si aprobaron "
         "todas sus ejecuciones planificadas (cada viewport y cada repetición) y cada una cita evidencias. Una ejecución "
         "bloqueada por un error de la herramienta de prueba y repetida completa en otra RUN se marca \"Reemplazada por "
         "RUNnn\" en la planilla: queda a la vista, pero cuenta su repetición. Una ejecución **fallida** por un defecto del "
         "sistema que se corrigió en la Etapa 5 se marca \"Corregida y revalidada en RUNnn\": cuenta la revalidación sobre la "
         "versión corregida, y la falla original se informa aparte en \"Antes de la corrección\".")
REGLA_LOGRO = ("Un requisito cuenta como **demostrado** solo si todas las pruebas de todos sus criterios están "
               "aprobadas y completas. Si hay alguna fallida es **no demostrado**; en cualquier otro caso (aprobadas "
               "incompletas, bloqueadas o sin ejecutar) es **parcial** y no suma al indicador, como exige la pauta.")
ARCHIVOS = {"F01": "index.html, tortas.html, pide-aqui.html", "F02": "pide-aqui.html", "F03": "registro.html",
            "F04": "modal de acceso (todas las páginas)", "F05": "carrito.html", "F06": "checkout.html", "F07": "pago.html",
            "F08": "mis-pedidos.html", "F09": "mis-pedidos.html", "F10": "panel-despacho.html", "F11": "mi-perfil.html",
            "F12": "admin-productos.html", "F13": "sin pantalla (por API, D02)", "F14": "sin pantalla (por API, D02)",
            "F15": "reporte-ventas.html", "F16": "sin pantalla (aviso del proveedor)", "F17": "carrito.html (enlace externo)",
            "F18": "páginas informativas", "Todos": "todas"}


def leer(nombre):
    with open(E3 / nombre, encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f, delimiter=";"))


def lista(texto):
    return [x.strip() for x in re.split(r"[,;]", texto or "") if x.strip()]


def pct(num, den, razon):
    return ("no calculable (" + razon + ")") if den == 0 else f"{100 * num / den:.1f} %"


def git_describe():
    try:
        return subprocess.run(["git", "describe", "--tags", "--always", "--dirty"], cwd=REPO, capture_output=True,
                              text=True, timeout=10).stdout.strip() or "(desconocida)"
    except Exception:
        return "(git no disponible)"


# Criterios que el protocolo declara cubiertos solo en parte: su requisito no puede contar como demostrado.
CA_PARCIALES = {"CA35": "la creación de usuarios (S28) y clientes (S24) no tiene prueba; P33 solo prueba la denegación"}


def requisitos_en_alcance():
    texto = (E3 / "02-criterios-y-protocolos.md").read_text(encoding="utf-8")
    m = re.search(r"\nSe conservan.*?\n(\|.*?)\n\n", texto, re.S)
    filas = OrderedDict()
    for linea in (m.group(1) if m else texto).splitlines():
        x = re.match(r"^\| (R[FI]\d\d) \| (.+?) \|", linea)
        if x and x.group(1) not in filas:
            filas[x.group(1)] = x.group(2).strip()
    return filas


def consolidar(estados):
    if "fallida" in estados:
        return "fallida"
    if "aprobada" in estados:
        return "aprobada"
    if "bloqueada" in estados:
        return "bloqueada"
    return "no ejecutada"


def main():
    reqs = requisitos_en_alcance()
    matriz = leer("matriz-requisitos-ca-pruebas.csv")
    flujos = {f["ID"]: f for f in leer("inventario-flujos.csv")}
    plan = leer("plan-ejecuciones.csv")
    planilla = leer("planilla-resultados.csv")

    planificadas = sorted({p for f in plan for p in lista(f["Pruebas"])})
    por_prueba = defaultdict(list)
    corregidas = [f for f in planilla if (f.get("Observaciones") or "").startswith("Corregida y revalidada en RUN")]
    reemplazadas = [f for f in planilla if (f.get("Observaciones") or "").startswith("Reemplazada por RUN")] + corregidas
    for fila in planilla:
        if fila in reemplazadas:
            continue  # bloqueada por un error de la herramienta y repetida en otra RUN: cuenta la repetición
        por_prueba[fila["Prueba"]].append(fila)
    cons, completa, detalle = {}, {}, {}
    for p in planificadas:
        filas = por_prueba.get(p, [])
        estados = [(f["Estado"] or "").strip().lower() for f in filas]
        cons[p] = consolidar(estados)
        completa[p] = bool(filas) and all(e == "aprobada" for e in estados) and all(f["Evidencias"].strip() for f in filas)
        detalle[p] = {e: estados.count(e) for e in ("aprobada", "fallida", "bloqueada")}
        detalle[p]["no ejecutada"] = len(estados) - sum(detalle[p].values())
        detalle[p]["planificadas"] = len(filas)

    ca_de = defaultdict(set); pruebas_de_ca = defaultdict(set); flujos_de = defaultdict(set); texto_ca = {}
    for f in matriz:
        ca_de[f["Requisito"]].add(f["Criterio"])
        pruebas_de_ca[f["Criterio"]].update(lista(f["Pruebas"]))
        flujos_de[(f["Requisito"], f["Criterio"])].update(lista(f["Flujo"]))
        texto_ca[f["Criterio"]] = f["Texto del criterio"]

    # 1) Cobertura del diseño
    cubiertos = [r for r in reqs if ca_de[r] and any(pruebas_de_ca[c] for c in ca_de[r])]
    # 2) y 3)
    n_plan = len(planificadas)
    aprob = [p for p in planificadas if cons[p] == "aprobada"]
    fall = [p for p in planificadas if cons[p] == "fallida"]
    bloq = [p for p in planificadas if cons[p] == "bloqueada"]
    noej = [p for p in planificadas if cons[p] == "no ejecutada"]
    ejecutadas = len(aprob) + len(fall)
    # 4) Logro demostrado
    estado_req, motivo_req = {}, {}
    for r in reqs:
        ps = sorted({p for c in ca_de[r] for p in pruebas_de_ca[c]})
        if not ps:
            estado_req[r], motivo_req[r] = "no demostrado", "sin criterios ni pruebas"
        elif any(cons.get(p) == "fallida" for p in ps):
            estado_req[r], motivo_req[r] = "no demostrado", "fallida: " + ", ".join(p for p in ps if cons.get(p) == "fallida")
        elif all(cons.get(p) == "aprobada" and completa.get(p) for p in ps) and ca_de[r] & set(CA_PARCIALES):
            c = sorted(ca_de[r] & set(CA_PARCIALES))[0]
            estado_req[r], motivo_req[r] = "parcial", f"pruebas aprobadas, pero {c} está cubierto solo en parte: {CA_PARCIALES[c]}"
        elif all(cons.get(p) == "aprobada" and completa.get(p) for p in ps):
            estado_req[r], motivo_req[r] = "demostrado", "todas las pruebas aprobadas y completas"
        elif not any(cons.get(p) == "aprobada" for p in ps):
            estado_req[r], motivo_req[r] = "no demostrado", "sin pruebas aprobadas todavía (" + ", ".join(f"{p}: {cons.get(p, 'no planificada')}" for p in ps) + ")"
        else:
            faltan = [f"{p} ({cons.get(p, 'no planificada')}{'' if cons.get(p) != 'aprobada' else ', incompleta'})" for p in ps
                      if not (cons.get(p) == "aprobada" and completa.get(p))]
            estado_req[r], motivo_req[r] = "parcial", "pendiente: " + ", ".join(faltan)
    demostrados = [r for r in reqs if estado_req[r] == "demostrado"]
    vigentes = [f for f in planilla if f not in reemplazadas]
    total_ejec = len(vigentes)
    ejec_hechas = sum(1 for f in vigentes if (f["Estado"] or "").strip().lower() in ("aprobada", "fallida"))
    n_herr = len(reemplazadas) - len(corregidas)
    partes = ([f"{n_herr} reemplazadas por repetición"] if n_herr else []) + ([f"{len(corregidas)} corregidas y revalidadas"] if corregidas else [])
    nota_reemp = f" ({'; '.join(partes)})" if partes else ""

    L = [
        "# Etapa 6 — Cálculo de indicadores (generado)", "",
        f"> Archivo generado por `e3 indicadores` el {datetime.datetime.now().astimezone().isoformat(timespec='seconds')} "
        f"sobre la versión `{git_describe()}`. **No editar a mano**: se sobrescribe. El análisis y las conclusiones van en `06-resultados.md`.", "",
        "## Indicadores", "",
        "| Indicador | Numerador | Denominador | Resultado | Cuidado de interpretación |", "|---|---|---|---|---|",
        f"| Cobertura del diseño | {len(cubiertos)} requisitos con criterios y pruebas | {len(reqs)} requisitos en alcance | {pct(len(cubiertos), len(reqs), 'sin requisitos')} | Mide planificación, no logro funcional |",
        f"| Ejecución del plan | {ejecutadas} pruebas distintas aprobadas o fallidas | {n_plan} pruebas planificadas | {pct(ejecutadas, n_plan, 'sin pruebas planificadas')} | Bloqueadas: **{len(bloq)}** · No ejecutadas: **{len(noej)}** (no se eliminan del plan) |",
        f"| Aprobación observada | {len(aprob)} aprobadas | {ejecutadas} ejecutadas | {pct(len(aprob), ejecutadas, 'aún no hay pruebas ejecutadas')} | Fallidas: **{len(fall)}**. Ejecuciones individuales: {ejec_hechas} de {total_ejec} planificadas con resultado{nota_reemp} |",
        f"| Logro demostrado | {len(demostrados)} requisitos demostrados | {len(reqs)} requisitos en alcance | {pct(len(demostrados), len(reqs), 'sin requisitos')} | Parciales: **{sum(1 for r in reqs if estado_req[r] == 'parcial')}** · No demostrados: **{sum(1 for r in reqs if estado_req[r] == 'no demostrado')}** |",
        "", "Los porcentajes describen esta validación, no la probabilidad de éxito en producción.", "",
        "**Criterio de consolidación.** " + REGLA, "", "**Criterio de logro.** " + REGLA_LOGRO, "",
    ]
    if corregidas:
        L += ["## Antes de la corrección", "",
              "Ejecuciones que fallaron por un defecto del sistema, corregido en la Etapa 5 y revalidado sobre la versión nueva. "
              "Siguen en la planilla y en las fichas de sus RUN originales.", "",
              "| RUN | Prueba | Estado original | Incidencia | Evidencias | Revalidación |", "|---|---|---|---|---|---|"]
        for f in corregidas:
            L.append(f"| {f['RUN']} | {f['Prueba']} | {f['Estado']} | {f['Incidencia'] or '—'} | {f['Evidencias'] or '—'} | {f['Observaciones']} |")
        L.append("")
    L += [
        "## Pruebas distintas", "",
        "| Prueba | Ejecuciones planificadas | Aprobadas | Fallidas | Bloqueadas | No ejecutadas | Consolidado | Completa |", "|---|---|---|---|---|---|---|---|",
    ]
    for p in planificadas:
        d = detalle[p]
        L.append(f"| {p} | {d['planificadas']} | {d['aprobada']} | {d['fallida']} | {d['bloqueada']} | {d['no ejecutada']} | {cons[p]} | {'sí' if completa[p] else 'no'} |")
    L += ["", "## Requisitos", "", "| Requisito | Descripción | Criterios | Pruebas | Estado | Motivo |", "|---|---|---|---|---|---|"]
    for r, desc in reqs.items():
        ps = sorted({p for c in ca_de[r] for p in pruebas_de_ca[c]})
        L.append(f"| {r} | {desc} | {', '.join(sorted(ca_de[r]))} | {', '.join(ps)} | {estado_req[r]} | {motivo_req[r]} |")
    L += ["", "## Matriz de conclusiones (esqueleto)", "",
          "Las columnas marcadas con ✎ las redacta el equipo en `06-resultados.md`; el resto sale de las ejecuciones. "
          "Evitar afirmaciones universales (\"sin errores\", \"totalmente seguro\", \"listo para producción\").", "",
          "| Requisito | Afirmación ✎ | Criterios | Ejecuciones y evidencias | Resultado | Límite de validez ✎ | Riesgo pendiente ✎ | Próxima acción ✎ |",
          "|---|---|---|---|---|---|---|---|"]
    for r in reqs:
        ps = sorted({p for c in ca_de[r] for p in pruebas_de_ca[c]})
        runs = sorted({f["RUN"] for p in ps for f in por_prueba.get(p, []) if (f["Estado"] or "").strip()})
        evid = sorted({e for p in ps for f in por_prueba.get(p, []) for e in lista(f["Evidencias"])})
        L.append(f"| {r} | | {', '.join(sorted(ca_de[r]))} | {', '.join(runs) or '—'}; {', '.join(evid) or 'sin evidencias aún'} | {estado_req[r]} | | | |")
    SALIDA.write_text("\n".join(L) + "\n", encoding="utf-8")

    # Matriz de trazabilidad (Etapa 7, entregable 3)
    cab = ["Requisito", "Descripción del requisito", "Flujo", "Pantalla", "Archivo", "Rol", "Servicio o integración",
           "Criterio", "Texto del criterio", "Prueba", "Ejecuciones (RUN: estado)", "Evidencias", "Resultado de la prueba",
           "Conclusión del requisito"]
    filas = []
    vistos = set()
    for f in matriz:
        for p in lista(f["Pruebas"]):
            for fl in lista(f["Flujo"]):
                clave = (f["Requisito"], fl, f["Criterio"], p)
                if clave in vistos:
                    continue
                vistos.add(clave)
                info = flujos.get(fl, {})
                ejec = "; ".join(f"{x['RUN']}: {x['Estado'] or 'pendiente'}" for x in por_prueba.get(p, []))
                ev = ", ".join(sorted({e for x in por_prueba.get(p, []) for e in lista(x["Evidencias"])}))
                filas.append([f["Requisito"], reqs.get(f["Requisito"], ""), fl, info.get("Pantalla", "—" if fl == "Todos" else ""),
                              ARCHIVOS.get(fl, ""), info.get("Rol", "Todos" if fl == "Todos" else ""),
                              " ".join((info.get("Servicios y protocolos") or ("Todos los servicios" if fl == "Todos" else "")).split()),
                              f["Criterio"], f["Texto del criterio"], p, ejec or "no planificada", ev or "—", cons.get(p, "—"),
                              f"{estado_req.get(f['Requisito'], '')}: {motivo_req.get(f['Requisito'], '')}"])
    with open(E3 / "trazabilidad.csv", "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh, delimiter=";")
        w.writerow(cab)
        w.writerows(filas)
    xlsx = "no generado (instalar openpyxl)"
    try:
        from openpyxl import Workbook
        from openpyxl.styles import Alignment, Font, PatternFill
        from openpyxl.utils import get_column_letter
        wb = Workbook()
        ws = wb.active
        ws.title = "Trazabilidad"
        ws.append(cab)
        for fila in filas:
            ws.append(fila)
        anchos = [10, 34, 8, 22, 24, 16, 34, 9, 50, 8, 34, 20, 14, 40]
        for i, a in enumerate(anchos, 1):
            ws.column_dimensions[get_column_letter(i)].width = a
        for c in ws[1]:
            c.font = Font(bold=True, color="FFFFFF")
            c.fill = PatternFill("solid", fgColor="6B4A3F")
            c.alignment = Alignment(wrap_text=True, vertical="top")
        colores = {"aprobada": "E6F4EA", "fallida": "FDE7E7", "bloqueada": "FFF4E5"}
        for fila in ws.iter_rows(min_row=2):
            for c in fila:
                c.alignment = Alignment(wrap_text=True, vertical="top")
            color = colores.get(fila[12].value)
            if color:
                fila[12].fill = PatternFill("solid", fgColor=color)
        ws.freeze_panes = "B2"
        ws.auto_filter.ref = ws.dimensions
        hoja = wb.create_sheet("Indicadores")
        hoja.append(["Indicador", "Numerador", "Denominador", "Resultado"])
        hoja.append(["Cobertura del diseño", len(cubiertos), len(reqs), pct(len(cubiertos), len(reqs), "sin requisitos")])
        hoja.append(["Ejecución del plan", ejecutadas, n_plan, pct(ejecutadas, n_plan, "sin pruebas planificadas")])
        hoja.append(["Aprobación observada", len(aprob), ejecutadas, pct(len(aprob), ejecutadas, "aún no hay pruebas ejecutadas")])
        hoja.append(["Logro demostrado", len(demostrados), len(reqs), pct(len(demostrados), len(reqs), "sin requisitos")])
        hoja.append([])
        hoja.append(["Bloqueadas", len(bloq)]); hoja.append(["No ejecutadas", len(noej)]); hoja.append(["Fallidas", len(fall)])
        hoja.append([]); hoja.append(["Regla de consolidación", REGLA.replace("**", "")]); hoja.append(["Regla de logro", REGLA_LOGRO.replace("**", "")])
        for c in hoja[1]:
            c.font = Font(bold=True)
        for col, a in zip("ABCD", (24, 14, 14, 34)):
            hoja.column_dimensions[col].width = a
        wb.save(E3 / "trazabilidad.xlsx")
        xlsx = "docs/e3/trazabilidad.xlsx"
    except ImportError:
        pass

    print(f"Cobertura del diseño:  {pct(len(cubiertos), len(reqs), 'sin requisitos')} ({len(cubiertos)}/{len(reqs)})")
    print(f"Ejecución del plan:    {pct(ejecutadas, n_plan, 'sin pruebas planificadas')} ({ejecutadas}/{n_plan}; bloqueadas {len(bloq)}, no ejecutadas {len(noej)})")
    print(f"Aprobación observada:  {pct(len(aprob), ejecutadas, 'aún no hay pruebas ejecutadas')} ({len(aprob)}/{ejecutadas}; fallidas {len(fall)})")
    print(f"Logro demostrado:      {pct(len(demostrados), len(reqs), 'sin requisitos')} ({len(demostrados)}/{len(reqs)})")
    print(f"Escrito: docs/e3/06-resultados-calculo.md, docs/e3/trazabilidad.csv ({len(filas)} filas), {xlsx}")


if __name__ == "__main__":
    main()
