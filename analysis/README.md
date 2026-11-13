# analysis/

Tools for checking the design and regenerating the fabrication outputs.

## `helpers/regen_fab.py`

After **any** change to the PCB or the schematic, run this from the repository root:

```
python analysis/helpers/regen_fab.py
```

It refills the GND pour and runs ERC and DRC; it stops if either reports anything. It then rewrites:

- `TPOMovil/TPOMovil.pdf`: the schematic
- `TPOMovil/fab/plancha/TPOMovil-cobre-1a1.pdf`: the 1:1 copper print for the iron transfer
- `TPOMovil/fab/plancha/TPOMovil-armado.pdf`: the assembly guide
- `TPOMovil/fab/gerber/*`: F.Cu, B.Cu, F.Silkscreen, Edge.Cuts (add `--drill` for the drill file)

Requirements: KiCad 9 in `C:\Program Files\KiCad\9.0` (or set `KICAD_BIN`) and `pip install pymupdf`.

Why it exists: before 2026-11-12 the copper PDF had been plotted from an out-of-date pour fill and lost a GND area (RV3's ground floated). Regenerating everything from the board in one step prevents that.

The old routing scripts for the single-sided layout (build_board / route / apply_routes) no longer exist. Any rerouting is now done by hand in KiCad, followed by this script.
