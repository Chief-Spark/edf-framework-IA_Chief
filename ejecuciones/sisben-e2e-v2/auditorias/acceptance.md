# Auditoría de la etapa Acceptance — SISBEN, corrida v2 (fase 1: el insumo)

| Campo | Valor |
|---|---|
| Versión | 1.0.0 |
| Fecha | 2026-11-29 |
| Estado | Dictamen del auditor independiente. No aprueba: la aprobación la registra el Orquestador |
| Auditor | Auditor independiente de la etapa Acceptance (agente). No participó en INT-020 ni vio el trabajo del analista; revisó desde cero |
| Framework | EDF/Oxygen 1.9.20 (`VERSION`) |
| Objeto | ART-020, `EXP/insumos/source-spec-acceptance.yaml` v1.0.0, sha256 `a4592622c157b2bd5105da5e9808709856b9ec5243eb00165d42d0414ce46594` (recalculado: coincide) |
| Fuentes | `EXP/fuentes/hu-sisben.md` 1.0.3; `EXP/fuentes/spec-sisben.md` 1.0.3 (§2, §7, §8, §10.3, §14, §15, Anexo A); muestra `EXP/fuentes/muestra/`; insumo aprobado `EXP/insumos/source-spec-validation.yaml` v1.2.0 (APR-005, sha256 `541b1a70…`); condiciones de APR-006 en `EXP/estado-ingesta.json:806-808`; `.kiro/skills/edf-acceptance/` (SKILL, references, esquema, plantillas, scripts, `assets/checklist-entrega.md`); `Motor-Oxigen/oxygen-acceptance`, `oxygen-validation`, `oxygen-curation` (solo lectura) |

Rutas relativas a `ejecuciones/sisben-e2e-v2/` salvo que empiecen por `.kiro/`, `tools/` o `Motor-Oxigen/`. `EXP` = `expedientes/sisben`; `INS` = `EXP/insumos/source-spec-acceptance.yaml`; `VAL` = `EXP/insumos/source-spec-validation.yaml`; `SKA` = `.kiro/skills/edf-acceptance`; `ACC` = `Motor-Oxigen/oxygen-acceptance/src/main/scala/com/experian/edf/oxygen/acceptance`; `SV` = `Motor-Oxigen/oxygen-validation/src/main/scala/com/experian/edf/oxygen/validation/engines/SparkValidator.scala`. Scratchpad del auditor (`SCR`): `/tmp/claude-0/-home-user-edf-framework-IA-Chief/17fd989e-8dfc-5ea8-ad37-44be188bb6cf/scratchpad/v2-aud-acc/`.

Escala de severidad (la de `auditorias/analisis.md` y `auditorias/validation.md`): **P0** = resultado incorrecto que nadie detectaría o guardrail roto; **P1** = una regla de la HU o la spec no queda implementada, o una regla del framework se incumple; hay que corregirlo antes de aprobar; **P2** = mejora o corrección menor que no cambia ningún valor desplegable. Los IDs `AUD-A-nn` son **locales** a este informe.

## 1. Alcance

| Incluido | Excluido |
|---|---|
| El insumo ART-020 completo: IN-01..IN-08, `tipo_carga`, condiciones, `fileActions`, supuestos, fixture, comentarios de cabecera y sus citas | Los artefactos de la propuesta (ART-021..023): todavía no existen (`EXP/estado-ingesta.json`, `ausente`) |
| La generación local del insumo con la skill (`render --audit`, simulador, `hocon_check`, suite) en `SCR/gen/`, solo como prueba | Compilar o ejecutar Scala, Spark, Maven o Java (prohibido por la tarea y por `SKA/SKILL.md:85-91`); el fork y el `inner` real |
| El recorrido del motor que sustenta D-A01 (condición 2 de APR-006) | El orden de los bloques del `inner` del fork (PA-013, condición 3 de APR-006): no está en el repositorio |

La etapa `validation` está `aprobada` con `transicion_habilitada: false` (`EXP/estado-ingesta.json`, etapa `validation`). Eso no afecta al insumo, pero el Paso 0.2 de la skill (`SKA/SKILL.md:25`) no deja generar la propuesta hasta que se apruebe la transición validation → acceptance.

## 2. Dictamen del insumo

**AJUSTES.** El insumo no tiene P0. Tiene un P1 que solo se cierra con la respuesta a PA-014 (AUD-A-01). Hoy `rechazo_automatico` está `abierto` sobre un valor desplegable (`accept`), y PA-014 es bloqueante, así que el insumo no puede aprobarse tal como está. Con la respuesta, el analista publica una versión nueva:

- **Opción (a), rechazar el cuerpo vacío.** Solo cambian el marcador de SUP-T2-001 (`[A:PA-014]` → `[C]`), `rechazo_automatico.estado` y la versión. Ningún valor desplegable cambia.
- **Opción (b), aceptar el cuerpo vacío.** Cambian `accept` y el fixture 910006, y antes hay que corregir el framework (AUD-A-02).

Todo lo demás cumple:

- **Condición 2 de APR-006.** El `filePattern` acepta `…/SISBEN_EXPERIAN_202601.txt`, y lo verifiqué en el código (§3.1).
- **Carga delta.** `tipo_carga: delta`, con `inferDelete` y `explicitDelete` deshabilitados.
- **FQS.** El umbral 0.90 y la fórmula del FQS siguen HU R-21/R-22 y spec RQ-02/RQ-03.
- **IN-05.** Es igual, código por código, al insumo de Validation v1.2.0.
- **Fixture.** Es sintético y cubre los tres escenarios de HU §5.2.
- **PII.** No hay.

Los P2 no bloquean la aprobación.

## 3. Verificaciones

### 3.1 D-A01 y condición 2 de APR-006 (AUD-V-12 / HF-107), comprobado en el código

| Paso | Evidencia | Resultado |
|---|---|---|
| 1. Validation selecciona el archivo sin marca de tiempo | `VAL:79` `file_pattern` D-05 (marca opcional, `txt|TXT`) | `…/prepared/SISBEN_EXPERIAN_202601.txt` cumple el patrón |
| 2. Nombre del directorio del marcador | `SV:309` (`fileNameOnly + "." + suffix`), `SV:1092` (`+ "." + fileId`), `SV:399` (`errorInFileName`, eventType −1002) | `validated/SISBEN_EXPERIAN_202601.txt.errorInFileName.<fileId>` |
| 3. Clave con la que Acceptance busca su configuración | `ACC/engines/SparkAcceptor.scala:131` (`removeFileExtension(fullPathFileName) matches elem._1`), `:152-157` (dos `FilenameUtils.removeExtension` si la ruta contiene `errorIn`; import `:13`) | `…/validated/SISBEN_EXPERIAN_202601.txt` |
| 4. `filePattern` de Acceptance | `INS:61` = `VAL:79`, carácter a carácter | La clave del paso 3 coincide (`String.matches`, coincidencia total). Con el patrón de spec §2 (`spec-sisben.md:38`) no coincide y el motor registra «No acceptance configuration found» (`:144-146`) |
| 5. Rechazo automático | `:165` y `:193-200` (`errorInFileName` en el nombre); `:166`: `customReason…` vale `false` por defecto | `moveFileToRejected` (`:182`) |
| 6. Llegada a `rejected/files/` | `:544-555`: `REJECTED_FILES_DIRECTORY` (`:54`) + `removeExtension(nombre)` + `.` + `fileId` | `rejected/files/SISBEN_EXPERIAN_202601.txt.errorInFileName.<fileId>`; `markDatasetAsFailed` con el motivo `errorInFileName` (`:180`) |
| 7. Cruce exhaustivo propio (`SCR/hf107.py`, `SCR/hf107.txt`) | Réplica de `FilenameUtils.removeExtension`. Prefijos `''`, `RT_`, `EP_`, `QP_`, `X`; tres periodos; cuatro formas de marca; extensiones `txt`, `TXT`, `Txt`, `csv`; los cuatro marcadores | 30 nombres seleccionados por Validation, 150 salidas: **150 encuentran configuración en Acceptance**. Con el patrón de spec §2 fallan 50 (todas las variantes sin marca de tiempo) |
| 8. Herramienta del framework | `python3 tools/verificar-claves.py --dir EXP/insumos` (`SCR/verificar-claves.txt`) | Coherente: 12 nombres, rc 0. Control negativo con el patrón de spec §2 (`SCR/neg/insumos/`): `X FILEPATTERN` en `SISBEN_EXPERIAN_202601.txt` y `.TXT`, rc 1 |
| 9. Regla de registro con `lineage.fileName` sin marca | `:596` (`getAcceptanceInfo(lineage.fileName)`); clave `lineage_fileName_sin_marca_de_tiempo` (`INS:71`) | Coincide. En el marcador no se llega a ese paso: el rechazo es automático |

