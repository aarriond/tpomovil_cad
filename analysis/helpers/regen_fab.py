"""Regenerate every TPOMovil fabrication output from the KiCad sources.

Run it from the repository root with the normal Python, after any change
to the PCB or the schematic:

    python analysis/helpers/regen_fab.py            # everything except the drill file
    python analysis/helpers/regen_fab.py --drill    # also the drill file + map
    python analysis/helpers/regen_fab.py --no-refill
    python analysis/helpers/regen_fab.py --step     # also the 3D model (when references or parts change)

Steps:
  1. Refill the GND pour (KiCad's bundled Python + pcbnew) and save the board.
     A stale fill once dropped a GND area from the print PDF (RV3 floated).
  2. ERC and DRC (with schematic parity). Stops if anything is reported.
  3. TPOMovil/TPOMovil.pdf                       schematic, all sheets
  4. TPOMovil/fab/plancha/TPOMovil-cobre-1a1.pdf  B.Cu + Edge.Cuts, B&W, 1:1, not mirrored,
                                                  small drill dots (what gets ironed)
     TPOMovil/fab/plancha/TPOMovil-armado.pdf     F.Cu + F.Silkscreen + F.Fab + Edge.Cuts,
                                                  colour, no values (assembly guide)
     The board reaches y = 230 mm, so it is plotted on an A3 copy and moved
     onto an A4 page by SHIFT_MM (the offset the original PDFs used).
  5. TPOMovil/fab/gerber/  F.Cu, B.Cu, F.Silkscreen, Edge.Cuts (Protel extensions).
     The drill file only changes with --drill (otherwise only its date would).

Needs: KiCad 9 (set KICAD_BIN if it is not in the default folder) and PyMuPDF
(pip install pymupdf) for the A3 -> A4 step.
"""
import argparse
import os
import re
import shutil
import subprocess
import sys
import tempfile

import pymupdf

KICAD_BIN = os.environ.get("KICAD_BIN", r"C:\Program Files\KiCad\9.0\bin")
CLI = os.path.join(KICAD_BIN, "kicad-cli.exe")
KPY = os.path.join(KICAD_BIN, "python.exe")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PRJ = os.path.join(ROOT, "TPOMovil")
PCB = os.path.join(PRJ, "TPOMovil.kicad_pcb")
SCH = os.path.join(PRJ, "TPOMovil.kicad_sch")
PLANCHA = os.path.join(PRJ, "fab", "plancha")
GERBER = os.path.join(PRJ, "fab", "gerber")

SHIFT_MM = (-42.164, -59.944)  # A3 plot -> A4 page, same placement as the original PDFs
A4_MM = (297.0, 210.0)

REFILL = (
    "import pcbnew,sys\n"
    "b=pcbnew.LoadBoard(sys.argv[1])\n"
    "pcbnew.ZONE_FILLER(b).Fill(b.Zones())\n"
    "pcbnew.SaveBoard(sys.argv[1],b)\n"
)


def run(cmd):
    print("  $", " ".join(os.path.basename(c) if i == 0 else c for i, c in enumerate(cmd)))
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"failed ({r.returncode}):\n{r.stdout}\n{r.stderr}")
    return r.stdout


def check_report(out, what):
    bad = [l for l in out.splitlines() if l.startswith("Found ") and not l.startswith("Found 0 ")]
    if bad:
        sys.exit(f"{what} is not clean:\n  " + "\n  ".join(bad) + "\nFix it before regenerating the outputs.")
    print(f"  {what}: clean")


DATE_LINE = re.compile(r"CreationDate|^G04 Created by KiCad|^; DRILL file .* date")


