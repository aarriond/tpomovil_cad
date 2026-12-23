# TPOMovil — Design Review (schematic + PCB)

**Project:** TPOMovil (KiCad 9, 10 hierarchical sheets, 2-layer PCB 145 × 91 mm)
**Date:** 2026-11-09 — branch `feature/limpieza-cnc`
**Target fabrication:** homemade, CNC isolation milling (unplated holes), university CNC (Aspire + Candle)
**Analyzers run:** `analyze_schematic.py`, `analyze_pcb.py --full --proximity`, `analyze_gerbers.py`, `cross_analysis.py`, `analyze_emc.py`, `analyze_thermal.py` (35 °C ambient), KiCad ERC and DRC (kicad-cli 9.0), plus two review helpers in `analysis/helpers/` (`pcbgeo.py`, `unplated_check.py`). Results: `analysis/2026-11-09_2046/`.

## Update — schematic revision after the review (2026-11-09)

The schematic was revised after this review (branch `feature/pcb-simple-faz`). ERC: 0 violations. The PCB was redone as a **single-sided 180 × 130 mm board for the toner-transfer (iron) method**: all copper on B.Cu plus a GND pour, 15 wire jumpers on the component side, modelled as board-only jumper footprints W1–W15 so there is no top copper (re-laid out on 2026-12-23: modules grouped in labelled silkscreen frames, BRK at the right edge, CNC link in the open centre, 0/90° tracks with arc corners), 0.6 mm signal / 1.0 mm power tracks, 0.5 mm clearance. DRC: 0 violations, 0 unconnected, schematic parity OK. Printing and assembly instructions: `TPOMovil/fab/plancha/LEEME.md`. The PCB findings further below refer to the old 145 × 91 mm two-layer layout.

### Corrections to this review

- **W1 recommendation was wrong.** Using PIO0_31 (header pin 17) for the MCU RX is not possible: on the LPC845-BRK, PIO0_30 (pin 16, LCD_D6) and PIO0_31 are shorted by a 0 Ω resistor, R19 (NXP UM11181 Rev 1.1, section 8.5). The MCU RX now uses **PIO0_11 (pin 24)** instead.
- **W4 is confirmed by NXP** (UM11181 section 6: the VDD header pin is an output; the board "may only be powered via USB"). Resolved the way the university kit does it: **JP1** between the 3.3 V regulator and VDD. **Remove JP1 before plugging the BRK's USB.**

- **W5 accepted as-is:** the LCD stays powered at 5 V with 3.3 V logic, the same as the university kit's circuit (where it works). R/W is tied to GND, so the LCD can never drive 5 V back into the MCU.

### Changes applied

