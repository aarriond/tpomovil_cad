"""Etapa 0 de la evaluación del PCB: extrae tablas compactas y corre las
comprobaciones deterministas. No usa ningún modelo.

Desde la raíz del repo (se relanza solo con el Python de KiCad si hace falta):

    python analysis/evaluacion/extraer_pcb.py                 # diseño actual
    python analysis/evaluacion/extraer_pcb.py --rev 1745d34   # un commit viejo (validación)

Salida en analysis/out/<actual|rev>/ :
    checks.md          resultado de las comprobaciones (lo que leen todos los agentes)
    pads.csv pistas.csv vias.csv huellas.csv textos.csv netlist.csv mcu.csv
    drc.txt erc.txt     violaciones agrupadas
    hashes.json        hash de las entradas de cada agente (corrida incremental)
    tamanos.txt        tamaño de los archivos crudos contra las tablas
"""
import argparse, csv, collections, hashlib, json, math, os, re, subprocess, sys, tempfile
import xml.etree.ElementTree as ET

KBIN = os.environ.get("KICAD_BIN", r"C:\Program Files\KiCad\10.0\bin")
CLI = os.path.join(KBIN, "kicad-cli.exe")
KPY = os.path.join(KBIN, "python.exe")
try:
    import pcbnew
except ImportError:  # relanzar con el Python de KiCad (pymupdf queda en el Python normal)
    sys.exit(subprocess.call([KPY] + sys.argv, env=dict(os.environ, EVAL_PY=sys.executable)))

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import reglas

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
MM = 1e6
POWER = re.compile(r"^(\+|GND$|3V3|VBUS|VIN)|/3V3_REG$")  # nets de alimentación (3V3_REG: salida de U3)
# Qué tablas lee cada agente (para el hash incremental)
AGENTES = {
    "fab-toner": ["checks.md", "drc.txt", "pistas.csv", "vias.csv", "pads.csv"],
    "paridad-pines": ["checks.md", "erc.txt", "netlist.csv", "mcu.csv"],
    "potencia-masa": ["checks.md", "pistas.csv", "huellas.csv"],
    "armado-serigrafia": ["checks.md", "textos.csv", "huellas.csv"],
}
# Abreviaturas usadas en las etiquetas de cobre/serigrafía
ALIAS = {"G": "GND", "ECO": "ECHO", "TRG": "TRIG", "5V": "+5V", "VCC": "+5V"}


def mm(v):
    return round(v / MM, 3)


def run(cmd):
    return subprocess.run(cmd, capture_output=True, text=True)


def norm_net(n):
    return "" if (not n or n.startswith("unconnected-")) else n


def preparar(rev, tmp):
    """Devuelve la carpeta del proyecto (la actual o una copia del commit)."""
    if not rev:
        return os.path.join(ROOT, "TPOMovil")
    dst = os.path.join(tmp, "repo")
    os.makedirs(dst)
    arch = subprocess.run(["git", "-C", ROOT, "archive", rev], capture_output=True, check=True).stdout
    subprocess.run(["tar", "-x", "-C", dst], input=arch, check=True)
    return os.path.join(dst, "TPOMovil")