**La condición 2 de APR-006 se cumple.** El marcador del archivo sin marca de tiempo llega a `rejected/files/`. Ese tramo de HU §5.1 depende todavía de que Validation emita el marcador, lo que queda pendiente en RG-012 (c), y de la confirmación del dueño de la spec sobre SUP-APR-02 (AUD-A-08).

### 3.2 Resto del insumo

| # | Qué | Evidencia | Resultado |
|---|---|---|---|
| V1 | Esquema y huecos | `render_templates.py --spec SCR/spec.yaml --out SCR/gen --audit` (`SCR/render.txt`) | rc 0. Todos los huecos de las ramas activas están llenos; ACC-TPL-03 se omite (S-ACC-01) y ACC-TPL-04 no se emite |
| V2 | Simulación | `simular_decision.py --spec SCR/spec.yaml` (`SCR/sim.json`) | 6/6 archivos y 2/2 umbrales alternativos coinciden. 910001: 19 aceptados y 1 rechazado (= spec §15) |
| V3 | HOCON | `hocon_check.py SCR/gen/hocon/*.conf` (`SCR/hocon.txt`) | Parsea, rc 0. `reject` en sintaxis nueva; `accept` en sintaxis antigua con la misma escala |
| V4 | Suite de la skill | `python3 -m pytest scripts/tests -q` (`SCR/pytest.txt`) | 170 pasan y 1 se omite |
| V5 | `tipo_carga: delta` (HF-90) | `INS:43`, `:136-141`; `render_templates.py:480-493`. Control negativo `SCR/neg/infer2.yaml` | `inferDelete` y `explicitDelete` en `false`, sin `contextualOverride` en el HOCON (`SparkAcceptor.scala:452-461`, `:675-682`). Con `inferDelete: true` el generador da error HF-90. Spec §10.3 y `contexto-ingesta.md:27-29,71` [C] |
| V6 | Umbral y fórmula | `INS:76-93`; HU R-21/R-22 (`hu-sisben.md:87-88`); spec RQ-02/RQ-03 (`spec-sisben.md:133-134`); Anexo A `handoff_acceptance` (`:536-538`) | `average("qs.RQS")` sobre lo que llega a Acceptance: los menores no llegan (RF-02) y los duplicados conservan RQS 1 (R-21). `accept >= 0.90` y la condición `< 0.90` son complementarios, con una sola escala. La frontera 9/10 se acepta (910003). En HU §5.2, «parametrizable» se cubre con `umbrales_alternativos` 0.95 (HF-23) sin tocar la configuración desplegable |
| V7 | Regla de registro | `INS:96-100`; spec RQ-04; `ACC/util/RecordValidationParser.scala:30-37`, `:107-115` | `errorlevelNotIn` y `errorcodeNotIn` comparan subcadenas sobre la lista unida. No hay riesgo, porque los niveles tienen un carácter (`1`, `3`, `""`) y ningún código es subcadena de otro (spec §8) |
| V8 | IN-05 frente a Validation v1.2.0 | Cruce programático (`campos[].codigo`, `reglas_entre_campos`, `codigos_especiales`, `quality_scores`) | 29 códigos: los 20 de sev. 1 y los 9 de sev. 3 son iguales. `RQS` con `anulan_niveles ["1"]`. `filas_footer: 0` y `historic_attributes: false`, así que no hay `errorInFooter` ni `errorInHistoricAttributes`. Los marcadores son los tres declarados. Los 8 pares código/nivel del fixture coinciden con su severidad en Validation |
| V9 | Fixture frente a HU §5.2 y spec §15 | `INS:186-302`; muestra, líneas 2-21 | **Aceptado**: 910001 reproduce la muestra (tipos 3/5/6/8 en las mismas posiciones; línea 21 `Grupo Z` → `ERR_016`; el menor de la línea 22 no llega). **Rechazado**: 910002, FQS 0.60, con un duplicado de RQS 1 y `SISBEN_ACC_001`. **Parametrizable**: FQS_095 y FQS_094. También cubre la frontera (910003), sev. 3 sin rechazo y los tres marcadores. Las épocas cuadran con los nombres (receivedDate 05-09/02/2026 09:30 −05:00; fileAsOfDate = 31/01/2026 Bogotá; asOfDate = 10/01/2026, HU §5.3). Excepciones en AUD-A-05 |
| V10 | Datos sintéticos y PII | `INS:205-302`; checklist C (`SKA/assets/checklist-entrega.md:38-44`) | `eventId` `SINT-*`. Los documentos son los de la muestra sintética (spec, cabecera «Datos»). No hay nombres ni apellidos (`validatedRecordJson` solo trae tipo y número). Sin credenciales y sin rutas locales: solo `s3://colombia-data/…` de spec §14 |
| V11 | Citas al motor en la cabecera | `INS:17-20`, `:25`, `:28`, `:155` | Todas exactas: `SparkAcceptor.scala:131`, `:152-157`, `:166`, `:193-200`, `:544-555`; `SparkValidator.scala:615-627` |
| V12 | No se copió el ejemplo de la skill | `SKA/SKILL.md:147` (`RQS_BAJO_UMBRAL_SISBEN`, `SISBFA00001`); `SKA/assets/examples/sisben/` | Nombre, reasonCode, rutas, fixture y fechas son propios |
| V13 | Guardrails y checklist A/B/C | `SKA/SKILL.md:93-106`; checklist | Cumplidos. Excepción: guardrail 8 / checklist A:23-26 y B:36 para los SUP-T2 (AUD-A-03) |

### 3.3 Supuestos

