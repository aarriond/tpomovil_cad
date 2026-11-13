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
| 1.0 mm | LPC845-BRK, conector del CNC Shield, HC-SR04, HC-06, JP1, conectores JST de pedales (0.95) |
| 1.1 mm | Pulsadores |
| 1.2 mm | Pines del LCD |
| 1.3 mm | Bornera J4 |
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
- **Orientación de módulos**: los textos de cobre junto al HC-SR04 (U1), al HC-06 (U4) y al conector del CNC Shield (SH1) dicen qué pin del módulo va en cada pad; el pad cuadrado es el pin 1. Antes de soldar los zócalos, marcar el pin 1 con marcador del lado de los componentes. Un módulo enchufado al revés recibe 5 V donde no corresponde.
- **CNC Shield**: micropasos 1/16 = poner **solo el jumper M2** debajo de cada DRV8825 (con los tres jumpers queda en 1/32). Ajustar **Vref ≈ 0.3 V** en cada driver antes de conectar los motores. Los 12 V de los motores van directo a la bornera del shield, **nunca a J4**.
- **Si imprimiste el PDF de cobre antes del 12/11/2026, volvé a imprimirlo**: el anterior tenía mal los textos de U1 y SH1 y le faltaba una zona de GND (el pote de contraste RV3 quedaba sin masa).
- Ver también las notas de compra, armado y firmware en `DESIGN_REVIEW.md`.
