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
     Both are plotted straight onto the board's own A4 page (the board sits
     inside it since the move to KiCad 10).
     TPOMovil/fab/plancha/TPOMovil-BOM.csv        parts grouped by value and footprint
                                                  (the assembly PDF has no values)
                                                  plus the EXTRA_BOM rows: parts to buy
                                                  that are not in the schematic (JP1 shunt)
  5. TPOMovil/fab/gerber/  B.Cu, F.Silkscreen, Edge.Cuts (Protel extensions). Single-sided:
     no F.Cu (wire jumpers are board-only footprints, not top copper).
     The drill file only changes with --drill (otherwise only its date would).

Needs: KiCad 10 (set KICAD_BIN if it is not in the default folder).
"""
import argparse
import csv
import json
import os
import re
import subprocess
import sys
import tempfile

KICAD_BIN = os.environ.get("KICAD_BIN", r"C:\Program Files\KiCad\10.0\bin")
CLI = os.path.join(KICAD_BIN, "kicad-cli.exe")
KPY = os.path.join(KICAD_BIN, "python.exe")

ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", ".."))
PRJ = os.path.join(ROOT, "TPOMovil")
PCB = os.path.join(PRJ, "TPOMovil.kicad_pcb")
SCH = os.path.join(PRJ, "TPOMovil.kicad_sch")
PLANCHA = os.path.join(PRJ, "fab", "plancha")
GERBER = os.path.join(PRJ, "fab", "gerber")

# Parts to buy that are not in the schematic: (Cant, Valor, Referencias, Huella).
EXTRA_BOM = [("1", "Jumper (shunt) 2,54 mm", "para JP1", "")]

PLANCHA_PLOTS = {
    "TPOMovil-cobre-1a1.pdf": ["-l", "B.Cu,Edge.Cuts", "--black-and-white", "--drill-shape-opt", "1"],
    "TPOMovil-armado.pdf": ["-l", "F.Cu,F.Silkscreen,F.Fab,Edge.Cuts", "--exclude-value",
                            "--drill-shape-opt", "2"],
}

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


def check_report(path, what):
    """Read a kicad-cli JSON report: the console text is localized, the JSON is not."""
    rep = json.load(open(path, encoding="utf8"))
    items = [v for s in rep.get("sheets", []) for v in s.get("violations", [])]
    for k in ("violations", "unconnected_items", "schematic_parity"):
        items += rep.get(k, [])
    if items:
        bad = sorted({f"{v.get('type')}: {v.get('description')}" for v in items})
        sys.exit(f"{what} is not clean ({len(items)} items):\n  " + "\n  ".join(bad)
                 + "\nFix it before regenerating the outputs.")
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


def plot_plancha(name, dst, pcb=PCB):
    """Plot one of PLANCHA_PLOTS at 1:1 on the board's A4 page."""
    run([CLI, "pcb", "export", "pdf", *PLANCHA_PLOTS[name], "--mode-single", "-o", dst, pcb])


def append_extra_bom(path, rows=EXTRA_BOM):
    """Append the rows the BOM lacks, quoted and line-ended like the rest of the file."""
    with open(path, encoding="utf8", newline="") as f:
        text = f.read()
    present = list(csv.reader(text.splitlines()))
    with open(path, "a", encoding="utf8", newline="") as f:
        w = csv.writer(f, quoting=csv.QUOTE_ALL, lineterminator="\r\n" if "\r\n" in text else "\n")
        w.writerows(r for r in rows if list(r) not in present)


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
        erc, drc = os.path.join(tmp, "erc.json"), os.path.join(tmp, "drc.json")
        run([CLI, "sch", "erc", "--format", "json", "-o", erc, SCH])
        check_report(erc, "ERC")
        run([CLI, "pcb", "drc", "--format", "json", "--schematic-parity", "--severity-all", "-o", drc, PCB])
        check_report(drc, "DRC")

        print("3. Schematic PDF")
        run([CLI, "sch", "export", "pdf", "-o", os.path.join(PRJ, "TPOMovil.pdf"), SCH])

        print("4. Plancha PDFs")
        for name in PLANCHA_PLOTS:
            plot_plancha(name, os.path.join(PLANCHA, name))

        run([CLI, "sch", "export", "bom", "--group-by", "Value,Footprint",
             "--fields", "QUANTITY,Value,Reference,Footprint", "--labels", "Cant,Valor,Referencias,Huella",
             "-o", os.path.join(PLANCHA, "TPOMovil-BOM.csv"), SCH])
        append_extra_bom(os.path.join(PLANCHA, "TPOMovil-BOM.csv"))

        print("5. Gerbers")
        run([CLI, "pcb", "export", "gerbers", "-l", "B.Cu,F.Silkscreen,Edge.Cuts",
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