| ID | Valor | Evaluación |
|---|---|---|
| SUP-T2-001 `[A:PA-014]` | `aceptar_cuerpo_vacio: false` | Lo que describe es correcto. Un delta sin registros, o con todas sus filas filtradas, queda sin eventos (`SV:1127-1131`, `:616`) y Validation emite `errorInEmptyFileBody` (`SV:620-627`). Como `accept` no contiene `isEmptyBodyFile`, el motor lo rechaza automáticamente (`SparkAcceptor.scala:198`). Está bien marcado como abierto, porque decide un valor desplegable |
| SUP-T2-002 `[P]`/`[PM]` | `FQS_BAJO_UMBRAL_SISBEN` / `SISBEN_ACC_001` | Razonable: el nombre incluye la fuente (exigido por `render_templates.py`), el código tiene 14 caracteres y no es subcadena de ninguno de spec §8. La unicidad global es el `[PM]` del checklist B:30. Falta que lo registre el dueño de la spec (AUD-A-07) |
| SUP-T2-003 `[P]` | `customReasonForAutomaticRejectionEnabled: false` | Razonable. Spec RQ-05 no pide `reasonCode` para los marcadores, y con `true` el resultado sería el mismo: los eventos del marcador no traen `RQS`, la condición vale `false` y el archivo va igual a `rejected/files/` por `:179-183` |
| S-ACC-01, 04, 05 | Catálogo de la skill | Declarados en `supuestos` e impresos por `--audit`; los textos concretan los datos de la spec (HF-29) |

### 3.4 PA-014: si está bien planteada y si falta otra pregunta

**Está bien planteada.** Nombra el disparador con su evidencia (`SV:615-627`), la laguna de las fuentes (HU R-22 y spec RQ-03 no definen el FQS sin registros) y las dos opciones. También dice que cambia `accept`, que se despliega, y por eso es bloqueante, con razón. Sugiero que el aprobador tenga en cuenta, o que se agregue a la ficha:

1. **El motor no distingue los dos casos.** «Sin novedades» y «todas las filas filtradas (solo menores)» producen el mismo marcador. La respuesta vale para los dos, y separarlos exigiría cambiar el motor.
2. **Opción (b) completa.** Habría que escribir la expresión exacta, p. ej. `accept = "isEmptyBodyFile or average(\"qs.RQS\") >= 0.90"`, en sintaxis antigua (`ACC/util/ExternalActionParser.scala:94-98`, `:105`). El motor la detecta por subcadena (`SparkAcceptor.scala:198`, `:380`, `:416`). El evento del marcador (eventType −1005) llega a `accepted/` y Curation lo omite (`SparkCurator.scala:176-177`). **Hoy la skill no puede generar (b)** sin que falle su propia prueba (AUD-A-02).
3. **Consecuencias de (a).** El archivo va a `rejected/files/`, se reporta como rechazo en `RPT_SISBEN_ACCEPTANCE_PROCESADOS` y, por contrato, puede llegar al DNP (RG-013). Conviene decir quién decide: el PO y el dueño de la spec, que agregaría la regla a spec §7.

**Falta otra pregunta, no bloqueante:**

- **Para el dueño del reporting estándar y el de la spec** (AUD-A-06): de dónde sale `RPT_SISBEN_ACCEPTANCE_RECHAZADOS` («registros con RQS 0», obligatorio por contrato con el DNP), dado cómo reparte el motor los registros entre `rejected/files/` y `rejected/records/`.
- **Para el dueño de la spec** (AUD-A-07): si se registra `SISBEN_ACC_001` en spec §8.

## 4. Hallazgos

| ID | Clasif. | Sev. | Hallazgo | Evidencia | Corrección |
|---|---|---|---|---|---|
| AUD-A-01 | insumo | **P1** | `rechazo_automatico` queda `abierto` sobre un valor desplegable. Con `aceptar_cuerpo_vacio: false`, `accept` sale sin `isEmptyBodyFile`. Depende de PA-014, que es bloqueante, así que el insumo no puede aprobarse en su estado actual | `INS:24-25`, `:102-106`, `:300`; `EXP/estado-ingesta.json:1041-1051` (PA-014, `bloqueante: true`) | Responder PA-014. Con (a): v1.0.1 con SUP-T2-001 `[C]` (citando la respuesta) y `estado: cerrado`. Con (b): `accept` con `isEmptyBodyFile`, `aceptar_cuerpo_vacio: true`, 910006 `decision_esperada: aceptado`, revisión §3c, y antes AUD-A-02 |
| AUD-A-02 | framework | **P1** (si PA-014 = b) · P2 si no | La skill no puede generar un `accept` que acepte el cuerpo vacío. La plantilla de pruebas afirma siempre `!FileAccept.contains("isEmptyBodyFile")`, sin mirar `aceptar_cuerpo_vacio`. El generador solo verifica un sentido (`isEmptyBodyFile` ⇒ `true`), no el inverso. El contrato de salida de la skill afirma «Cuerpo vacío: no se acepta para SISBEN», un valor del ejemplo histórico que no sale de ninguna fuente y puede sesgar la decisión | `SKA/assets/templates/AcceptanceExpressionsSpec.scala.tpl:146-149` (RF-ACC-02 del requisito histórico); `SKA/scripts/render_templates.py:384-385`; `SKA/SKILL.md:247` | Condicionar la aserción a `rechazo_automatico.aceptar_cuerpo_vacio` (si es `true`, exigir `isEmptyBodyFile` y que el marcador de cuerpo vacío quede «aceptado»). Agregar la verificación inversa en `verify_spec`. Reescribir `SKILL.md:247` como regla general («según `aceptar_cuerpo_vacio` del insumo»). Agregar una prueba de la suite para (b) |
| AUD-A-03 | framework | P2 | Los supuestos del insumo (SUP-T2-001..003) no se pueden declarar en el bloque `supuestos`, porque el esquema solo admite IDs `S-ACC-nn`. Quedan en comentarios, `--audit` no los imprime y la propuesta del Paso 4 no los listaría. Eso choca con el guardrail 8 y con el checklist A:23-26 y B:36 | `SKA/assets/schema/source-spec.schema.yaml:246-257` (`pattern: "^S-ACC-\\d{2}$"`); `INS:23-30`; `SCR/render.txt` (solo S-ACC-01/04/05); `SKA/SKILL.md:104-106`, `:208-209` | Admitir en el esquema los IDs de los supuestos del insumo (`SUP-…`) o un bloque `supuestos_insumo` que el generador imprima con su marcador y su dueño. Mientras tanto, el Orquestador copia SUP-T2-001..003 en la entrega |
| AUD-A-04 | framework | P2 | Ni el simulador ni la prueba generada comprueban que cada directorio del fixture encuentra configuración (paso E3). Deciden el marcador solo por el nombre. Con el `filePattern` de spec §2, el simulador sigue dando 910004 como `rechazo_automatico` (6/6 coinciden), cuando el motor no lo procesaría. Hoy solo protegen las `claves_de_prueba`, escritas a mano, y `verificar-claves.py` | `SKA/scripts/simular_decision.py:137`; plantilla `AcceptanceExpressionsSpec.scala.tpl:96-101`, `:196`; `SparkAcceptor.scala:131`, `:144-146`; control negativo en `SCR/neg/` | En el simulador, aplicar `removeFileExtension` + `filePattern` a cada directorio y devolver «sin_configuracion». En ACC-TPL-05, agregar una prueba de que `engineFileKey(dir)` coincide con `FilePattern` para cada directorio del fixture |
| AUD-A-05 | insumo | P2 | Los eventos de marcador no reproducen lo que escribe Validation. Validation pone `asOfDate = lineage.receivedDate` y `errorCodes = validationResult.errors`. En el fixture, 910005 y 910006 tienen `asOfDate` 1770301800000, distinto de su `receivedDate`; 910004 y 910005 traen `errorCodes: []`, cuando Validation llevaría `SISBEN_ERR_024` y `SISBEN_ERR_025` (`VAL` `codigos_especiales`). Con SUP-T2-003 = `false` no cambia la decisión; pesaría si `customReason` pasara a `true` | `SV:303-304`; `INS:284` (receivedDate) frente a `:290`, `:296` frente a `:302`; `INS:278`, `:290` | `asOfDate` = `receivedDate` del archivo; `errorCodes` con `{errorCodeValue: SISBEN_ERR_024, errorLevel: "1"}` en 910004 y `SISBEN_ERR_025` en 910005 (910006 sin errores, `SV:626`) |
| AUD-A-06 | spec | P2 | `RPT_SISBEN_ACCEPTANCE_RECHAZADOS` («registros con RQS 0», obligatorio con el DNP) no sale tal cual de ninguna ruta del motor. En un archivo aceptado, `rejected/records/` también trae los duplicados, que tienen RQS 1. En un archivo rechazado completo, los registros con RQS 0 se quedan en `rejected/files/`. No hay pregunta abierta sobre esto | `spec-sisben.md:375`; `SparkAcceptor.scala:445`, `:577` (registros), `:549` (archivo completo); `INS:241` | Abrir una pregunta no bloqueante para el dueño del reporting estándar y el dueño de la spec (como PA-012): el reporte lee las dos rutas y filtra por `errorLevel = "1"`, o la spec ajusta su definición |
| AUD-A-07 | spec | P2 | `SISBEN_ACC_001` es un código nuevo que no está en spec §8, que se presenta como el catálogo completo de códigos | `spec-sisben.md:140-163`; `INS:26-27`, `:86` | El dueño de la spec lo registra en §8 (o fija otro); hasta entonces sigue como SUP-T2-002 `[P]`. Puede ir en la misma propuesta que lleva D-01..D-05 al Anexo A |
| AUD-A-08 | insumo | P2 | D-A01 está marcado `[C]`, pero hereda D-05 de Validation, que se apoya en SUP-APR-02 (opción (a) de PA-011, simulada). El dueño de la spec todavía tiene que confirmarla «antes de integrar o certificar». El insumo no dice que, si el dueño elige (b), D-A01 se revierte junto con D-05 | `INS:14-21`, `:57`; `EXP/estado-ingesta.json:1005-1015` (PA-011, respuesta SUP-APR-02) | Agregar en la cabecera de D-A01: «depende de SUP-APR-02; si el dueño de la spec elige (b) en PA-011, D-A01 se revierte por §3c junto con D-05» |
| AUD-A-09 | insumo | P2 | En HU §5.2, «pasan a accepted los registros … sin marca OxygenDuplicate» solo se prueba a nivel de expresión: el único duplicado está en 910002, que se rechaza completo. Tampoco hay un caso justo por debajo de 0.90 con el umbral desplegado (el más cercano es 0.60) | `hu-sisben.md:235`; `INS:241`; `SCR/sim.json` (910002: 0 aceptados, 0 rechazados) | Agregar un archivo aceptado con un duplicado (p. ej. 910011: 9 válidos, 1 duplicado de RQS 1 y 1 sev. 1, con FQS 10/11 ≈ 0.909, que acepta 9) y uno con FQS 0.89 (rechazado con `SISBEN_ACC_001`) |
| AUD-A-10 | framework | P2 | ART-020 está registrado como `prevalidado` sin campo `hash`. El sha256 solo aparece en el texto libre de `reportada_por`, así que el registro no fija qué versión se aprueba (el mismo patrón que AUD-V-14 de Validation) | `EXP/estado-ingesta.json:290-302` frente a ART-010 (`hash: sha256:541b1a70…`) | El Orquestador registra `hash: sha256:a4592622c157b2bd5105da5e9808709856b9ec5243eb00165d42d0414ce46594`. La herramienta de la corrida (`cmd_artefacto`) debería exigir el hash al pasar a `prevalidado` |

