# Auditoría de la etapa Validation — SISBEN, corrida v2

| Campo | Valor |
|---|---|
| Versión | 1.0.0 |
| Fecha | 2026-11-29 |
| Estado | Dictamen del auditor independiente. No aprueba: la aprobación la registra el Orquestador |
| Auditor | Auditor independiente de la etapa Validation (agente). No participó en INT-007 ni vio el trabajo del generador; revisó desde cero |
| Framework | EDF/Oxygen 1.9.17 (`VERSION`) |
| Fuentes | `EXP/fuentes/hu-sisben.md` 1.0.3 y `EXP/fuentes/spec-sisben.md` 1.0.3; muestra `EXP/fuentes/muestra/`; insumo aprobado `EXP/insumos/source-spec-validation.yaml` v1.1.0 (APR-003, desviaciones D-01..D-04); `.kiro/skills/edf-validation/` (SKILL, references, `assets/checklist-entrega.md`, esquema, generador, prevalidador, `verificar_hocon.py`); `Motor-Oxigen/` (solo lectura) |

Rutas relativas a `ejecuciones/sisben-e2e-v2/` salvo que empiecen por `.kiro/` o `Motor-Oxigen/`. `EXP` = `expedientes/sisben`; `PROP` = `EXP/propuestas/validation`. El scratchpad del auditor es `/tmp/claude-0/-home-user-edf-framework-IA-Chief/17fd989e-8dfc-5ea8-ad37-44be188bb6cf/scratchpad/v2-aud-val/` (`SCR`).

Escala de severidad (la de `auditorias/analisis.md`): **P0** = resultado incorrecto que nadie detectaría o guardrail roto; **P1** = una regla de la HU o la spec no queda implementada, o una regla del framework se incumple; hay que corregirlo antes de aprobar; **P2** = mejora o corrección menor que no cambia ningún valor desplegable.

Los IDs `AUD-V-nn` de este informe son **locales**. Cuando cito un ID histórico de la skill con el mismo prefijo (p. ej. el AUD-V-04 de `SKILL.md:209`), lo escribo «AUD-V-04 de la skill».

## 1. Alcance

| ID | Artefacto | Ruta | Estado en el expediente | Auditado contra |
|---|---|---|---|---|
| ART-011 | Processor, `SISBENSpec`, `SISBENValidatedEvent`, `SISBENFileMetadata` | `PROP/src/main/scala/.../sisben/` | `prevalidado` | HU §4.1-§4.4 y §5.1; spec §2-§8; insumo; checklist §3; `ValidationProcessor.scala`, `Validator.scala`, `SparkValidator.scala`, `Util.scala` |
| ART-012 | Capa A: `FieldSpec`, `FieldValidators`, `FieldValidatorsSpec` | `PROP/src/{main,test}/scala/.../common/` | `prevalidado` | spec §3 (orden de evaluación), §4, §6; plantillas `capa-a/` |
| ART-013 | `SISBENValidationProcessorSpec`, fixture, 6 catálogos, `docs/codigos-error-sisben.csv` | `PROP/src/test/`, `PROP/docs/` | `prevalidado` | insumo `fixture` y `catalogos`; spec §8, §9; HU §5.1 |
| ART-014 | HOCON aditivo | `PROP/env/application-conf/innersource/propuesta/` | `prevalidado` | spec §2, §6, §7; checklist §4; `SparkValidator.scala` (`filePattern`, `validate[]`, `metrics[]`), confs de lookups del motor |
| ART-015 | `manifest.json` | `PROP/manifest.json` | `prevalidado` | hashes recalculados; marcas `ASSUMPTION`/`RESUELTO` del código |

## 2. Dictamen por artefacto

| ID | Dictamen | Motivo | Hallazgos |
|---|---|---|---|
| ART-011 | **APROBADO** | Reproduce el insumo y es coherente con la API del motor: constructor `(ProcessorContext)`, `createValidatedEvents(rawRecord, ctx)`, `domainData` siempre `Some` con `asOfDate = None` si la fecha es inválida, `ObjectError` con argumentos con nombre, `listDuplicateEvents` con los 17 argumentos de `Validator.scala:208-210`, sin `println` ni PII en el único log. Cada escenario de HU §5.1 que depende del processor sale con el código correcto. Si la decisión de AUD-V-04 pone el contador de menores en el processor, se regenera | AUD-V-04 (decisión pendiente), AUD-V-07 |
| ART-012 | **APROBADO** | Plantilla fija, idéntica a la del ejemplo salvo las marcas `RESUELTO` (verificado con `diff`). Orden de evaluación de spec §3, un código por campo, reglas entre campos que respetan «no se evalúa si alguno de sus campos ya tiene error», `solo_ceros` (D-02) y clave de duplicado normalizada | — |
| ART-013 | **AJUSTES** | El caso `TRUNCADA_23` (D-04) sale con 22 columnas: la prueba ScalaTest generada fallará en el fork y la fila con 23 columnas de HU §5.1 no está en el fixture. Los otros 25 casos coinciden con su `esperado` | AUD-V-01, AUD-V-08 |
| ART-014 | **AJUSTES** | `filePattern` correcto en el bloque, `validate[]` y `metrics[]`; `lookupHome` en los 6 lookups; `HOCON OK`. Pero, con el `filePattern` de la spec, el archivo sin marca de tiempo no recibe `SISBEN_ERR_024` (HU §5.1). Si el dueño de la spec elige la opción (b) de AUD-V-03, el artefacto pasa sin cambios | AUD-V-03 |
| ART-015 | **APROBADO** | 18 hashes iguales a los recalculados; `supuestos` = las 10 marcas `ASSUMPTION` del código; `supuestos_resueltos` = D-03. Cambiará al regenerar ART-013 | AUD-V-07, AUD-V-09 |

Ningún hallazgo es P0. Hay tres P1 que caen fuera de los artefactos generados: AUD-V-01 en el insumo, y AUD-V-03 y AUD-V-04 en la spec. Por ellos **la etapa Validation no está lista para aprobar**. AUD-V-01 se corrige en el insumo, vía `edf-analisis`, sin pregunta abierta. AUD-V-03 y AUD-V-04 necesitan una decisión del dueño de la spec: hoy la HU §5.1 pide dos cosas que ni la spec ni el motor permiten.

## 3. Verificaciones ejecutadas por el auditor

