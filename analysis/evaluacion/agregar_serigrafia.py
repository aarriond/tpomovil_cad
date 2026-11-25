"""Agrega etiquetas de armado al PCB buscando un lugar libre cerca de cada pieza.

    "C:\\Program Files\\KiCad\\9.0\\bin\\python.exe" analysis/evaluacion/agregar_serigrafia.py

Las etiquetas están en ETIQUETAS. Una etiqueta que ya existe (mismo texto y capa
a menos de 10 mm del destino) no se vuelve a agregar, así que se puede correr
de nuevo. Evita: pads, textos visibles de la misma capa, cuerpos (courtyard) de
otras piezas, el borde y, en B.Cu, las pistas de otras nets.
Después hay que correr regen_fab.py (rellena el GND y regenera las salidas).
"""
import math, os, sys
import pcbnew

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PCB = os.path.join(ROOT, "TPOMovil", "TPOMovil.kicad_pcb")
MM = 1e6
# (texto, capa, ref, pad o None, distancia máx. en mm[, desplazamiento fijo dx,dy desde el pad])
ETIQUETAS = [
    ("FRENO", "F.Silkscreen", "RV1", None, 9),
    ("FRENO", "B.Cu", "RV1", None, 9),
    ("ACEL", "F.Silkscreen", "RV2", None, 9),
    ("5V MAX", "F.Silkscreen", "J1", None, 10),
    ("JP1 SACAR CON USB", "F.Silkscreen", "JP1", None, 0, (-5.6, -2.4, 90)),  # columna propia, no alineada con "U3"
    ("1", "F.Silkscreen", "MD1", "1", 2.6),
    ("K", "F.Silkscreen", "D1", "1", 0, (-2.6, 0)),  # pin 1 = K (orden K-R-G-B), a la izquierda, afuera del cuerpo
    ("K", "F.Silkscreen", "D2", "1", 0, (-2.6, 0)),  # pin 1 = K (orden K-R-G-B), a la izquierda, afuera del cuerpo
    ("K", "F.Silkscreen", "D3", "1", 0, (-2.6, 0)),  # pin 1 = K (orden K-R-G-B), a la izquierda, afuera del cuerpo
    ("K", "F.Silkscreen", "D4", "1", 0, (-2.6, 0)),  # pin 1 = K (orden K-R-G-B), a la izquierda, afuera del cuerpo
    ("BC557", "F.Silkscreen", "Q6", None, 6),
    ("BC557", "F.Silkscreen", "Q9", None, 6),
    ("BC557", "F.Silkscreen", "Q10", None, 6),
    ("MCP1700", "F.Silkscreen", "U3", None, 7),
    ("FALLA", "F.Silkscreen", "SW1", None, 8),
    ("SUBIR", "F.Silkscreen", "SW2", None, 8),
    ("BAJAR", "F.Silkscreen", "SW3", None, 8),
    ("CONTRASTE", "F.Silkscreen", "RV3", None, 9),
    ("1", "F.Silkscreen", "DS1", "1", 2.6),
    ("USB", "F.Silkscreen", "MD1", "20", 0, (3.6, -7.62, 90)),  # CN2 de la BRK: extremo de los pines 20/21 (UM11181 fig. 2 y 3)
    ("STATE", "F.Silkscreen", "U2", "1", 0, (-3.4, 0)),  # HC-05: STATE RXD TXD GND VCC EN
    ("EN", "F.Silkscreen", "U2", "6", 0, (-2.4, 0)),
    # evaluación del 24/11/2026 (ARM-1..ARM-5)
    ("16", "F.Silkscreen", "DS1", "16", 2.6),
    ("1", "B.Cu", "DS1", "1", 3.5),
    ("16", "B.Cu", "DS1", "16", 3.5),
    ("GND", "F.Silkscreen", "U3", "1", 3.5),  # MCP1700: 1 GND, 2 VI, 3 VO
    ("VI", "F.Silkscreen", "U3", "2", 3.5),
    ("VO", "F.Silkscreen", "U3", "3", 3.5),
    ("GND", "B.Cu", "U3", "1", 6),  # en B.Cu solo entra GND (marca el extremo del pin 1)
    ("CONTRASTE", "B.Cu", "RV3", None, 9),
    ("USB: SACAR JP1", "B.Cu", "MD1", "20", 12),  # junto al USB de la BRK; al lado de JP1 no entra en B.Cu
    ("5V MAX", "B.Cu", "J1", None, 10),
    ("1", "B.Cu", "MD1", "1", 3),
    ("FALLA", "B.Cu", "SW1", None, 8),
    ("SUBIR", "B.Cu", "SW2", None, 8),
    ("BAJAR", "B.Cu", "SW3", "1", 0, (3.25, 2.25)),  # entre las pistas de SW3; afuera cortaba el relleno de GND
]
# Pedales (JST): 1 = +3V3, 2 = cursor, 3 = GND. En B.Cu solo entran algunas (las pistas ocupan el resto)
for _rv in ("RV1", "RV2"):
    ETIQUETAS += [("3V3", "F.Silkscreen", _rv, "1", 3.5), ("S", "F.Silkscreen", _rv, "2", 3.5),
                  ("G", "F.Silkscreen", _rv, "3", 3.5), ("G", "B.Cu", _rv, "3", 3.5)]
