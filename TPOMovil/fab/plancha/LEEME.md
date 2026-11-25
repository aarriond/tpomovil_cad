# TPOMovil — placa de una cara por método de la plancha

Placa de 180 × 130 mm, cobre solo del lado de abajo, con **10 puentes de alambre** del lado de los componentes.
Entra en una placa virgen de 20 × 15 cm.

## Archivos

| Archivo | Para qué |
|---|---|
| `TPOMovil-cobre-1a1.pdf` | Lo que se imprime y se plancha (negro = cobre que queda). |
| `TPOMovil-armado.pdf` | Guía de armado: dónde va cada componente y cada puente (las barras rojas). |
| `../gerber/` | Gerber y taladrado, por si después se manda a fabricar o se usa la CNC. |

## 1. Imprimir

- Impresora **láser** (la de chorro de tinta no sirve), en papel ilustración/glossy o papel de revista.
- Escala **100 % / tamaño real**. Desactivar "ajustar a la página".
- **No espejar**: el PDF ya sale en el sentido correcto para el lado del cobre. Los textos ("5V", "GND", "TPOMovil") se ven al revés en el papel y quedan bien leídos en la placa.
- Comprobar la escala con una regla: el rectángulo del borde mide 180 × 130 mm.

## 2. Transferir y atacar

1. Lijar el cobre con lana de acero o lija fina y limpiar con alcohol. No tocarlo con los dedos.
2. Apoyar el papel con el tóner contra el cobre y planchar a temperatura máxima, sin vapor, 3–5 min, apretando y moviendo. Insistir en los bordes: la placa es grande.
3. Dejar enfriar, remojar en agua tibia y sacar el papel frotando suave.
4. Revisar con lupa. Retocar cortes de pista con marcador indeleble; separar pistas pegadas con un cúter.
5. Atacar con percloruro férrico. Las zonas grandes en negro (el plano de GND) aceleran el ataque.
6. Sacar el tóner con acetona o thinner.

## 3. Agujerear

Los pads tienen un puntito blanco en el centro para guiar la mecha.

| Mecha | Para |
|---|---|
| 0.8 mm | Resistencias, capacitores, transistores, regulador, pote de contraste y puentes (la mayoría) |
| 0.9 mm | LEDs RGB |
| 1.0 mm | LPC845-BRK, conector del CNC Shield, HC-SR04, HC-05, JP1, pines del LCD, conectores JST de pedales (0.95) |
| 1.1 mm | Pulsadores |
| 1.3 mm | Bornera J1 |
| 2.5 mm | Fijaciones del LCD |
| 3.2 mm | Agujeros de montaje (M3) en las esquinas |

## 4. Puentes (lado de los componentes)

Alambre rígido (por ejemplo, de cable UTP) en línea recta entre los dos agujeros que marca `TPOMovil-armado.pdf`.
Los más largos conviene hacerlos con alambre aislado.

| Señal | Largo aprox. |
|---|---|
| GND (×5) | 5–8 mm |
| BT_TX | 5 mm |
| ADC_ACEL | 5 mm y 22 mm |
| ECHO | 16 mm |
| LED_R | 26 mm |

Poner los puentes **antes** que los componentes, sobre todo los que pasan debajo de la LPC845-BRK.

## 5. Soldar y probar

- Orden sugerido: puentes, resistencias, capacitores, transistores, zócalos y conectores, al final LEDs y módulos.
- **Antes de enchufar nada**: con el téster en continuidad, comprobar que no haya corto entre +5V y GND ni entre +3V3 y GND.
- Primera prueba con la fuente de 5 V sola (sin BRK, sin LCD ni módulos): medir 3.3 V en JP1.
- **JP1 puesto** = la BRK se alimenta desde la placa. **Sacar JP1 antes de enchufar el USB de la BRK.**
- **Anillo de cobre de 0,5 mm alrededor de cada agujero**: es para que un agujero un poco corrido no corte el pad.
  - La BRK (MD1), el LCD (DS1) y el pote de contraste (RV3) se agrandaron el 19/11/2026.
  - El resto de los pads se agrandó el 25/11/2026.
  - Excepciones, para no acercarse a menos de 0,5 mm de las pistas vecinas: los LED RGB quedan en 0,375 mm, el zócalo del HC-05 en 0,425 mm y el link del CNC Shield en 0,475 mm.
  - Igual conviene marcar el centro con un punzón antes de perforar, sobre todo en los LED.