| # | Verificación | Comando (desde la raíz del repositorio) | Resultado |
|---|---|---|---|
| V1 | Insumo aprobado | `sha256sum EXP/insumos/source-spec-validation.yaml` | `0b373e65…5700c` = APR-003 / `estado-ingesta.json` (ART-010) |
| V2 | Verificación del spec | `python3 .kiro/skills/edf-validation/scripts/render_templates.py --spec EXP/insumos/source-spec-validation.yaml --solo-verificar` (`SCR/solo-verificar.txt`) | `source-spec OK (22 campos, 29 códigos).` rc 0, sin avisos (D-01 y D-02 activas) |
| V3 | Generación limpia | `… render_templates.py --spec … --out SCR/gen` (`SCR/gen.log`) | 18 archivos, rc 0 |
| V4 | Reproducibilidad | `diff -r SCR/gen PROP` (`SCR/diff.txt`) | Vacío, rc 0: la propuesta es byte a byte la salida del generador, `manifest.json` incluido (`6f9b2565…`) |
| V5 | Hashes del manifiesto | `sha256sum` de cada archivo de `PROP` frente a `manifest.json` | 18 de 18 iguales |
| V6 | HOCON | `PYTHONPATH=<scratchpad>/wheels/pyhocon-0.3.61-py3-none-any.whl:<scratchpad>/wheels/pyparsing-3.2.5-py3-none-any.whl python3 .kiro/skills/edf-validation/scripts/verificar_hocon.py --generado PROP --fuente sisben --archivo-ejemplo SISBEN_EXPERIAN_202601.20260205093000-0500.txt` (también sobre `SCR/gen`; `SCR/verificar_hocon.txt`) | `HOCON OK` en los dos; `headerRows=1`, `footerRows=0`, `deDupVersion='EXTN'`, 6 lookups. pyhocon no está instalado: se cargó desde los wheels del scratchpad por `PYTHONPATH` (zipimport), sin instalar nada |
| V7 | `filePattern` frente a los nombres de HU §5.1 | `String.matches` (equivalente Python `re.fullmatch`) con la ruta completa `s3://colombia-data/sisben/preparation/prepared/<nombre>` (`SCR/filepattern.txt`) | Cumplen el patrón el nombre válido, `RT_…`, `EP_…` y los tres de fechas. **`SISBEN_EXPERIAN_202601.txt` no lo cumple** → AUD-V-03 |
| V8 | Muestra frente a spec §15 | `python3 .kiro/skills/edf-validation/scripts/prevalidar_archivo.py --spec EXP/insumos/source-spec-validation.yaml --archivo EXP/fuentes/muestra/SISBEN_EXPERIAN_202601.20260205093000-0500.txt --hoy 2026-11-17 --detalle` (y `--hoy 2026-11-29`; `SCR/preval-muestra-*.json`) | 21 registros, 1 filtrado (línea 22), 20 validados, 1 con sev. 1 (línea 21, `SISBEN_ERR_016`), 0 duplicados, RQS 0.95, acepta 19. **Coincide con §15**, con las dos fechas |
| V9 | Fixture frente al `esperado` del insumo | `prevalidar_archivo.py --spec … --archivo PROP/src/test/resources/sisben/SISBEN_EXPERIAN_202601.20260205093000-0500.txt --lookups PROP/src/test/resources/sisben/lookup --hoy 2026-02-05 --detalle`, comparado caso a caso con `SCR/comparar_fixture.py` (`SCR/comparacion-fixture.txt`) | **25 de 26 OK.** Falla `TRUNCADA_23` (línea 24): 22 columnas, sin código; esperado `SISBEN_ERR_026` → AUD-V-01 |
| V10 | Suite de la skill | `python3 -m pytest -q -p no:cacheprovider .kiro/skills/edf-validation` (`SCR/pytest-*.txt`) | 228 passed, 7 skipped sin pyhocon; **235 passed** con los wheels en `PYTHONPATH`. Ninguna prueba detecta AUD-V-01 |
| V11 | Sin cambios en el repositorio | `find . -newer SCR/solo-verificar.txt -type f -not -path ./.git/*` | Ningún archivo modificado por las corridas |
| V12 | Escenarios de HU §5.1 | Lectura del código y de las pruebas generadas, más V8 y V9 | Tabla de §4 |
| V13 | Códigos y DSL frente al motor | `RecordValidationParser.scala:23-34, 107-114`; `ValidationProcessor.scala:355-363`; `SparkAcceptor.scala:159-183` | Coherentes (ver §5) |
| V14 | PII, credenciales y valores del ejemplo de la skill | `grep` de credenciales, rutas de usuario y `println` en `PROP`; tokens de datos de `.kiro/skills/edf-validation/assets/examples/sisben/input/` buscados en `PROP` | Sin credenciales ni rutas locales; un único `logger.warn`, solo con el código (`SISBENValidationProcessor.scala:97`). Del ejemplo solo coinciden `05001` (DIVIPOLA real del DANE, permitido por la spec) y `01/01/2099` (valor del Anexo A). Ningún valor propio del ejemplo (`RT_`/`EP_` como `file_tag`, `SISBEN_HOME_…`, códigos `ERR_001`/`ERR_008`, fechas 2024) |
| V15 | Marcas en el código frente al manifiesto | `grep -rhoE "ASSUMPTION [A-Z0-9-]+"` y `"RESUELTO …"` en `PROP` | 10 `ASSUMPTION` = `manifest["supuestos"]`; 7 `RESUELTO` = D-03 |
| V16 | Valores del nombre válido (HU §5.1, escenario 1) | Cálculo equivalente al de `SISBENFileMetadata.scala:298-305` | `receivedDate` = 1770301800000 (2026-02-05 09:30 −05:00); `fileAsOfDate` = 1769835600000 (= `fechaCorte` de HU §5.3); `fileTag` = `REGULAR`. Correctos, pero ninguna prueba los afirma (AUD-V-08) |

## 4. Escenarios de HU §5.1