Observaciones del motor, que no son hallazgos del insumo:

- `removeFileExtension` y `shouldAutomaticReject` buscan `errorIn` o el marcador como subcadena de la **ruta** o del nombre (`SparkAcceptor.scala:153`, `:194-198`). Las rutas de spec §14 no contienen esas cadenas.
- La configuración se elige con `acceptanceConfig.find`, que devuelve la primera coincidencia (`:131`). El riesgo de solape con otra ingesta es PA-013 (condición 3 de APR-006), que el insumo ya declara (`INS:21`).

## 5. Resumen para el Orquestador

| Severidad | Insumo | Spec | Framework | Motor |
|---|---|---|---|---|
| P0 | — | — | — | — |
| P1 | AUD-A-01 (PA-014) | — | AUD-A-02 (solo si PA-014 = b) | — |
| P2 | AUD-A-05, 08, 09 | AUD-A-06, 07 | AUD-A-03, 04, 10 | — |

La condición 2 de APR-006 (AUD-V-12 / HF-107) **se cumple** en el insumo y está comprobada en el código (§3.1). La condición 3 (PA-013) sigue a cargo del ingeniero al fusionar el `inner`.

## 6. Re-auditoría por diferencia: ART-020 v1.1.0

| Campo | Valor |
|---|---|
| Objeto | `INS` v1.1.0, sha256 `cdba97f1eb49679b6e1a40764aadce66c4b6209498a3ef1993c42658febaab72` (recalculado: coincide) |
| Base | v1.0.0 (`a4592622…`), leída con `git show 0d4a214:…` (solo lectura) en `SCR/v110/v100.yaml` |
| Método | `diff` de texto más comparación estructurada (YAML cargado) de todos los bloques y de cada evento del fixture; las verificaciones de §3 se repitieron sobre la v1.1.0, con salidas en `SCR/v110/` |

En esta sección, `INS:nn` remite a la v1.1.0.

### 6.1 Qué cambió

| Bloque | Cambio | Evaluación |
|---|---|---|
| Valores desplegables (`archivo`, `calidad`, `condiciones`, `fileActions`, `registro`, `intervencion_manual`, `contextual_override`, `tipo_carga`, `diagnostico_validation`, `severidades`) | **Ninguno** (comparación estructurada) | — |
| `rechazo_automatico` | Solo cambia `estado`: `abierto` → `cerrado` (`INS:122`). `aceptar_cuerpo_vacio: false` y `customReason…: false` no cambian | Correcto con SUP-APR-03, que eligió la opción (a) (`EXP/estado-ingesta.json:1041-1051`, PA-014 `resuelta`) |
| Cabecera | SUP-T2-001 pasa a `[P] SUP-APR-03`, con las reglas que lo sostienen (`INS:26-31`). D-A01 declara que depende de SUP-APR-02 y que se revierte con D-05 (`INS:22-23`). Hay un registro de cambios (`INS:38-47`) | Correcto. `[P]` es el marcador adecuado: la decisión del aprobador está simulada y la confirma el dueño real |
| `supuestos` | S-ACC-05 dice «nueve directorios» en vez de «seis» | Coherente con el fixture |
| Fixture: marcadores | 910004 lleva `SISBEN_ERR_024` (nivel `1`) y 910005 lleva `SISBEN_ERR_025` (nivel `1`), los dos con `esperado_registro: false`. 910005 y 910006 pasan a `asOfDate = receivedDate`. 910006 sigue sin errores. Los demás campos no cambian | Igual que `SV:303-304` y `:626`. Con un código de nivel 1, el evento no cumple `recordAcceptance`, y eso no cambia la decisión del archivo, que es un rechazo automático. `errorCodeName`, `messageKey` y `errorType` son `[P]` (`INS:44`) y no los lee ninguna expresión |
| Fixture: 910011 | 11 eventos: 10 con RQS 1, de ellos un duplicado (`SINT-D-10`, clave `6|1000000401`, sobreviviente `SINT-D-01`), y 1 con sev. 1 (`ERR_021`). FQS 10/11 ≈ 0.909 → aceptado, **9 aceptados** | Cubre HU §5.2 («sin marca OxygenDuplicate») con un archivo aceptado |
| Fixture: 910012 | 100 eventos, 89 con RQS 1 → FQS 0.89 → rechazado con `SISBEN_ACC_001` | Frontera inferior con el umbral desplegado |
| Fixture: 910013 | «Solo menores»: un evento −1005 con `asOfDate = receivedDate`, sin errores → rechazo automático | Documenta SUP-APR-03. Para el motor, 910013 y 910006 son indistinguibles (el mismo marcador, §3.4 punto 1): el caso prueba la decisión, no una ruta distinta |
| Fixture: el resto | 910001..910003 y `umbrales_alternativos` no cambian | — |

