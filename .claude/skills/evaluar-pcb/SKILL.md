---
name: evaluar-pcb
description: Evalúa el PCB TPOMovil contra el esquemático con un orquestador y 4 subagentes, gastando el mínimo de tokens. Usar cuando se pida revisar, evaluar o validar el PCB de TPOMovil.
---
# Evaluar el PCB de TPOMovil

Vos sos el orquestador. Los subagentes no se hablan entre sí ni lanzan otros agentes. Regla de oro: **nadie lee archivos `.kicad_*` crudos**; todo sale de las tablas de la etapa 0.

## 1. Etapa 0 (Python, sin modelo)
```
python analysis/evaluacion/extraer_pcb.py            # o --rev <commit> para un commit viejo
```
Escribe `analysis/out/<actual|rev>/`. Leé solo `checks.md` (no los CSV). Los ERROR de ahí ya son hallazgos verificados: no hace falta un agente para confirmarlos. La línea **Tipo de placa** dice si es simple faz (plancha) o doble faz (fábrica); los límites salen de las clases del `.kicad_pro`.

## 2. Subagentes (en paralelo, solo los que hagan falta)
Agentes: `pcb-fab-toner`, `pcb-paridad-pines`, `pcb-potencia-masa`, `pcb-armado-serigrafia`.

Corrida incremental: el hash de cada agente cubre solo sus tablas y su definición (no `checks.md` ni `contexto.md`; si cambiás `contexto.md` a propósito, borrá `analysis/out/cache/`). Para cada agente, tomá su hash de `hashes.json`. Si existe `analysis/out/cache/<agente>-<hash>.json`, usá ese resultado y **no lances el agente**. Si no, lanzalo con un pedido de una línea:
`Carpeta: analysis/out/<actual|rev>/. Respondé solo el JSON.`
Guardá la respuesta tal cual en el archivo de cache.

## 3. Unir y verificar
1. Juntá los ERROR/AVISO de `checks.md` y los JSON de los agentes. Unificá duplicados (misma ref y mismo problema).
2. **Cada bloqueante o importante de un agente se verifica** con un Grep puntual sobre la tabla que cita su `evidencia`. Si el dato no está o no dice eso, descartalo y anotalo en "Descartados".
3. Lo de `contexto.md` "Ya decidido" nunca es hallazgo.

## 4. Informe
`analysis/informes/<AAAA-MM-DD>.md`, en castellano y corto:
- Resumen (una línea por severidad)
- Tabla: id · sev · ref · hallazgo · acción · origen (check o agente)
- Descartados (una línea cada uno)
- Pendientes que no se pueden revisar desde los archivos (pinouts reales, jumpers)

## 5. Aplicar correcciones (solo si el pedido lo incluye)
Alcance acordado: serigrafía libre; cobre solo para corregir bloqueantes, sin cambiar el netlist; esquemático no se toca (se informa).
Después de cualquier cambio: `python analysis/helpers/regen_fab.py` y de nuevo la etapa 0. El resumen de `checks.md` tiene que quedar sin ERROR y la paridad igual.

## Validación del sistema
`--rev e443ac2^` (antes de las correcciones del 12/11/2026) tiene que dar ERROR en las etiquetas de U1, SH1 y U4 y AVISO de PDF de cobre desactualizado. Correrla en la rama simple faz: la doble no genera ese PDF y no lo puede comparar. Si algo de eso no aparece, el extractor se rompió.