| Escenario (`hu-sisben.md`) | Código | Prueba generada | Prevalidación | Resultado |
|---|---|---|---|---|
| Nombre válido: periodo 202601, recepción 2026-02-05 09:30 −05:00, `REGULAR` (:117-120) | `FieldValidators.scala:200-214`; `SISBENFileMetadata.scala:298-310` | Solo «es válido» (`SISBENValidationProcessorSpec.scala:264-267`) | `nombre_valido: true` | Cumple (V16); sin aserción de valores (AUD-V-08) |
| Sin marca de tiempo → `SISBEN_ERR_024` (:122-125) | `validarNombre` sí lo emite; el motor no llega a llamarlo | `:285-288`, solo contra `RecordValidator` | — | **No cumple en el motor** (AUD-V-03) |
| Periodo futuro, recepción anterior al periodo o posterior a hoy (:127-129) | `FieldValidators.scala:222-233`; `SISBENSpec.scala:176-178` (D-01) | `:269-283` (cada regla aislada) y `:285-288` | — | Cumple |
| Header distinto → `SISBEN_ERR_025` (:131-133) | `FieldValidators.scala:178-189` | `:246-262` (nombres EDF y nombres fuente) | Header de la muestra válido | Cumple |
| Fila con 10 o 23 columnas → `SISBEN_ERR_026` (:135-137) | `FieldValidators.scala:270-271` | `:217-222` (genérica, cubre 3 y 23 columnas); `:408-411` (10); `:413-416` (23, **mal construida**) | L23 OK; L24 sin código | Lógica correcta; caso del fixture defectuoso (AUD-V-01) |
| Menores 1 y 2: se filtran y no cuentan (:139-146) | `FieldValidators.scala:168-175`; processor `:78` | `:316-322` | L4 y L5 filtradas; muestra L22 filtrada | Filtro correcto |
| … «el log incrementa REGISTROS MENORES DE EDAD» (:142) | Ninguno | Ninguna | `filas_filtradas` mezcla menores y líneas vacías (3 en el fixture) | **No cumple** (AUD-V-04) |
| Adultos 3, 4, 5, 6, 8, PPT sin errores (:148-158) | dominio y catálogo `202` | 3, 4, 6, PPT (`:306-341`) | 5 y 8 solo en la muestra | Cumple; 5 y 8 sin prueba Scala (AUD-V-08) |
| Tipo 7 → `SISBEN_ERR_023` con causa `TIPO_PENDIENTE_CREACION` (:160-162) | `FieldValidators.scala:246-249`; `SISBENSpec.scala:158-159` | `:343-346` (solo el código) | L10 `ERR_023` | Cumple; la causa no se afirma (AUD-V-08) |
| Tipo 9 → `SISBEN_ERR_014` (:164-166) | dominio | `:348-351` | L11 | Cumple |
| `0000` → `SISBEN_ERR_029` (:168-170) | `solo_ceros` (`FieldValidators.scala:250-254`) | `:353-356` | L12 | Cumple |
| Tipo 6 con `PA1000106` sin errores (:172-174) | alfanumérico | `:333-336` | L8 | Cumple |
| 11 con 05001 → `SISBEN_ERR_028` (:176-178) | RV-SIS-03 (`SISBENSpec.scala:155-157`) | `:368-371` | L15 | Cumple |
| 05 con `BOLIVAR` → `SISBEN_ERR_004` (:180-182) | RV-SIS-01, sin mayúsculas ni tildes (`FieldValidators.scala:242`) | `:373-376` | L16 | Cumple |
| Grupo `Z` / Nivel `22` (:184-186) | dominio / rango | `:358-366` | L13, L14 | Cumple |
| Estado `ACTIVO` → `SISBEN_ERR_021` (:188-190) | tipo numérico | `:393-396` | L20 | Cumple |
| Marca `N` → `SISBEN_INC_020`, RQS 1 (:192-194) | sev. 3 no anula `RQS` (`FieldValidators.scala:258-261`) | `:398-401` (sin aserción de RQS) | L21 | Cumple |
| CNS vacía → `SISBEN_ERR_022` (:196-198) | obligatorio | `:378-381` | L17 | Cumple |
| Digitación vacía sin errores (:200-202) | opcional vacío no se valida | `:383-386` | L18 | Cumple |
| Fechas `2026-01-10` y `10/01/2026` (:204-210) | `Fechas.parsear` estricto | BASE y FECHA_ISO | L2, L3 | Cumple |
| `MUÑOZ` / `JOSÉ` sin errores (:212-214) | sin restricción de caracteres (spec §3.1) | `:403-406` | L22 | Cumple |
| Duplicado `1000000199` / `0001000000199` (:216-220) | clave normalizada; `indiceAConservar` (mayor fecha, luego mayor `eventId`) | `:423-440` | L26 `OxygenDuplicate`, L27 se conserva, RQS 1 | Cumple (D-04 corrige el Anexo A) |
| RQS (:222-223) | `QualityScoreSpec("RQS", Set("1"))` | `:124-127` | RQS 0.95 en la muestra | Cumple |

## 5. Coherencia con el motor

| Tema | Evidencia en el motor | Propuesta | Resultado |
|---|---|---|---|
| Selección del bloque | `SparkValidator.scala:176` (`fullPathFileName matches elem._1`); sin coincidencia: `:187-190` «No validation configuration found» y `restoreInProcessFileToOriginal` | `filePattern` con `.*` (`validation-configs-sisben.conf:14`) | Correcto para los nombres con marca; ver AUD-V-03 |
| `validate[]` y `metrics[]` | `SparkValidator.scala:1436-1450` (`data.filePattern.get`), `:955` | `filePattern` en los dos (`:29`, `:39`) | Correcto |
| Marcadores de archivo | `SparkValidator.scala:384-401` (nombre, −1002), `:409-430` (header, −1003); `validationErrorFile` escribe los `errors` en el marcador (`:294-316`) | `fileName` y `header` = `errorlevelNotIn("1")` | `SISBEN_ERR_024`/`025` quedan en el evento marcador y en el `FilenameValidationEvent` |
| DSL | `RecordValidationParser.scala:23-34` (`errorcodeNotIn` sobre `errorCodeValue`), `:107-114` (`errorlevelNotIn` sobre `errorLevel`, con `contains`) | Códigos en `errorCodeValue`; niveles `1`/`3`; marca de duplicado con nivel vacío | Correcto: 29 códigos de 14 caracteres, ninguno es subcadena de otro ni de `OxygenDuplicate`, ninguno contiene `RQS` |
| `decodeErrorObject` | `Validator.scala:209` lo llama siempre; `ValidationProcessor.scala:355-363` solo transforma códigos de 11 caracteres | Ningún código mide 11 | Sin efecto en los códigos; ver AUD-V-11 |
| Duplicados `EXTN` | `SparkValidator.scala:682-701`: delega en `listDuplicateEvents` y no agrega la marca | El processor marca todos menos uno (`SISBENValidationProcessor.scala:124-138`) | Correcto. `eventId` es un UUID de ancho fijo (`IdGenerator.scala:23-37`): la comparación de texto equivale a la numérica |
| `customReason` | `SparkAcceptor.scala:166-183`: con `customReasonForAutomaticRejectionEnabled` en `false` (valor por defecto), el archivo marcado se rechaza con el motivo `errorInFileName`/`errorInHeader`, no con el código | Validation no fija la clave (es del insumo de Acceptance, `interpretar-salida.md:87`) | Coherente. El código del rechazo vive en el marcador validado: se anota para Acceptance |
| Filas filtradas | `SparkValidator.scala:1127-1131` las descarta sin contarlas; `ValidationProcessor.scala:250` devuelve un booleano | `shouldFilterRow` = `debeFiltrar` | Ver AUD-V-04 |
| Lookups | `Motor-Oxigen/oxygen-curation/src/main/resources/local/oxygen-lookup-local.conf:2-10`: `tableName`, `file = ${oxygen.application.paths.lookupHome}"/…"`, `keys[].index` | Misma forma (`lookups-sisben.conf:62-115`) | Correcto. El motor admite `caseSensitive` por llave (`:20-21`), relevante para VAL-SP09; queda como supuesto abierto |