def agrupar_violaciones(js, clave):
    g = collections.defaultdict(list)
    for v in js.get(clave, []):
        items = "; ".join(i.get("description", "") for i in v.get("items", []))[:160]
        g[(v.get("severity"), v.get("type"))].append(items)
    out = []
    for (sev, typ), ej in sorted(g.items()):
        out.append(f"{sev} {typ} x{len(ej)}")
        out += [f"  - {e}" for e in ej[:3]]
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--rev", help="commit a evaluar (por defecto, el árbol actual)")
    a = ap.parse_args()
    out_dir = os.path.join(ROOT, "analysis", "out", a.rev or "actual")
    os.makedirs(out_dir, exist_ok=True)
    W = lambda name: os.path.join(out_dir, name)
    checks = []  # (nivel, tema, texto)
    C = lambda nivel, tema, txt: checks.append((nivel, tema, txt))

    with tempfile.TemporaryDirectory() as tmp:
        prj = preparar(a.rev, tmp)
        pcb_path = os.path.join(prj, "TPOMovil.kicad_pcb")
        doble = reglas.es_doble_faz(prj)
        ancho_pot, ancho_sen = reglas.anchos_de_clase(prj)
        sch_path = os.path.join(prj, "TPOMovil.kicad_sch")

        # ---------- ERC / DRC / netlist (kicad-cli) ----------
        run([CLI, "sch", "erc", "--format", "json", "--severity-all", "-o", os.path.join(tmp, "erc.json"), sch_path])
        run([CLI, "pcb", "drc", "--format", "json", "--schematic-parity", "--severity-all",
             "-o", os.path.join(tmp, "drc.json"), pcb_path])
        run([CLI, "sch", "export", "netlist", "--format", "kicadxml", "-o", os.path.join(tmp, "n.xml"), sch_path])
        erc = json.load(open(os.path.join(tmp, "erc.json"), encoding="utf8"))
        erc_v = [v for s in erc.get("sheets", []) for v in s.get("violations", [])]
        open(W("erc.txt"), "w", encoding="utf8").write(
            "\n".join(agrupar_violaciones({"v": erc_v}, "v")) or "ERC: 0 violaciones\n")
        drc = json.load(open(os.path.join(tmp, "drc.json"), encoding="utf8"))
        lines = []
        for k in ("violations", "unconnected_items", "schematic_parity"):
            lines.append(f"## {k}: {len(drc.get(k, []))}")
            lines += agrupar_violaciones(drc, k)
        open(W("drc.txt"), "w", encoding="utf8").write("\n".join(lines) + "\n")
        n_drc = sum(len(drc.get(k, [])) for k in ("violations", "unconnected_items", "schematic_parity"))
        C("OK" if not erc_v else "ERROR", "ERC", f"{len(erc_v)} violaciones (detalle en erc.txt)")
        C("OK" if not n_drc else "ERROR", "DRC",
          f"{len(drc.get('violations', []))} violaciones, {len(drc.get('unconnected_items', []))} sin conectar, "
          f"{len(drc.get('schematic_parity', []))} de paridad (detalle en drc.txt)")

        # ---------- netlist del esquemático ----------
        root = ET.parse(os.path.join(tmp, "n.xml")).getroot()
        comps = {c.get("ref"): c.findtext("value") for c in root.iter("comp")}
        sch_pin = {}  # (ref,pin) -> (net, función)
        for n in root.iter("net"):
            for nd in n.iter("node"):
                sch_pin[(nd.get("ref"), nd.get("pin"))] = (norm_net(n.get("name")), nd.get("pinfunction") or "")
        with open(W("netlist.csv"), "w", newline="", encoding="utf8") as f:
            w = csv.writer(f); w.writerow(["ref", "valor", "pin", "funcion", "net"])
            for (r, p), (net, fn) in sorted(sch_pin.items()):
                w.writerow([r, comps.get(r, ""), p, fn, net])

        # ---------- placa (pcbnew) ----------
        b = pcbnew.LoadBoard(pcb_path)
        L = b.GetLayerName
        pads, fps = [], {}
        for fp in b.GetFootprints():
            ref = fp.GetReference()
            fps[ref] = fp
            for p in fp.Pads():
                pads.append(dict(ref=ref, pad=p.GetNumber(), net=norm_net(p.GetNetname()),
                                 x=mm(p.GetPosition().x), y=mm(p.GetPosition().y),
                                 **dict(zip("wh", reglas.medidas_en_placa(mm(p.GetSize(pcbnew.B_Cu).x), mm(p.GetSize(pcbnew.B_Cu).y),
                                                                          p.GetOrientationDegrees()))),
                                 drill=mm(p.GetDrillSize().x), forma=p.GetShape(),
                                 tipo="NPTH" if p.GetAttribute() == pcbnew.PAD_ATTRIB_NPTH else "PTH"))
        with open(W("pads.csv"), "w", newline="", encoding="utf8") as f:
            w = csv.DictWriter(f, list(pads[0])); w.writeheader(); w.writerows(pads)
        with open(W("huellas.csv"), "w", newline="", encoding="utf8") as f:
            w = csv.writer(f); w.writerow(["ref", "valor", "huella", "x", "y", "rot", "cara"])
            for r, fp in sorted(fps.items()):
                w.writerow([r, fp.GetValue(), fp.GetFPID().GetUniStringLibItemName(), mm(fp.GetPosition().x),
                            mm(fp.GetPosition().y), fp.GetOrientationDegrees(), L(fp.GetLayer())])

        segs, vias = [], []
        for t in b.GetTracks():
            if t.GetClass() == "PCB_VIA":
                vias.append([t.GetNetname(), mm(t.GetPosition().x), mm(t.GetPosition().y),
                             mm(t.GetWidth(pcbnew.F_Cu)), mm(t.GetDrillValue())])
            elif t.GetClass() == "PCB_TRACK":
                s, e = t.GetStart(), t.GetEnd()
                segs.append([L(t.GetLayer()), t.GetNetname(), mm(t.GetWidth()), mm(s.x), mm(s.y),
                             mm(e.x), mm(e.y), round(t.GetLength() / MM, 2)])
        with open(W("pistas.csv"), "w", newline="", encoding="utf8") as f:
            w = csv.writer(f); w.writerow(["capa", "net", "ancho", "x1", "y1", "x2", "y2", "largo"]); w.writerows(segs)
        with open(W("vias.csv"), "w", newline="", encoding="utf8") as f:
            w = csv.writer(f); w.writerow(["net", "x", "y", "diam", "perf"]); w.writerows(vias)

        textos = []
        for d in b.GetDrawings():
            if d.GetClass() == "PCB_TEXT":
                textos.append(("placa", d))
        for r, fp in fps.items():
            for d in [fp.Reference(), fp.Value()] + [g for g in fp.GraphicalItems() if g.GetClass() == "PCB_TEXT"]:
                textos.append((r, d))
        with open(W("textos.csv"), "w", newline="", encoding="utf8") as f:
            w = csv.writer(f); w.writerow(["origen", "texto", "capa", "x", "y", "alto", "grosor", "espejado", "visible", "rot"])
            for o, d in textos:
                w.writerow([o, d.GetText(), L(d.GetLayer()), mm(d.GetPosition().x), mm(d.GetPosition().y),
                            mm(d.GetTextHeight()), mm(d.GetTextThickness()), int(d.IsMirrored()),
                            int(d.IsVisible()), d.GetTextAngleDegrees()])

        # ---------- comprobaciones ----------
        # 1. paridad pin a pin (independiente del DRC)
        malos = []
        for p in pads:
            k = (p["ref"], p["pad"])
            if k in sch_pin and sch_pin[k][0] != p["net"]:
                malos.append(f"{p['ref']}.{p['pad']}: esquemático {sch_pin[k][0] or '(sin net)'} / PCB {p['net'] or '(sin net)'}")
        faltan = sorted({r for r, _ in sch_pin} - set(fps)) + sorted(set(fps) - {r for r, _ in sch_pin} - {r for r, fp in fps.items() if r.startswith("H") or fp.IsBoardOnly()})
        for r in comps:
            if r in fps and fps[r].GetValue() != comps[r]:
                malos.append(f"{r}: valor esquemático {comps[r]} / PCB {fps[r].GetValue()}")
        C("ERROR" if malos or faltan else "OK", "Paridad",
          f"{len(sch_pin)} pines comparados; diferencias: {malos[:8] or 'ninguna'}; componentes sin par: {faltan or 'ninguno'}")

        C("INFO", "Tipo de placa", ("doble faz, de fábrica" if doble else "simple faz, plancha")
          + f"; clases: alimentación {ancho_pot} mm, señal {ancho_sen} mm")

        # 2. simple faz: nada de cobre en F.Cu ni vías; los puentes de alambre son huellas
        #    "solo placa" con dos pads del mismo número unidos (duplicate_pad_numbers_are_jumpers)
        fcu = [s for s in segs if s[0] != "B.Cu"]
        puentes, malos_p = [], []
        for r, fp in sorted(fps.items(), key=lambda kv: (kv[0].rstrip("0123456789"), int("0" + kv[0].lstrip("ABCDEFGHIJKLMNOPQRSTUVWXYZ")))):
            if fp.IsBoardOnly() and fp.GetDuplicatePadNumbersAreJumpers():
                ps = list(fp.Pads())
                nets = {norm_net(q.GetNetname()) for q in ps}
                largo = mm((ps[0].GetPosition() - ps[-1].GetPosition()).EuclideanNorm()) if len(ps) == 2 else 0
                puentes.append(f"{r} {nets.pop() if len(nets) == 1 else '?'} {largo:.1f} mm")
                if len(ps) != 2 or len({q.GetNumber() for q in ps}) != 1 or len({q.GetNetname() for q in ps}) != 1 or not ps[0].GetNetname():
                    malos_p.append(r)
        smd = [f"{p['ref']}.{p['pad']}" for p in pads if p["drill"] == 0 and p["tipo"] == "PTH"]
        if doble:
            otros = [x for x in smd if not x.startswith("JW")]
            C("ERROR" if puentes or otros else "OK", "Doble faz",
              f"puentes de alambre: {puentes or 'ninguno'}; pads SMD fuera de los net ties JW: {otros or 'ninguno'}; "
              f"pistas en F.Cu: {len(fcu)}, en B.Cu: {len(segs) - len(fcu)}; "
              f"vías: {len(vias)} (diámetro/perforación {sorted({(v[3], v[4]) for v in vias})})")
        else:
            C("ERROR" if fcu or vias or malos_p else "OK", "Simple faz",
              f"{len(puentes)} puentes de alambre (huellas solo placa: {', '.join(puentes)}); "
              f"mal armados: {malos_p or 'ninguno'}; pistas fuera de B.Cu: {len(fcu)}; vías: {len(vias)}")
            C("ERROR" if smd else "OK", "Simple faz", f"pads SMD (no se sueldan en simple faz con THT): {smd or 'ninguno'}")

        # 3. anchos
        porn = collections.defaultdict(list)
        for s in segs:
            porn[s[1]].append(s[2])
        finos = {n: min(v) for n, v in porn.items() if POWER.match(n) and min(v) < ancho_pot}
        C("AVISO" if finos else "OK", "Anchos",
          f"alimentación < {ancho_pot} mm: {finos or 'ninguna'}; mínimo general {min(min(v) for v in porn.values())} mm")
        largos = sorted(((sum(1 for _ in v), n) for n, v in porn.items() if POWER.match(n)), reverse=True)
        C("INFO", "Anchos", "segmentos por net de alimentación: " + ", ".join(f"{n} {c}" for c, n in largos))

        # 4. perforaciones y anillo
        anillo = collections.defaultdict(list)  # huella -> anillos < mínimo (solo pads con net)
        for p in pads:
            if p["drill"] and p["tipo"] == "PTH" and p["net"]:
                ring = round((min(p["w"], p["h"]) - p["drill"]) / 2, 2)
                if ring < reglas.ANILLO_PLANCHA:
                    anillo[f"{fps[p['ref']].GetFPID().GetUniStringLibItemName()} ({p['w']}x{p['h']} perf {p['drill']})"].append((ring, p["ref"]))
        for v in vias:
            if (v[3] - v[4]) / 2 < reglas.anillo_min_via(doble):
                anillo["vía"].append((round((v[3] - v[4]) / 2, 2), v[0]))
        C("AVISO" if anillo else "OK", "Perforaciones", f"anillo < {reglas.ANILLO_PLANCHA} mm (pads con net; vías < {reglas.anillo_min_via(doble)}): " + (
            "; ".join(f"{k}: anillo {min(r for r, _ in v)}, {len(v)} pads en {sorted({x for _, x in v})}" for k, v in anillo.items())
            or "ninguno"))
        porfp = collections.defaultdict(set)
        for p in pads:
            if p["drill"]:
                porfp[fps[p["ref"]].GetFPID().GetUniStringLibItemName()].add(p["drill"])
        C("INFO", "Perforaciones", "; ".join(f"{k}: {sorted(v)}" for k, v in sorted(porfp.items())))

        # 5. relleno de zonas: guardado contra recalculado
        def estado():
            b.BuildConnectivity()
            zs = [(z.GetNetname(), round(z.GetFilledArea() / 1e12, 1),
                   z.GetFilledPolysList(z.GetFirstLayer()).OutlineCount()) for z in b.Zones()]
            return zs, b.GetConnectivity().GetUnconnectedCount(False)
        z0, u0 = estado()
        pcbnew.ZONE_FILLER(b).Fill(b.Zones())
        z1, u1 = estado()
        viejo = any(abs(x[1] - y[1]) > max(1.0, 0.005 * y[1]) or x[2] != y[2] for x, y in zip(z0, z1))
        C("ERROR" if viejo or u0 or u1 else "OK", "Relleno GND",
          f"guardado {z0} sin conectar {u0}; recalculado {z1} sin conectar {u1}"
          + (" -> EL RELLENO GUARDADO ESTÁ DESACTUALIZADO" if viejo else ""))
        # 6. textos: espejado, tamaño, visibilidad
        mal = []
        for o, d in textos:
            ly, t = L(d.GetLayer()), d.GetText()
            if not d.IsVisible() or ly not in ("B.Cu", "F.Silkscreen", "B.Silkscreen"):
                continue
            if ly.startswith("B.") and not d.IsMirrored():
                mal.append(f"'{t}' ({o}) en {ly} sin espejar")
            if ly.startswith("F.") and d.IsMirrored():
                mal.append(f"'{t}' ({o}) en {ly} espejado")
            if d.GetTextHeight() / MM < 0.8:
                mal.append(f"'{t}' ({o}) alto {mm(d.GetTextHeight())} < 0.8")
        C("ERROR" if mal else "OK", "Textos", f"{mal or 'espejado y tamaños correctos'}")
        sin_ref = sorted(r for r, fp in fps.items() if not r.startswith("H") and not (doble and r.startswith("JW")) and not (
            fp.Reference().IsVisible() and L(fp.Reference().GetLayer()) in ("F.Silkscreen", "F.Fab")))
        C("AVISO" if sin_ref else "OK", "Textos", f"huellas sin referencia visible en el armado: {sin_ref or 'ninguna'}")

        # 7. etiquetas de pines (cobre y serigrafía) contra el pad más cercano
        def candidatos(ref, pad, net, hop=True):
            fn = sch_pin.get((ref, pad), ("", ""))[1]
            c = {pad, fn, net, net.split("/")[-1]}
            for n2 in (salto.get(net, ()) if hop else ()):
                c |= {n2, n2.split("/")[-1]}
            return {re.sub(r"[^A-Z0-9+]", "", x.upper()) for x in c if x}
        def coincide(word, cands):
            wn = ALIAS.get(word, word)
            for c in cands:
                cc = c.lstrip("+")
                if wn in (c, cc) or word in (c, cc):
                    return True
                it = iter(cc)  # abreviatura: letras en orden y misma inicial
                if cc and word[0] == cc[0] and all(ch in it for ch in word.lstrip("+")):
                    return True
            return False
        por_ref = collections.defaultdict(list)
        for (r, p), (net, _) in sch_pin.items():
            por_ref[r].append(net)
        salto = collections.defaultdict(set)
        for r, nets in por_ref.items():
            if r.startswith("R") and not r.startswith("RV") and len(nets) == 2 and all(nets):
                salto[nets[0]].add(nets[1]); salto[nets[1]].add(nets[0])
        etiquetas, errores = [], []
        for o, d in textos:
            ly = L(d.GetLayer())
            if o != "placa" or ly not in ("B.Cu", "F.Silkscreen"):
                continue
            if d.GetTextHeight() / MM >= 1.2:
                continue  # títulos de los marcos de cada módulo, no son rótulos de pin
            words = d.GetText().split()
            bb = d.GetBoundingBox()
            cx, cy = bb.GetCenter().x / MM, bb.GetCenter().y / MM
            ang = math.radians(d.GetTextAngleDegrees())
            dx, dy = math.cos(ang), -math.sin(ang)
            if d.IsMirrored():  # se espeja en el marco del texto, antes de rotar
                dx, dy = -dx, -dy
            ext = abs(bb.GetWidth() / MM * dx) + abs(bb.GetHeight() / MM * dy)
            txt, pos = d.GetText(), 0
            for wd in words:
                i = txt.index(wd, pos); pos = i + len(wd)
                f = (i + len(wd) / 2) / len(txt) - 0.5
                wx, wy = cx + dx * ext * f, cy + dy * ext * f
                best = min(pads, key=lambda p: (p["x"] - wx) ** 2 + (p["y"] - wy) ** 2)
                dist = math.hypot(best["x"] - wx, best["y"] - wy)
                if dist > 4.5:
                    continue  # no es etiqueta de pin (título, nombre de net suelto)
                wn = re.sub(r"[^A-Z0-9+]", "", wd.upper())
                if not wn or not any(coincide(wn, candidatos(q["ref"], q["pad"], q["net"], hop=False))
                                     for q in pads if q["ref"] == best["ref"]):
                    continue  # etiqueta de función ("FRENO", "BC557"), no nombra un pin de esa pieza
                ok = coincide(wn, candidatos(best["ref"], best["pad"], best["net"]))
                lin = f"{ly} '{wd}' -> {best['ref']}.{best['pad']} ({best['net'] or 'sin net'}) {'OK' if ok else 'NO COINCIDE'}"
                etiquetas.append(lin)
                if not ok:
                    errores.append(lin)
        C("ERROR" if errores else "OK", "Etiquetas de pines",
          f"{len(etiquetas)} palabras revisadas; no coinciden: {errores or 'ninguna'}")

        # 8. pin 1 distinguible en componentes polarizados
        pol = re.compile(r"^(U|SH|J(?!W)|D|Q|MD|DS|C6|JP|RV)")  # JW = puentes de alambre, sin polaridad
        sinpin1 = []
        for r, fp in sorted(fps.items()):
            ps = list(fp.Pads())
            if not pol.match(r) or len(ps) < 2 or "Potentiometer" in fp.GetFPID().GetUniStringLibItemName():
                continue
            p1 = [p for p in ps if p.GetNumber() in ("1", "A1")] or ps[:1]
            if all(p.GetShape() == p1[0].GetShape() for p in ps):
                sinpin1.append(r)
        C("AVISO" if sinpin1 else "OK", "Pin 1", f"polarizados sin pad 1 distinto: {sinpin1 or 'ninguno'}")

        # 9. salidas de fabricación al día: el gerber de cobre y F.Silkscreen recién
        #    exportado tiene que tener el mismo dibujo que el del repo (regen_fab.py
        #    genera los PDF de plancha en el mismo paso).
        if True:
            gdir = os.path.join(tmp, "g")
            run([CLI, "pcb", "export", "gerbers", "-l", "F.Cu,B.Cu,F.Silkscreen" if doble else "B.Cu,F.Silkscreen", "-o", gdir + os.sep, pcb_path])
            def dibujo(path):
                if not os.path.exists(path):
                    return None
                return [l for l in open(path, encoding="utf8", errors="ignore").read().splitlines()
                        if not l.startswith(("G04", "%TF", "%TA", "%TO", "%TD"))]
            viejas = [f for f in (["TPOMovil-F_Cu.gtl"] if doble else []) + ["TPOMovil-B_Cu.gbl", "TPOMovil-F_Silkscreen.gto"]
                      if dibujo(os.path.join(gdir, f)) != dibujo(os.path.join(prj, "fab", "gerber", f))]
            pdf = os.path.join(prj, "fab", "plancha", "TPOMovil-cobre-1a1.pdf")
            if os.environ.get("EVAL_PY") and os.path.exists(pdf):
                r_ = run([os.environ["EVAL_PY"], os.path.join(ROOT, "analysis", "evaluacion", "comparar_pdf.py"), pcb_path, pdf])
                dif = r_.stdout.strip()
                try:
                    if float(dif) > 0.05:
                        viejas.append(f"TPOMovil-cobre-1a1.pdf ({dif} % de píxeles distintos)")
                except ValueError:
                    viejas.append(f"no se pudo comparar el PDF: {r_.stderr.strip()[-200:]}")
            C("AVISO" if viejas else "OK", "Salidas",
              f"gerbers que no coinciden con la placa (regenerar con regen_fab.py): {viejas or 'ninguno'}")

        bb = b.GetBoardEdgesBoundingBox()
        C("INFO", "Borde", f"Edge.Cuts x {mm(bb.GetX())}..{mm(bb.GetRight())}, y {mm(bb.GetY())}..{mm(bb.GetBottom())} "
          f"({mm(bb.GetWidth())} x {mm(bb.GetHeight())} mm)")

        # MCU: tabla compacta para paridad-pines
        with open(W("mcu.csv"), "w", newline="", encoding="utf8") as f:
            w = csv.writer(f); w.writerow(["pin", "funcion", "net"])
            for (r, p), (net, fn) in sorted(sch_pin.items(), key=lambda k: (k[0][0], int(k[0][1]) if k[0][1].isdigit() else 0)):
                if r == "MD1":
                    w.writerow([p, fn, net])

    # ---------- checks.md, hashes, tamaños ----------
    orden = {"ERROR": 0, "AVISO": 1, "OK": 2, "INFO": 3}
    md = [f"# Comprobaciones deterministas ({a.rev or 'árbol actual'})", "",
          f"Resumen: {sum(c[0]=='ERROR' for c in checks)} ERROR, {sum(c[0]=='AVISO' for c in checks)} AVISO", ""]
    md += [f"- **{n}** [{t}] {x}" for n, t, x in sorted(checks, key=lambda c: orden[c[0]])]
    md += ["", "## Etiquetas de pines (detalle)"] + [f"- {e}" for e in etiquetas]
    open(W("checks.md"), "w", encoding="utf8").write("\n".join(md) + "\n")

    h = {}
    for ag, files in AGENTES.items():
        s = hashlib.sha256()
        # solo las tablas propias y la definición del agente: checks.md y contexto.md
        # cambian con cualquier cosa y harían relanzar a todos
        for fn in [f for f in files if f != "checks.md"] + [os.path.join(ROOT, ".claude", "agents", f"pcb-{ag}.md")]:
            p = os.path.normpath(W(fn))
            if os.path.exists(p):
                s.update(open(p, "rb").read())
        h[ag] = s.hexdigest()[:16]
    json.dump(h, open(W("hashes.json"), "w"), indent=1)

    crudo = sum(os.path.getsize(os.path.join(ROOT, "TPOMovil", f)) for f in os.listdir(os.path.join(ROOT, "TPOMovil"))
                if f.endswith((".kicad_pcb", ".kicad_sch")))
    tabla = {f: os.path.getsize(W(f)) for f in sorted(os.listdir(out_dir)) if f.endswith((".csv", ".txt", ".md"))}
    tabla.pop("tamanos.txt", None)
    lines = [f"crudo (.kicad_pcb + .kicad_sch): {crudo} bytes"] + [f"{f}: {s}" for f, s in tabla.items()]
    lines.append(f"total tablas: {sum(tabla.values())} bytes ({100*sum(tabla.values())/crudo:.1f} % del crudo)")
    for ag, files in AGENTES.items():
        n = sum(tabla.get(f, 0) for f in files)
        lines.append(f"entrada de {ag}: {n} bytes ({100*n/crudo:.1f} %)")
    open(W("tamanos.txt"), "w", encoding="utf8").write("\n".join(lines) + "\n")
    print(open(W("checks.md"), encoding="utf8").read().split("## Etiquetas")[0])
    print(lines[-6:])


if __name__ == "__main__":
    main()
