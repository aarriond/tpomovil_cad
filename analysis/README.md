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

Requirements: KiCad 10 in `C:\Program Files\KiCad\10.0` (or set `KICAD_BIN`). The evaluation's PDF comparison (`evaluacion/comparar_pdf.py`) also needs `pip install pymupdf`.

Why it exists: before 2026-11-12 the copper PDF had been plotted from an out-of-date pour fill and lost a GND area (RV3's ground floated). Regenerating everything from the board in one step prevents that.

The old routing scripts for the single-sided layout (build_board / route / apply_routes) no longer exist. Any rerouting is now done by hand in KiCad, followed by this script.

## `evaluacion/`: evaluación del PCB con subagentes

Skill `/evaluar-pcb` (en `.claude/skills/`). Etapa 0 sin modelo:

```
python analysis/evaluacion/extraer_pcb.py              # árbol actual
python analysis/evaluacion/extraer_pcb.py --rev <sha>  # un commit viejo
```

Deja en `analysis/out/<actual|sha>/` (ignorado por git) tablas compactas (~5 % del tamaño de los `.kicad_*`) y `checks.md` con las comprobaciones deterministas: ERC/DRC agrupados, paridad pin a pin, simple faz, anchos, anillos, relleno de GND guardado contra recalculado, espejado y tamaño de textos, etiquetas de pines contra el pad más cercano, pin 1, y salidas (gerbers y PDF de cobre) contra la placa. Los 4 subagentes (`.claude/agents/pcb-*.md`) leen solo esas tablas más `evaluacion/contexto.md`; sus resultados se guardan en `analysis/out/cache/` por hash de entrada.

- `comparar_pdf.py`: compara el PDF de planchado con uno recién generado (lo usa el extractor).
- `agregar_serigrafia.py`: ubica etiquetas de armado en un lugar libre (sin pads, textos, cuerpos ni pistas en B.Cu). Se puede volver a correr; no duplica.

Validación: `--rev e443ac2^` tiene que marcar las etiquetas invertidas de U1/SH1/U4 y el PDF de cobre desactualizado.