## 6. Hallazgos

| ID | Clasificación | Sev. | Hallazgo | Evidencia | Corrección propuesta |
|---|---|:-:|---|---|---|
| AUD-V-01 | insumo | P1 | El caso `TRUNCADA_23` (D-04) declara `columnas: 23`, pero para el generador `columnas` solo **recorta**. La línea sale con las 22 columnas del registro base. La prueba generada afirma `SISBEN_ERR_026` sobre una fila válida y **fallará** al correr en el fork, de modo que la prueba de la definición de terminado (HU §6) queda en rojo. Además, la fila con 23 columnas de HU §5.1 no está en el fixture: solo la cubre la prueba genérica `:217-222` | `EXP/insumos/source-spec-validation.yaml:224`; `PROP/src/test/resources/sisben/SISBEN_EXPERIAN_202601.20260205093000-0500.txt:24` (22 columnas); `PROP/src/test/scala/.../sisben/SISBENValidationProcessorSpec.scala:413-416`; `.kiro/skills/edf-validation/scripts/render_templates.py:190-192`; V9 | Vía `edf-analisis`, reemplazar en `TRUNCADA_23` `columnas: 23` por `columnas_extra: ["X"]` (valor sintético), actualizar la descripción de D-04 y regenerar ART-013 y ART-015. Volver a correr V9: debe dar 26 de 26 |
| AUD-V-02 | framework | P1 | Confirma HF-101. Un `columnas` mayor o igual al número de campos no hace nada y nadie avisa. `check_fixture` no contrasta cada caso con su `esperado`, aunque la réplica Python ya existe en `prevalidar_archivo.py`. Por eso `--solo-verificar` da OK y la suite (235 pruebas) pasa | `render_templates.py:182-193`, `:585-600`; `.kiro/skills/edf-validation/assets/schema/source-spec.schema.yaml:441-442` (sin descripción de la semántica); `hallazgos-framework.md:26` | Error del generador si `columnas >= len(campos)`, con la sugerencia de usar `columnas_extra`. Mejor aún: `check_fixture` ejecuta la réplica sobre cada caso y falla si el resultado difiere del `esperado`. Documentar `columnas`/`columnas_extra` en el esquema y agregar la prueba de regresión |
| AUD-V-03 | spec | P1 | El archivo sin marca de tiempo (`SISBEN_EXPERIAN_202601.txt`) no cumple el `filePattern` de spec §2. El motor no encuentra configuración, lo deja como estaba (`restoreInProcessFileToOriginal`) y no emite marcador: no hay `SISBEN_ERR_024` ni archivo rechazado, y el archivo vuelve a quedar en `prepared/` para la siguiente corrida. La HU se contradice: R-01 dice que «solo procesa archivos con la marca», y §5.1 pide rechazarlo con `SISBEN_ERR_024`. La prueba generada `:285-288` pasa porque solo ejercita `RecordValidator`, y por eso da una seguridad falsa. El AUD-V-04 de la skill lo llama «decisión de la spec», pero la spec 1.0.3 no tiene esa decisión | `EXP/fuentes/hu-sisben.md:52`, `:122-125`; `EXP/fuentes/spec-sisben.md:38`, `:52`; insumo `:68`, `:194`; `PROP/env/.../validation-configs-sisben.conf:14`, `:29`, `:39`; `Motor-Oxigen/oxygen-validation/.../engines/SparkValidator.scala:176`, `:187-190`, `:279`; `SISBENValidationProcessorSpec.scala:285-288`; V7 | Decisión del dueño de la spec (se lleva al Orquestador). **(a), recomendada:** ampliar el `filePattern` de spec §2 y del insumo, p. ej. a `.*SISBEN_EXPERIAN_\d{6}[^/]*\.(txt\|TXT)`, para que el processor reciba el archivo y RA-01 emita `SISBEN_ERR_024` con el marcador −1002. Así se cumplen HU §5.1 y R-01 (no se lee ningún registro) y el archivo deja de reintentarse. Hay que comprobar que el patrón no capture otras fuentes del bucket; en ese marcador `receivedDate` queda en 0L (`SISBENFileMetadata.scala:298-300`). Después se regeneran ART-014 y ART-015. **(b):** mantener el patrón y reescribir el escenario de HU §5.1 («no se procesa; queda en `prepared/`»), con su manejo operativo |
| AUD-V-04 | spec | P1 | HU §5.1 exige que el log incremente «REGISTROS MENORES DE EDAD». La spec lo lista como conteo del log (§5, RF-02) y como línea de `Log_Sisben` (§14), pero dice que las skills no generan los reportes. El motor descarta las filas filtradas sin contarlas, y `count(*)` solo cuenta los eventos emitidos. Ningún artefacto ni prueba cubre el criterio. El dato tampoco se puede derivar con exactitud del resultado validado: los leídos menos el header menos los validados mezclan menores y líneas vacías (RF-01); el prevalidador también los mezcla (`filas_filtradas` = 3 en el fixture: dos menores y una línea vacía) | `hu-sisben.md:139-143`; `spec-sisben.md:113-118`, `:369-373`; `SparkValidator.scala:1127-1131`; `ValidationProcessor.scala:250`; `SISBENValidationProcessor.scala:78`; `.kiro/skills/edf-validation/scripts/prevalidar_archivo.py:355`; `SCR/preval-fixture-0205.json` | Decisión del dueño de la spec sobre la fuente del contador. Opciones: lo calcula el reporting estándar y la spec acepta un indicador «filtrados» (menores más líneas vacías), o define cómo separarlos; o se pide una extensión del motor para contar filtros por motivo sin PII (la API actual no lo permite). Hoy no existe una vía por log por registro razonable para unos 28 millones de filas. Cuando se decida, agregar el escenario a la prueba que corresponda. Si la decisión cae en el processor, ART-011 se regenera |
| AUD-V-05 | framework | P2 | La skill no detecta que la spec pida un conteo de filas filtradas. `filtro_filas` no tiene dónde declararlo y ni el SKILL ni el checklist advierten que el motor no lo produce. El generador pudo reportarlo solo por revisión manual | `.kiro/skills/edf-validation/assets/schema/source-spec.schema.yaml` (`filtro_filas`); `SKILL.md:204-219`; `assets/checklist-entrega.md` §2-§4 | Agregar a «Hechos del motor» y al checklist: «el motor no cuenta filas filtradas (`SparkValidator.scala:1127-1131`); si la spec pide el conteo, es una discrepancia para el Orquestador». Opcionalmente, `filtro_filas.conteo_log` para que `--solo-verificar` avise |
| AUD-V-06 | framework | P2 | `--solo-verificar` no avisa cuando un `fixture.nombres_invalidos` no cumple `file_pattern`. Un nombre así nunca recibirá el código en el motor, y la prueba generada lo da por rechazado. El texto de `SKILL.md:208-209` atribuye el comportamiento a «decisión de la spec», sin que la spec lo diga | `render_templates.py:564-566` (solo regex y reglas de fecha); `SKILL.md:208-209`; V7 | Aviso del generador para cada nombre inválido fuera de `file_pattern` («el motor no lo selecciona: sin marcador ni código»), y en la prueba generada separar los nombres que el motor selecciona de los que no. Corregir la redacción de `SKILL.md:209` |
| AUD-V-07 | insumo | P2 | VAL-SP01 (`SISBEN_ERR_027` para error interno) y VAL-PA04 (`outputEventType = 30`) los fija la fuente (spec §8 y §1; HU §3), pero siguen como `ASSUMPTION` abiertos | `spec-sisben.md:23`, `:160`; `hu-sisben.md:40`; `SISBENSpec.scala:196`; `SISBENValidationProcessor.scala:56`; `PROP/manifest.json:87-98` | Agregarlos a `supuestos_resueltos` con su cita en la próxima versión del insumo (la de AUD-V-01) |
| AUD-V-08 | framework | P2 | Cobertura de las pruebas generadas. No hay aserción de los valores del nombre válido (periodo, `receivedDate`, `fileAsOfDate`, `fileTag`; HU §5.1, escenario 1), de la causa `TIPO_PENDIENTE_CREACION`, ni de `RQS = 1` en `MARCA_TEXTO` y en el duplicado. Los tipos 5 y 8 no están en el fixture | `SISBENValidationProcessorSpec.scala:264-267`, `:343-346`, `:398-401`, `:423-426`; insumo `:201-227`; V16 | Plantilla: afirmar `messageKey` en las reglas `valor_con_codigo_propio`, los valores de `parsearNombre`/`FileMetadata` del fixture y el RQS de cada caso con `codigos`. Insumo: agregar casos sintéticos para los tipos 5 y 8 |
| AUD-V-09 | framework | P2 | `manifest.json` no registra el insumo del que sale (ruta, versión, sha256). La relación ART-015 ↔ APR-003 solo se prueba regenerando (V4) | `render_templates.py:1160-1175`; `PROP/manifest.json:1-6` | Agregar `insumo: {ruta, sha256}` al manifiesto |
| AUD-V-10 | framework | P2 | Registro del expediente. ART-014 apunta a `propuestas/validation/propuesta/`, que no existe (la ruta real es `propuestas/validation/env/application-conf/innersource/propuesta/`), y ART-011..015 no llevan hash | `EXP/estado-ingesta.json:213` | El Orquestador corrige la ruta y registra al menos el hash de ART-015 (`sha256:6f9b2565…4471`), que cubre los demás |
| AUD-V-11 | motor | P2 | Informativo. `decodeErrorObject` reconstruye cada `ObjectError` con cuatro argumentos, así que el `errorType = "event"` que pone el processor se pierde en el evento validado. El DSL no lo lee y no cambia ningún resultado | `Validator.scala:209`; `ValidationProcessor.scala:355-363`; `SISBENValidationProcessor.scala:61-62` | Ninguna en la propuesta. Anotarlo en `references/interpretar-salida.md` para quien lea `errorType` en `validated/` |

