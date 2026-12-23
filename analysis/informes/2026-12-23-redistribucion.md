# Redistribución del PCB — 23/12/2026

Rama `feature/redistribucion-pcb`. El esquemático no se tocó y la paridad sigue en 231 pines.

## Qué cambió
- **Distribución.** Cada módulo quedó agrupado dentro de un marco con su nombre en F.Silk: LED, LPC845-BRK, LCD, BOTONERA, TANQUE, FUENTE, ADC ACEL, ADC FRENO, CNC y BLUETOOTH.
  - Entre bloques hay al menos 5 mm. La excepción es DS1–SH1, con 4,97 mm (aceptado).
  - La BRK quedó contra el borde derecho, con el USB del lado del borde.
  - Los módulos RGB están arriba, con los JW encima.
  - La fuente quedó agrupada a la izquierda, junto a J1.
- **Ruteo.** Todo se ruteó de nuevo con Freerouting 2.6, en simple faz.
  - B.Cu: 321 tramos, todos a 0/90°, sin diagonales.
  - Las 174 vueltas son arcos de radio 0,2 a 2 mm.
  - Las entradas a los pads del LPC845 son verticales, con al menos 0,5 mm de tramo recto fuera del pad.
- **Puentes.** Pasaron de 10 a 15, todos rectos y de 3,6 a 7 mm:
  - 11 de GND, que unen las islas del plano;
  - 2 de +5V;
  - 1 de +3V3;
  - 1 de LCD_D7.

  Ninguno queda debajo de MD1. Dos de GND quedan debajo del LCD; está anotado en el LEEME.
- **Serigrafía.** El rótulo HC-05 se sacó de encima de los rótulos de U2. También se movieron las referencias de C7 (estaba dentro de C6) y de J1 (pisaba "5V MAX").

## Verificación
- `extraer_pcb.py`:
  - 0 ERROR y 0 AVISO;
  - ERC 0 y DRC 0;
  - paridad de 231 pines;
  - relleno GND sin pads desconectados;
  - potencia ≥ 1,0 mm;
  - gerbers al día.
- DRC con las reglas de PCBWay solas: solo DS1/R31 (`R31_under_LCD`, aceptado).
- Chequeos por script: 0 esquinas de 90° sin arco y 0 entradas no verticales al LPC845.

## Hallazgos de los agentes

| id | sev | ref | hallazgo | acción | origen |
|---|---|---|---|---|---|
| FAB-5 | menor | DS1 | 2 puentes de GND debajo del LCD | Soldarlos y medir antes de montar DS1 (en el LEEME) | fab-toner |
| ARM-6 | menor | C7 | Ref C7 dentro del círculo de C6 | Corregido | armado-serigrafia |
| — | menor | J1 | Ref J1 sobre "5V MAX" | Corregido | revisión propia |
| FAB-1/2 | menor | U2, SH1 | Anillo de 0,425 y 0,475 mm (umbral del check: 0,35) | Opcional: pads de 2,0 mm. Ya estaba antes | fab-toner |
| FAB-3 | menor | RV1, RV2 | Mecha de 0,95 para el JST | Ya decidido (0,95–1,0); probar un pin | fab-toner |
| PIN-1 | menor | R29/R30 | ECHO llega a ≈ 3,44 V | Opcional: R30 de 2k. Es del esquemático | paridad-pines |
| ARM-1/2/3/7/8 | menor | U3, JP1, RV1/RV2, C6, módulos | Faltan rótulos en B.Cu (VI/VO, JP1, S, +, nombres) | Opcional, ya estaba antes | armado-serigrafia |

## Descartados
- FAB-4 (pads de MD1 a 0,34 mm entre sí): el pad mide 2,0 mm en x, así que quedan 0,54 mm libres, y el DRC da limpio.
- PIN-2 (TXD del HC-05 a 5 V): el módulo saca el TXD a 3,3 V (tiene regulador propio) y el pinout está confirmado el 19/11.
- ARM-4/5 (títulos de marco sobre JP1, DS1, RV2 y SW2): con las cajas reales de los textos no hay solapamiento.

## Pendientes
- El contorno de MD1 queda a 4,3 mm del borde derecho; la meta del plan era ≤ 1 mm. Para acercarlo hay que volver a rutear la zona de la BRK. Conviene confirmar con la placa real que el USB queda accesible.

## Segunda vuelta (mismo día): CNC al centro y puentes como huellas
- **SH1 (CNC)** pasó a horizontal en el hueco central (x 135–150, y 110), entre BLUETOOTH y ADC FRENO. Así sus cables ya no pasan por arriba de la BRK ni del LCD.
  - Se volvieron a rutear solo el CNC, TRIG, ECHO y FRENO; el resto del cobre quedó como estaba.
  - Queda a 4,5 mm de U2: aceptado, como DS1–SH1 en la versión anterior.
  - El rótulo "G" de SH1 quedó solo en la serigrafía: en el cobre, el plano necesita ese hueco para llegar al pad GND.
- **Puentes:** siguen siendo 15, pero ahora son huellas "solo placa" W1–W15. Cada una tiene dos pads del mismo número unidos (`duplicate_pad_numbers_are_jumpers`).
  - **No queda cobre en F.Cu ni vías**, así que un fabricante no lo toma como doble faz.
  - Los gerbers ya no incluyen F.Cu.
  - Reparto: 10 de GND, 2 de DIR_MOTOR, 1 de +5V, 1 de +3V3 y 1 de LCD_D7.
  - Las huellas están en `TPOMovil.pretty/Puente_alambre_*mm`.
- **Extractor:** el check "Simple faz" ahora exige que no haya cobre fuera de B.Cu ni vías, y valida cada puente. La paridad ignora las huellas solo placa.
- **Verificación:**
  - `extraer_pcb.py`: 0 ERROR y 0 AVISO;
  - DRC 0, con paridad 0;
  - DRC de PCBWay solo: DS1/R31;
  - B.Cu solo a 0/90°, con todas las vueltas en arco.
- **Pendiente:** volver a correr la skill `evaluar-pcb`, porque cambiaron las tablas.

## Tercera vuelta: chaflanes, teardrops, simple faz sin metalizar y nombres de marcos
- **Vueltas:** las 194 son chaflanes de 45°, de 0,2 a 2 mm; ya no quedan arcos. Así se puede fabricar en casa.
- **Teardrops:** 219, rectos, en todas las uniones de pista con pad. KiCad los regenera al rellenar el plano.
- **Pads sin metalizar:** quedó en revisión para una segunda versión. Se probó y se descartó por ahora:
  - KiCad 10 guarda los pads con agujero en todas las capas de cobre;
  - si se los marca NPTH (agujero sin metalizar) quedan fuera de la paridad.

  Los pads siguen siendo PTH normales.
  - `TPOMovil.pretty` se sincronizó con la placa (incluye los teardrops).
  - J1 pasó a la copia `TPOMovil:TerminalBlock_Phoenix_MKDS-1,5-2-5.08…`. Para eso se cambió el campo Footprint en `Fuente.kicad_sch`; el netlist no cambió.
- **Marcos:** los diez nombres quedaron sobre la línea de arriba de su marco.
  - BLUETOOTH: el marco se ensanchó.
  - LCD y ADC FRENO: el borde superior subió 3 y 1,5 mm.
- **Extractor:**
  - los textos de 1,2 mm o más (títulos de marco) no se toman como rótulos de pin.
- **Verificación:**
  - 0 ERROR y 0 AVISO;
  - DRC 0 con paridad;
  - DRC de PCBWay solo: DS1/R31;
  - B.Cu solo a 0/45/90°.