- **Etiquetas de armado (19/11/2026)**: la serigrafía marca FRENO (RV1) y ACEL (RV2), "5V MAX" en J1, "JP1 SACAR CON USB", el pin 1 de la BRK y **USB** en el extremo donde va el conector USB de la BRK (pines 20/21), la K (cátodo, pin GND) de cada LED RGB junto al pad cuadrado, los tres BC557 (Q6, Q9, Q10; el resto son 2N5551) y el MCP1700 (U3). En el cobre también dice FRENO junto a RV1.
- **Etiquetas de armado (24/11/2026)**: en `TPOMovil-armado.pdf` se agregaron:
  - El pin 16 del LCD.
  - GND, VI y VO junto al MCP1700 (U3). El pin 1 es GND.
  - Las patas de los extremos de cada transistor: E…C en los 2N5551 y C…E en los BC557. La B siempre es la del medio.
  - 3V3, S y G en los conectores de los pedales FRENO y ACEL. Así el cable no queda invertido.

  En el cobre se agregaron:
  - 1 y 16 del LCD, y el pin 1 de la BRK.
  - GND junto al pin 1 de U3.
  - G en los dos pedales y 3V3 en ACEL.
  - CONTRASTE, "5V MAX" y FALLA, SUBIR y BAJAR.
  - **"USB: SACAR JP1"** junto al extremo USB de la BRK.
- **Orientación de módulos**: `TPOMovil-armado.pdf` muestra el nombre de cada pin junto a los zócalos del HC-SR04 (U1: VCC TRG ECO GND), del HC-05 (U2, 6 pines: STATE RXD TXD GND VCC EN; STATE y EN quedan sin conectar) y junto a la bornera J1 (+5V / GND). Del lado del cobre están los mismos nombres, y el pad cuadrado es el pin 1. **Antes de soldar los zócalos de U1 y U2, marcar con marcador indeleble un punto junto al pin 1 (VCC en U1, STATE en U2) del lado de los componentes**, para no enchufar un módulo al revés (recibiría 5 V en un pin de señal).
- **Pinouts confirmados con las piezas (19/11/2026)**: HC-SR04 VCC TRIG ECHO GND; HC-05 STATE RXD TXD GND VCC EN; LED RGB GND(K) R G B (pad cuadrado = K). El link al CNC Shield (SH1) se cablea afuera de la placa con el orden de la serigrafía (5V G YS YD EN XS XD), que es el que deja las pistas rectas desde la BRK.
- **BRK en el zócalo**: el USB queda hacia la derecha (lado de los LEDs). La zona táctil del otro extremo sobresale unos 16 mm a la izquierda del pin 1, por encima de R32: como la BRK va en zócalo, pasa por arriba de las resistencias acostadas.
- **CNC Shield, antes de conectar los motores** (para cada uno de los dos DRV8825):
  1. Micropasos 1/16: poner **solo el jumper M2** debajo del driver (en algunas placas está serigrafiado **MS3**; es el que va al pin M2 del DRV8825). Con los tres jumpers queda en 1/32.
  2. **Vref: ya ajustado (confirmado el 12/11/2026).** Solo hay que repetirlo si se cambia un driver o se lo pasa a otro zócalo. Procedimiento: alimentar solo la lógica (5 V por el link, **sin** 12 V y **sin** motores). Medir con el téster entre la parte de metal del potenciómetro del driver y GND, y girarlo con un destornillador plástico o aislado hasta leer **Vref ≈ 0.30 V** (corriente = 2 × Vref = 0.6 A, la del 17HS2408). Si después el motor calienta mucho, bajar a 0.25 V.
  3. Recién entonces conectar los motores y los 12 V. Los 12 V van directo a la bornera del shield, **nunca a J1**. No desconectar un motor con el driver alimentado.
- **Cristal de la BRK (PIO0_8 / PIO0_9)**: estos pines manejan LCD_D7 y EN_C4. **Revisado (12/11/2026): la BRK no tiene cristal**, así que los dos pines están libres. En el firmware **no habilitar el oscilador externo** (XTALIN/XTALOUT en `PINENABLE0`, que vienen apagados) y usar esos pines como GPIO comunes.
- **Si imprimiste el PDF de cobre antes del 12/11/2026, volvé a imprimirlo**: el anterior tenía mal los textos de U1 y SH1 y le faltaba una zona de GND (el pote de contraste RV3 quedaba sin masa).
- Ver también las notas de compra, armado y firmware en `DESIGN_REVIEW.md`.