Datos sintéticos: los 118 eventos que cambiaron o son nuevos llevan `eventId` `SINT-*`, su `validatedRecordJson` solo trae `TIP_DOCUMENTO` y `NUM_DOCUMENTO` con documentos sintéticos, y no traen nombres. No hay PII.

### 6.2 Verificaciones repetidas

| Verificación | Resultado |
|---|---|
| `render_templates.py --audit` (`SCR/v110/render.txt`) | rc 0; ACC-TPL-01, 02, 05 y 06 (9 directorios); ACC-TPL-03 omitido; S-ACC-01/04/05 |
| **El HOCON no cambia** | `diff -r SCR/gen/hocon SCR/v110/gen/hocon` sin diferencias. sha256 de `sisben-acc-tpl-01-acceptance-block.conf` `b06b642c…` y de `sisben-acc-tpl-02-file-conditions.conf` `50f964b8…`, los mismos de la v1.0.0 |
| `hocon_check.py` (`SCR/v110/hocon.txt`) | rc 0 |
| `simular_decision.py` (`SCR/v110/sim.json`) | **9/9 archivos y 2/2 umbrales alternativos coinciden**: 910001 acepta 19 (1 rechazado); 910003 acepta 9 (1 rechazado); 910011 acepta 9 (2 rechazados); 910002 y 910012 se rechazan con `SISBEN_ACC_001`; 910004/05/06/13, rechazo automático |
| `tools/verificar-claves.py --dir EXP/insumos` (`SCR/v110/verificar-claves.txt`) | Coherente, 12 nombres, rc 0 |
| Cruce propio HF-107 (`SCR/v110/hf107.py`, que ahora lee los patrones de los dos insumos; `SCR/v110/hf107.txt`) | 30 nombres seleccionados por Validation, **150 de 150** salidas con configuración en Acceptance; 50 fallarían con el patrón de spec §2. La condición 2 de APR-006 sigue cumplida |
| Suite de la skill (`SCR/v110/pytest.txt`) | 170 pasan y 1 se omite |

### 6.3 Estado de los hallazgos

| ID | Estado | Motivo |
|---|---|---|
| AUD-A-01 | **Cerrado** | PA-014 resuelta (SUP-APR-03, opción a); `rechazo_automatico.estado: cerrado` (`INS:122`); SUP-T2-001 `[P]` citando la decisión |
| AUD-A-02 | Cerrado en el insumo; sigue en el framework como **HF-109** (lote 1.9.21) | Con la opción (a) deja de bloquear: el `accept` sin `isEmptyBodyFile` pasa la aserción de la plantilla. Baja a P2 |
| AUD-A-03 | Sigue en el framework como **HF-110** (lote 1.9.21) | No bloquea. SUP-T2-001..003 siguen solo en comentarios (`INS:25-36`); el Orquestador los copia en la entrega mientras tanto |
| AUD-A-04 | Sigue en el framework como **HF-111** (lote 1.9.21) | No bloquea. El cruce propio y `verificar-claves.py` cubren el riesgo para este insumo |
| AUD-A-05 | **Cerrado** | §6.1, marcadores |
| AUD-A-06 | Trasladado a **PA-015** (abierta, no bloqueante) | `EXP/estado-ingesta.json`, PA-015 |
| AUD-A-07 | Trasladado a **PA-016** (abierta, no bloqueante) | `EXP/estado-ingesta.json`, PA-016 |
| AUD-A-08 | **Cerrado** | `INS:22-23` |
| AUD-A-09 | **Cerrado** | 910011 y 910012 (§6.1) |
| AUD-A-10 | **Abierto** (framework, P2) | ART-020 sigue `prevalidado` sin campo `hash` (`EXP/estado-ingesta.json:290-302`). El mensaje del coordinador no lo menciona. El Orquestador debe registrar `sha256:cdba97f1…` antes de aprobar, para que la aprobación quede atada a la v1.1.0 |

### 6.4 Hallazgo nuevo

| ID | Clasif. | Sev. | Hallazgo | Evidencia | Corrección |
|---|---|---|---|---|---|
| AUD-A-11 | framework | P2 | El registro de la etapa `acceptance` está desfasado. Su lista `preguntas_abiertas` todavía dice `["PA-014"]`, aunque PA-014 está `resuelta`, y no incluye PA-015 ni PA-016, que están abiertas y tienen `etapa_afectada: acceptance`. La condición 4 del checklist de bloqueo puede leer la lista de la etapa | `EXP/estado-ingesta.json:344-346` (etapa `acceptance`) frente a `:1041-1051` y las fichas PA-015/PA-016 | El Orquestador actualiza la lista de la etapa a `["PA-015", "PA-016"]` y regenera `estado-ingesta.md` |

### 6.5 Dictamen de la v1.1.0

**APROBADO.** No quedan P0 ni P1. El HOCON desplegable es el mismo, byte a byte, que el que auditó §3, y los únicos cambios están en las marcas, la cabecera y el fixture, todos verificados. La condición 2 de APR-006 sigue cumplida, y la condición 3 (PA-013) sigue a cargo del ingeniero al fusionar el `inner`.

Quedan abiertos, sin bloquear:
- **Antes de registrar la aprobación:** el Orquestador corrige AUD-A-10 y AUD-A-11.
- **En el framework:** HF-109..111, a cargo del lote 1.9.21.
- **Preguntas al dueño de la spec y al del reporting:** PA-015 y PA-016.
- **Confirmaciones de los dueños reales:** SUP-APR-02 y SUP-APR-03, que hoy son decisiones simuladas.

| Severidad | Insumo | Spec | Framework | Motor |
|---|---|---|---|---|
| P0 | — | — | — | — |
| P1 | — | — | — | — |
| P2 abiertos | — | PA-015, PA-016 (antes AUD-A-06/07) | AUD-A-10, AUD-A-11; HF-109..111 (antes AUD-A-02/03/04) | — |

## 7. Fase 2: la propuesta `EXP/propuestas/acceptance/` (framework 1.9.21)

