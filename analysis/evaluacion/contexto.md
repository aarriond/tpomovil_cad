# Contexto fijo de TPOMovil (lo leen todos los agentes)

## Placa
- Doble faz, 100 × 100 mm, para mandar a fabricar (PCBWay/JLCPCB): agujeros metalizados, máscara, plano de GND en las dos caras. Rama `feature/pcb-100-doble-faz`.
- Sin puentes de alambre. JW1–JW12 son net ties SMD (cobre): no se compran ni se sueldan.
- Reglas: separación 0,25; pista 0,4 señal / 0,8 alimentación; 19 vías 0,8/0,4; texto ≥ 0,8 mm; cobre-borde 0,5.
- Textos de B.Cu espejados (se leen bien desde el cobre). Pad cuadrado = pin 1.
- La BRK (MD1) va en zócalo; los módulos U1 (HC-SR04), U2 (HC-05, 6 pines), DS1 (LCD 1602) y el link SH1 al CNC Shield se enchufan.
- Pistas a 0/45/90° con vueltas en chaflán; ruteo con Freerouting. USB de la BRK en el extremo de los pines 20/21 (derecha). Bornera J1 con +5V arriba y los cables entrando desde el borde.

## Ya decidido o verificado (no reportar)
- La BRK no tiene cristal: PIO0_8 / PIO0_9 libres (LCD_D7, EN_C4).
- Vref de los DRV8825 ajustado; micropasos 1/16 (jumper M2). Los 12 V del motor van directo al shield, no pasan por la placa.
- J1 sin protección contra inversión: decidido.
- LCD a 5 V con lógica de 3,3 V y R/W a GND: aceptado.
- Pinouts confirmados con las piezas (19/11/2026): HC-05 STATE-RXD-TXD-GND-VCC-EN (STATE y EN sin conectar, a propósito), HC-SR04 VCC-TRG-ECO-GND, D1-D4 son módulos RGB de cátodo común con resistencias (pines GND B G R) en zócalo 1x04; pad 1 = GND (K), cuadrado (22/12/2026). JW1-JW12 (antes R5-R16) son net ties en cobre; los módulos traen sus resistencias, a propósito. Los LED miran hacia afuera: el zócalo está espejado. SH1 se cablea afuera con el orden de la placa (5V G YS YD EN XS XD).
- JP1 alimenta VDD de la BRK desde U3 (MCP1700, máx. 6 V). Sacar JP1 antes de enchufar el USB de la BRK.
- Consumo: +5 V ≈ 150 mA peor caso; +3V3 < 30 mA.
- Asignaciones a propósito: TX de la UART en PIO0_24 (el depurador solo escucha ese pin, no compite); MARCHA_UP en PIO0_4 en paralelo con el botón USER; LED_R/G/B en PIO1_2/1/0 (el LED de la BRK acompaña el color); los pines 18 y 21 del header duplican 22 y 19 y quedan sin uso.
- Distribución del 24/12/2026: componentes bajos (resistencias acostadas, TO-92, cerámicos, U3) debajo del LCD, a propósito; las reglas de PCBWay marcan 25 superposiciones de courtyard con DS1, aceptadas. MCP1700, BC557 y los 2N5551 de Q4, Q5 y Q7 quedan rotulados debajo del LCD: solo hacen falta al soldar. Sin etiquetas en el cobre.
- Todos los pads de componentes tienen anillo ≥ 0,5 mm; copias en TPOMovil.pretty.
- Los valores de R y C salen en fab/plancha/TPOMovil-BOM.csv; la guía de armado muestra solo referencias, a propósito. El jumper de JP1 lo agrega regen_fab.py (EXTRA_BOM).
- RV1 y RV2 en la placa son **conectores JST XH de 3 pines** (huella JST_XH_B3B), no potenciómetros: los pedales van por cable. Mecha 0,95 mm: correcta, el pin de 0,64 tiene 0,905 de diagonal (a mano se usa 1,0, ver LEEME). No reportar. El único potenciómetro soldado es RV3 (3386P, 0,8 mm).
- Los valores de F.Fab no salen en ningún entregable (el PDF de armado usa --exclude-value y F.Fab no va al gerber): no reportar superposiciones ni textos fuera del borde de F.Fab.
- Capacitores para una v2: C7 lejos de J1 y C5 lejos de la salida de U3. Moverlos obliga a rerutear; medir 3V3_REG en la primera prueba.
- C6 ya tiene "+" dibujado en su huella.

## LPC845-BRK (limitaciones que importan)
- PIO0_30 y PIO0_31 unidos por R19 (0 Ω) en la BRK. PIO0_24/25 = UART del depurador (VCOM).
- PIO1_0/1/2 = LED RGB propio de la BRK (activo bajo). PIO0_4 = botón USER (pull-up 10 k). PIO0_12 = ISP, PIO0_5 = RESET, PIO0_2/3 = SWD.
- PIO0_10/11 = open-drain real (sin pull-up interno).
- ADC: ADC_0 PIO0_7, 1 PIO0_6, 2 PIO0_14, 3 PIO0_23, 4 PIO0_22, 5 PIO0_21, 6 PIO0_20, 7 PIO0_19, 8 PIO0_18, 9 PIO0_17, 10 PIO0_13, 11 PIO0_4.
- UART, CTimer y PINT van por la switch matrix: cualquier pin sirve.

## Formato de salida (obligatorio para todos los agentes)
Respondé **solo** un arreglo JSON, sin texto antes ni después, con un máximo de 8 hallazgos:
```
[{"id":"FAB-1","sev":"bloqueante|importante|menor","ref":"R23 / net / x,y","hallazgo":"una línea",
  "evidencia":"archivo: dato concreto","accion":"una línea","conf":"alta|media|baja"}]
```
- Sin evidencia concreta de las tablas, no hay hallazgo. `[]` si no encontrás nada.
- No repitas lo que `checks.md` ya marca como OK ni lo de "Ya decidido".
- **bloqueante** = la placa no funciona o se daña algo; **importante** = funciona mal o es difícil de armar; **menor** = cosmético.
