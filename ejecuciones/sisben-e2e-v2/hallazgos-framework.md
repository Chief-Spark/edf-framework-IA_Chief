# Hallazgos del framework durante la corrida v2

Defectos del framework (skills, herramientas, plantillas) encontrados durante la corrida. Regla acordada: se registran,
se corrigen con su prueba de regresión (commit aparte en esta rama) y la corrida sigue. La numeración continúa la de la
corrida anterior (HF-01..HF-83 en `ejecuciones/sisben-e2e/hallazgos-framework.md`).

| ID | Etapa | Hallazgo | Evidencia | Corrección | Commit |
|---|---|---|---|---|---|
| HF-84 (fusión) | pinning | P1. No había referencia del comportamiento de `ColombiaIdentityMatcher` (bloqueo solo por número, regla 2, 1/2 equivalentes, JW ≥ 0,75) | `decisiones-externas/propuesta-correccion-spec-11.md` §2, §6; rama paralela | `edf-pinning/references/comportamiento-colombia-matcher.md` ([C] lo decidido, [P] lo leído en código) | 4909846 |
| HF-85 (fusión) | pinning | P2. El insumo no podía declarar el `reusePin` vigente esperado (job compartido, `true`) | `brief-herencia-pin.md` §6 | Campo en la plantilla del insumo; escalamiento N4 solo si el valor verificado difiere; el bloque no escribe la clave | 4909846 |
| HF-86 (fusión) | curation | P2. Un registro con `HOMOLOGACION_PENDIENTE` recibe un PIN nuevo duplicado sin advertencia | matcher regla 0 | Advertencia en `interpretar-salida.md` y `decisiones-y-abiertos.md` | 4909846 |
| HF-87 (fusión) | analisis | P1. La «prioridad 2 por nombre» de una spec de Colombia no existe en el matcher y no se detectaba | propuesta §2 | Ambigüedad bloqueante; `verificar-insumo-pinning.py` da error | 4909846 |
| HF-88 (fusión) | state_calculation | P0. La skill exigía `where` por fuente; en JDK 17 no hay Nashorn. Sin `where`, MRV toma el evento más reciente de cualquier fuente y la sección sale con nulos | `Pregunta-R26.md` §2; `MostRecentValue.scala:16-24`, `CalculationStateCalculator.scala:146-163` | Nunca `where`/`CALCULATED`; separación con `plugin.recentBy` + `defaultValue` ([P]) o decisión del PO; sin separación = hallazgo | 4909846 |
| HF-89 (fusión) | analisis | P1. No se preguntaba si el archivo es carga completa o delta ni cómo llegan las salidas | `Pregunta-R26.md` §7 | Pregunta obligatoria; `tipo_carga` en los insumos | 4909846 |
| HF-90 (fusión) | acceptance | P0. Nada impedía `inferDelete` habilitado con archivo delta (borraría a los ausentes) | `Pregunta-R26.md` §7 | Error del generador con `delta` o sin `tipo_carga` | 4909846 |
| HF-91 (fusión) | synthesis | P1. Igual para `shouldFilterDeletedEvents = true` | ídem | Hallazgo del verificador; ruta HOCON [PM] | 4909846 |
| HF-92 (fusión) | analisis, acceptance | P2. Fuentes «Full Load / no hay delta» y «se supone inferDelete» vigentes | `curation-pinning-sisben.md`, `especificacion-sisben.md` | Marcadas [S]; QP en el glosario | 4909846 |

## Herramienta de la corrida (HC)

| ID | Hallazgo | Corrección |
|---|---|---|
| HC-06 | La herramienta de la corrida anterior fijaba la spec 1.0.2, `reuse_pin = false` y la versión 1.9.0 en la cabecera de la bitácora | Copia para v2: spec 1.0.3, `reuse_pin = true` (job compartido), versión leída de `VERSION`, nota de decisiones humanas en la vista |
