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
| HF-93 (INT-001 #1) | orquestador | P1. La semilla aún dice «CALCULATED solo sobre campos Foundation (HF-77)» en ART-071 y cita «Nashorn OQ-TR-2» en ART-073, contra HF-88 | `estado-ingesta.seed.json:504,521` | 1.9.17 | 1d11187 |
| HF-94 (INT-001 #2) | steering | P1. `reusePIN = false` como regla [C] para toda ingesta nueva, contra un job compartido con `reusePin = true` | `02-lexico-edf.md:152`, `03-pipeline.md:121`, `07-contratos-frontera.md:127`, prompt `00:24` | 1.9.17 | 1d11187 |
| HF-95 (INT-001 #3) | steering | P2. `07:126` da [C] la validación binaria contra BDIIREGI; `edf-pinning/references/decisiones-pendientes.md:27` dice que no hay implementación | `07:126` | 1.9.17 | 1d11187 |
| HF-96 (INT-001 #4) | analisis | P2. `deteccion-ambiguedades.md` no tiene paso para JDK 17 (separación por fuente sin `where`, secciones nulas) | `:116-117` | 1.9.17 | 1d11187 |
| HF-97 (INT-001 #5) | analisis | P2. La plantilla de contexto omite columnas de supuestos (04 §6) y nivel/etapa de riesgos | `contexto-ingesta.md.tpl:49,59` | 1.9.17 | 1d11187 |
| HF-98 (INT-001 #6) | analisis | P2. La plantilla de mapeo no tiene sitio para los campos que agrega el proceso | `mapeo-campos.md.tpl:9,27` | 1.9.17 | 1d11187 |
| HF-99 (INT-001 #7) | analisis | P2. `SKILL.md` indica `verificar-*.py <ingesta-id>` sin `--dir` (corrida fuera de la raíz) | `edf-analisis/SKILL.md:105-106` | 1.9.17 | 1d11187 |
| HF-100 (AUD-E0-11) | analisis, validation | P1. La verificación del insumo de Validation en el Modo 2 se quedaba en `--solo-verificar`, que da OK con las reglas de fecha del nombre inactivas y la regla de ceros como lista literal (causa de AUD-E0-01/02) | `edf-analisis/SKILL.md:101`; `checklist-entrega.md:9-10, 24-25` | Modo 2 paso 4 aplica el checklist §1-§2; `--solo-verificar` avisa (se silencia con cita de la spec) | 1d11187 |
| HF-101 (INT-007 #1, AUD-V-02) | validation | P1. Un caso de fixture con `columnas` mayor que el número de columnas se genera recortado (22 en vez de 23) sin aviso; `--solo-verificar` no contrasta el `esperado` del fixture | `render_templates.py:190-191, 592-599`; `source-spec.schema.yaml:441` | 1.9.18 | f48df0f |
| HF-102 (AUD-V-05) | validation | P2. La skill no advierte que el motor descarta las filas filtradas sin contarlas (un contador por motivo no sale de Validation) | `SparkValidator.scala:1127-1131`; `SKILL.md` | 1.9.18 | f48df0f |
| HF-103 (AUD-V-06) | validation | P2. `--solo-verificar` no avisa cuando un nombre de `nombres_invalidos` cae fuera del `file_pattern` (el motor no lo procesa; la prueba solo ejercita la capa A) | `render_templates.py`; `SKILL.md:209` | 1.9.18 | f48df0f |
| HF-104 (AUD-V-08) | validation | P2. Las pruebas generadas no afirman los valores del nombre válido, la causa TIPO_PENDIENTE_CREACION ni RQS = 1 con sev. 3 | plantillas de `SISBENValidationProcessorSpec` | 1.9.18 | f48df0f |
| HF-105 (AUD-V-09) | validation | P2. `manifest.json` no registra de qué insumo salió (ruta, sha256) | `render_templates.py` (manifest) | 1.9.18 | f48df0f |
| HF-106 (Orquestador, BIT-0053/0054) | orquestador | P2. Una pregunta que surge en la auditoría de una etapa ya iniciada y que debe responderse antes de **aprobar** la etapa (no antes de entrar) no tiene representación: marcarla bloqueante dispara la cond. 4 sobre la transición ya habilitada (habría que suspenderla, §3c) | `validar-expediente.py` cond. 4; `references/03` §1 | 1.9.18 | f48df0f |
| HF-107 (AUD-V-12) | validation, acceptance | P1. El marcador de Validation solo llega a `rejected/files/` si el `filePattern` de Acceptance acepta el mismo nombre (`SparkAcceptor.scala:131`); `verificar-claves.py` no compara los dos patrones | `verificar-claves.py`; ejemplo de Acceptance | 1.9.20 | cdae7b3 |
| HF-108 (INT-015) | validation | P2. El manifiesto guardaba la ruta del insumo tal como se pasó (absoluta del entorno), contra la nota d1 del checklist; el sha256 del manifiesto dependía de la invocación | `render_templates.py:1239` | Ruta portable (`insumos/<archivo>` o nombre); prueba | 1.9.19 · 4035dc3 |
| HF-109 (AUD-A-02) | acceptance | P2. La plantilla de pruebas afirma siempre que `accept` no contiene `isEmptyBodyFile` y `SKILL.md:247` fija «cuerpo vacío no se acepta para SISBEN» (valor del ejemplo, sin fuente); la opción de aceptar el cuerpo vacío no se puede generar | `AcceptanceExpressionsSpec.scala.tpl:146-149`; `render_templates.py:384-385`; `SKILL.md:247` | 1.9.21 | 9574ae6 |
| HF-110 (AUD-A-03) | acceptance | P2. El esquema solo admite IDs `S-ACC-nn` en `supuestos`: los supuestos del analista (SUP-T2-nnn) quedan en comentarios y `--audit` no los imprime (guardrail 8) | `source-spec.schema.yaml:254` | 1.9.21 | 9574ae6 |
| HF-111 (AUD-A-04) | acceptance | P2. Ni el simulador ni la prueba generada comprueban que cada directorio del fixture encuentre configuración por `filePattern` (con el patrón de spec §2 el simulador sigue en 6/6) | `simular_decision.py:137` | 1.9.21 | 9574ae6 |
| HF-112 (INT-027 D-1) | acceptance | P2. En los bloques `cada` y `por_cada`, `--audit` solo revisa el primer elemento de cada lista (el docstring dice «todas las ramas»): un hueco en otro elemento no aparece en la auditoría | `render_templates.py:240, 259, 292` | pendiente | pendiente |
| HF-113 (AUD-A-14) | acceptance | P2. La plantilla de la prueba cita `SparkAcceptor.scala:190-198`; el rechazo automático está en `:193-200` | plantilla `AcceptanceExpressionsSpec.scala.tpl` | pendiente | pendiente |
| HF-114 (AUD-A-15) | acceptance | P2. Nadie comprueba que el `lineage.fileName` de cada evento cumpla el `filePattern` (`SparkAcceptor.scala:596`), y `render_templates.py` genera aunque un directorio del fixture no encuentre configuración | `render_templates.py`; `simular_decision.py` | pendiente | pendiente |

## Herramienta de la corrida (HC)

| ID | Hallazgo | Corrección |
|---|---|---|
| HC-06 | La herramienta de la corrida anterior fijaba la spec 1.0.2, `reuse_pin = false` y la versión 1.9.0 en la cabecera de la bitácora | Copia para v2: spec 1.0.3, `reuse_pin = true` (job compartido), versión leída de `VERSION`, nota de decisiones humanas en la vista |
| HC-07 (AUD-E0-10) | `cmd_artefacto` no registraba el evento `propuesta` del prompt 08 (paso 6) al anotar un artefacto como `prevalidado` | El comando lo registra; evento retroactivo para ART-001..004 y ART-010 |
| HC-08 (AUD-A-11) | Al resolver una pregunta, la herramienta no la quitaba de `etapas[].preguntas_abiertas` | `cmd_pregunta` la quita al cerrarla; limpieza de las ya cerradas (PA-014). Las listas por etapa solo llevan las bloqueantes (`--etapas-bloqueadas`); PA-015 y PA-016 no lo son |
