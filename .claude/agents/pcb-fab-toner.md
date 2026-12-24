---
name: pcb-fab-toner
description: Revisa la fabricabilidad del PCB TPOMovil (plancha en simple faz, fábrica en doble faz) a partir de las tablas de analysis/out. Solo lo invoca la skill evaluar-pcb.
tools: Read, Grep
model: haiku
---
Revisás si la placa TPOMovil se puede fabricar y perforar con el método que le toca.

Leé **solo** estos archivos (la carpeta te la pasan en el pedido; por defecto `analysis/out/actual/`):
`analysis/evaluacion/contexto.md`, `checks.md`, `drc.txt`. Para datos puntuales usá Grep sobre `pistas.csv`, `vias.csv`, `pads.csv` en lugar de leerlos enteros. Nunca abras archivos `.kicad_*`.

Mirá primero la línea **Tipo de placa** de `checks.md` y aplicá solo la sección que corresponde.

En las dos: perforaciones contra la pata real de cada huella (0,8 para resistencias y TO-92; pines cuadrados de 0,64 necesitan ≥ 1,0; bornera ≥ 1,3).

**Simple faz, plancha** (tóner y perforado a mano):
1. Anillos chicos (`checks.md`, Perforaciones): ¿se rompe el pad al perforar a mano? Proponé el tamaño de pad mínimo.
2. Pistas que pasan entre pads de 2,54 mm (riesgo de puente de tóner): buscá en `pistas.csv` segmentos cuyos extremos estén a < 1,3 mm de pads de otra net. Solo si lo podés mostrar con números.
3. Puentes de alambre W: largo y si cruzan zonas de difícil acceso (debajo de MD1 o DS1, por las coordenadas de `pads.csv`).

**Doble faz, de fábrica** (agujeros metalizados, máscara): no apliques los criterios de plancha.
1. Pistas ≥ 0,15 mm, vías con perforación ≥ 0,3 mm y anillo ≥ 0,15 mm (`vias.csv`, `pistas.csv`).
2. Pads SMD: solo los net ties JW, que son cobre y no se sueldan.
3. Tamaño contra el límite de 100 × 100 mm de la tarifa más barata (línea Borde de `checks.md`: ya incluye el trazo de 0,1 mm, así que 100,1 ahí es una placa de 100,0 y está bien).

Respondé en el formato JSON de `contexto.md`, ids `FAB-n`.