## 7. Checklist de entrega (`assets/checklist-entrega.md`)

| Sección | Resultado del auditor |
|---|---|
| §1 Source-spec | Cumple: `--solo-verificar` OK, generado con el script, `supuestos_resueltos` declarados, datos sintéticos. Las discrepancias AUD-V-03 y AUD-V-04 deben ir en la entrega al Orquestador |
| §2 Códigos y DSL | Cumple: longitud fija, sin subcadenas, niveles `1`/`3`, `validate[].fileName`/`header`, `filePattern` en `validate[]` y `metrics[]`, reglas de fecha activas y `solo_ceros` |
| §3 Processor | Cumple: todos los puntos (constructor, `@transient lazy val`, sin `fileMetadata` en el constructor, solo `createValidatedEvents(rawRecord, ctx)`, `SILENCIO-INTENCIONAL` en cada `Try`/`NonFatal`, `asOfDate = None`, `keysForDuplicate` nunca vacío, sin `println`) |
| §4 HOCON | Cumple en la forma. Quedan para el ingeniero: la fusión aditiva, el chequeo HF-54 de la tabla `202` (Curation también la registra) y el ambiente (F-04) |
| §5 Seguridad | Cumple; compilación declarada no certificada (F-01) |
| §6 Human-in-the-Loop | No aplica al auditor |

## 8. Ruta para cerrar la etapa

1. El Orquestador lleva AUD-V-03 y AUD-V-04 al dueño de la spec. Son decisiones de fuente y no se resuelven en silencio.
2. `edf-analisis` emite el insumo v1.2.0 con AUD-V-01 y, si aplica, AUD-V-07, más la `file_pattern` de la decisión de AUD-V-03. Pasa por aprobación.
3. Se regenera la propuesta y se repiten V2 a V10: `diff -r` limpio, 26 de 26 en el fixture y muestra = spec §15.
4. AUD-V-02, 05, 06, 08 y 09 entran a `hallazgos-framework.md` (AUD-V-02 ya está como HF-101).

## 9. Re-auditoría del insumo v1.2.0 (§3c, paso 3)

| Campo | Valor |
|---|---|
| Fecha | 2026-11-29 |
| Objeto | Solo el insumo `EXP/insumos/source-spec-validation.yaml` v1.2.0 (`sha256:541b1a70c7debea4386088bfe35e9eb6ae3463828d6f7b93380882d7669edb1f`), contra la v1.1.0 aprobada en APR-003 (`git show 53dd2f1:…`, `0b373e65…`). Los artefactos ART-011..015 no se dictaminan aquí: se regeneran después |
| Cambios declarados | AUD-V-01 (TRUNCADA_23 con `columnas_extra: ["X"]`) y D-05 (PA-011, SUP-APR-02 [simulado], opción a: `filePattern` `.*SISBEN_EXPERIAN_\d{6}(\.\d{14}[+-]\d{4})?\.(txt\|TXT)`; la regex de RA-01 no cambia) |
| Estado del expediente | `analisis` aprobada con `transicion_habilitada = false`; `validation` en `no_iniciada`; ART-010 en `prevalidado` |
| Scratchpad | `SCR/reaud/` |