ETIQUETAS += [("3V3", "B.Cu", "RV2", "1", 3.5)]
# TO-92: 2N5551 E-B-C (pad 1 a GND), BC557 C-B-E. Solo los extremos: la "B" del medio cae sobre el cuerpo
for _q, _orden in [(q, "EBC") for q in ("Q1", "Q2", "Q3", "Q4", "Q5", "Q7", "Q8")] + \
                  [(q, "CBE") for q in ("Q6", "Q9", "Q10")]:
    ETIQUETAS += [(_orden[0], "F.Silkscreen", _q, "1", 3), (_orden[2], "F.Silkscreen", _q, "3", 3)]
OCULTAR_REF = ["H1", "H2", "H3", "H4"]  # referencias sobre el borde, no aportan al armado


def rect(bb, m=0.0):
    return (bb.GetX() / MM - m, bb.GetY() / MM - m, bb.GetRight() / MM + m, bb.GetBottom() / MM + m)


def cruza(a, b):
    return not (a[2] < b[0] or b[2] < a[0] or a[3] < b[1] or b[3] < a[1])


def seg_toca_rect(x1, y1, x2, y2, r):
    """Liang-Barsky: ¿el segmento entra al rectángulo r?"""
    dx, dy = x2 - x1, y2 - y1
    t0, t1 = 0.0, 1.0
    for p, q in ((-dx, x1 - r[0]), (dx, r[2] - x1), (-dy, y1 - r[1]), (dy, r[3] - y1)):
        if p == 0:
            if q < 0:
                return False
        else:
            t = q / p
            if p < 0:
                t0 = max(t0, t)
            else:
                t1 = min(t1, t)
            if t0 > t1:
                return False
    return True


