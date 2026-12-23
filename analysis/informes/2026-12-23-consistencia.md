# Revisión de consistencia — 23/12/2026 (rama feature/redistribucion-pcb, después del área prohibida de H1–H4)

## Resumen
- Bloqueantes: 0
- Importantes: 0
- Menores: 7. Se corrigieron 5 (C-1 a C-5); C-6 y C-7 quedan como están.
- Etapa 0: 0 ERROR y 0 AVISO. DRC del proyecto limpio y paridad de pines en 0. El DRC de PCBWay solo marca DS1/R31, que está aceptado.
- Agentes: fab-toner, potencia-masa y armado-serigrafia se corrieron de nuevo. paridad-pines salió de caché porque sus tablas no cambiaron.

## Hallazgos
| id | sev | ref | hallazgo | acción | origen |
|---|---|---|---|---|---|
| C-1 | menor | LEEME.md / W11, W13, W14 | El LEEME decía que había 2 puentes de GND debajo del LCD, pero son 3: W11, W13 y W14 caen dentro del contorno de DS1 (agujeros en x 152,7–227,7, y 123,8–154,8). | **Corregido** en `fab/plancha/LEEME.md`. Hay que soldarlos y medirlos antes de montar DS1. | fab-toner (FAB-2), verificado en pads.csv |
| C-2 | menor | U2 (pads 1,85/1,0), SH1 (1,95/1,0) | Tienen el anillo más fino de la placa: 0,43 y 0,48 mm. Los demás tienen ≥ 0,5. | **Corregido**: pads de 2,0/1,0 en la placa y en TPOMovil.pretty. La separación queda en 0,54 mm. | fab-toner (FAB-1), verificado en pads.csv |
| C-3 | menor | U3 | El MCP1700 no tiene rótulos de pines en B.Cu (solo VI/GND/VO en F.Silk). Visto desde el lado de soldadura queda espejado. | **Corregido**: VO, VI y G en B.Cu (0,8 mm), a la izquierda de cada pad. | armado-serigrafia (ARM-2), verificado en textos.csv |
| C-4 | menor | RV1, RV2 pin 2 | En B.Cu están 3V3 y G, pero falta la S del cursor. | **Corregido**: "S" en B.Cu, a la izquierda de RV1-2 y debajo de RV2-2. | armado-serigrafia (ARM-3), verificado en textos.csv |
| C-5 | menor | JP1 | En B.Cu no hay ningún rótulo junto a JP1. El aviso "USB: SACAR JP1" en B.Cu está junto a la BRK. | **Corregido**: "JP1" en B.Cu, a la derecha del jumper. | armado-serigrafia (ARM-4), verificado en textos.csv |
| C-6 | menor | Q6/Q9/Q10-C | Las colas de alimentación de los RGB van en 0,6 mm. Con decenas de mA la caída es menor a 10 mV. | Sin cambios. | potencia-masa (POT-1) |
| C-7 | menor | C6/C7 | Quedan a unos 20–24 mm de pista de J1. Sirven igual como desacople general. | Opcional en una v2. | potencia-masa (POT-2) |

## Descartados
- ARM-1 (la referencia de C4 encima del valor de C5), ARM-5 (valores de F.Fab fuera del borde) y ARM-6 (valores de F.Fab sobre F.Silk): son textos de **valor** en F.Fab. El PDF de armado se genera con `--exclude-value` y F.Fab no va al gerber, así que no se ven en ningún lado.
- ARM-7 (textos con rot 180 en F.Silk): en el render se leen derechos.

## Pendientes que no se pueden revisar desde los archivos
- La altura real del LCD sobre la placa, para saber si los alambres W11, W13 y W14 pueden rozar su placa.
- PTH o NPTH: lo define el usuario.
- Los jumpers de M2 y los puntos de pin 1 siguen pendientes, como antes.

Después de las correcciones: DRC del proyecto limpio con la paridad en 0. El DRC de PCBWay solo marca DS1/R31. La etapa 0 da 0 ERROR y 0 AVISO. Se regeneraron el gerber de B.Cu y los PDF.