| Campo | Valor |
|---|---|
| Objeto | ART-021 `hocon/sisben-acc-tpl-01-acceptance-block.conf` (`b06b642c…`); ART-022 `hocon/sisben-acc-tpl-02-file-conditions.conf` (`50f964b8…`); ART-023 `src/test/`: Spec `SISBENAcceptanceExpressionsSpec.scala` (`f7a66a03…`) y 9 fixtures. Recalculé los tres hashes y coinciden. El hash de árbol `b9f283ea…` se reproduce con `find src/test -type f \| sort \| xargs sha256sum \| sha256sum` desde la raíz de la propuesta |
| Insumo | ART-020 v1.1.0 `cdba97f1…`, aprobado en APR-009 y registrado con su hash (AUD-A-10 cerrado) |
| Estado del expediente | La transición validation → acceptance está aprobada (APR-010, `transicion_habilitada: true`), así que el Paso 0 de la skill se cumple. La etapa `acceptance` está `en_progreso` con PA-010, PA-015 y PA-016 (AUD-A-11 cerrado) |
| Salidas | `SCR/f2/` |

En esta sección, `PROP` = `EXP/propuestas/acceptance` y `SPEC` = `PROP/src/test/scala/com/experian/edf/oxygen/acceptance/source/sisben/SISBENAcceptanceExpressionsSpec.scala`.

### 7.1 Dictamen por artefacto

| ID | Dictamen | Motivo | Hallazgos |
|---|---|---|---|
| ART-021 | **APROBADO** | El bloque `configs[]` es igual byte a byte al auditado en §3 y §6: `filePattern` D-A01, `reject` con `anyOf(FQS_BAJO_UMBRAL_SISBEN)`, `accept >= 0.90`, `recordAcceptance` de RQ-04, `customReason… = false`, sin `isEmptyBodyFile` (SUP-APR-03) y sin `contextualOverride` (delta). No aparecen `0.95` ni `0.94` | — |
| ART-022 | **APROBADO** | Una condición, `FQS_BAJO_UMBRAL_SISBEN` / `average("qs.RQS") < 0.90` / `SISBEN_ACC_001` / `isLogged = true`, igual a la del insumo | — (la unicidad global es el `[PM]` del checklist B:30) |
| ART-023 | **APROBADO** con P2 | El Spec cubre HU §5.2 y es coherente con la API del motor (§7.3). Los 9 fixtures son iguales a los del insumo, sintéticos y sin PII | AUD-A-14, AUD-A-15 |

### 7.2 Verificaciones

| # | Verificación | Resultado |
|---|---|---|
| F1 | Regeneración limpia: `render_templates.py --spec SCR/f2/spec.yaml --out SCR/f2/gen --audit`, y otra vez sin `--audit` en `SCR/f2/gen2` | rc 0 las dos veces. `diff -r PROP SCR/f2/gen`: **sin diferencias**. `diff -r gen gen2`: sin diferencias, así que la generación es reproducible. ACC-TPL-03 omitido. Ningún `{{` ni `}}` sin resolver |
| F2 | `simular_decision.py` (`SCR/f2/sim.json`) | **9/9 y 2/2**, rc 0. Aceptados/rechazados: 910001 19/1, 910003 9/1, 910011 9/2. 910002 y 910012 se rechazan con `SISBEN_ACC_001`. 910004/05/06/13, rechazo automático |
| F3 | Control negativo de HF-111: el `filePattern` de spec §2 en `SCR/f2/neg/spec2.yaml` | El simulador da `sin_configuracion` para 910004, 8/9, **rc 1**: HF-111 funciona. `render_templates.py` genera de todos modos (rc 0), ver AUD-A-15 |
| F4 | `hocon_check.py PROP/hocon/*.conf` (`SCR/f2/hocon.txt`) | rc 0. pyhocon no está instalado (opcional según checklist A) |
| F5 | `tools/verificar-claves.py --dir EXP/insumos` (`SCR/f2/vc.txt`) | Coherente, 12 nombres, rc 0 |
| F6 | Cruce propio HF-107 (`SCR/v110/hf107.py` sobre los insumos; `SCR/f2/hf107.txt`) | 150/150 |
| F7 | Suite de la skill 1.9.21 (`SCR/f2/pytest.txt`) | 177 pasan y 1 se omite |
| F8 | Fixtures (`PROP/src/test/resources/sisben/validated/*/part-00000.json`) | 9 directorios. 20, 10, 10, 1, 1, 1, 11, 100 y 1 eventos, con JSON válido. `lineage.datasetId` = sufijo del directorio. `lineage.fileName` correcto; el de 910004 es `SISBEN_EXPERIAN_202601.txt`. eventType 30, −1002, −1003 y −1005 según el marcador. Los marcadores traen `ERR_024` (910004) y `ERR_025` (910005). RQS binario. `eventId` `SINT-*`. No hay nombres ni rutas locales |
| F9 | Supuestos y marcas | El Spec declara `ASSUMPTION S-ACC-04`, «Compilación NO certificada (F-01)» y la `PARTE MANUAL` de ACC-TPL-04 (inactiva) |
| F10 | HF-112 (D-1): `--audit` solo revisa el primer elemento de `cada` y `por_cada` | Este artefacto no se ve afectado. La generación resuelve cada hueco de **todos** los elementos y falla si falta uno (`render_templates.py:152-160`, `:202-208`), y F1 no deja huecos. El defecto solo afecta a la tabla de auditoría (P2, a cargo del lote) |

### 7.3 Prueba generada frente a HU §5.2 y la API del motor

| Escenario o punto | Cómo lo prueba `SPEC` | Evaluación |
|---|---|---|
| HU §5.2 «Archivo aceptado» (19/20; pasan los registros sin sev. 1 y sin `OxygenDuplicate`) | «decisión de archivo» sobre 910001, 910003 y 910011. «regla de registro» evento por evento: `SINT-M-20` (sev. 1) y `SINT-D-10` (duplicado) dan `false`; `SINT-F-09` (sev. 3) da `true` | Cubierto. El duplicado ya está en un archivo aceptado (cierre de AUD-A-09). La cuenta (19, 9) la da el simulador; el Spec afirma cada registro |
| HU §5.2 «Archivo rechazado» (FQS 0.60, ningún registro avanza) | 910002 y 910012 se rechazan con `SISBEN_ACC_001` registrado (`partials.filter(isLogged && result)`) | Cubierto. «Ningún registro avanza» lo garantiza el motor: el rechazo mueve el archivo antes de evaluar los registros (`SparkAcceptor.scala:256-260`, `:328`) |
| HU §5.2 «Umbral parametrizable» (0.95) | «umbral alternativo»: sustituye el literal en `accept` y en la condición, con 19/20 y 47/50 | Cubierto sin tocar el HOCON, que no contiene 0.95 ni 0.94 |
| HU §5.1 / RA-01: archivo sin marca hasta `rejected/files/` | Test nuevo HF-111 («cada directorio del fixture encuentra configuración por filePattern»), con `engineFileKey("/ruta/sintetica/validated/" + dir)` = `FilenameUtils.removeExtension` una o dos veces. Luego «decisión de archivo»: `automaticReject(dir)` | Igual al motor: `:131`, `:144-146`, `:152-157` y `:193-200` (`FilenameUtils` es el mismo import, `:13`). El destino (`:544-555`, `rejected/files/<nombre sin fileId>.<fileId>`) es código del motor que se recorrió en §3.1. El Spec no ejecuta `SparkAcceptor`, así que la llegada física queda para la evidencia de pipeline |
| Marcador de cuerpo vacío (910006, 910013) | El test HF-109 afirma `FileAccept.contains("isEmptyBodyFile") == AceptarCuerpoVacio` (`false`) y que el marcador se rechaza; los dos directorios dan `rechazo_automatico` | Igual a SUP-APR-03 y a `:198` |
| API del motor | `AcceptanceLexer.apply(String): Option[…]` (`ACC/engines/dsl/AcceptanceLexer.scala:51`). `AcceptanceEvaluator.apply(Map[String, AcceptanceCondition], Map[String, Int])`, `compile`, `execute(…, executor: QualityScoreParser): (Boolean, List[AcceptanceCondition])` (`AcceptanceEvaluator.scala:14`, `:24`, `:40`). `AggregatesParserDF(sqlCtx, DataFrame) extends QualityScoreParser` y `AggregatesParserDF.createQSDataFrame(SparkSession, Dataset[TaggedValidatedEvent])` (`ACC/util/AggregatesParser.scala:14-17`, `:177`). `ExternalActionParser extends AggregatesParserDF` (`ExternalActionParser.scala:31`), así que `accept` se evalúa con la misma gramática que en el motor. `RecordValidationParser(Left(event))` con `boolExpr`. `AcceptanceCondition` con 5 argumentos (`AcceptanceAST.scala:75`, `SparkDatasetAcceptor.scala:284`) | Firmas y orden de evaluación coherentes: reject antes que accept (`:256-267`); un `accept` que lanza vale `false` (`:647-659`). La compilación sigue sin certificar (F-01, S-ACC-04 y S-ACC-05) |

