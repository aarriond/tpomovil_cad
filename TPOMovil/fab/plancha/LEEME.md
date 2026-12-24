# TPOMovil — placa doble faz de 100 × 100 mm (para mandar a fabricar)

Rama `feature/pcb-100-doble-faz`. Placa de **100 × 100 mm**, cobre de los dos lados con plano de GND en ambas caras, agujeros metalizados y **sin puentes de alambre**. Entra en el tamaño más barato de PCBWay/JLCPCB (≤ 100 × 100 mm).

## Archivos

| Archivo | Para qué |
|---|---|
| `../gerber/` | Gerber (F.Cu, B.Cu, máscaras, serigrafía, borde) y taladrado. Se comprime la carpeta en un .zip y se sube al fabricante. |
| `TPOMovil-armado.pdf` | Guía de armado: dónde va cada componente. |
| `TPOMovil-BOM.csv` | Lista de materiales agrupada por valor. JW1 a JW12 figuran, pero son cobre en la placa (net ties): no se compra ni se suelda nada. El jumper (shunt) de JP1 figura al final. |

Opciones de pedido: 2 capas, FR-4 1,6 mm, cobre 1 oz, terminación HASL, cualquier color. Las reglas de `KiCAD_Custom_DRC_Rules_for_PCBWay/` (corridas solas, sin mezclarlas con las del proyecto) solo marcan 25 superposiciones de courtyard, todas de piezas que van debajo del LCD (DS1), a propósito.

## Cómo es la placa

- **Componentes debajo del LCD**: el LCD (DS1) va a ~10 mm de la placa sobre su tira de pines, y debajo quedan componentes bajos: resistencias acostadas, transistores TO-92, capacitores cerámicos y el MCP1700 (U3). **Soldar todo lo de abajo y probarlo antes de montar el LCD.** Los transistores, a ras de la placa (que no pasen los ~8 mm de alto).
- R1, R17, R19, R25, R26, R28, R29, R30, R32, R37 y R38 van **acostadas (7,62 mm entre agujeros)**.
- JW1 a JW12 son pistas (net ties): no hay nada que soldar.
- Distancias de cobre de fábrica: 0,25 mm entre pistas; pistas de 0,4 mm (señal) y 0,8 mm (+5V, +3V3, GND); vías de 0,8/0,4 mm.

## Soldar y probar

- Orden sugerido: resistencias, capacitores, transistores, zócalos y conectores, al final LEDs y módulos. El LCD va después de probar todo lo que queda debajo.
- **Antes de enchufar nada**: con el téster en continuidad, comprobar que no haya corto entre +5V y GND ni entre +3V3 y GND.
- Primera prueba con la fuente de 5 V sola (sin BRK, sin LCD ni módulos): medir 3.3 V en JP1.
- **JP1 puesto** = la BRK se alimenta desde la placa. **Sacar JP1 antes de enchufar el USB de la BRK.** El jumper (shunt) figura en la BOM.
- **BRK en el zócalo**: el USB queda hacia la derecha (lado de los LEDs). La zona táctil del otro extremo sobresale unos 16 mm a la izquierda del pin 1, por encima de R26, R37 y C1: como la BRK va en zócalo, pasa por arriba.
- **Qué dice la serigrafía** (se ve también en `TPOMovil-armado.pdf`):
  - Pedales: FRENO y ACEL, con 3V3, S y G en cada conector, para que el cable no quede invertido.
  - Bornera J1: "5V MAX", +5V (pad cuadrado, el de arriba) y GND (el de abajo). Los cables entran desde el borde de la placa.
  - Pulsadores: SUBIR, BAJAR y FALLA. Pote de contraste: CONTRASTE.
  - Jumper JP1: SACAR CON USB.
  - LPC845-BRK: el nombre, la marca de pin 1 y, en el extremo donde va el conector USB, **USB** y **SACAR JP1**.
  - LCD 1602: el nombre y los pines 1 y 16.
  - Transistores: E y C en las patas de los extremos (la del medio es la B). Q6, Q9 y Q10 son **BC557** (lo dice al lado); Q1 a Q5, Q7 y Q8 son **2N5551**.
  - Regulador U3: MCP1700, con VI, VO y G.
  - HC-SR04 (U1: VCC TRG ECO GND) y HC-05 (U2: STATE RXD TXD GND VCC EN); el pad cuadrado es el pin 1.
  - CNC SHIELD (SH1): 5V G YS YD EN XS XD, un rótulo sobre cada pin.
  - Zócalos de los módulos RGB: GND B G R.
- **Módulos LED RGB**: D1 a D4 son módulos de cátodo común con las resistencias incluidas y pines **GND B G R**. Cada uno va en un zócalo hembra de 1×4. **El LED mira hacia afuera**: el zócalo está espejado, así que en la placa, con la serigrafía al derecho, dice **GND B G R** de izquierda a derecha (el pad cuadrado es GND). Un KY-016 visto de frente dice R G B GND: se enchufa con el pin GND en el pad cuadrado y queda con el LED mirando hacia el borde de la placa, para que se vea desde afuera. Medida de referencia: KY-016 (plaqueta de 20 × 15 mm, pines en el lado de 15 mm; parado en el zócalo ocupa 15 mm a lo ancho). Como las columnas están cada 15 mm, los zócalos de D2 y D4 van 5 mm más abajo para que los módulos vecinos no se toquen.
- **Link al CNC Shield (SH1)**: en los 7 agujeros se suelda una **tira de pines macho 1×7 de 2,54 mm** (recta). Al shield se va con cables Dupont hembra-hembra, respetando el orden de la serigrafía (5V G YS YD EN XS XD), que es el que deja las pistas rectas desde la BRK.
- **Antes de soldar los zócalos de U1 y U2**, marcar con marcador indeleble un punto junto al pin 1 (VCC en U1, STATE en U2) del lado de los componentes, para no enchufar un módulo al revés (recibiría 5 V en un pin de señal). STATE y EN del HC-05 quedan sin conectar.
- **Pinouts confirmados con las piezas**: HC-SR04 VCC TRIG ECHO GND; HC-05 STATE RXD TXD GND VCC EN.
- **CNC Shield, antes de conectar los motores** (para cada uno de los dos DRV8825):
  1. Micropasos 1/16: poner **solo el jumper M2** debajo del driver (en algunas placas está serigrafiado **MS3**; es el que va al pin M2 del DRV8825). Con los tres jumpers queda en 1/32.
  2. **Vref: ya ajustado (confirmado el 12/11/2026).** Solo hay que repetirlo si se cambia un driver o se lo pasa a otro zócalo. Procedimiento: alimentar solo la lógica (5 V por el link, **sin** 12 V y **sin** motores). Medir con el téster entre la parte de metal del potenciómetro del driver y GND, y girarlo con un destornillador plástico o aislado hasta leer **Vref ≈ 0.30 V** (corriente = 2 × Vref = 0.6 A, la del 17HS2408). Si después el motor calienta mucho, bajar a 0.25 V.
  3. Recién entonces conectar los motores y los 12 V. Los 12 V van directo a la bornera del shield, **nunca a J1**. No desconectar un motor con el driver alimentado.
- **Cristal de la BRK (PIO0_8 / PIO0_9)**: estos pines manejan LCD_D7 y EN_C4. **Revisado (12/11/2026): la BRK no tiene cristal**, así que los dos pines están libres. En el firmware **no habilitar el oscilador externo** (XTALIN/XTALOUT en `PINENABLE0`, que vienen apagados) y usar esos pines como GPIO comunes.
- Ver también las notas de compra, armado y firmware en `DESIGN_REVIEW.md`.