| Change | Detail |
|---|---|
| 3.3 V regulator | LP2985 (SOT-23-5) → **MCP1700-3302E, TO-92** (1 GND, 2 VIN, 3 VOUT; **max 6 V input**). Feeds VDD through JP1 (net `3V3_REG` → `+3V3`). |
| 12 V removed from the board | J1 is now 2-pin (1 = +5 V, 2 = GND). **Motor 12 V goes from the PSU straight to the CNC Shield's own terminal.** GND stays common via the link header. |
| Bluetooth | MCU TX → module RX on PIO0_24 (pin 10, the debug probe only listens there). Module TX → MCU RX on **PIO0_11 (pin 24)**, open-drain input with a 10 kΩ pull-up (R32) to 3.3 V. HC-05 socket (6 pins) order is **STATE-RXD-TXD-GND-VCC-EN** (confirmed with the part 2026-11-19; STATE and EN not connected). Pin 1 = STATE (square pad). The symbol lives in the project library `HC-05.kicad_sym`. |
| Buttons | The old button pull-ups (the R32/R33 of that revision, not today's parts) were removed: MARCHA_UP (PIO0_4) uses the BRK's own 10 kΩ pull-up, MARCHA_DOWN (PIO0_1) and PINT (PIO0_0) use internal pull-ups. |
| LED drivers | R20–R23 2.2 k → 1 k (solid saturation with white, 36 mA). |
| Added | C6 100 µF + C7 100 nF on +5 V at J1; H1–H4 M3 mounting holes. |
| ADC pull-downs | **R37 / R38 100 kΩ** from ADC_ACEL / ADC_FRENO to GND (after the RC filter). An unplugged pedal now reads 0 (idle / no brake) instead of floating; error with the pedal plugged in < 2.5 %. |
| Boot glitch | **R33–R36 10 kΩ** base-to-GND on the four cathode NPNs (Q1, Q2, Q3, Q8). While the MCU is in reset its pins have pull-ups, so the cylinder LEDs could flash; with the pull-down the base stays ≈ 0.4 V. The colour NPNs (Q4/Q5/Q7) don't need it: a LED only lights with its cathode transistor on, and those pins are also pulled by the BRK's own RGB LED. On-time base current drops only 2.6 → 2.5 mA. |
| LCD backlight | R31 270 Ω → **100 Ω** (≈ 15–20 mA instead of 4–7 mA). If the module already has its own backlight resistor and looks too bright, go back to 270 Ω. |
| LED colour pins | LED_R / LED_G / LED_B moved to header pins 29 / 31 / 30 so each bus matches the colour of the BRK's on-board LED on the same pin. |
| Footprints | LPC845-BRK with 1.0 mm holes; RGB LEDs with 1.6 mm pads; CNC link header reordered (5V, G, YS, YD, EN, XS, XD) without 12 V pads; several resistors as 7.62 / 10.16 mm horizontal (may go back to vertical depending on the final PCB approach). |

### MCU pin map (current — use this one in the firmware)

| Header pin | LPC845 pin | Function |
|---|---|---|
| 1 / 2 | PIO0_16 / PIO0_17 | STEP / DIR transmission stepper (shield Y) |
| 3 | PIO0_18 | Drivers enable (shield EN) |
| 4 / 5 | PIO0_19 / PIO0_20 | STEP / DIR engine stepper (shield X) |
| 6 / 7 | PIO0_21 / PIO0_22 | HC-SR04 TRIG / ECHO |
| 8 | PIO0_23 (ADC_3) | Brake pedal (FRENO) |
| 10 | PIO0_24 | UART TX → HC-05 RXD |
| 12–16, 19 | PIO0_26–30, PIO0_8 | LCD RS, E, D4, D5, D6, D7 |
| 20 / 40 | GND / VDD | VDD fed through JP1 (or by the BRK's USB with JP1 removed) |
| 22 | PIO0_9 | EN_C4 |
| 24 | PIO0_11 | UART RX ← HC-05 TXD (open-drain pin, external pull-up R32) |
| 26 / 27 / 28 | PIO0_13 / PIO0_14 / PIO0_15 | EN_C3 / EN_C2 / EN_C1 |
| 29 / 30 / 31 | PIO1_2 / PIO1_1 / PIO1_0 | LED_R / LED_B / LED_G — same colours as the BRK's own RGB LED on those pins (the BRK LED is lit when the pin is low, the cylinder bus when it is high) |
| 33 | PIO0_6 (ADC_1) | Throttle pedal (ACEL) |
| 35 | PIO0_4 | MARCHA_UP (BRK pull-up + USER button in parallel) |
| 38 | PIO0_1 | MARCHA_DOWN (enable internal pull-up) |
| 39 | PIO0_0 | PINT_FALLA (enable internal pull-up) |
| unused | 9/34 reset, 11 VCOM RX, 17 (tied to pin 16 by R19), 18 & 21 (duplicates of 22 & 19), 23, 25 ISP, 32 BRK pot, 36/37 SWD | leave unconnected |

### Notes for purchasing, assembly and firmware

- **C6** 100 µF electrolytic: ≥ 10 V. **C5** 4.7 µF: multilayer ceramic (radial), 5 mm pitch.
- **J1** has no reverse-polarity protection and the MCP1700 is rated 6 V max: mark "+5V / GND" clearly next to the terminal and check the PSU polarity before plugging in.
- **RV1 / RV2** are JST-XH connectors to the external pedal pots (3V3 – wiper – GND), not on-board pots.
- **PINT_FALLA** (PIO0_0): C3 is discharged at power-up, so the pin reads 0 for a few ms. Use a **falling-edge** interrupt (not low level), or enable it after ~20 ms, or every reset will raise a false fault.
- **CNC Shield EN pull-up**: some CNC Shield V3 boards pull EN (D8) up to 5 V. If yours does, header pin 3 (PIO0_18) sees 5 V through that resistor: fine in digital mode with the MCU powered, but don't power the shield while the BRK is unpowered (with JP1 fitted both come up together). Never configure PIO0_18 as analog (ADC_8).
- **PIO0_10** (header pin 23, unused) is true open-drain with no internal pull-up: configure it as an output driven low so it doesn't float.
- **JP1** needs a 2.54 mm jumper shunt in the BOM.
- **R31 100 Ω**: actual backlight current depends on whether the LCD module has its own series resistor (often ~100 Ω). Anything up to ~20 mA is fine.
- **Resistor footprints** are currently mixed (2.54 mm vertical, 7.62 / 10.16 mm horizontal), a leftover of the single-sided layout attempt. Unify them once the PCB approach is chosen (10.16 mm horizontal for single-sided, so resistors can bridge tracks; 7.62 mm or vertical for double-sided).
- **DRV8825**: the 17HS2408 motors are 0.6 A → set **Vref ≈ 0.3 V** on each driver before connecting them. **Done (confirmed 2026-11-12).** Set it again only if a driver is replaced or moved to another socket.
- **Microstepping: 1/16** (200 × 16 = **3200 steps/rev**). On the DRV8825 that is **only the M2 jumper** under each driver; all three jumpers give 1/32 (all three = 1/16 only on an A4988). Firmware: STEP frequency = rpm × 3200 / 60, so 15–150 rpm = 800 Hz – 8 kHz.
- **Pinouts confirmed with the actual parts (2026-11-19):** RGB LEDs **K-R-G-B** (pad 1 = common cathode, square pad; symbol `Device:LED_KRGB`), **HC-05** STATE-RXD-TXD-GND-VCC-EN, HC-SR04 VCC-TRIG-ECHO-GND. The CNC Shield link (SH1) is wired off-board, so it keeps the order that gives straight tracks from the BRK: 5V G YS YD EN XS XD.
- **Copper pin labels** next to U1 (HC-SR04), U2 (HC-05) and SH1 (CNC Shield link) name the module pin on each pad; the square pad is pin 1. Fixed 2026-11-12: the U1 and SH1 labels were in reverse order (VCC was printed next to the GND pad), and U2 now uses the module's own names (STATE RXD TXD GND VCC EN, one label per pad since 2026-11-19).
- **J1 reverse-polarity / overvoltage protection**: decided against (2026-11-12). Check the PSU polarity and never connect the 12 V motor supply to J1.
- **Before 2026-11-12, `TPOMovil-cobre-1a1.pdf` was plotted from an out-of-date ground-pour fill.** A 19 cm² GND area around the LCD was missing, which left RV3 pin 3 (contrast pot GND) unconnected. The current PDF matches the board and the gerbers; discard any older printout.
- **PIO0_8 / PIO0_9 are the LPC845's XTALIN / XTALOUT**, and they carry LCD D7 and EN_C4. **Checked on the board (2026-11-12): the BRK has no crystal fitted**, so both pins are free. Firmware rule: **don't enable XTALIN / XTALOUT in SWM `PINENABLE0`** (they are disabled after reset), and use PIO0_8 / PIO0_9 as plain GPIO.
- **Assembly guide pin names** (`TPOMovil-armado.pdf`, front silkscreen): U1 VCC TRG ECO GND, U2 STATE RXD TXD GND VCC EN, J1 +5V / GND. Mark pin 1 of U1 and U2 by hand before soldering the sockets.
- **Regenerating outputs**: run `python analysis/helpers/regen_fab.py` after any PCB or schematic change (see `analysis/README.md`).
- Power budget: +5 V ≈ 150 mA worst case (a 1 A supply is plenty); +3V3 far below the MCP1700's 250 mA.

### PCB evaluation (2026-11-19)

Run with the `/evaluar-pcb` skill (deterministic checks plus 4 subagents; see `analysis/README.md`). Full report: `analysis/informes/2026-11-19.md`.

- No blockers: ERC/DRC clean, schematic and PCB identical pin by pin, GND fill and fabrication outputs match the board.
- Silkscreen added: FRENO / ACEL on the pedal connectors (FRENO also in copper), "5V MAX" at J1, "JP1 SACAR CON USB", pin 1 of the BRK and the LCD, K (cathode) under each RGB LED, BC557 on Q6/Q9/Q10, MCP1700 on U3, FALLA / SUBIR / BAJAR on the buttons, CONTRASTE on RV3. H1–H4 references hidden.
- Follow-up the same day (requested by the user):
  - Pads enlarged to a 0.5 mm annular ring: DS1 2.0 × 2.8 mm with a 1.0 mm drill, MD1 2.2 × 2.0 mm, RV3 1.8 mm. The modified footprints are in `TPOMovil.pretty`. Two tracks were nudged to keep 0.5 mm clearance: +5 V next to RV3, and +5 V next to U2.
  - U2 is now an HC-05 on a 1×6 socket. Pins 2–5 sit where the HC-06's pins 1–4 were, so the RXD/TXD/GND/VCC routing is unchanged.
  - RGB LEDs are now K-R-G-B: the pad 1 and pad 2 nets were swapped, and the R anode track passes between pads 1 and 3. The silkscreen "K" sits next to the square pad.
  - The BRK's USB (CN2, NXP UM11181 fig. 2/3) is at the pin 20/21 end, which faces right toward the free area, and is marked "USB". Rotating the BRK would have meant rerouting all 40 pins for no gain. The touch pad at the other end overhangs about 16 mm past pin 1, but it clears the low parts because the BRK sits in a socket.

### PCB evaluation (2026-11-24)

Run again with `/evaluar-pcb`. Full report: `analysis/informes/2026-11-24.md`.

- No blockers. The 5 important findings were all about assembly labels, and they are now fixed (commit 95f8462; the netlist is unchanged).
- Assembly guide (front silkscreen):
  - LCD pin 16.
  - GND / VI / VO next to the MCP1700 (U3).
  - E…C on the 2N5551s and C…E on the BC557s, at the two end pins of each transistor.
  - 3V3 / S / G on the FRENO and ACEL pedal connectors.
- Copper (solder side):
  - LCD 1 and 16, and BRK pin 1.
  - GND at U3's pin 1.
  - G on both pedal connectors, and 3V3 on ACEL.
  - CONTRASTE, "5V MAX", and FALLA / SUBIR / BAJAR.
  - "USB: SACAR JP1" next to the BRK's USB end. It does not fit next to JP1 in copper.
- Not applied (minor): R/G/B letters on the LEDs, a few overlapping texts in the assembly guide, and the J1 reference close to the board edge.
- Follow-up on 2026-11-25: the annular ring was widened to 0.5 mm (pad = drill + 1.0 mm) on every remaining footprint. This covers the TO-92s, resistors, capacitors, push buttons, JSTs, JP1 and the U1 socket.
  - Three footprints stop where they would come closer than 0.5 mm to the neighbouring copper:
    - RGB LEDs: 1.65 mm pads, 0.375 mm ring. Pads 2 and 3 are 2.16 mm apart, and the R anode track runs between pads 1 and 3.
    - U2 (HC-05 socket): 1.85 mm pads, 0.425 mm ring.
    - SH1: 1.95 mm pads, 0.475 mm ring.
  - Copies of the modified footprints are in `TPOMovil.pretty`, and the schematic Footprint fields point to `TPOMovil:`. The netlist is unchanged.

### Part renumbering (2026-11-12)

Gaps left by removed parts were closed. The sections above use the new references; the original review below keeps the old ones.

| Old | New | Part |
|---|---|---|
| J4 | J1 | 5 V screw terminal |
| MD2 | MD1 | LPC845-BRK |
| Q11 | Q10 | BC557, red bus |
| R34 | R32 | 10k pull-up, HC-06 TXD |
| R35–R38 | R33–R36 | 10k base pull-downs, cathode NPNs |
| R39 / R40 | R37 / R38 | 100k pull-downs, ACEL / FRENO |
| U4 | U2 | HC-06 socket |
| U5 | U3 | MCP1700 regulator |

The original review follows unchanged.

## Verdict

**The schematic is electrically sound. The PCB is NOT ready for homemade CNC fabrication as currently routed.**

- ERC: 0 violations. DRC: 0 unconnected, 0 schematic/PCB differences, only cosmetic silkscreen warnings.
- No wrong pinout, missing connection or wrong component value was found in the circuit.
- The blocker is specific to home fabrication. Without plated holes, about 40 nets only work if some pads are soldered on the **top** side. Many of those pads sit under connector bodies, sockets or modules, where top-side soldering is impossible ([C1](#c1)).
- For a professional (plated) PCB order, the board is ready after fixing [C2](#c2) and the labels in [W3](#w3).

## Critical Findings

| # | Severity | Issue | Basis |
|---|----------|-------|-------|
| <a id="c1"></a>C1 | CRITICAL (homemade only) | 40 nets rely on top-layer copper landing on through-hole pads. With unplated holes, ~43 of those pads are on parts that cannot be soldered from the top: MD2 socket (16 pins), LCD header DS1 (9), sockets U1/U4 (5), CNC link SH1 (7), J4, RV1/RV2 (JST), RV3. Those connections would be open circuits. | Raw-file verified (`unplated_check.py`: union-find over pads/tracks/vias/pour islands, top and bottom of each pad unlinked) |
| <a id="c2"></a>C2 | CRITICAL | MD2 (LPC845-BRK) uses `DIP-40_W15.24mm_Socket` with **0.8 mm holes**. Standard 2.54 mm pin headers / female header strips have 0.64 mm square pins (0.9 mm diagonal) and need ≥1.0 mm holes. The 15.24 mm (600 mil) row spacing must also be measured on the real board before milling. | Raw-file verified (drill size); row spacing is inference (NXP UM11181 could not be downloaded) |
| <a id="w1"></a>W1 | WARNING | Bluetooth UART is on PIO0_24/PIO0_25. NXP's schematic labels these as the board's TXD/RXD lines, which go to the on-board debug probe's virtual COM port. With USB connected, the probe and the HC-06 can both drive PIO0_25 (output contention, garbled data). | Pin labels from NXP AN14442 Fig. 2; probe drive behaviour is inference |
| <a id="w2"></a>W2 | WARNING | U4 socket order is TXD-RXD-GND-VCC. The two most common 4-pin HC-06 boards read **RXD-TXD**-GND-VCC from one end, so TX/RX would be swapped (MCU TX facing module TX). Fixable in firmware with the LPC845 switch matrix (swap the two pins), no hardware change. | Inference (module MPN unknown); check against your module |
| <a id="w3"></a>W3 | WARNING | J4 screw terminal puts +12 V right next to +5 V with no labels, and a CNC board has **no silkscreen**. Wiring 12 V into the 5 V terminal destroys the LCD, HC-06, HC-SR04 and LP2985 output side. Same issue for every socket orientation (U1, U4, SH1). | Raw-file verified |
| <a id="w4"></a>W4 | WARNING | Two 3.3 V sources: U5 (LP2985) feeds MD2 pin 40 (VDD), and the BRK's own regulator powers the same rail from USB. With USB connected and external 5 V off, the BRK can back-feed the +5 V rail through U5 (LCD, HC-06, HC-SR04, LED drivers). | Inference (LP2985 reverse-current behaviour not checked against its PDF) |
| <a id="w5"></a>W5 | WARNING | LCD DS1 is powered at 5 V and driven with 3.3 V logic. Works on most 1602 modules, but controllers that specify V_IH = 0.7·VDD need 3.5 V, which 3.3 V doesn't reach. | Inference |
| <a id="w6"></a>W6 | WARNING (usability) | DS1 footprint is rotated 180° (header at the bottom). With the board in its drawn orientation the LCD text reads upside down. Confirm this is intended for the enclosure. | Raw-file verified (footprint angle 180°) |

## Component Summary

65 components: 33 resistors, 5 capacitors, 10 BJTs (7 × 2N5551 NPN, 3 × BC557 PNP), 4 RGB LEDs, 3 push buttons, 2 pot connectors (JST XH) + 1 trimmer, 1 regulator (only SMD part), 2 module sockets (HC-SR04, HC-06), LCD 1602, LPC845-BRK, CNC Shield link header, 3-way screw terminal. 85 nets, 4 rails (+12 V, +5 V, +3V3, GND).
Sourcing: 0 / 22 unique parts have manufacturer part numbers (fine for a student build, but limits verification; see Review Limits).

## Power Tree

```
J4 (screw terminal, external supply)
├── +12V ──(1.5 mm track)──► SH1 EXT_V ──► CNC Shield V3 VMOT (2 × DRV8825 + 2 × NEMA17 17HS2408, ~1 A total)
├── +5V  ──┬─► DS1 LCD logic + backlight (R31 270 Ω, ~7 mA)
│          ├─► U1 HC-SR04 (~15 mA)      ├─► U4 HC-06 (8–40 mA)
│          ├─► SH1 5V (shield logic)     ├─► LED colour drivers Q6/Q9/Q11 (≤36 mA, multiplexed)
│          └─► U5 LP2985-3.3 (LDO, SOT-23-5, ON/OFF tied to VIN, BP open, Cin 1 µF, Cout 4.7 µF)
│                 └── +3V3 ──► MD2 pin 40 VDD (LPC845) · RV1/RV2 pots · R32/R33 pull-ups
└── GND (pours on both layers, 69 stitching vias)
```

Budget: +5 V ≈ 120 mA worst case, +3V3 ≈ 20 mA (LP2985 rated 150 mA). U5 dissipation ≈ (5 − 3.3) V × 20 mA ≈ 35 mW. Thermal analyzer: 0 findings. Any 5 V supply ≥ 0.5 A and 12 V ≥ 1.5 A is enough.

## Analyzer Verification

- **Component / net counts:** schematic 65 = PCB 65 footprints; DRC schematic parity 0 differences.
- **LPC845-BRK (MD2) pinout:** all 40 header pins in the custom symbol `LPC845_Custom:LPC845-BRK` match NXP's schematic of the board (AN14442 rev 1.0, Figure 2, "LPC845_BOB"), including the duplicated pins (PIO0_05 on 9/34, PIO0_08 on 19/21, PIO0_09 on 18/22). Pin 20 = GND, pin 40 = VDD. **Datasheet-verified (NXP document).**
- **Transistors:** 2N5551 symbol/footprint pad 1 = E (GND), 2 = B, 3 = C; BC557 pad 1 = C, 2 = B, 3 = E (+5 V). Both match the standard TO-92 pinouts of those part numbers (inference, high confidence — no PDF in this session).
- **RGB LEDs:** pad 1 = R anode (square pad), 2 = common cathode, 3 = G, 4 = B — the most common 5 mm common-cathode order (longest lead = cathode = pad 2). Check your LEDs before soldering. Note: the TPO document in `tpomovil_server` says "pin 4 = common cathode", which contradicts the schematic. The schematic follows the common convention, so the document is probably the one that's wrong.
- **LP2985-3.3 (U5):** 1 VIN, 2 GND, 3 ON/OFF, 4 BP, 5 VOUT — matches the usual TI SOT-23-5 pinout (inference).
- **Modules:** HC-SR04 socket VCC-TRIG-ECHO-GND matches the module (inference). HC-06: see W2. LCD 16-pin standard order (1 VSS … 15 A, 16 K).
- **CNC Shield link:** D2 = X STEP, D3 = Y STEP, D5 = X DIR, D6 = Y DIR, D8 = EN, matching the CNC Shield V3 Arduino mapping and the current firmware (`P0_19/20` motor, `P0_16/17` transmission, `P0_18` enable).

### MCU pin map (use this in the firmware)

| Header pin | LPC845 pin | Net | Function |
|---|---|---|---|
| 1 / 2 | PIO0_16 / PIO0_17 | STEP_/DIR_TRANSMISION | Transmission stepper (shield Y) |
| 3 | PIO0_18 | ENABLE_SHIELD | Drivers enable (shield D8) |
| 4 / 5 | PIO0_19 / PIO0_20 | STEP_/DIR_MOTOR | Engine stepper (shield X) |
| 6 / 7 | PIO0_21 / PIO0_22 | TRIGGER / ECHO | HC-SR04 (ECHO divided 1k/2.2k → 3.44 V) |
| 8 | PIO0_23 (ADC_3) | ADC_FRENO | Brake pot RV1 (1k + 100 nF, fc 1.6 kHz) |
| 33 | PIO0_06 (ADC_1) | ADC_ACEL | Throttle pot RV2 (1k + 100 nF) |
| 10 / 11 | PIO0_24 / PIO0_25 | BT_RX / BT_TX | HC-06 (MCU TX → module RX) — see W1/W2 |
| 12–16, 19 | PIO0_26–30, PIO0_08 | LCD RS, E, D4–D7 | LCD 4-bit, R/W tied to GND |
| 28, 27, 26, 22 | PIO0_15, 14, 13, 09 | EN_C1…EN_C4 | Cylinder cathode NPNs Q1, Q2, Q3, Q8 |
| 29, 31, 30 | PIO1_2, PIO1_0, PIO1_1 | LED_R, LED_G, LED_B | Colour bus drivers (also the BRK's on-board RGB LED cathodes) |
| 35 | PIO0_04 | PINT_FALLA | Fault button SW1 (1k + 100 nF, uses internal pull-up) |
| 38 / 39 | PIO0_01 / PIO0_00 | MARCHA_UP / MARCHA_DOWN | Gear buttons SW2/SW3 (10k pull-ups) |
| 9, 34, 25, 36, 37, 32 | RESET, ISP, SWD, on-board pot | — | Left free on purpose (do not use in firmware) |

## Signal Analysis Review

- **LED matrix (raw-file verified topology, values computed):** 3 colour buses (NPN Q4/Q5/Q7 → PNP Q11/Q6/Q9 high-side, 10k pull-ups, 1k base) feed R 220 Ω / G,B 120 Ω per LED. 4 cathode NPNs (Q1/Q2/Q3/Q8, 2.2k bases). Red: (5 − 0.1 − 2.0 − 0.2)/220 ≈ 12 mA; green/blue: (5 − 0.1 − 3.2 − 0.2)/120 ≈ 12.5 mA (11–15 mA over V_F spread). Colour NPN: I_B 1.2 mA for I_C 4.1 mA → saturated. PNP: I_B 4.1 mA for ≤ 48 mA → saturated. Cathode NPN with white (R+G+B = 36 mA) and I_B 1.2 mA → forced β 30, at the 2N5551 minimum h_FE at that current → see S3.
- **HC-SR04 echo divider R29/R30:** 5 V × 2.2k / 3.2k = 3.44 V — OK for a 3.3 V input.
- **ADC filters R26/C1, R28/C2:** 1.59 kHz low-pass — fine for pedals sampled at ≤ 1 kHz.
- **Fault input:** R25 1k + C3 100 nF; release edge set by the internal pull-up (~5–10 ms) — acts as hardware debounce; enable the input hysteresis in firmware.
- **Gear buttons:** no RC, debounce in firmware.
- **UART crossing:** MCU TXD → module RXD and module TXD → MCU RXD are correct on the MCU side (but see W1/W2).

## PCB Layout Analysis

- 2 layers, 65 footprints (64 THT + 1 SMD), 72 vias (1.6/0.8 mm), GND pours on both sides, tracks 0.4 / 0.6 / 0.8 / 1.5 mm.
- Design rules sized for home fabrication: 0.4 mm clearance, 0.5 mm copper-to-edge, 0.3 mm only between pads of U5 and D1–D4 (custom rule).
- **Tightest spots for the CNC:** U5 SOT-23-5 pad gaps 0.35 mm (+5 V / GND / +5 V side by side); RGB LED staggered pads 0.36 mm. Check both with a multimeter before powering.
- **No board mounting holes:** the four 2.5 mm holes belong to the LCD.
- **Drill list:** 221 × 0.8, 16 × 0.9, 15 × 1.0, 6 × 0.95, 12 × 1.1, 16 × 1.2, 5 × 1.3, 4 × 2.5 mm (~295 holes).
- Gerbers in `fab/` match the board (same copper as committed).

## EMC / Cross-Domain

The EMC analyzer reports 65 "reference plane gap" findings and 3 "missing stitching via" findings. These rules target fast digital edges. Every signal on this board is slow (stepper pulses ≤ a few kHz, 9600-baud UART, LCD at kHz rates), and the board doesn't need EMC certification. **Dismissed** (see False Positives). Cross-analysis: only DA-001 (decoupling on +5 V), handled in S2.

## All Issues & Suggestions

| Severity | Issue | Detail / fix |
|---|---|---|
| CRITICAL | C1 top-side soldering | Pick one: **(A)** reroute so every track reaching an MD2/DS1/U1/U4/SH1/J4/RV1/RV2/RV3 pad arrives on B.Cu (switch layers with a via next to the pad); **(B)** order a plated PCB (the board is ready for that after C2/W3); **(C)** keep the routing and use parts you can solder from the top: male pin headers with the plastic spacer slid up for MD2, DS1, SH1, U1, U4, RV1, RV2 (modules on female jumper cables), plus bottom-side patch wires for J4 and RV3. |
| CRITICAL | C2 MD2 holes | Change MD2 holes to 1.0 mm (keep the 1.6 mm pad). Measure the BRK row spacing (should be 15.24 mm). |
| WARNING | W1 UART shared with debug probe | Move the HC-06 to PIO0_31 (pin 17, MCU RX) and PIO0_10 (pin 23, open-drain, MCU TX + 4.7k pull-up to 3V3). Or at least add a 1k series resistor in BT_TX. |
| WARNING | W2 HC-06 pin order | Compare with your module. If it reads RXD-TXD-GND-VCC, swap U0_TXD/U0_RXD in the firmware switch matrix. |
| WARNING | W3 no labels | Add copper text (B.Cu, mirrored) next to J4 (`+12V +5V GND`), U1, U4, SH1, RV1 (`FRENO`), RV2 (`ACEL`). Consider a 2-pin terminal for 12 V separate from 5 V. |
| WARNING | W4 3.3 V back-feed | Turn on the external 5 V before plugging USB, and never run USB-only with the shield and modules connected. Optional: Schottky diode in series with U5's output (rail drops to ~3.0 V, still fine). |
| WARNING | W5 LCD logic level | If the LCD shows garbage, lower the LCD logic supply or use a 3.3 V-compatible module. |
| WARNING | W6 LCD orientation | Confirm the LCD reads correctly in the final enclosure orientation. |
| SUGGESTION | S1 U5 SMD | Replace with a TO-92 3.3 V LDO (e.g. MCP1700-3302E/TO, max 6 V input, 250 mA, 1 µF caps; **different pinout: 1 GND, 2 VIN, 3 VOUT**) — removes the only fine-pitch spot. |
| SUGGESTION | S2 +5 V bulk | Add 100 µF electrolytic + 100 nF at J4 on +5 V. |
| SUGGESTION | S3 cathode drive | R20–R23 2.2k → 1k (I_B 2.6 mA) for solid saturation with white (36 mA). |
| SUGGESTION | S4 mounting | Add 4 × M3 holes at the board corners. |
| SUGGESTION | S5 boot glitch | LEDs may light briefly at reset (GPIOs default to input with pull-up; PIO1_0–2 also see the on-board LED). Configure these pins first thing in `main()`. |
| SUGGESTION | S6 assembly | No silkscreen on a CNC board → print `TPOMovil/fab/TPOMovil-mapa-ensamblado.pdf` (references + values, 1.8× scale) as the assembly map. |
| SUGGESTION | S7 BOM | Fill in MPNs (or at least the exact modules bought) so the next review can check datasheets. |

## Positive Findings

1. ERC and DRC clean; schematic and PCB in sync.
2. The custom LPC845-BRK symbol matches NXP's board schematic pin for pin, including the duplicated pins.
3. MCU pins avoid RESET, ISP, SWD and the on-board potentiometer, so programming and debugging stay available.
4. LED driver stage correctly designed: proper level shifting to 5 V high-side with pull-ups that keep the PNPs off, ~12 mA per LED.
5. 5 V sensor echo divided down before reaching the 3.3 V MCU; R/W of the LCD tied low so the LCD never drives 5 V into the MCU.
6. Analog inputs filtered, pots fed from 3.3 V (full ADC range, no over-voltage).
7. Design rules already chosen for home fabrication (0.4 mm, 1.6/0.8 mm vias).

## False Positives / Reviewer Overrides

- GP-001 (65), RP-001 (3), EE-001: EMC heuristics for fast edges — not applicable at these signal speeds.
- DC-002 "no decoupling near U1" and DA-001: U1/U4/DS1 are modules with their own decoupling; real gap handled as S2.
- GR-004 (paste layer), FD-001 (fiducials), DFM-001 (board size price tier), OR-001 (orientation), 17 DRC silkscreen warnings: irrelevant for a hand-assembled CNC board.
- DS-001 / SS-001: documentation gaps (no MPNs, no datasheets), not circuit faults — but they limit verification (below).

## Not Performed / Review Limits

- **Datasheets:** no `datasheets/` folder, no MPNs, no distributor API keys. The LPC845-BRK was checked against NXP AN14442; NXP's UM11181 manual and board schematic could not be downloaded (blocked), so the row spacing and the debug-probe UART details are unverified. All other part pinouts are checked against standard pinouts from general knowledge (inference-level), not PDFs.
- **SPICE:** not run — no simulator installed (ngspice / LTspice / Xyce). Passive values were checked by hand above.
- **Lifecycle audit:** not run — no MPNs and no API keys.
- **Deep-review JSON gate:** not produced; the per-part review is recorded in this document instead.
- **Previous review delta:** no earlier review document. Earlier analyzer runs (2026-11-07) predate the auto-layout and footprint changes (65 component changes), so a finding-by-finding delta isn't meaningful.
