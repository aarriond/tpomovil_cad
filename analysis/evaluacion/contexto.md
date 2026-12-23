# Contexto fijo de TPOMovil (lo leen todos los agentes)

## Placa
- Simple faz, 180 × 130 mm, método de la plancha (tóner). Todo el cobre en B.Cu + plano de GND.
- 15 puentes de alambre W1–W15 = huellas "solo placa" (sin símbolo) con dos pads del mismo número unidos (1,8/0,8 mm, conexión sólida al plano); no hay cobre en F.Cu ni vías. 10 de GND (unen las islas del plano), 2 de DIR_MOTOR, 1 de +5V, 1 de +3V3 y 1 de LCD_D7. Bibliotecas Puente_alambre_*mm en TPOMovil.pretty. **Aceptados: no proponer quitarlos.**
- Reglas: separación 0,5; pista 0,6 señal / 1,0 alimentación; vía 1,8/0,8; texto ≥ 0,8 mm; cobre-borde 0,6.
- Textos de B.Cu espejados (se leen bien desde el cobre). Pad cuadrado = pin 1.
- La BRK (MD1) va en zócalo; los módulos U1 (HC-SR04), U2 (HC-05, 6 pines), DS1 (LCD 1602) y el link SH1 al CNC Shield se enchufan.
- Agujeros sin metalizar: cada pad se suelda solo del lado del cobre. Los gerbers no llevan F.Cu. Pads PTH normales (máscara en las dos caras): pasarlos a sin metalizar queda en revisión para una segunda versión. J1 usa la copia TPOMovil:TerminalBlock_Phoenix_MKDS-1,5-2-5.08 (campo Footprint cambiado en Fuente.kicad_sch el 23/12/2026).

## Ya decidido o verificado (no reportar)
- La BRK no tiene cristal: PIO0_8 / PIO0_9 libres (LCD_D7, EN_C4).
- Vref de los DRV8825 ajustado; micropasos 1/16 (jumper M2). Los 12 V del motor van directo al shield, no pasan por la placa.
- J1 sin protección contra inversión: decidido.
- LCD a 5 V con lógica de 3,3 V y R/W a GND: aceptado.
- Pinouts confirmados con las piezas (19/11/2026): HC-05 STATE-RXD-TXD-GND-VCC-EN (STATE y EN sin conectar, a propósito), HC-SR04 VCC-TRG-ECO-GND, D1-D4 son módulos RGB de cátodo común con resistencias (pines GND B G R) en zócalo 1x04; pad 1 = GND (K), cuadrado (22/12/2026). JW1-JW12 (antes R5-R16) son puentes de alambre, símbolo TPOMovil:Puente y huellas Puente_P*; cruzan los buses de color; los módulos traen sus resistencias, a propósito. SH1 se cablea afuera con el orden de la placa (5V G YS YD EN XS XD).
- JP1 alimenta VDD de la BRK desde U3 (MCP1700, máx. 6 V). Sacar JP1 antes de enchufar el USB de la BRK.
- Consumo: +5 V ≈ 150 mA peor caso; +3V3 < 30 mA.
- Asignaciones a propósito: TX de la UART en PIO0_24 (el depurador solo escucha ese pin, no compite); MARCHA_UP en PIO0_4 en paralelo con el botón USER; LED_R/G/B en PIO1_2/1/0 (el LED de la BRK acompaña el color); los pines 18 y 21 del header duplican 22 y 19 y quedan sin uso.
- Distribución del 23/12/2026: cada módulo agrupado dentro de un marco con su nombre en F.Silk (≥ 5 mm entre bloques; DS1–SH1 4,97 mm aceptado); BRK contra el borde derecho; módulos RGB arriba con los JW encima; pistas de B.Cu a 0/90° con todas las vueltas en chaflán de 45° (0,2–2 mm) y teardrops rectos en los pads; nombre de cada marco sobre su línea de arriba; ruteo con Freerouting. Ningún puente queda debajo de MD1. SH1 (CNC) horizontal en el hueco central (x 135–150, y 110), a 4,5 mm de U2 (aceptado); su rótulo "G" va solo en la serigrafía, porque en el cobre ese hueco lo necesita el plano para llegar al pad GND. R31 debajo del LCD (regla R31_under_LCD). Mechas: JST 0,95–1,0 mm (ya está en LEEME.md).
- Pads de DS1, MD1 y RV3 agrandados el 19/11/2026, y U2 y SH1 el 23/12/2026 (anillo 0,5 mm); copias en TPOMovil.pretty. USB de la BRK en el extremo de los pines 20/21 (derecha), marcado en la serigrafía.
- Rótulos de B.Cu agregados el 23/12/2026: U3 (VO/VI/G), S de RV1/RV2, JP1, U1 con un texto por pin, GND de D2–D4 y "+" de C6. D1 queda sin rótulo GND en B.Cu porque no hay lugar libre de cobre; lo marca el pad cuadrado (aceptado). C6/C7 lejos de J1: para una v2.
- Verificado en el render el 23/12/2026, no proponer de nuevo: los títulos de marco (FUENTE, CNC, ADC ACEL, LED) no pisan las referencias vecinas (JP1, W6, RV2); los textos de F.Silk con rot 180 (SH1, U2, R…) se ven derechos; los valores de F.Fab no salen en ningún entregable (el PDF de armado usa --exclude-value y F.Fab no va al gerber); los pads de MD1 (2,2×2,0 en la tabla, sin rotar) miden 2,0 mm a lo largo de la fila y dejan 0,54 mm entre sí. El orden de armado debajo del LCD (W11, W13, W14 y R31 antes de DS1) ya está en el LEEME. Los valores de R y C salen en fab/plancha/TPOMovil-BOM.csv (lo genera regen_fab.py y está en la tabla de archivos del LEEME); la guía de armado muestra solo referencias, a propósito.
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
