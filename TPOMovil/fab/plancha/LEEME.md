# TPOMovil — placa de una cara por método de la plancha

Placa de 150 × 100 mm, cobre solo del lado de abajo, con **20 puentes de alambre** (W1 a W8 y JW1 a JW12) del lado de los componentes.
Entra justa en una placa virgen estándar de 15 × 10 cm (conviene comprar la de 20 × 15 y cortar, para tener margen al planchar).
Debajo del LCD solo va R31 (acostada).

## Archivos

| Archivo | Para qué |
|---|---|
| `TPOMovil-cobre-1a1.pdf` | Lo que se imprime y se plancha (negro = cobre que queda). |
| `TPOMovil-armado.pdf` | Guía de armado: dónde va cada componente y cada puente (W1 a W8: una línea entre sus dos agujeros). |
| `TPOMovil-BOM.csv` | Lista de materiales agrupada por valor: qué valor lleva cada referencia (la guía de armado no muestra valores). Incluye el jumper (shunt) de JP1. |
| `../gerber/` | Gerber y taladrado, por si después se manda a fabricar o se usa la CNC. |

## 1. Imprimir

- Impresora **láser** (la de chorro de tinta no sirve), en papel ilustración/glossy o papel de revista.
- Escala **100 % / tamaño real**. Desactivar "ajustar a la página".
- **No espejar**: el PDF ya sale en el sentido correcto para el lado del cobre. Los textos del cobre (+5V y GND en J1, el "1" del pin 1 de U1, U2, MD1 y DS1, y "USB: SACAR JP1") se ven al revés en el papel y quedan bien leídos en la placa.
- Imprimir siempre el PDF de cobre actual y descartar las impresiones anteriores.
- Comprobar la escala con una regla: el rectángulo del borde mide 150 × 100 mm.

## 2. Transferir y atacar

1. Lijar el cobre con lana de acero o lija fina y limpiar con alcohol. No tocarlo con los dedos.
2. Apoyar el papel con el tóner contra el cobre y planchar a temperatura máxima, sin vapor, 3–5 min, apretando y moviendo. Insistir en los bordes.
3. Dejar enfriar, remojar en agua tibia y sacar el papel frotando suave.
4. Revisar con lupa. Retocar cortes de pista con marcador indeleble; separar pistas pegadas con un cúter.
5. Atacar con percloruro férrico. Las zonas grandes en negro (el plano de GND) aceleran el ataque.
6. Sacar el tóner con acetona o thinner.

## 3. Agujerear

Los pads tienen un puntito blanco en el centro para guiar la mecha.

| Mecha | Para |
|---|---|
| 0.8 mm | Resistencias, capacitores, transistores, regulador, pote de contraste y puentes (la mayoría) |
| 1.0 mm | LPC845-BRK, conector del CNC Shield, HC-SR04, HC-05, zócalos de los módulos RGB, JP1, pines del LCD, conectores JST de pedales (0.95) |
| 1.1 mm | Pulsadores |
| 1.3 mm | Bornera J1 |
| 2.5 mm | Fijaciones del LCD |
| 3.2 mm | Agujeros de montaje (M3) en las esquinas |

## 4. Puentes (lado de los componentes)

Alambre rígido (por ejemplo, de cable UTP) en línea recta entre los dos agujeros que marca `TPOMovil-armado.pdf`.

**JW1 a JW12 también son puentes**: llevan los colores R, G y B hasta cada módulo cruzando los buses. Los módulos RGB ya traen sus resistencias, así que acá no va ninguna. La serigrafía marca con una línea entre sus dos agujeros todos menos JW1, JW4, JW7 y JW10, que la tienen solo en `TPOMovil-armado.pdf`.
Los más largos conviene hacerlos con alambre aislado.

| Puente | Señal | Largo aprox. | Dónde |
|---|---|---|---|
| W1 | +5V | 3,4 mm | Junto a RV1 (FRENO) |
| W2 | GND | 6,3 mm | Entre los pulsadores y la BRK |
| W3 | GND | 4,6 mm | Junto al HC-SR04 |
| W4 | LCD_RS | 3,9 mm | Junto al extremo USB de la BRK (queda debajo de la plaqueta) |
| W5 | TRIGGER | 7,1 mm | Entre el HC-SR04 y la BRK |
| W6 | MARCHA_UP | 6,2 mm | Junto a RV2 (ACEL) |
| W7 | PINT_FALLA | 4,3 mm | Unos 19 mm a la izquierda del pin 40 de la BRK |
| W8 | 3V3_REG | 10,2 mm | Fuente, borde izquierdo |

Los W son cortos y rectos; W8 conviene hacerlo con alambre aislado. W4 queda debajo de la BRK: soldarlo y medir continuidad antes de montarla. Poner los puentes **antes** que los componentes.

## 5. Soldar y probar

- Orden sugerido: puentes, resistencias, capacitores, transistores, zócalos y conectores, al final LEDs y módulos.
- **Antes de enchufar nada**: con el téster en continuidad, comprobar que no haya corto entre +5V y GND ni entre +3V3 y GND.
- Primera prueba con la fuente de 5 V sola (sin BRK, sin LCD ni módulos): medir 3.3 V en JP1.
- **JP1 puesto** = la BRK se alimenta desde la placa. **Sacar JP1 antes de enchufar el USB de la BRK.** El jumper (shunt) figura en la BOM.
- **Anillo de cobre de 0,5 mm o más alrededor de cada agujero**: es para que un agujero un poco corrido no corte el pad. Igual conviene marcar el centro con un punzón antes de perforar.
- **BRK en el zócalo**: el USB queda hacia la derecha (lado de los LEDs). La zona táctil del otro extremo sobresale unos 16 mm a la izquierda del pin 1; debajo solo quedan pistas, así que no hay nada que la toque.
- **DRC de PCBWay**: las reglas de `KiCAD_Custom_DRC_Rules_for_PCBWay/` solo marcan R31 debajo del LCD, que es a propósito. No hay que mezclar esas reglas con las del proyecto: bajan la separación a 0,127 mm y tapan los 0,5 mm que necesita la plancha.
- **Qué dice la serigrafía** (se ve también en `TPOMovil-armado.pdf`):
  - Pedales: FRENO y ACEL, con 3V3, S y G en cada conector, para que el cable no quede invertido.
  - Bornera J1: "5V MAX", +5V (pad cuadrado, el de arriba) y GND (el de abajo). Los cables entran desde el borde de la placa.
  - Pulsadores: SUBIR, BAJAR y FALLA. Pote de contraste: CONTRASTE.
  - Jumper JP1: SACAR CON USB.
  - LPC845-BRK: el nombre, la marca de pin 1 y, en el extremo donde va el conector USB, **USB: SACAR JP1**.
  - LCD 1602: el nombre y los pines 1 y 16.
  - Transistores: E y C en las patas de los extremos (la del medio es la B). Q6, Q9 y Q10 son **BC557** (lo dice al lado); Q1 a Q5, Q7 y Q8 son **2N5551**.
  - Regulador U3: MCP1700, con VI, VO y G.
  - HC-SR04 (U1: V T E G = VCC TRIG ECHO GND) y HC-05 (U2: ST RX TX GND VCC EN = STATE RXD TXD GND VCC EN); el pad cuadrado es el pin 1.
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