### 9.1 Dictamen

**Insumo v1.2.0: APROBADO.** D-05 cambia solo las tres líneas de `filePattern` del HOCON, y AUD-V-01 cambia solo el fixture y su prueba. El motor selecciona el bloque con el patrón nuevo y el processor rechaza con `SISBEN_ERR_024` el archivo sin marca y las variantes `RT_`/`EP_`. El patrón no captura ningún nombre ajeno conocido. La muestra sigue igual a §15 y el fixture da 26 de 26.

El insumo no tiene hallazgos P0 ni P1. Queda un P1 fuera de él (AUD-V-12, contrato con Acceptance), que es condición para cumplir HU §5.1 de punta a punta. AUD-V-04 (spec, contador de menores) sigue abierto y bloquea el cierre de la etapa, no el insumo.

### 9.2 Verificaciones

| # | Verificación | Comando o evidencia | Resultado |
|---|---|---|---|
| R1 | Hash | `sha256sum EXP/insumos/source-spec-validation.yaml` | `541b1a70…edb1f` = el reportado |
| R2 | Diferencia del insumo | `diff SCR/reaud/v110.yaml EXP/insumos/…` (`SCR/reaud/diff-insumo.txt`) | Fuera de los comentarios cambian dos líneas: `file_pattern` (`:79`) y TRUNCADA_23 (`:235`). Nada más |
| R3 | `--solo-verificar` | `render_templates.py --spec … --solo-verificar` | `source-spec OK (22 campos, 29 códigos).` rc 0, sin avisos |
| R4 | Efecto aislado de D-05 en lo desplegable | Variante v1.2.0 con el `file_pattern` de v1.1.0 (`SCR/reaud/v120-sin-D05.yaml`), generada con el mismo generador y comparada con `diff -r` contra la generación de v1.2.0 | Solo cambian `validation-configs-sisben.conf:14, :29, :39` (las tres `filePattern`) y los hashes del manifiesto. Ningún `.scala`, catálogo ni lookup cambia |
| R5 | Efecto de AUD-V-01 | `diff -r SCR/gen SCR/reaud/gen` | Fixture `:24` con 23 columnas (`…;10/01/2026;X`). Hay más cambios en la prueba y el manifiesto (aserciones HF-104 y un bloque `insumo` en el manifiesto) que vienen del **generador actualizado**, no del insumo: con el generador actual, la v1.1.0 ya no pasa (`rc 2`, «columnas = 23 no recorta nada… (HF-101)»), lo que cierra AUD-V-02 |
| R6 | Selección en el motor | `SparkValidator.scala:176` (`fullPathFileName matches` el `filePattern` del bloque) | Con la ruta completa en `s3://colombia-data/sisben/preparation/prepared/`, el nombre sin marca cumple el patrón nuevo y no cumplía el anterior (`SCR/reaud/nombres.txt`) |
| R7 | Rechazo por el processor | Recorrido del motor: `:324-331` (instancia el processor; `SISBENFileMetadata` no lanza con un nombre que no cumple, `:298-310`); `:360-366` (cuerpo no vacío); `:384-401` (`validateFilename` → `errorlevelNotIn("1")` falso → marcador `errorInFileName`, −1002, con los `errors` en el evento, `:294-316`); `:1092` (en `validated/` como `<nombre>.errorInFileName.<fileId>`). Réplica: `prevalidar_archivo.py` sobre la muestra renombrada (`SCR/reaud/sin-marca/`) | `MARCADOR errorInFileName`, sin registros leídos, con el código `codigos_especiales.nombre_archivo` = `SISBEN_ERR_024` (`FieldValidators.scala:231-232`). Cumple HU §5.1 («no se lee ningún registro») y RA-01 |
| R8 | Llegada a `rejected/files/` | `SparkAcceptor.scala:131` (selección por `removeFileExtension(ruta) matches filePattern`), `:153-157`, `:159-183` (rechazo automático del marcador), `:193-200`, `:544-555` (`moveFileToRejected` a `REJECTED_FILES_DIRECTORY`, `:54`) | Ocurre **solo si** el `filePattern` de Acceptance acepta `…/SISBEN_EXPERIAN_202601.txt`. Si no lo acepta: «No acceptance configuration found» (`:144-146`) y el marcador se queda en `validated/` → AUD-V-12 |
| R9 | `RT_`, `EP_` y otros prefijos | `nombres.py` (replica `info_nombre`/`nombre_valido_el_dia` del generador): 19 nombres | Los `RT_`/`EP_`/`QP_`, con y sin marca, cumplen el `filePattern` (por el `.*`) y **el regex los rechaza** (`SISBEN_ERR_024`): el grupo 1 `()` está vacío y `matches()` se aplica al nombre sin ruta (`FieldValidators.scala:200-204`). Los nombres con periodo de 7 dígitos, otra extensión, `.zip`, marca sin offset, `.inprocess`, `SISBEN_202601.txt` u otra fuente no se seleccionan |
| R10 | Otras ingestas | Búsqueda de nombres `*SISBEN_EXPERIAN*` en el repositorio | Ninguna otra ingesta usa nombres que terminen en `SISBEN_EXPERIAN_AAAAMM[.marca].txt`. No puedo verificar el orden de los bloques en el inner del fork (`find` toma el primero, `:176`), porque no está en el repositorio (AUD-V-13) |
| R11 | Muestra frente a §15 | `prevalidar_archivo.py … --hoy 2026-11-17` y `2026-11-29` | 21 / 1 filtrado / 20 / 1 sev. 1 (`ERR_016`) / 0 duplicados / RQS 0.95 / acepta 19: **igual a §15** |
| R12 | Fixture frente a `esperado` | Generación v1.2.0 + `prevalidar_archivo.py --lookups … --hoy 2026-02-05 --detalle` + `comparar_fixture.py` (`SCR/reaud/comparacion-fixture.txt`) | **26 de 26 OK**; TRUNCADA_23 con 23 columnas → `SISBEN_ERR_026` |
| R13 | HOCON | `verificar_hocon.py --generado SCR/reaud/gen …` (pyhocon desde los wheels por `PYTHONPATH`) | `HOCON OK`; `filePattern` nuevo en el bloque, `validate[]` y `metrics[]` |
| R14 | Suite de la skill | `python3 -m pytest -q -p no:cacheprovider .kiro/skills/edf-validation` (con pyhocon) | 244 passed |

### 9.3 Estado de los hallazgos anteriores