### 7.4 HF-110 en el insumo: si bloquea

**No bloquea la aprobación de la propuesta.** La condición 5 de APR-009 basta si se amplía para nombrar también a SUP-T2-001. Motivos:

1. **No cambia ningún artefacto.** Copié SUP-T2-001..003 en el bloque `supuestos` de una copia del insumo (`SCR/f2/neg/spec_sup.yaml`, válida con el esquema 1.9.21). `--audit` los imprime, y `diff -r PROP SCR/f2/neg/gen_sup` sale **sin diferencias**: los supuestos no entran en las plantillas.
2. **Lo que pide el checklist lo cubre la entrega.** El punto A:26-27 de 1.9.21 (`SKA/assets/checklist-entrega.md`, «un punto en rojo bloquea la entrega», `:3`) queda en rojo para un insumo aprobado con 1.9.20. Lo que el punto protege (que el aprobador vea cada supuesto con su dueño) se cumple igual si la entrega del Paso 4 los lista.
3. **Hueco de la condición 5.** Solo nombra a SUP-T2-002 y SUP-T2-003. SUP-T2-001 está en la condición 3, que fija su dependencia de SUP-APR-03 pero no pide copiarlo en la entrega. Ver AUD-A-12.

### 7.5 Hallazgos

| ID | Clasif. | Sev. | Hallazgo | Evidencia | Corrección |
|---|---|---|---|---|---|
| AUD-A-12 | insumo | P2 | Queda HF-110 en el insumo. SUP-T2-001..003 siguen en comentarios, así que el punto A:26-27 del checklist 1.9.21 está en rojo. La condición 5 de APR-009 cubre SUP-T2-002 y 003, pero no SUP-T2-001 | `INS:25-36`, `:177-200`; `SKA/assets/checklist-entrega.md:3`, `:26-27`; `EXP/estado-ingesta.json`, APR-009 condiciones 3 y 5 | En la entrega se copian los tres SUP-T2-001..003, con dueño y marcador. El Orquestador puede extender la condición 5 a SUP-T2-001. Opcional: v1.1.1 del insumo con los tres en `supuestos`; los artefactos no cambian (§7.4) y solo hay que registrar el hash nuevo |
| AUD-A-13 | framework | P2 | ART-021, ART-022 y ART-023 están en `prevalidado` sin campo `hash`. El de ART-023 es un hash de árbol cuya receta no está escrita en ningún sitio | `EXP/estado-ingesta.json`, etapa `acceptance` (`hash: null` en los tres) | Registrar `sha256:b06b642c…`, `sha256:50f964b8…` y el árbol `b9f283ea…` con su receta (§7, campo «Objeto») antes de aprobar. Igual que en AUD-A-10, `cmd_artefacto` debería exigir el hash |
| AUD-A-14 | framework | P2 | La plantilla cita `SparkAcceptor.scala:190-198` para `shouldAutomaticReject`, pero en el código está en `:193-200` | `SKA/assets/templates/AcceptanceExpressionsSpec.scala.tpl:98`, `:153`; `SPEC` (mismas citas); `SparkAcceptor.scala:193-200` | Corregir la cita en la plantilla del lote (no cambia el comportamiento) |
| AUD-A-15 | framework | P2 | La selección por `filePattern` (HF-111) cubre el directorio, pero quedan dos huecos. (1) Nadie comprueba que el `lineage.fileName` de **cada evento** del fixture cumpla el `filePattern`: el motor lo exige en la regla de registro (`.get`, `:596`) y, si falla, se cae en el ejecutor (ACC-R03). Hoy solo lo cubren las dos `claves_de_prueba` `lineage_*`. (2) `render_templates.py` genera un fixture con un directorio sin configuración (rc 0 en F3), así que el error solo aparece en el simulador o al compilar | `SparkAcceptor.scala:593-599`; `SPEC` test HF-111; `SCR/f2/neg/` | Agregar a la prueba HF-111 y al simulador `event.lineage.fileName.matches(FilePattern)` para cada evento. Que `verify_spec` falle si un directorio o un `nombre_lineage` del fixture no tiene configuración |

**Estado de los anteriores:**
- **Cerrados:** AUD-A-10 (ART-020 con hash) y AUD-A-11 (lista de preguntas de la etapa actualizada).
- **Cerrados en 1.9.21:** HF-109, HF-110 y HF-111. Comprobados: el test de HF-109 en `SPEC` y la variable `AceptarCuerpoVacio`; el patrón de IDs `SUP-…` en el esquema (`source-spec.schema.yaml:260`); `sin_configuracion` en el simulador (F3). Lo que queda de HF-110 en el insumo es AUD-A-12.
- **Abierto:** HF-112, en P2, sin impacto en estos artefactos (F10).

### 7.6 Dictamen de la propuesta

**APROBADO: ART-021, ART-022 y ART-023.** No hay P0 ni P1. La propuesta es la generación exacta y reproducible del insumo aprobado. El HOCON desplegable es el mismo que el auditado en las fases anteriores. La simulación da 9/9 y 2/2, y el contrato con Validation se mantiene (150/150).

**Antes de registrar la aprobación:**
- AUD-A-13: registrar los hashes de los tres artefactos.
- AUD-A-12: la entrega lista SUP-T2-001..003.

**Siguen vigentes:**
- F-01: el Spec no está compilado.
- La llegada física del marcador a `rejected/files/` la certifica la evidencia de pipeline de Acceptance, que todavía está pendiente (`observada: null`).
- PA-013, condición 3 de APR-006, al fusionar el `inner`.
- PA-010, PA-015 y PA-016.
- La confirmación real de SUP-APR-02 y SUP-APR-03.

| Severidad | Artefacto | Insumo | Spec | Framework | Motor |
|---|---|---|---|---|---|
| P0 | — | — | — | — | — |
| P1 | — | — | — | — | — |
| P2 | — | AUD-A-12 | PA-015, PA-016 | AUD-A-13, 14, 15; HF-112 | — |

## 8. Re-auditoría por diferencia de ART-023 (§3d, framework 1.9.22)

