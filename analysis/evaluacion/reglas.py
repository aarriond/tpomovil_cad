"""Tipo de placa y límites que usa extraer_pcb.py. Sin pcbnew, para poder testearlo."""
import json
import os

ANILLO_PLANCHA = 0.35  # mm, anillo mínimo práctico con plancha y perforado a mano
ANILLO_FABRICA = 0.15  # mm, anillo mínimo de vía en fábrica


def es_doble_faz(prj):
    """La placa de fábrica entrega máscara de F.Cu; la de plancha no."""
    return os.path.exists(os.path.join(prj, "fab", "gerber", "TPOMovil-F_Mask.gts"))


def anchos_de_clase(prj):
    """(alimentación, señal) en mm, de las clases Power y Default del .kicad_pro."""
    with open(os.path.join(prj, "TPOMovil.kicad_pro"), encoding="utf8") as f:
        clases = json.load(f).get("net_settings", {}).get("classes", [])
    w = {c["name"]: c["track_width"] for c in clases if "track_width" in c}
    return w.get("Power", 1.0), w.get("Default", 0.6)


def anillo_min_via(doble):
    return ANILLO_FABRICA if doble else ANILLO_PLANCHA


def medidas_en_placa(w, h, grados):
    """Ancho (x) y alto (y) del pad en ejes de la placa: KiCad los da en los del pad."""
    return (h, w) if round(grados / 90) % 2 else (w, h)