| ID | Estado |
|---|---|
| AUD-V-01 | **Cerrado** en el insumo (R5, R12). Falta regenerar ART-013/015 |
| AUD-V-02 | **Cerrado** en el framework: el generador rechaza la v1.1.0 con la cita HF-101 (R5) |
| AUD-V-03 | **Cerrado** en el insumo por D-05 (R6, R7, R9). El cierre de punta a punta depende de AUD-V-12. La decisión es SUP-APR-02 [simulada]; el dueño de la spec debe confirmarla y llevar D-05 al Anexo A (insumo `:28-34`) |
| AUD-V-04 | **Abierto** (spec). No es objeto de este insumo; sigue bloqueando el cierre de la etapa |
| AUD-V-07 | Abierto (P2): VAL-SP01 y VAL-PA04 siguen sin `supuestos_resueltos` en la v1.2.0 |
| AUD-V-05, 06, 08, 09 | Del framework: los resuelve el lote del framework, no el insumo. La aserción HF-104 y el bloque `insumo` del manifiesto (R5) apuntan a AUD-V-08 y AUD-V-09 |

### 9.4 Hallazgos nuevos

| ID | Clasificación | Sev. | Hallazgo | Evidencia | Corrección propuesta |
|---|---|:-:|---|---|---|
| AUD-V-12 | framework | P1 | Contrato Validation → Acceptance. Con D-05, el marcador del archivo sin marca llega a Acceptance como `…/SISBEN_EXPERIAN_202601.txt.errorInFileName.<fileId>`, y el motor lo cruza con el `filePattern` de Acceptance después de quitarle dos extensiones, es decir, como `…/SISBEN_EXPERIAN_202601.txt`. La forma de ejemplo de la skill de Acceptance (`.*<NOMBRE>_\d{6}\.\d{14}[+-]\d{4}\.txt`) no lo acepta, y entonces el archivo nunca llega a `rejected/files/`. Ni `tools/verificar-claves.py` ni la skill de Acceptance cruzan el `filePattern` entre etapas | `SparkValidator.scala:309`, `:1092`; `SparkAcceptor.scala:131`, `:144-146`, `:153-157`, `:544-555`; `.kiro/skills/edf-acceptance/SKILL.md:144`; `tools/verificar-claves.py` (sin `filePattern`) | El insumo de Acceptance debe llevar D-05 (marca opcional y `TXT`) y un caso de prueba con el marcador sin marca de tiempo. El framework debe agregar a `verificar-claves.py` que el `filePattern` de Acceptance acepte todo nombre que acepta el de Validation |
| AUD-V-13 | spec | P2 | El `.*` inicial y la marca opcional hacen que SISBEN reciba y rechace con `SISBEN_ERR_024` cualquier archivo cuyo nombre termine en `SISBEN_EXPERIAN_AAAAMM.txt`, incluido un posible `QP_…` del proceso QP (otra ingesta, HU §2), cuyo nombre las fuentes no fijan. Antes el riesgo ya existía para los nombres con marca; D-05 lo extiende a los nombres sin marca. Además, el primer bloque del inner que coincida gana (`SparkValidator.scala:176`), y el inner del fork no está disponible | R9, R10; `hu-sisben.md:29`; `SparkValidator.scala:176` | El dueño de la spec confirma el nombre de los archivos QP y que no llegan a `sisben/preparation/prepared/`. Si llegan, anclar el `filePattern` a la ruta de entrada de spec §14. El ingeniero revisa el orden de los bloques al fusionar el inner |
| AUD-V-14 | framework | P2 | Registro del expediente. ART-010 está en `prevalidado` con el texto de la v1.2.0 (`541b1a70…`), pero su `hash` sigue siendo el de la v1.1.0 (`0b373e65…`), así que el registro no dice qué versión se va a aprobar | `EXP/estado-ingesta.json` (ART-010); `EXP/bitacora.md:1080` | El Orquestador registra el hash propuesto (`541b1a70…`) y conserva `0b373e65…` solo en APR-003 |

## 10. Re-auditoría de la propuesta regenerada (insumo v1.2.0, framework 1.9.19)

| Campo | Valor |
|---|---|
| Fecha | 2026-11-29 |
| Objeto | `PROP` regenerada con el insumo v1.2.0 (APR-005, `541b1a70…`) y el framework 1.9.19 (`VERSION`). Revisión por diferencia contra el commit `b798304` (primera auditoría) |
| Hashes | `manifest.json` = `a8acf157b69da1e81484d26a43aa0d9e98c8c7046d133957ce6c45246c8bb3f0`; árbol (`sha256sum` ordenado de los 19 archivos) = `f982aa58…`: los dos iguales a los reportados |
| Scratchpad | `SCR/reaud2/` |

### 10.1 Dictamen por artefacto

| ID | Dictamen | Motivo |
|---|---|---|
| ART-011 | **APROBADO** | No cambia respecto a `b798304`, y vale el dictamen de §2 |
| ART-012 | **APROBADO** | No cambia |
| ART-013 | **APROBADO** | El fixture tiene TRUNCADA_23 con 23 columnas (`…;10/01/2026;X`). La Spec agrega las aserciones HF-104: valores de `parsearNombre`, causa de `SISBEN_ERR_023`/`029` y RQS de cada caso con códigos. Prevalidación del fixture: 26 de 26 |
| ART-014 | **APROBADO** | Solo cambian las tres `filePattern` de D-05, ya auditado en §9. `HOCON OK` |
| ART-015 | **APROBADO** | Los 18 hashes coinciden; el bloque `insumo` usa la ruta portable `insumos/source-spec-validation.yaml` con `541b1a70…`, el insumo aprobado |

**La etapa Validation se puede aprobar.** Los artefactos no tienen P0 ni P1. AUD-V-04 deja de bloquear (§10.4), con las condiciones que indico allí. Siguen abiertos P2 que no cambian ningún valor desplegable y el P1 de frontera HF-107 (AUD-V-12), que corresponde al insumo de Acceptance.

### 10.2 Verificaciones