def main():
    b = pcbnew.LoadBoard(PCB)
    lid = {b.GetLayerName(l): l for l in range(pcbnew.PCB_LAYER_ID_COUNT)}
    fps = {f.GetReference(): f for f in b.GetFootprints()}
    edge = rect(b.GetBoardEdgesBoundingBox(), -1.0)

    for r in OCULTAR_REF:
        if r in fps:
            fps[r].Reference().SetVisible(False)

    def textos(capa):
        out = [d for d in b.GetDrawings() if d.GetClass() == "PCB_TEXT" and b.GetLayerName(d.GetLayer()) == capa]
        for f in fps.values():
            for t in [f.Reference(), f.Value()] + [g for g in f.GraphicalItems() if g.GetClass() == "PCB_TEXT"]:
                if t.IsVisible() and b.GetLayerName(t.GetLayer()) == capa:
                    out.append(t)
        return out

    pads = [(p, f.GetReference()) for f in fps.values() for p in f.Pads()]
    pistas = [t for t in b.GetTracks() if t.GetClass() == "PCB_TRACK" and t.GetLayer() == pcbnew.B_Cu]
    for f in fps.values():
        f.BuildCourtyardCaches()
    cuerpos = {r: rect(f.GetCourtyard(pcbnew.F_CrtYd).BBox()) for r, f in fps.items()
               if f.GetCourtyard(pcbnew.F_CrtYd).OutlineCount()}

    for texto, capa, ref, pad, dmax, *fijo in ETIQUETAS:
        f = fps[ref]
        if pad:
            c = [p for p in f.Pads() if p.GetNumber() == pad][0].GetPosition()
        else:
            c = f.GetPosition()
        cx, cy = c.x / MM, c.y / MM
        if any(t.GetText() == texto and math.hypot(t.GetPosition().x / MM - cx, t.GetPosition().y / MM - cy) < 10
               for t in textos(capa)):
            print(f"ya existe: {texto} {capa} {ref}")
            continue
        t = pcbnew.PCB_TEXT(b)
        t.SetText(texto)
        t.SetLayer(lid[capa])
        cu = capa == "B.Cu"
        h = 1.0 if cu else 0.8
        t.SetTextSize(pcbnew.VECTOR2I(int(h * MM), int(h * MM)))
        t.SetTextThickness(int((0.2 if cu else 0.15) * MM))
        t.SetMirrored(cu)
        if fijo:
            if len(fijo[0]) > 2:
                t.SetTextAngleDegrees(fijo[0][2])
            t.SetPosition(pcbnew.VECTOR2I(int((cx + fijo[0][0]) * MM), int((cy + fijo[0][1]) * MM)))
            b.Add(t)
            print(f"{texto:14} {capa:13} {ref:4} -> fijo {cx + fijo[0][0]:.2f},{cy + fijo[0][1]:.2f}")
            continue
        ocupados = [rect(x.GetBoundingBox(), 0.25) for x in textos(capa)]
        best = None
        paso = 0.25
        for ang in (0, 90):
          t.SetTextAngleDegrees(ang)
          for ring in range(1, int(dmax / paso) + 1):
              rr = ring * paso
              n = max(8, int(2 * math.pi * rr / paso))
              for k in range(n):
                  a = 2 * math.pi * k / n
                  x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
                  t.SetPosition(pcbnew.VECTOR2I(int(x * MM), int(y * MM)))
                  r_ = rect(t.GetBoundingBox())
                  if not (edge[0] <= r_[0] and r_[2] <= edge[2] and edge[1] <= r_[1] and r_[3] <= edge[3]):
                      continue
                  m = 0.65 if cu else 0.3
                  if any(cruza(r_, rect(p.GetBoundingBox(), m)) for p, _ in pads):
                      continue
                  # sin ambigüedad: el pad más cercano es de esta pieza (y es el pad pedido)
                  cerca = min(pads, key=lambda q: (q[0].GetPosition().x / MM - x) ** 2 + (q[0].GetPosition().y / MM - y) ** 2)
                  if cerca[1] != ref or (pad and cerca[0].GetNumber() != pad):
                      continue
                  if any(cruza(r_, o) for o in ocupados):
                      continue
                  if any(cruza(r_, bb) for rf, bb in cuerpos.items() if rf != ref or not pad):
                      continue
                  if cu and any(seg_toca_rect(s.GetStart().x / MM, s.GetStart().y / MM, s.GetEnd().x / MM,
                                              s.GetEnd().y / MM, (r_[0] - s.GetWidth() / MM / 2 - 0.6, r_[1] - s.GetWidth() / MM / 2 - 0.6,
                                                                  r_[2] + s.GetWidth() / MM / 2 + 0.6, r_[3] + s.GetWidth() / MM / 2 + 0.6))
                                for s in pistas):
                      continue
                  best = (x, y)
                  break
              if best:
                  break
          if best:
              break
        if not best:
            print(f"SIN LUGAR: {texto} {capa} {ref}")
            continue
        t.SetPosition(pcbnew.VECTOR2I(int(best[0] * MM), int(best[1] * MM)))
        b.Add(t)
        print(f"{texto:14} {capa:13} {ref:4} -> {best[0]:.2f},{best[1]:.2f}")
    pcbnew.SaveBoard(PCB, b)


if __name__ == "__main__":
    main()