def restore_if_only_dates(folder):
    """git-restore gerber/drill files whose only change is the generation date."""
    out = subprocess.run(["git", "-C", ROOT, "diff", "--name-only", "--", folder],
                         capture_output=True, text=True).stdout.split()
    for rel in out:
        diff = subprocess.run(["git", "-C", ROOT, "diff", "-U0", "--", rel],
                              capture_output=True, text=True).stdout.splitlines()
        changed = [l[1:] for l in diff if l[:1] in "+-" and not l.startswith(("+++", "---"))]
        if changed and all(DATE_LINE.search(l) for l in changed):
            subprocess.run(["git", "-C", ROOT, "checkout", "--", rel], check=True)
            print(f"  unchanged (only the date): {rel}")


def a3_to_a4(src, dst):
    mm = 72 / 25.4
    dx, dy = SHIFT_MM[0] * mm, SHIFT_MM[1] * mm
    a = pymupdf.open(src)
    w, h = a[0].rect.width, a[0].rect.height
    out = pymupdf.open()
    page = out.new_page(width=A4_MM[0] * mm, height=A4_MM[1] * mm)
    page.show_pdf_page(pymupdf.Rect(dx, dy, dx + w, dy + h), a, 0)
    out.save(dst, garbage=3, deflate=True)


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--drill", action="store_true", help="also regenerate the drill file and map")
    ap.add_argument("--no-refill", action="store_true", help="skip refilling the GND pour")
    ap.add_argument("--step", action="store_true", help="also regenerate the 3D model TPOMovil.step (slow)")
    args = ap.parse_args()

    for exe in (CLI, KPY):
        if not os.path.exists(exe):
            sys.exit(f"not found: {exe} (set KICAD_BIN)")

    with tempfile.TemporaryDirectory() as tmp:
        if not args.no_refill:
            print("1. Refill GND pour")
            script = os.path.join(tmp, "refill.py")
            open(script, "w").write(REFILL)
            run([KPY, script, PCB])

        print("2. ERC / DRC")
        check_report(run([CLI, "sch", "erc", "-o", os.path.join(tmp, "erc.rpt"), SCH]), "ERC")
        check_report(run([CLI, "pcb", "drc", "--schematic-parity", "--severity-all",
                          "-o", os.path.join(tmp, "drc.rpt"), PCB]), "DRC")

        print("3. Schematic PDF")
        run([CLI, "sch", "export", "pdf", "-o", os.path.join(PRJ, "TPOMovil.pdf"), SCH])

        print("4. Plancha PDFs")
        a3 = os.path.join(tmp, "board.kicad_pcb")
        txt = open(PCB, encoding="utf8").read()
        open(a3, "w", encoding="utf8").write(re.sub(r'\(paper "[^"]*"\)', '(paper "A3")', txt, count=1))
        shutil.copy(os.path.join(PRJ, "TPOMovil.kicad_pro"), os.path.join(tmp, "board.kicad_pro"))
        plots = {
            "TPOMovil-cobre-1a1.pdf": ["-l", "B.Cu,Edge.Cuts", "--black-and-white", "--drill-shape-opt", "1"],
            "TPOMovil-armado.pdf": ["-l", "F.Cu,F.Silkscreen,F.Fab,Edge.Cuts", "--exclude-value",
                                    "--drill-shape-opt", "2"],
        }
        for name, opts in plots.items():
            raw = os.path.join(tmp, "a3-" + name)
            run([CLI, "pcb", "export", "pdf", *opts, "--mode-single", "-o", raw, a3])
            a3_to_a4(raw, os.path.join(PLANCHA, name))

        print("5. Gerbers")
        run([CLI, "pcb", "export", "gerbers", "-l", "F.Cu,B.Cu,F.Silkscreen,Edge.Cuts",
             "-o", GERBER + os.sep, PCB])
        if args.drill:
            run([CLI, "pcb", "export", "drill", "--generate-map", "--map-format", "pdf",
                 "-o", GERBER + os.sep, PCB])
        restore_if_only_dates(GERBER)

        if args.step:
            print("6. 3D model")
            run([CLI, "pcb", "export", "step", "--force", "--subst-models",
                 "-o", os.path.join(PRJ, "TPOMovil.step"), PCB])

    print("Done. Check `git diff --stat` and look at the PDFs before committing.")


if __name__ == "__main__":
    main()