| # | Verificación | Resultado |
|---|---|---|
| Q1 | `git diff --stat b798304 -- PROP` (solo lectura) | Cambian 4 archivos: `validation-configs-sisben.conf` (3 líneas de `filePattern`), el fixture (línea 24), `SISBENValidationProcessorSpec.scala` (+42/−2, todo HF-104 y TRUNCADA_23) y `manifest.json` (3 hashes y el bloque `insumo`) |
| Q2 | `--solo-verificar` y generación limpia en `SCR/reaud2/gen`; `diff -r SCR/reaud2/gen PROP` | `source-spec OK (22 campos, 29 códigos)`, sin avisos; `diff` vacío: la propuesta se reproduce byte a byte |
| Q3 | Hashes del manifiesto contra los archivos | 18 de 18 |
| Q4 | Muestra (`prevalidar_archivo.py --hoy 2026-11-29`) | 1 filtrado / 20 / 1 sev. 1 (`ERR_016`) / 0 duplicados / RQS 0.95 / 19 aceptados: igual a §15 |
| Q5 | Fixture contra los `esperado` (`SCR/reaud2/comparacion-fixture.txt`) | 26 de 26 |
| Q6 | `verificar_hocon.py` sobre `PROP` (pyhocon desde los wheels por `PYTHONPATH`) | `HOCON OK` |
| Q7 | Suite de la skill, con pyhocon | 245 passed |
| Q8 | Controles nuevos del generador sobre variantes negativas (`SCR/reaud/v120-sin-D05.yaml`, `SCR/reaud/v110.yaml`, `SCR/reaud2/neg-esperado.yaml`) | Con el patrón sin D-05: `AVISO fixture.nombres_invalidos: SISBEN_EXPERIAN_202601.txt no cumple archivo.file_pattern…` (HF-103). Con la v1.1.0: error `columnas = 23 no recorta nada… (HF-101)`. Con un `esperado` alterado: `AVISO fixture GRUPO_INVALIDO: la réplica da … (HF-101)` |
| Q9 | Marcas en el código | 10 IDs `ASSUMPTION` (11 marcas: VAL-SP08 aparece dos veces) = `manifest["supuestos"]` |

### 10.3 Cierre de hallazgos

| ID | Estado | Evidencia |
|---|---|---|
| AUD-V-01 | **Cerrado** | Q1, Q5 (fixture línea 24 con 23 columnas → `ERR_026`) |
| AUD-V-02 | **Cerrado** | Q8: error con `columnas` que no recorta y aviso si un caso difiere de su `esperado` (`render_templates.py`, `contrastar_fixture`) |
| AUD-V-03 | **Cerrado dentro de Validation** | D-05 en las tres `filePattern` (Q1); recorrido del motor en §9.2 R6-R7. De punta a punta depende de HF-107 (AUD-V-12) en Acceptance |
| AUD-V-05 | **Cerrado** | `SKILL.md:212`, `assets/checklist-entrega.md:17-18`, `references/interpretar-salida.md:36` (HF-102): el motor no cuenta filas filtradas y la petición de conteo se trata como discrepancia |
| AUD-V-06 | **Cerrado** | Aviso del generador (Q8; `render_templates.py:1299-1310`, HF-103) y redacción corregida en `SKILL.md:208-210` («comportamiento del motor, no una decisión de la spec») |
| AUD-V-08 | **Cerrado en el framework**, con un residuo P2 en el insumo | Aserciones HF-104 (Q1). Quedan sin prueba Scala los tipos 5 y 8, que la muestra sí cubre (Q4): para eso falta agregar casos al fixture del insumo. Las épocas de `SISBENFileMetadata` no se pueden probar sin el JAR (F-01), pero `parsearNombre`, del que salen, ya está afirmado |
| AUD-V-09 | **Cerrado** | `manifest.json` con `insumo: {ruta portable, sha256}` (HF-105, HF-108) |
| AUD-V-10 | **Cerrado en parte** | La ruta de ART-014 está corregida (`propuestas/validation/env/application-conf/innersource/propuesta/`). ART-011..015 siguen con `hash: null` en `EXP/estado-ingesta.json`. Corrección: registrar al menos el `sha256:a8acf157…` en ART-015 antes de aprobar |
| AUD-V-14 | **Cerrado** | ART-010 aprobado con `sha256:541b1a70…` |
| AUD-V-07 | Abierto, P2 | VAL-SP01 y VAL-PA04 siguen sin `supuestos_resueltos` |
| AUD-V-11, 13 | Abiertos, P2 | Sin cambios; no bloquean |
| AUD-V-12 | Abierto, P1 de frontera (HF-107 `pendiente`) | No bloquea Validation. Es condición de entrada del insumo de Acceptance, que debe aceptar `…/SISBEN_EXPERIAN_202601.txt` |

### 10.4 Conciliación AUD-V-04 / PA-012

**Conclusión: acepto la desviación. AUD-V-04 deja de bloquear la aprobación de Validation y no hace falta marcar PA-012 con `bloquea: aprobacion` (HF-106).** Lo bajo a P2 con las condiciones de abajo.

Por qué:

1. **El dueño del contador es el reporting, no Validation.** La spec define el «Conteo en el log» de RF-02 (`spec-sisben.md:115-118`) como una línea de `Log_Sisben` (`:373`), y dice que esos reportes son del «reporting estándar de EDF; las skills del framework no los generan» (`:369`). La HU lo pone en alcance como reporting estándar (`hu-sisben.md:27`, §2) y lo repite en R-27 (`:98`).
2. **La definición de terminado de Validation no lo incluye.** HU §6 (`:355`) pide «Processor, HOCON y catálogos… desde la spec», probados con `SISBENValidationProcessorSpec` y con la prevalidación de la muestra frente a §15. Los dos pasan (Q4, Q5, Q7).
3. **El resto del escenario de HU §5.1 sí se cumple en Validation.** «Se descarta sin error» y «no cuenta en el RQS ni en el FQS» (`:141`) están implementados y probados: `debeFiltrar`, fixture MENOR_RC/MENOR_TI y la línea 22 de la muestra. Solo el paso «el log incrementa» (`:142`) queda fuera de los artefactos de Validation.
4. **Bloquear no corregiría nada.** El motor descarta las filas filtradas sin dejar rastro (`SparkValidator.scala:1127-1131`) y la API del processor no tiene cómo exponer un conteo por motivo. Ningún cambio en ART-011..015 produce el dato, así que el riesgo queda bien ubicado en la certificación de `Log_Sisben` (RG-011).

Condiciones (P2, para el Orquestador):

- **C1.** La desviación debe quedar escrita: el paso «el log incrementa REGISTROS MENORES DE EDAD» de HU §5.1 no se verifica en Validation, y su evidencia en Zephyr pasa a la certificación de `Log_Sisben`. El escenario no puede marcarse como pasado en Validation.
- **C2.** RG-011 debe decir que, si la separación entre menores y líneas vacías obliga a cambiar el filtro o el processor, la etapa Validation se reabre por §3c. PA-012 dice «sin cambios al motor», pero no excluye cambios en el processor (p. ej., que Validation deje un rastro sin PII por motivo de filtro), y eso sí cambia ART-011. No vale dejar de filtrar las líneas vacías: saldrían como registros con `SISBEN_ERR_026` y alterarían el FQS, contra RF-01 (`spec-sisben.md:117`).
- **C3.** PA-012 sigue abierta con respuesta simulada parcial (SIM-DEV-01). Los dueños reales (PO, reporting y spec) deben confirmarla. Si alguno exige que el contador salga de Validation, AUD-V-04 vuelve a P1 y la pregunta se marca `bloquea: aprobacion`.