| Campo | Valor |
|---|---|
| Objeto | `PROP` regenerada con 1.9.22 (HF-112..114) a partir del mismo insumo, ART-020 v1.1.0 `cdba97f1…`, que es igual en `25385c7` y en el árbol de trabajo |
| Base | La generación aprobada en APR-011, leída del commit `25385c7` con `git archive` (solo lectura) y guardada en `SCR/f3/apr011/` |
| Salidas | `SCR/f3/` |

### 8.1 Qué cambió

| Comprobación | Resultado |
|---|---|
| `diff -r` entre `SCR/f3/apr011/…/propuestas/acceptance` y `PROP` | **Solo dos líneas del Spec**, las dos en comentarios. La 251 (docstring de `automaticReject`) y la 306 (test HF-109) pasan de `SparkAcceptor.scala:190-198` a `:193-200`, que es la cita correcta (`SparkAcceptor.scala:193-200`, `shouldAutomaticReject`). No cambia ninguna línea de código Scala |
| Los dos `.conf` (ART-021 y ART-022) | Sin cambios: `b06b642c…` y `50f964b8…` |
| Fixture (9 `part-00000.json`) | Sin cambios |
| Spec | `517682b7780261d812c934e9798c6a965931bc165f6bc0012829d828c10ee013`, antes `f7a66a03…` |
| Árbol `src/test` (misma receta que APR-011) | `11776824555a8f693443aebbb5d08beb24f03699b0e94565bbce1df5a0306bb4`, antes `b9f283ea…`. Coincide con lo que informa el generador |
| Regeneración limpia con 1.9.22 (`render_templates.py --spec SCR/f3/spec.yaml --out SCR/f3/gen --audit`) | rc 0; `diff -r PROP SCR/f3/gen` sin diferencias |

### 8.2 Verificaciones repetidas

| Verificación | Resultado |
|---|---|
| `simular_decision.py` (`SCR/f3/sim.json`) | **9/9 y 2/2**, rc 0. La salida JSON es idéntica a la de §7 (`SCR/f2/sim.json`) |
| `hocon_check.py`, `verificar-claves.py`, cruce `hf107.py` | rc 0, coherente y 150/150 |
| Suite de la skill 1.9.22 | 181 pasan y 1 se omite |

### 8.3 HF-112: `--audit` ahora recorre todos los elementos

Comparé `SCR/f2/render.txt` (1.9.21, 152 líneas) con `SCR/f3/render.txt` (1.9.22, 146 líneas):

- **Faltan 8 filas** porque estaban repetidas en 1.9.21. Eran duplicados exactos de `eventId`, `identidad.subscriber`, `Fuente`, `nombre`, `fixture.archivos`, `directorio`, `fuente` y `fileActions.manualReview?`. No se pierde ningún hueco.
- **Aparecen 2 filas nuevas**, con huecos que solo están vacíos o llenos en elementos que no son el primero:
  1. `validated-events.json.tpl validatedRecordJson spec=nulo`. Es el evento de los marcadores (910004, 910005, 910006 y 910013), donde `validatedRecordJson: null` es lo correcto por contrato (`SV:303`, HF-26). El primer evento del primer archivo lo tenía lleno, y por eso antes no salía.
  2. `AcceptanceExpressionsSpec.scala.tpl reason_code_esperado? spec=lleno`. Es el caso FQS_094, que lo declara. FQS_095, el primero, lo omite, y eso es válido porque se espera «aceptado».
- **No sale nada que sea un defecto.** No hay ninguna fila `schema=False`. Todas las filas `ausente` y `nulo` corresponden a ramas inactivas: ACC-TPL-03 (`severidades.habilitado = false`), `manualReview`, `manual*` nulos (`intervencion_manual.habilitada = false`), ACC-TPL-04 sin decisión (`contextual_override`) y los opcionales ya citados.

### 8.4 HF-114: `lineage.fileName` frente a `filePattern`

| Punto | Evidencia | Evaluación |
|---|---|---|
| Generador | `SKA/scripts/render_templates.py:498-511` (`verify_spec`): cada directorio debe encontrar configuración (HF-111) y cada `nombre_lineage` debe cumplir el `filePattern` (`getAcceptanceInfo`, `SparkAcceptor.scala:596`) | Funciona. Controles negativos en `SCR/f3/neg/`: (a) con 910011 y `nombre_lineage: OTRA_FUENTE_…`, **rc 1** con el error HF-114; (b) con el `filePattern` de spec §2, **rc 1** con HF-111 y HF-114 en 910004. Así queda cerrada la parte (2) de AUD-A-15, porque el generador ya no genera un fixture sin configuración |
| Simulador | `SKA/scripts/simular_decision.py:174-176`: `sin_configuracion_lineage` | En el control (a) da 8/9 y no coincide; detecta el caso |
| Prueba por evento | El Spec no cambió en esto (§8.1) | Es suficiente. La plantilla escribe el `lineage.fileName` de **todos** los eventos de un archivo desde su `nombre_lineage` (`SKA/assets/templates/validated-events.json.tpl:2`), así que comprobarlo por archivo equivale a comprobarlo por evento en todo fixture generado |
| Alcance | El simulador aplica la comprobación también a los marcadores, donde el motor no evalúa la regla de registro (rechazo automático antes de `:596`) | Es más conservador que el motor, pero sin falsos positivos. En Validation, el nombre del marcador y su `lineage.fileName` salen del mismo archivo (`SV:301`, `:309`) |
| En la propuesta | Los 9 `nombre_lineage` cumplen `filePattern` (render rc 0); 910004 tiene `SISBEN_EXPERIAN_202601.txt` | Cumple |

### 8.5 Estado de los hallazgos

- **Cerrados:**
  - AUD-A-14, por HF-113 (§8.1).
  - AUD-A-15, por HF-114 (§8.4).
  - AUD-A-12, por la condición 2 de APR-011, que reescribe la condición 5 de APR-009 con SUP-T2-001..003.
  - AUD-A-13: los hashes quedaron registrados en APR-011.
  - HF-112, comprobado (§8.3).
- **Nuevo:**

| ID | Clasif. | Sev. | Hallazgo | Evidencia | Corrección |
|---|---|---|---|---|---|
| AUD-A-16 | framework | P2 | ART-023 sigue registrado con el árbol aprobado en APR-011 (`b9f283ea…`), pero el árbol en disco ahora es `11776824…`, y la etapa ya está `aprobada` (APR-012) | `EXP/estado-ingesta.json`, etapa `acceptance`, ART-023 `hash`; §8.1 | El Orquestador registra la re-aprobación por §3d de ART-023 con `sha256:11776824555a8f693443aebbb5d08beb24f03699b0e94565bbce1df5a0306bb4` (misma receta) y el Spec `517682b7…`, y cita APR-011. ART-021 y ART-022 no cambian |

### 8.6 Dictamen

**ART-023 regenerado: APROBADO.** No hay P0 ni P1. La diferencia con lo aprobado en APR-011 son dos comentarios con la cita corregida. Los `.conf`, el fixture y el código del Spec no cambian, y la simulación es idéntica. HF-112 no destapa ningún hueco nuevo en las ramas activas, y HF-114 funciona en el generador y en el simulador.

**Pendiente para el Orquestador:** registrar el hash nuevo (AUD-A-16). Las condiciones de APR-011 y APR-012 siguen vigentes, entre ellas F-01 y RG-014 (evidencia diferida).
