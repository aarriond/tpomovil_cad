"""Compara el PDF de planchado del repo con uno recién generado desde la placa.

    python analysis/evaluacion/comparar_pdf.py <board.kicad_pcb> <TPOMovil-cobre-1a1.pdf>

Imprime el porcentaje de píxeles distintos (a 50 dpi). Lo usa extraer_pcb.py;
necesita el Python normal con pymupdf (el de KiCad no lo trae).
"""
import os, re, shutil, subprocess, sys, tempfile

sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "helpers"))
import pymupdf
import regen_fab as rf


def raster(path):
    pix = pymupdf.open(path)[0].get_pixmap(dpi=50, colorspace=pymupdf.csGRAY)
    return pix.samples


def main(pcb, pdf):
    with tempfile.TemporaryDirectory() as tmp:
        a3 = os.path.join(tmp, "board.kicad_pcb")
        txt = open(pcb, encoding="utf8").read()
        open(a3, "w", encoding="utf8").write(re.sub(r'\(paper "[^"]*"\)', '(paper "A3")', txt, count=1))
        pro = os.path.join(os.path.dirname(pcb), "TPOMovil.kicad_pro")
        if os.path.exists(pro):
            shutil.copy(pro, os.path.join(tmp, "board.kicad_pro"))
        raw, nuevo = os.path.join(tmp, "a3.pdf"), os.path.join(tmp, "nuevo.pdf")
        subprocess.run([rf.CLI, "pcb", "export", "pdf", "-l", "B.Cu,Edge.Cuts", "--black-and-white",
                        "--drill-shape-opt", "1", "--mode-single", "-o", raw, a3], capture_output=True, check=True)
        rf.a3_to_a4(raw, nuevo)
        x, y = raster(nuevo), raster(pdf)
        if len(x) != len(y):
            print("100.0")
            return
        print(f"{100 * sum(1 for i in range(len(x)) if abs(x[i] - y[i]) > 64) / len(x):.3f}")


if __name__ == "__main__":
    main(*sys.argv[1:3])
