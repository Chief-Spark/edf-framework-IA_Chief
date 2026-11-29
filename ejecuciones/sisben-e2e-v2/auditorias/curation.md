# Auditoría de la etapa Curation — SISBEN, corrida v2 (fase 1: los insumos)

| Campo | Valor |
|---|---|
| Versión | 1.0.0 |
| Fecha | 2026-11-29 |
| Estado | Dictamen del auditor independiente. No aprueba: la aprobación la registra el Orquestador |
| Auditor | Auditor independiente de la etapa Curation (agente). No participó en INT-030 ni vio el trabajo del analista; revisó desde cero |
| Framework | EDF/Oxygen 1.9.21 (`VERSION`) |
| Objeto | ART-030 `EXP/insumos/source-spec-curation.yaml` v1.0.0, sha256 `beff7ae37362a0906f5f9684fbed7505d4ed97eff670651ef88062de0d6aad6f` (recalculado: coincide), con su fixture `EXP/insumos/fixture-curation/` (`accepted-events.input.yaml` sha256 `37c21247…`, `lookups/LEEME.md`). ART-034 `EXP/insumos/contrato-curation-pinning.md` v1.0.0, sha256 `4dcdaefa7f6ff491726c350b5bd05e0c6b483b17d56707e744e685b46410da38` (recalculado: coincide) |
| Fuentes | `EXP/fuentes/spec-sisben.md` 1.0.3 (§1, §2, §3, §9.4, §10.1-§10.4, §11, §14); `EXP/fuentes/hu-sisben.md` 1.0.3 (R-05, R-09, R-17, R-18, R-23, R-24, §5.3, §5.4); insumos aprobados `source-spec-validation.yaml` v1.2.0 (sha256 `541b1a70…`) y `source-spec-acceptance.yaml` v1.1.0 (sha256 `cdba97f1…`); `EXP/estado-ingesta.json` (PA-001..PA-003, PA-008/SUP-APR-04, PA-013, RG-015, APR-012); `decisiones-externas/` (`propuesta-correccion-spec-11.md` §6, `brief-herencia-pin.md` §6); `.kiro/skills/edf-curation/` (SKILL, references, esquema, plantillas, scripts, checklist); steering `11`; `.kiro/skills/edf-pinning/references/comportamiento-colombia-matcher.md`; `.kiro/skills/edf-analisis/references/fuentes/pinning-muric.md` §3.1; `Motor-Oxigen/` (oxygen-curation, oxygen-pinning, oxygen-acceptance, oxygen-validation; solo lectura) |

Rutas relativas a `ejecuciones/sisben-e2e-v2/` salvo que empiecen por `.kiro/`, `tools/` o `Motor-Oxigen/`. Abreviaturas: `EXP` = `expedientes/sisben`; `INS` = `EXP/insumos/source-spec-curation.yaml`; `FIX` = `EXP/insumos/fixture-curation/accepted-events.input.yaml`; `CON` = `EXP/insumos/contrato-curation-pinning.md`; `SPEC` = `EXP/fuentes/spec-sisben.md`; `HU` = `EXP/fuentes/hu-sisben.md`; `SKC` = `.kiro/skills/edf-curation`; `MAT` = `.kiro/skills/edf-pinning/references/comportamiento-colombia-matcher.md`; `ST11` = `.kiro/steering/11-contrato-curation-pinning.md`; `CUR` = `Motor-Oxigen/oxygen-curation/src/main/scala/com/experian/edf/oxygen/curation/engines`; `PIN` = `Motor-Oxigen/oxygen-pinning/src/main/scala/com/experian/edf/oxygen/pinning`. Scratchpad del auditor (`SCR`): `/tmp/claude-0/-home-user-edf-framework-IA-Chief/17fd989e-8dfc-5ea8-ad37-44be188bb6cf/scratchpad/v2-aud-cur/`.

Escala de severidad (la de `auditorias/analisis.md`, `validation.md` y `acceptance.md`): **P0** = resultado incorrecto que nadie detectaría o guardrail roto; **P1** = una regla de la HU o la spec no queda implementada, o una regla del framework se incumple; hay que corregirlo antes de aprobar; **P2** = mejora o corrección menor que no cambia ningún valor desplegable. Los IDs `AUD-C-nn` son **locales** a este informe.

## 1. Alcance

| Incluido | Excluido |
|---|---|
| ART-030 completo (cabecera, D-C01, `archivo`, `parametros`, homologación, reglas de documento, catálogos, los 33 `campos_curados`, `extension_subscriber_relation`, fixture y lookups) | Los artefactos de la propuesta ART-031..033 y ART-040: `ausente` en `EXP/estado-ingesta.json` (etapa `curation_flow`) |
| ART-034 completo, con cada cita al motor y a las decisiones | Compilar o ejecutar Scala, Spark, Maven o Java (prohibido por la tarea y por `SKC/SKILL.md:82-88`); el fork, el `inner` real y la lista real `identifying-attributes-new.json` |
| La generación local del insumo con la skill (`--solo-verificar`, generación completa, `hocon_check.py`, suite, `verificar-claves.py`, `auditar-skills.py`) en `SCR/gen/`, solo como prueba | El código de `ColombiaIdentityMatcher` (no está en `Motor-Oxigen/`; RG-004) |
| HF-115 y HF-116 de `hallazgos-framework.md:40-41` | Las decisiones humanas PA-001..PA-003: se toman como dadas |

La etapa `curation_flow` está `no_iniciada`, con `transicion_habilitada: false`, y APR-012 (condición 8) la deja bloqueada hasta aprobar el insumo de Curation. El Paso 0 de la skill (`SKC/SKILL.md:20-27`) no deja generar la propuesta todavía: mi generación en `SCR/gen/` es solo de prueba.

## 2. Dictamen por insumo

| Insumo | Dictamen | Motivo |
|---|---|---|
| **ART-030** `source-spec-curation.yaml` v1.0.0 | **APROBADO** | No tiene P0 ni P1. Valida contra el esquema, genera los 12 artefactos de forma reproducible y su salida esperada cumple los 8 escenarios de HU §5.3. Los 33 campos curados siguen spec §10.1 en nombre, orden, tipo y transformación. `omitir_si_nulas` cubre todas las claves de identidad que SISBEN publica y el matcher lee (condición 3 de PA-008), y las demás claves de §10.1 siguen saliendo con `null`. Los P2 (AUD-C-02, -03, -04, -05, -06) se pueden llevar a la v1.0.1 sin cambiar ningún valor desplegable |
| **ART-034** `contrato-curation-pinning.md` v1.0.0 | **AJUSTES** | Tiene un P1 (AUD-C-01): marca `[C]` la omisión de las claves nulas, que se apoya en SUP-APR-04 (aprobador simulado) y en `MAT` §5 `[P]`. `MAT:15-18` lo prohíbe de forma explícita («Nunca `[C]`»), y ART-030 la marca `[P]` (`INS:99`). La corrección solo cambia marcadores. Lo demás cumple: las tres filas siguen steering `11` §4, las citas al motor son correctas y no hay valores reales |

## 3. Verificaciones

### 3.1 Ejecuciones

| # | Verificación | Resultado |
|---|---|---|
| V1 | Sumas sha256 de ART-030 y ART-034 | Coinciden con `beff7ae3…` y `4dcdaefa…` |
| V2 | `render_templates.py --spec INS --solo-verificar` | `source-spec OK (33 campos curados, 1 con concatenacion; 12 plantillas y 13 eventos esperados calculados)`, rc 0 |
| V3 | `render_templates.py --spec INS --out SCR/gen` | `OK: 12 artefactos … (compilación no_certificada)`, rc 0. Una segunda generación en `SCR/gen2` es idéntica (`diff -r` vacío) |
| V4 | `hocon_check.py SCR/gen/fragmentos/*.conf` | `OK` en los 2 fragmentos |
| V5 | `python3 tools/verificar-claves.py --dir EXP/insumos` | `Claves publicadas por Curation: 34 · citas revisadas: 3 · RESULTADO: claves coherentes`, rc 0 |
| V6 | Suite de la skill (`pytest SKC/scripts/tests -q -p no:cacheprovider`) | `141 passed, 2 skipped` |
| V7 | `python3 tools/auditar-skills.py --skill edf-curation` | `silencios sin marca: 0 · referencias obsoletas: 0 · AUDITORIA OK` |
| V8 | `MANIFEST.json` | `zona_horaria_fechas: {America/Bogota, requisito}`, `advertencias: []`, 8 `supuestos_resueltos`. Quedan abiertos `C-CUR-05`, `C-CUR-07`, `CUR-PT01` y `CUR-PT02` (todos de la skill y con ID en `SKC/references/decisiones-y-abiertos.md`). Es correcto que `C-CUR-05` siga abierto: su parte de omisión depende de SUP-APR-04, que es simulado |
| V9 | Script propio `SCR/scripts/check_hu53.py` sobre `SCR/gen/expected/curated-events.json` (épocas calculadas con `zoneinfo`, sin usar el generador) | 76 de 77 comprobaciones pasan. La que falla es un error de mi script, no del insumo: evaluaba `segundoNombre` de evt-0003 como booleano, y su valor es `null`, que es lo esperado |

### 3.2 HU §5.3 y spec §10 frente a la salida esperada

| Escenario (HU §5.3 / spec) | Esperado | Obtenido | |
|---|---|---|---|
| Estandarización de nombres (`HU:251-253`) | `GARCIA LOPEZ`, `JOSE` | evt-0002: `GARCIA LOPEZ`, `JOSE` | Cumple |
| Nombre completo con `Ñ` (`HU:255-257`) | `ANA PEÑA RUIZ` | evt-0003: `ANA PEÑA RUIZ`; `segundoNombre` vacío → `null` sin advertencia | Cumple |
| Homologación (`HU:259-261`) | `standardizedIdType = 1`, `tipoDocumentoSisben = "3"` | evt-0001: `1` y `"3"` | Cumple |
| Número de documento (`HU:263-265`) | `"1000000101"` y original `" 0001000000101"` | evt-0001: `"1000000101"` y `" 0001000000101"`, con el espacio inicial | Cumple: el original no se recorta (`SKC/SKILL.md:53`) |
| Fechas a epoch (`HU:267-269`) | `1768021200000` | evt-0001: `1768021200000`. Calculado aparte: 2026-01-10 00:00 America/Bogota = `1768021200000` | Cumple |
| Fecha de corte y tipo (`HU:271-273`) | `1769835600000`, `REGULAR` | `1769835600000`, `REGULAR`. Calculado aparte: 2026-01-31 00:00 Bogotá = `1769835600000` | Cumple |
| Nombre que queda vacío (`HU:275-277`) | `primerApellido` nulo y `primerApellido:NO_NORMALIZABLE` | evt-0004: la clave está presente con `null`, hay advertencia y el registro sigue | Cumple |
| Severidad 3 (`HU:279-283`) | `idMarca` nulo y `idMarca:FORMATO_INVALIDO`; `RUIZ`; todas las claves de §10.1 | evt-0005: las 34 claves, `idMarca: null` con advertencia, `segundoApellido: "RUIZ"` | Cumple |
| R-05 (`HU:61`), formato ISO | El mismo epoch que con `dd/MM/yyyy` | evt-0010 = evt-0001 en las tres fechas | Cumple |
| Fecha vacía o inválida (`SPEC:267-268`) | Nulo; con advertencia si es inválida | evt-0011: `fechaDigitacion` nula sin advertencia; `fechaActualizacionPersona` nula con `FORMATO_INVALIDO` | Cumple |
| Identificadores como texto (`HU:65`, R-09) | Texto, conserva los ceros | evt-0013: `idHogar` de 20 dígitos y `idFichaOrigen` `"0000000001"` como texto | Cumple |
| Estado y marca como dato (R-26) | `10` y `10` | evt-0012: `idEstado 10`, `idMarca 10` | Cumple |
| Homologación PPT y pasaporte (`SPEC:210, 213`) | `11`; `5` y número en mayúsculas | evt-0008: `11`; evt-0009: `5`, `PA1000109`, original `pa1000109` | Cumple |
| Orden y tipos de §10.1 (`SPEC:246-281`) | 34 claves en el orden de la tabla | Los 13 eventos tienen las claves en ese orden. Los tipos `entero`/`largo`/`texto` coinciden con la columna «Tipo de salida» | Cumple |

### 3.3 Puntos pedidos en particular

**PA-008, condición 3: `omitir_si_nulas` cubre cada clave de identidad que SISBEN publica y el matcher lee.** Se cumple.

- `INS:99` declara las tres claves `standardizedIdType`, `standardizedIdNumber` y `standardizedIdName`. Coincide con el valor por defecto del esquema (`SKC/assets/schema/source-spec.schema.yaml:124-127`) y con steering `11` §3 (`ST11:64`).
- La lista que lee el matcher de Colombia (`pinning-muric.md` §3.1; `ST11:43`) trae además teléfonos y direcciones estandarizados, `pinningKeySSR` y banderas de fuente. SISBEN no publica ninguna de esas claves: ningún `campos_curados[].destino` de `INS:168-201` las nombra.
- `currentPartyType`, `currentPartyIdNumber` y `subscriberBlockReason` pueden salir con `null`, pero no están en esa lista.
- Lo que no se puede ver desde el repositorio es el contenido real de la lista en el fork. CON lo deja `[PM]` (`CON:64`). Ver AUD-C-07.

**Las demás claves de §10.1 siguen saliendo con `null`.** Se cumple. En `SCR/gen/expected/curated-events.json` están presentes con `null`:

- `segundoNombre` (evt-0003) y `primerApellido` (evt-0004);
- `idMarca` (evt-0005);
- las cuatro partes del nombre (evt-0006);
- `tipoDocumento` y `currentPartyType` (evt-0007);
- las dos fechas de evt-0011;
- `subscriberBlockReason` (en todos los eventos).

`resumen.json["claves_omitidas_por_nulas"]` solo lista `standardizedIdName` (evt-0006) y `standardizedIdType` (evt-0007), y `claves_omitidas_por_severidad` está vacío. Cumple `niveles_no_almacenar: []` y `niveles_anular: []` (`INS:96-97`; `SPEC:311`). El código generado aplica la omisión solo a las tres claves de identidad (`SISBENCurationSpec.OmitirSiNulas`; `SISBENCuratedEvent.scala:80-82`).

**`subscriberRelation`.** Se cumple. El formato es `<standardizedIdType>_<standardizedIdNumber>` (`SPEC:285`; `INS:205-209`): `1_1000000101` y `5_PA1000109`. En evt-0007 falta el tipo, así que se conserva el valor del evento aceptado (`1000000107`) y se advierte `subscriberRelation:COMPONENTE_FALTANTE`. Nunca sale vacío (`ST11:67`). La prueba generada cubre el gancho (`SISBENCurationProcessorSpec.scala:91-104`).

**Homologación de la tabla 202 con el tipo 7 pendiente (HF-86).** Se cumple.

- `INS:141-150` reproduce `SPEC:203-213`: 1→10, 2→7, 3→1, 4→4, 5→8, 6→5, 7 pendiente, 8→9, PPT→11. Coincide con `SKC/assets/checklist-entrega.md:42-43`.
- La tabla embebida no tiene el `7` (`SISBENCurationSpec.scala:74-76`).
- El CSV sintético trae `7;;`, como permite HF-38.
- evt-0007 da `tipoDocumento: null` con `HOMOLOGACION_PENDIENTE` y no publica `standardizedIdType`.
- CON §4 (`CON:47-49`) describe el PIN nuevo duplicado `[P]` con su cita (`MAT` §4, punto 3) y explica por qué no debería llegar: Validation rechaza el tipo 7 con `SISBEN_ERR_023`.

Observaciones menores: AUD-C-05 (el fixture no prueba los tipos 4, 5 y 8) y AUD-C-06 (el CSV no trae `descripcion`).

**Fechas en America/Bogota, `Ñ` y original sin recorte.** Se cumplen.

- `zona_horaria_fechas` y `zona_asofdate_etapa_anterior` valen `America/Bogota`, con origen `requisito` (`INS:91-93`; R-23). El manifest no tiene advertencias.
- `conservar_enie: true` (`INS:95`; spec §10.2 paso 2). La referencia protege la `Ñ` antes de quitar las marcas diacríticas (`SKC/scripts/curation_reference.py:119-132`).
- `original` publica el valor sin recortar (`curation_reference.py:111-116`). Lo comprueban evt-0001 y evt-0009.

**`filePattern`: el de spec §2 es correcto para Curation, y es mejor que el ampliado.** El ampliado es el de Validation D-05 y Acceptance D-A01, que hace opcional la marca de tiempo.

- El motor busca el processor dos veces:
  - por dataset, con `removeExtension(processInstruction.location)` (`CUR/SparkCurator.scala:188`);
  - por evento, con `lineage.fileName` (`CUR/SparkCurator.scala:275`).
- Acceptance escribe el aceptado en `ACCEPTED_DIRECTORY/<getName(location)>` (`Motor-Oxigen/oxygen-acceptance/.../SparkDatasetAcceptor.scala:179, 193`). La ruta validada es `<fileName>.<fileId>` (`Motor-Oxigen/oxygen-validation/.../SparkValidator.scala:244-246`; `SKC/references/dsl-config-reference.md:33-36`).
- `removeExtension` quita entonces el `.<datasetId>`, no el `.txt`, y la clave termina en `…-0500.txt`. Con un `datasetId` sintético (`SCR/scripts/fp.py`), el patrón `INS:79` acepta la clave de `:188` y el `lineage.fileName`, con `-0500` o `+0100` y con `txt` o `TXT`. Rechaza `SISBEN_EXPERIAN_202601.txt`.
- Un archivo sin marca de tiempo nunca llega a `accepted/`: Validation lo rechaza por RA-01 (`SPEC:52`) y su marcador va a `rejected/files/` (condición 2 de APR-006). Ampliar el patrón no aporta nada a Curation y lo expondría a PA-013.
- Solo hay que precisar la redacción del comentario `INS:34-36`, que dice «la ruta del aceptado sin extensión». Ver AUD-C-03.

**Citas al motor en ART-034.** Son todas correctas.

| Cita | Contenido verificado |
|---|---|
| `PIN/util/PinningIOUtils.scala:23-30` (`CON:31, 72`) | `readCuratedEvents`: `INPUT_REF_DIR` si está definido y no vacío; si no, `curatedDir/*/*` |
| `PIN/util/IdentityMatcher.scala:46-49` (`CON:32`) | El comentario «If a curatedEvent does not contain the identifyingAttributes, then the value would be ""» |
| `PIN/util/IdentityMatcher.scala:53-55` (`CON:29`) | `doesMatch` de la clase base: mismo `subscriberRelation` y `subscriber` ⇒ `(true, 0.0)` |
| `PIN/extension/ISIdentityMatcher.scala:46-54` (`CON:43`) | `attributes.get(...).get.toString` en los ocho atributos |
| Ausencia de `EventPinner.scala` (`CON:72`) | Correcto (`ST11:31`, HF-61) |
| Citas de ART-030 a `SparkCurator.scala:275` y `:188` (`INS:34-35`) | Correctas |

La única observación es de marcador y no de cita: AUD-C-08.

**Sin PII ni valores copiados del ejemplo SISBEN de la skill.** Se cumple. Comparé con un script (`SCR/scripts/copias.py`) cada cadena del fixture contra:

- `SKC/assets/examples/sisben/fixture/accepted-events.input.yaml` y `source-spec.sisben.yaml`;
- `SKC/references/especificacion-sisben.md`;
- el ejemplo de `ST11` §5.

Con el ejemplo de la skill solo comparte los ID `evt-000n` (formato) y los códigos `SISBEN_INC_*` (vienen de spec §8). Con `ST11` §5 solo comparte los códigos DIVIPOLA `05`/`05001`/`ANTIOQUIA`/`MEDELLIN`, que son reales y públicos (`SPEC:13`). Los demás valores salen del Anexo A de la spec y de los ejemplos de HU §5.3, que son sintéticos. `lookups/LEEME.md` marca la carpeta como sintética (AC-30), y ni ART-030 ni ART-034 traen valores reales, rutas personales ni credenciales.

**Contrato de entrada y coherencia con Validation y Acceptance.**

- `campos_entrada` (`INS:101-104`) es igual, nombre por nombre y en orden, a `campos[].nombre` de Validation v1.2.0.
- `codigos_error` coincide con Validation para los 22 códigos por campo. Los tres de `reglas_entre_campos` (`ERR_023`, `ERR_028`, `ERR_029`) son de severidad 1, no llegan a Curation y no tienen efecto con `niveles_* = []`.
- El fixture solo trae errores de severidad 3 (`FIX:53-55, 85-86`), lo que es coherente con la regla de Acceptance v1.1.0.
- La entrada 202 del fragmento de lookups es equivalente a la de Validation (archivo, `;` y `cod_sisben`). Solo cambia `fileFormat = "csv"`, que el insumo ya deja `[PM]` por HF-54 (`INS:31-33`).

## 4. Hallazgos

| ID | Clasificación | Sev. | Hallazgo | Evidencia | Corrección |
|---|---|---|---|---|---|
| AUD-C-01 | insumo (ART-034) | **P1** | La omisión de las claves de identidad nulas está marcada `[C]` en las filas de `standardizedIdType` y `standardizedIdName`, y la misma celda dice «`[P]` del aprobador simulado». Esa omisión es la desviación D-C01 de spec §10.1 y HU §5.3/§5.4. Se apoya en SUP-APR-04, que es simulado y `[P]` según `EXP/estado-ingesta.json:1137` y `BIT-0125`, y en el riesgo `MAT` §5 `[P]`. `MAT:15-18` dice que un hecho del insumo que se apoye en esa página «va `[PM]` […] Nunca `[C]`», y RG-015 sigue abierto (alto) hasta que confirmen los dueños reales. ART-030 la marca `[P]`: los dos insumos se contradicen | `CON:21`, `CON:23` (columna Estado); `INS:16`, `INS:99`; `EXP/estado-ingesta.json:1359-1364` | Cambiar las dos celdas a «`[C]` clave, tipo y normalización · `[P]` omisión (SUP-APR-04, simulado; D-C01; RG-015)». Citar `MAT` §5 como `[P]` y dejar `[PM]` que el fork conserve la omisión (ya está en `CON:65`). Publicar la v1.0.1 con su nuevo hash |
| AUD-C-02 | insumo (ART-030, ART-034) y registro | P2 | El alcance de D-C01 está descrito de forma incompleta, en dos puntos: (1) D-C01 y RG-015 solo nombran `standardizedIdName`, aunque la omisión también aparta a `standardizedIdType` de la letra de spec §10.1 (`= tipoDocumento`, que es nulo con `HOMOLOGACION_PENDIENTE`) y de HU §5.4 («standardizedIdType nulo»); (2) la cabecera parafrasea §10.4.3 sin su condición, «por tener severidad 3». SUP-APR-04 sí cubre «todas las standardizedId*», así que no cambia ningún valor; pero el dueño de la spec debe ver las dos desviaciones al confirmar | `INS:16-21`; `SPEC:274, 276, 309`; `HU:283, 303-305`; `EXP/estado-ingesta.json:1360` | En `INS`, que D-C01 cite también `standardizedIdType` (evt-0007), HU §5.4 y §10.4.3 literal. El Orquestador amplía la descripción de RG-015 con un `correccion` |
| AUD-C-03 | insumo (ART-030) | P2 | El comentario del `filePattern` dice que `:188` usa «la ruta del aceptado sin extensión». En realidad se quita el `.<datasetId>` y la clave conserva `.txt`: si se leyera literal, parecería que el patrón con `\.(txt\|TXT)` no puede coincidir. Además, el `.*` inicial acepta un nombre con prefijo y con marca de tiempo (p. ej. `QP_SISBEN_EXPERIAN_…-0500.txt`). Si QP compartiera el pipeline, PA-013 también tocaría a Curation, y el insumo no lo menciona. El valor del patrón es correcto (§3.3) | `INS:34-36`, `INS:79`; `CUR/SparkCurator.scala:188`; `SparkDatasetAcceptor.scala:193`; `EXP/estado-ingesta.json:1197` | Reescribir: «:188 compara la ruta del aceptado (`<fileName>.<datasetId>`) sin su última extensión, es decir, con `.txt`». Agregar una nota: «PA-013: el `.*` inicial también admitiría un nombre con prefijo y marca; se revisa con PA-013 al fusionar el inner». Opcional: agregar un ejemplo sintético con offset `+` |
| AUD-C-04 | insumo (ART-030) y registro | P2 | ART-030 está registrado con riesgo `medio`, pero trae la desviación D-C01 (RG-015 alto) y la frontera de identidad con Pinning (N3, steering `11` §3; `analisis/plan-de-ruta.md:17`). ART-034 ya está en `alto`. Además, ninguno de los dos tiene `hash` en `estado-ingesta.json`, que es el precedente de AUD-A-13 y APR-011, condición 1 | `EXP/estado-ingesta.json:405-412, 444` | El Orquestador registra el `hash` de los dos insumos antes de aprobarlos y sube ART-030 a `alto`, o justifica por qué se queda en `medio` |
| AUD-C-05 | insumo (fixture) | P2 | El fixture prueba la homologación de los tipos `3`, `6`, `7` y `PPT`, pero no la de `4`, `5` ni `8`, que son válidos (`SPEC:208-212`). La muestra de spec §15 usa `5` y `8`. La tabla embebida es correcta, pero ningún caso del `ProcessorSpec` la ejercita para esos tres códigos | `FIX:61-75`; `SCR/gen/expected/resumen.json` (`homologacion_tipo_documento`) | Agregar tres eventos sintéticos: `4`→`4`, `5`→`8` y `8`→`9` |
| AUD-C-06 | insumo (ART-030) y framework | P2 | El CSV sintético de la 202 sale con la columna `descripcion` vacía (`1;10;`), mientras que Validation v1.2.0 registra la misma tabla con sus descripciones. El generador ya soporta `homologacion_tipo_documento.descripciones` (`render_templates.py:945-948`; el ejemplo de la skill lo usa en `source-spec.sisben.yaml:138`), pero el esquema no declara la clave y ningún reference la documenta. Por eso el analista no podía saber que existía | `SCR/gen/src/test/resources/sisben/lookups/202_SISBEN_PROCESS_ID_TYPE_HO.csv`; `SKC/assets/schema/source-spec.schema.yaml:136-156`; `EXP/insumos/source-spec-validation.yaml:184` | Insumo: agregar `descripciones` con los textos de spec §9.4. Framework: declarar `descripciones` en el esquema (objeto código → texto) y documentarla en `SKC/references/inventario-plantillas.md` |
| AUD-C-07 | insumo (ART-034) | P2 | La casilla «`omitir_si_nulas` cubre las tres claves de identidad» (`CON:57`) no deja registrado lo que pide el residuo de `MAT:110-112`: que la ingesta no publica ninguna **otra** clave de la lista del matcher (teléfonos, direcciones, `pinningKeySSR`, banderas). Lo comprobé y se cumple (§3.3), pero el contrato no lo dice | `CON:57`; `MAT:108-112`; `ST11:43` | Completar la casilla: «SISBEN no publica otras claves de la lista (`ST11` §2.1, `pinning-muric.md` §3.1); el contenido real de la lista del fork es `[PM]` (§6 #1)» |
| AUD-C-08 | insumo (ART-034) | P2 | La fila «Atributo ausente → el motor lo entrega como `""`» está marcada «`[C]` comentario del motor». Es el comentario de la clase base, pero la construcción de `TaggedIdentity`/`Identity` está en oxygen-core, que es `[A:oxygen-core]` en `ST11` §6 #2 | `CON:32`; `PIN/util/IdentityMatcher.scala:46-49`; `ST11:30, 125` | Marcarla «`[P]` (comentario de `IdentityMatcher.scala:46-49`; la construcción en oxygen-core es `[A:oxygen-core]`, `ST11` §6 #2)» |
| AUD-C-09 | artefacto (análisis) | P2 | `mapeo-campos.md` D5 sigue con `[A:PA-008]` aunque PA-008 está resuelta (SUP-APR-04, BIT-0125). ART-030 y ART-034 lo citan como fuente (`INS:7`, `CON:8`) | `EXP/analisis/mapeo-campos.md:58, 76, 87` | `edf-analisis` actualiza D5 a «`[P]` SUP-APR-04 (D-C01): la clave se omite» y el Orquestador registra el cambio |
| AUD-C-10 | framework | P2 | **HF-115 confirmado**, con una precisión de cita. La plantilla titula la columna «¿Puede ser `null`?» (`contrato-curation-pinning.md.tpl:16`, no `:17`, que es el separador), contra «¿Puede faltar? (nunca `null`, §3)» de `ST11:73`. Su lista de verificaciones (`:19-25`) tampoco incluye la comprobación de `omitir_si_nulas` que exige `MAT:110-112`; el analista la tuvo que agregar a mano (`CON:57`) | `.kiro/skills/edf-analisis/assets/templates/contrato-curation-pinning.md.tpl:16, 19-25`; `hallazgos-framework.md:40` | Corregir la cita de HF-115 a `:16`. En la plantilla: copiar literal el encabezado de `ST11` §4 y agregar las casillas «`omitir_si_nulas` cubre cada clave de la lista que publica la ingesta» y «ninguna otra clave de la lista sale con `null`» |
| AUD-C-11 | framework | P2 | **HF-116 confirmado.** `preparar()` exige un CSV en `lookups_dir` para cada catálogo que no sea el de homologación, también para los `uso_curation: solo_validation` y `registrar_en_curation: false` que el esquema admite (`schema:176-177`). Después `generar()` los copia a `src/test/resources/<fuente>/lookups/` aunque Curation no los registre ni los consulte. El analista lo esquivó, con razón, declarando solo la 202 (`INS:158-165`). No afecta al resultado | `SKC/scripts/render_templates.py:987-990` y `:1034-1040`; `hallazgos-framework.md:41` | Ampliar la cita de HF-116 a `:1034-1040`. Exigir y copiar solo los CSV con `registrar_en_curation: true` o `uso_curation != solo_validation`, con una prueba |

**Sin hallazgos de motor ni de spec nuevos.** Las tensiones con la spec (§10.1 «nulo si todos faltan» y HU §5.3/§5.4) ya están registradas como D-C01 y RG-015, y las resuelven los dueños reales.

## 5. Conclusión

- **ART-030: APROBADO.** Los P2 AUD-C-02, -03, -05 y -06 entran en una v1.0.1 cuando convenga. Ninguno cambia el HOCON, el mapeo ni los valores esperados, salvo los eventos que se agreguen al fixture.
- **ART-034: AJUSTES.** Solo hay que corregir AUD-C-01, que es un cambio de marcadores, y conviene incluir AUD-C-07 y -08 en la misma versión.
- **Antes de aprobar los dos:** el Orquestador registra los hashes y revisa el riesgo de ART-030 (AUD-C-04).
- **Siguen vigentes, y la aprobación de Curation debe citarlos:** RG-015 (alto), RG-009 (Stock: retención de los deltas aceptados), RG-004 (verificación diferida del matcher), HF-54 (una sola entrada para la 202 en el inner) y PA-013.

**Nota de procedimiento.** Durante la revisión ejecuté sin querer, una vez, `git status --porcelain` (solo lectura; descarté la salida). No volví a usar git y no escribí nada fuera de este informe y de `SCR`.

## 6. Re-auditoría por diferencia (ART-030 v1.1.0, ART-034 v1.1.0, ART-002 v1.1.1)

Pedido del coordinador, posterior a la v1.0.0 de este informe. Base de comparación: las versiones auditadas en las §1-§5, leídas del commit `0a5e55b` con `git show` (solo lectura, autorizado para esta re-auditoría) y guardadas en `SCR/old/`. Los hashes de esa base coinciden con los de §2 (`beff7ae3…`, `4dcdaefa…`, y `739291c8…` para `mapeo-campos.md`). Las reglas son las mismas que antes: no corregí nada ni escribí en git, y fuera de este informe solo escribí en `SCR`.

| Artefacto | Versión | sha256 (recalculado) |
|---|---|---|
| ART-030 `INS` | 1.1.0 | `95944b727dd7e37003365f680db8ac8485e6e174d2d9141f117223301f0efd91` (coincide con `95944b72…`) |
| Fixture `FIX` | — | Cambia: se agregan evt-0014..0016 |
| ART-034 `CON` | 1.1.0 | `8ca943ac8e50ef9ffe73bdf2f5c70b16eb06234f253c259eafaf1d6f5341cec1` (coincide con `8ca943ac…`) |
| ART-002 `EXP/analisis/mapeo-campos.md` | 1.1.1 | `d318bb9abee78d789ea0851406ed22e2e9dece00e83b8c5d7f61ebe2df0468d9` (coincide con `d318bb9a…`) |

### 6.1 Ningún valor desplegable cambia

Comparé la generación de la v1.0.0 (`SCR/gen`) con la de la v1.1.0 (`SCR/gen-v11`):

- **Idénticos byte a byte:** todo `src/main/` (Capa A, Capa B y processor), los tres fragmentos de `fragmentos/` (bloque HOCON con el mismo `filePattern` y el mismo processor, entrada de lookups de la 202 y domain dictionary con las 34 claves), `TransformacionesSpec.scala` y `lookups/LEEME.md`.
- **Solo cambian archivos de prueba o de referencia:**
  - `SISBENCurationProcessorSpec.scala`: 21 líneas nuevas y ninguna borrada.
  - `src/test/resources/sisben/accepted-events.json`.
  - El CSV sintético de la 202, que ahora trae `descripcion`.
  - `expected/curated-events.json` y `resumen.json`.
  - En `MANIFEST.json`, solo los `sha256` de esos archivos (CUR-TPL-11, CUR-TPL-12 y tres `otros_archivos`). El resto del manifest es igual: zona, `advertencias: []` y los 8 `supuestos_resueltos`.
- **El diff de `INS`** (`SCR/old/source-spec-curation.yaml` frente a `INS`) solo toca comentarios de cabecera (`INS:3`, `:16-23`, `:39-47`) y agrega `homologacion_tipo_documento.descripciones` (`INS:162-171`). Esa clave solo alimenta el CSV sintético (`render_templates.py:945-948`). `parametros`, `campos_curados`, `homologacion_tipo_documento.tabla`/`pendientes`, `archivo.file_pattern`, `catalogos` y `extension_subscriber_relation` no cambian.
- **Los diffs de `CON` y de ART-002** son de texto y marcadores. No cambian ninguna clave, tipo ni normalización.

### 6.2 Verificaciones repetidas

| # | Verificación | Resultado |
|---|---|---|
| R1 | `--solo-verificar` | `source-spec OK (33 campos curados, 1 con concatenacion; 12 plantillas y 16 eventos esperados calculados)`, rc 0 |
| R2 | Generación completa, dos veces (`SCR/gen-v11`, `SCR/gen-v11b`) | `OK: 12 artefactos`; `diff -r` vacío (reproducible) |
| R3 | `hocon_check.py` | `OK` en los 2 fragmentos |
| R4 | `verificar-claves.py --dir EXP/insumos` | `Claves publicadas por Curation: 34 · citas revisadas: 3 · claves coherentes` |
| R5 | Suite de la skill | `141 passed, 2 skipped` |
| R6 | `SCR/scripts/check_hu53.py` sobre la v1.1.0 | Pasan 85 de 86 comprobaciones. Falla la misma de V9, que es un error de mi script. Los 13 eventos de la v1.0.0 salen idénticos (todos los escenarios de HU §5.3 siguen cumpliendo) |
| R7 | evt-0014..0016 | Homologan `4`→`4`, `5`→`8` y `8`→`9` en `tipoDocumento`, `standardizedIdType` y `currentPartyType`, con `subscriberRelation` `4_1000000114`, `8_1000000115` y `9_1000000116`. No llevan advertencias y el único `null` es `subscriberBlockReason`. Coinciden con `SPEC:208-212` |
| R8 | CSV de la 202 | Igual, fila por fila, a `filas_sinteticas` de Validation v1.2.0 (`EXP/insumos/source-spec-validation.yaml:184`) y a `SPEC:205-213` |

### 6.3 Estado de los hallazgos

| ID | Estado | Evidencia |
|---|---|---|
| AUD-C-01 (P1) | **Cerrado** | `CON:22` y `CON:24`: «`[C]` clave, tipo y normalización · `[P]` omisión (SUP-APR-04, simulado; D-C01; RG-015; `comportamiento-colombia-matcher.md` §5 `[P]`)». Ahora coincide con `INS:16` |
| AUD-C-02 | **Cerrado** | `INS:16-23` nombra las dos claves, cita HU §5.4, transcribe §10.4.3 literal y explica que la omisión es por valor nulo y no por severidad. RG-015 se amplió: «las claves standardizedIdType y standardizedIdName nulas se omiten (SUP-APR-04, D-C01); standardizedIdType es nulo con HOMOLOGACION_PENDIENTE» (`EXP/estado-ingesta.json`, RG-015) |
| AUD-C-03 | **Cerrado** | `INS:39-43`: la ruta del aceptado es `<fileName>.<datasetId>`, se compara «con `.txt`» y la nota de PA-013 remite a la condición 3 de APR-006 |
| AUD-C-04 | **Abierto** (Orquestador) | ART-030 y ART-034 siguen sin `hash`, y ART-030 sigue en riesgo `medio`. Lo resuelve el registro de la aprobación, no un insumo nuevo |
| AUD-C-05 | **Cerrado** | `FIX:97-111` y R7 |
| AUD-C-06 | **Cerrado** en el insumo; la parte de framework pasa a **HF-117** | `INS:162-171`, R8; `hallazgos-framework.md:42` (pendiente) |
| AUD-C-07 | **Cerrado** | `CON:58`: SISBEN no publica teléfonos, direcciones, `pinningKeySSR` ni banderas, y el contenido de la lista del fork queda `[PM]`. La cita a `brief-herencia-pin.md` §6.2 es correcta: dice que el archivo no trae ni dirección ni teléfono |
| AUD-C-08 | **Cerrado** | `CON:33`: `[P]` con la cita del comentario y `[A:oxygen-core]` (`ST11` §6 #2) |
| AUD-C-09 | **Cerrado a medias** | D5 está corregido (`mapeo-campos.md:58`), pero `:87` sigue con `[A:PA-008]`. Ver AUD-C-12 |
| AUD-C-10, AUD-C-11 | **Abiertos** (lote del framework) | HF-115 y HF-116 siguen pendientes en `hallazgos-framework.md:40-41`. Las correcciones de cita de §4 todavía no se aplicaron. No bloquean los insumos |

**Sobre `mapeo-campos.md:76` y `:87`, que es lo que preguntó el coordinador.**

- **`:76` es aceptable tal como está.** Está en la sección de notas y describe el origen de la tensión, que sigue siendo cierta: la letra de la spec y steering `11` §3 todavía difieren, y la desviación D-C01 no la elimina. No lleva marcador de estado. Una coletilla opcional, «resuelta con SUP-APR-04 `[P]` (D-C01; RG-015)», evitaría que alguien la lea como pregunta viva.
- **`:87` pide un ajuste.** Es la tabla «Pendientes de este documento» y su columna Estado dice `[A:PA-008]`, es decir, abierta. Eso contradice la fila D5 del mismo documento (`:58`, `[P]` SUP-APR-04) y el estado de PA-008 en `EXP/estado-ingesta.json:1137`, que figura como resuelta.
- **El pendiente sí existe, con otro dueño.** Falta la confirmación de los dueños reales de la spec y del job de Pinning, y esa confirmación vive en RG-015. Por eso conviene corregir el marcador y no borrar la fila.

### 6.4 Hallazgos nuevos

| ID | Clasificación | Sev. | Hallazgo | Evidencia | Corrección |
|---|---|---|---|---|---|
| AUD-C-12 | artefacto (análisis, ART-002) | P2 | Queda un marcador abierto sobre una pregunta resuelta: la tabla de pendientes dice `[A:PA-008]` mientras D5 dice `[P]` SUP-APR-04. La nota de versión de la 1.1.1 limita la revisión §3d a «solo la fila D5» | `EXP/analisis/mapeo-campos.md:6`, `:58`, `:87` | En `:87`, el estado pasa a «`[P]` SUP-APR-04 (D-C01); falta la confirmación de los dueños reales: RG-015». Opcionalmente, agregar la coletilla a `:76`. Ampliar la nota de versión de la 1.1.1 (o publicar la 1.1.2) con esas líneas |
| AUD-C-13 | framework (registro del Orquestador) | P2 | ART-002 está `aprobado` con el hash de la 1.1.0 (`sha256:739291c8…`, `EXP/estado-ingesta.json:82`), pero el archivo ya es la 1.1.1 (`d318bb9a…`). La revisión §3d de un artefacto aprobado tiene que dejar su evento y su hash nuevo | `EXP/estado-ingesta.json:80-82` | El Orquestador registra la revisión §3d de ART-002 (evento `correccion` que cita APR-001 y AUD-C-09/-12) con el hash de la versión final |

### 6.5 Dictamen por artefacto

| Artefacto | Dictamen | Motivo |
|---|---|---|
| **ART-030** `source-spec-curation.yaml` v1.1.0 | **APROBADO** | Cierra AUD-C-02, -03, -05 y -06 sin cambiar ningún valor desplegable (§6.1). Todas las verificaciones repetidas pasan (§6.2). Solo queda AUD-C-04, que se resuelve en el registro de la aprobación |
| **ART-034** `contrato-curation-pinning.md` v1.1.0 | **APROBADO** | Cierra el P1 AUD-C-01, y también AUD-C-07 y -08. Solo cambian marcadores y texto, y las citas siguen siendo correctas. Pendiente del Orquestador: registrar el hash (AUD-C-04) |
| **ART-002** `mapeo-campos.md` v1.1.1 | **AJUSTES** | D5 queda bien, pero `:87` mantiene `[A:PA-008]` (AUD-C-12). El ajuste es de un marcador y no toca ningún mapeo. Además, el registro del hash depende de AUD-C-13. `:76` es aceptable |

Ninguno de estos artefactos tiene P0 ni P1 abiertos. Las condiciones de §5 siguen vigentes para la aprobación de Curation: RG-015, RG-009, RG-004, HF-54 y PA-013.

**Adenda (ART-002 v1.1.2, sha256 `511b96edd25c9869cc2d990b8de68c796ae74ad28a1239b634bdcbf767e757e8`, recalculado: coincide).** Dictamen: **APROBADO**. El diff contra la v1.1.1 (`d318bb9a…`, leída con `git show d923a04`) solo cambia `:6` (la cabecera anota los dos cambios), `:76` (agrega «Resuelta con SUP-APR-04 `[P]`») y `:87` (el texto propuesto, con RG-015). Ningún mapeo cambia y `[A:PA-008]` ya solo aparece en el historial de la cabecera. Con esto se cierran AUD-C-09 y AUD-C-12; AUD-C-13 sigue abierto hasta que el Orquestador registre el hash `511b96ed…`.

## 7. Fase 2: la propuesta `EXP/propuestas/curation/` (ART-031, ART-032, ART-033 y ART-040)

Generada desde ART-030 v1.1.0 (APR-014, sha256 `95944b72…`, recalculado) con el framework 1.9.21. Abreviatura: `PRO` = `EXP/propuestas/curation`. Reglas: no corregí nada; escribí solo en este informe y en `SCR` (`SCR/f2`).

### 7.1 Integridad y reproducibilidad

| # | Verificación | Resultado |
|---|---|---|
| P1 | Hashes de carpeta (`find <c> -type f \| LC_ALL=C sort \| xargs sha256sum \| sha256sum` desde `PRO`) | `src/main` `6a248797…` · `fragmentos` `9c0ae574…` · `src/test` `28ba87bf…` · `MANIFEST.json` `7faadd29…`. Coinciden los cuatro |
| P2 | Regeneración limpia en `SCR/f2` y `diff -r SCR/f2 PRO` | Vacío. La propuesta es la salida exacta del generador para ART-030 v1.1.0, e idéntica a `SCR/gen-v11` de §6 |
| P3 | `MANIFEST.json` | Tiene 12 entradas en `archivos`. Los `sha256` de todas las entradas coinciden con los archivos, y cada archivo, salvo el manifest, aparece una sola vez (checklist, «Generación»). `fusionar: true` solo en CUR-TPL-07, -08 y -09 (los fragmentos) |
| P4 | `--solo-verificar`, `hocon_check.py PRO/fragmentos/*.conf`, `verificar-claves.py`, suite, `auditar-skills.py` | OK (16 eventos) · OK ×2 · 34 claves coherentes · `141 passed, 2 skipped` · `AUDITORIA OK` (silencios sin marca: 0) |
| P5 | Pruebas frente a la salida esperada (script ad hoc) | Los 16 `val esperado` de `SISBENCurationProcessorSpec.scala` son iguales, en valores y en orden de claves, a `PRO/expected/curated-events.json`. Las 16 aserciones de `relacion` coinciden con el `subscriberRelation` esperado (evt-0007 → el valor copiado). HU §5.3 sigue 8/8 (§3.2, R6) |
| P6 | Supuestos abiertos | `C-CUR-05`, `C-CUR-07`, `CUR-PT01`, `CUR-PT02`, como reporta el generador. Los 8 `RESUELTO` coinciden con `supuestos_resueltos` del insumo |

### 7.2 El processor frente a la API del motor (ART-031)

| Contrato del motor | Propuesta | |
|---|---|---|
| `abstract class CurationProcessor(curationProcessorContext)`; `curateEvent(TaggedValidatedEvent): CuratedEvent` (`CUR/CurationProcessor.scala:17, 36`) | `class SISBENCurationProcessor(context: CurationProcessorContext) extends CurationProcessor(context)`; `override def curateEvent(event: TaggedValidatedEvent): CuratedEvent` (`PRO/src/main/.../processor/SISBENCurationProcessor.scala:29, 87`) | Cumple. El constructor tiene un solo parámetro, que es lo que instancia `CuratorUtils.scala:18-19` por reflexión |
| `outputEventType` y `enrichEventWithPayload` (`CurationProcessor.scala:40, 56`, ambos `@deprecated`; el motor los usa en `Curator.scala:80, 83, 173-174`) | `override val outputEventType: Int = 30` y `enrichEventWithPayload = event.payload` (`:49, :52`) | Cumple spec §1 y CUR-AP08 |
| `subscriberRelation(TaggedValidatedEvent): String` (`CurationProcessor.scala:59`). Se invoca después de `curateEvent`, con el mismo evento y en el mismo hilo (`Curator.scala:78`→`:89`, `:156`→`:179`) | `override def subscriberRelation` (`:71-85`) reutiliza el registro curado por hilo (`ThreadLocal` `@transient lazy`, identidad `eq`, `remove()` tras usarlo). Si el evento no es el mismo, vuelve a curar con el mismo núcleo; si falla, devuelve el valor copiado | Cumple. El orden de evaluación del motor hace válida la caché (HF-35) y nunca se devuelve `""` (`ST11:67`) |
| `CuratedEvent.write` → `ScalaJacksonUtil.fromJson(write, Map)` → `curatedRecordJson` (`Curator.scala:101, 157`) | `SISBENCuratedEvent.write = curatedRecord` (JSON de Gson con `serializeNulls`, sobre un `LinkedHashMap` en el orden de §10.1; `SISBENCuratedEvent.scala:139-149`). Mismo patrón que `DefaultOxygenCuratedEvent.scala:12-14` | Cumple. Una clave omitida no está en el mapa y una clave nula llega como `null`. La conserva el `Map` del motor; la serialización a disco es `[PM]` (`CON:65`) |
| Lookup: `OxygenLookup.get(tabla, Map(col -> valor))`, como en `Util.getLookup` (`extension/util/Util.scala:44-46`) | `cargarHomologacion` (`:111-120`) consulta una vez las 8 claves no pendientes (`SISBENCurationSpec.ClavesHomologacion`, sin el `7`), con la misma forma de acceso que `Util`. La fusión da prioridad al lookup sobre la tabla embebida (`:45`), y si faltan claves lo advierte con un `warn` sin datos | Cumple. La firma de `OxygenLookup` está en oxygen-core, que no está en `Motor-Oxigen/`, y por eso sigue `ASSUMPTION CUR-PT02` (C-CUR-09) |
| Sin excepciones por registro (`SparkCurator.scala:278-284` descarta el evento si se lanza una) | `curar` envuelto en `NonFatal`; registra `registro:ERROR_INTERNO` y un log con `eventId` y la clase de la excepción, sin valores (`:152-160`) | Cumple CUR-RC03/06. No hay PII en los logs |

### 7.3 Comportamiento pedido

- **Omisión D-C01.** `SISBENCuratedRecord.toJavaMap` publica cada `standardizedId*` solo si tiene valor (`SISBENCuratedEvent.scala:80-82`) y las otras 30 claves con `.orNull` (`:54-86`).
  - En `PRO/expected`, evt-0006 no trae `standardizedIdName` y evt-0007 no trae `standardizedIdType`.
  - En evt-0007, `tipoDocumento` y `currentPartyType` sí salen como `null`.
  - `OmitirSiNulas` tiene exactamente las tres claves.
- **`subscriberRelation`.** Cumple spec §10.1. Se arma como `standardizedIdType_standardizedIdNumber` (`:123-141`). Si falta un componente, conserva el valor aceptado y advierte `subscriberRelation:COMPONENTE_FALTANTE`, como en evt-0007. Resultados: `4_1000000114`, `8_1000000115`, `9_1000000116`, `11_1000000108`, `5_PA1000109`.
- **Fechas.**
  - `ZonaFechas = America/Bogota`.
  - Los formatos son `dd/MM/uuuu` y `uuuu-MM-dd`, en modo `ResolverStyle.STRICT` (`Transformaciones.scala:24-25`), así que `31/02/2025` sale `FORMATO_INVALIDO`.
  - Cada fecha se lleva a `atStartOfDay(zona)` (`:56-63`).
  - `fechaCorte` es `YearMonth.atEndOfMonth.atStartOfDay(zona)` (`:137-148`).
  - Valores: `1768021200000` y `1769835600000` (HU §5.3).
- **`Ñ`.** Se pasa a mayúsculas con `Locale.ROOT`, la `Ñ` se protege antes de la descomposición NFD y después se restaura (`Transformaciones.scala:36-46`): `PEÑA` → `PEÑA`, `josé` → `JOSE` y `Ruíz` → `RUIZ`. Hay un caso límite: una `Ñ` que llega descompuesta (`N` seguida del combinante U+0303) se pierde. Ver AUD-C-16.
- **Original sin recorte.** `original` lee `registro.crudo` (`SISBENAcceptedRecord.scala`, `crudo`) y el resto de las transformaciones lee el valor recortado (`processor:186-190`).

### 7.4 HOCON, lookups y diccionario (ART-032)

- **Bloque de Curation** (`PRO/fragmentos/curation-common-application-inner.sisben.conf`).
  - Un solo elemento `{filePattern, processor}`, con el patrón de spec §2 y el FQCN de la clase generada (`com.experian.edf.oxygen.curation.source.sisben.processor.SISBENCurationProcessor`).
  - No trae claves de etapa: ni `runMode`, ni `excludes`, ni `include*`.
  - Es una regla aditiva (checklist, «Configuración»).
- **Lookups** (`oxygen-lookup-inner.sisben.conf`).
  - Solo trae la 202 (`tableName`, `file = ${lookupHome}"/202_SISBEN_PROCESS_ID_TYPE_HO.csv"`, `delimiter = ";"`, `keys = [{index = "cod_sisben"}]`).
  - **HF-54.** La entrada de Validation (`EXP/propuestas/validation/env/application-conf/innersource/propuesta/lookups-sisben.conf:37-45`) es equivalente: mismo archivo, mismo delimitador y misma llave, y además declara `fileFormat = "csv"`. El motor indexa por `tableName` (`SKC/SKILL.md:125`), así que si el inner es común debe quedar **una sola** entrada. Recomiendo conservar la de Validation, que es la más completa, y no agregar la de Curation. Eso es la condición 4 de APR-014, que queda `[PM]` para el ingeniero al fusionar.
  - Según `runbook-ejecucion.md:42-43`, el CSV real se sube a `lookupHome/sisben/`, pero el fragmento lo busca en la raíz de `lookupHome`. Ver AUD-C-15.
- **Diccionario** (`colombia-domain-dictionary-inner.sisben.json`).
  - Trae 34 entradas `{name, description}` en el orden de §10.1, sin `dataType` ni `handler` (C-CUR-06; checklist). Las descripciones no tienen valores.
  - **Riesgo.** El archivo destino es el diccionario **compartido** de Colombia, y Synthesis lo indexa con `fields.map(elem => (elem.name, elem)).toMap` (`Motor-Oxigen/oxygen-synthesis/.../consistencycheck/domain/DomainDictionaryInternal.scala:47`). Si un nombre se repite, gana el último, sin error.
  - Siete nombres que SISBEN publica son de uso común en Colombia: `standardizedIdType`, `standardizedIdNumber`, `standardizedIdName`, `currentPartyType`, `currentPartyIdNumber`, `subscriberBlockStatus` y `subscriberBlockReason`. Es probable que ya existan en el diccionario del fork `[P]`. Si se agregan duplicados, se sobrescribe la entrada de otras fuentes. Ver AUD-C-14.

### 7.5 Pruebas (ART-033)

- **Fixture.** `SISBENCurationProcessorSpec.scala` cubre los 16 eventos sintéticos con comparación del JSON completo, lo que verifica la omisión, los `null` y el orden. Además, por evento, comprueba `relacion` y que `COMPONENTE_FALTANTE` solo aparezca en evt-0007.
- **Transformaciones.** `TransformacionesSpec.scala` tiene 15 pruebas: nombres con `Ñ`, fechas, documento, homologación y concatenación.
- **Datos.** `accepted-events.json` y el CSV de la 202 son sintéticos; el CSV es igual al de Validation. `lookups/LEEME.md` marca la carpeta como sintética (AC-30).
- **Lo que falta.** Ninguna prueba ejercita `curateEvent` ni `subscriberRelation` con un `TaggedValidatedEvent` real. Es la prueba del lado del fork que la checklist deja pendiente hasta tener el JAR (AUD-C9; F-01). La compilación sigue **no certificada**.

### 7.6 ART-040 (`curation_stock`): qué hace el motor y qué falta

ART-040 no tiene ningún archivo propio: es el mismo processor y el mismo bloque, que corren con `runMode = stock`. Lo que hace el motor en ese modo es lo siguiente:

- **Entrada.** `runInternal(STOCK)` llama a `performStockCuration()` y después a `performEventSyncFull()` (`CUR/SparkCurator.scala:75-77`). `performStockCuration` cura **todo** `ACCEPTED_DIRECTORY/*` hacia `curatedDir/stock`, con `archive = true` (`:137-151`).
- **Selección del processor.** No pasa por la comprobación por dataset de `:188` ni por `excludes`: cada evento busca su processor por `lineage.fileName` (`:275`). El mismo `filePattern` sirve, y un evento sin processor se descarta sin log.
- **Archivado.** `saveCuratedData(…, archive = true)` llama a `archiveCuratedDir()`, que mueve **todo** `curatedDir`, incluido `flow/`, a `archivedDir/curated-archived-on-<ts>/` antes de escribir `stock/` (`CUR/CuratorIOUtils.scala:42-54, 69-70`). Después de un stock, Pinning (`curatedDir/*/*`) solo ve `stock/`.
- **Duplicados.** No se descartan (`dropDuplicates = false`, `:219-225`). Una persona que vino en varios deltas tiene varios eventos curados, y los resuelve Synthesis por LFP (spec §12).
- **Orquestación.** Al terminar, todos los datasets pendientes se marcan como éxito (`:143`).

Falta, antes de aprobar `curation_stock`:

1. **RG-009.** Confirmar con plataforma que `acceptance/accepted/` retiene **todos** los deltas aceptados, sin expiración. Si no, una re-curación pierde personas.
2. Confirmar que `ACCEPTED_DIRECTORY` y `curatedDir` del ambiente son los propios de SISBEN (spec §14: `s3://colombia-data/sisben/acceptance/accepted/` y `…/curation/curated/`) y no directorios compartidos. Si fueran compartidos, el archivado de `:47` movería la salida curada de otras fuentes `[PM]`.
3. Confirmar que la configuración `lambdaSync` que exige `performEventSyncFull` (`:116-126`) existe en el ambiente de stock `[PM]`.
4. **Evidencia.** Hace falta una corrida del DAG `collection-stock` con datos sintéticos que deje `curatedDir/stock`. El número de eventos debe ser igual a la suma de los aceptados de todos los deltas, y `flow/` debe quedar archivado.

### 7.7 Hallazgos de la fase 2

| ID | Clasificación | Sev. | Hallazgo | Evidencia | Corrección |
|---|---|---|---|---|---|
| AUD-C-14 | framework (y condición de integración de ART-032) | **P1** | Las instrucciones de fusión del diccionario dicen «agregar las entradas de `fields[]`», pero no dicen qué hacer si un `name` ya existe en el diccionario compartido de Colombia. El motor no falla con un duplicado: gana el último (`toMap`). Una entrada SISBEN sin `dataType` ni `handler` sustituiría la de otra fuente para siete nombres comunes, y el cambio dejaría de ser aditivo (guardarraíl 1, `SKC/SKILL.md:121-124`) sin que nadie lo detecte. Además, si esas entradas existen con un `handler`, SISBEN lo heredaría, en contra de spec §12 («todos usan el comportamiento por defecto») | `DomainDictionaryInternal.scala:47`; `SKC/references/runbook-ejecucion.md:44-45`; `PRO/fragmentos/colombia-domain-dictionary-inner.sisben.json` (`_generado_por`); `SPEC` §12 | **Para SISBEN**, como condición de la aprobación de ART-032, igual que HF-54: antes de fusionar, el ingeniero busca cada `name` en el diccionario del fork. Si ya existe, conserva la entrada existente, no agrega la de SISBEN y registra su `dataType`/`handler` `[PM]`. Si una de ellas tiene un `handler` distinto de LFP, se escala al dueño de la spec por §12. **Framework**: agregar esa regla al runbook, al `_generado_por` del fragmento y a la checklist («ningún `name` queda dos veces en el diccionario del fork») |
| AUD-C-15 | framework | P2 | El runbook manda subir el CSV real a `lookupHome/sisben/`, pero el fragmento lo busca en `${lookupHome}/202_SISBEN_PROCESS_ID_TYPE_HO.csv`. Si se sigue el runbook, el lookup no encuentra el archivo; en el mejor caso se usa la tabla embebida con un `warn`, y Collibra deja de mandar | `SKC/references/runbook-ejecucion.md:42-43`; `PRO/fragmentos/oxygen-lookup-inner.sisben.conf` (`file`) | Alinear el runbook con la ruta del fragmento, o generar la ruta con la subcarpeta. Con HF-54, la ruta válida es la de la entrada que quede en el inner |
| AUD-C-16 | framework | P2 | Una `Ñ` descompuesta (`N` + U+0303) sale como `N`: la protección de la `Ñ` se hace antes de la descomposición NFD y solo reconoce la forma compuesta. Lo reproduje con la referencia: `nombre('PEÑA', True)` → `PENA`. El Scala tiene la misma lógica. Con UTF-8 en NFC no ocurre, pero spec §10.2 no admite excepciones | `PRO/src/main/.../common/Transformaciones.scala:40-43`; `SKC/scripts/curation_reference.py:119-132` | Normalizar a NFC antes de pasar a mayúsculas, en Scala y en la referencia, y agregar una prueba con la `Ñ` descompuesta |
| AUD-C-17 | framework (registro del Orquestador) | P2 | ART-040 está `prevalidado` con el mismo `reportada_por` que el generador de flow, pero su artefacto es «evidencia del DAG collection-stock», que no existe (§7.6). Además, ART-031..033 no tienen `hash` en el expediente, aunque el coordinador ya publicó los hashes de carpeta (es el precedente de AUD-A-13 y AUD-C-04) | `EXP/estado-ingesta.json:521` (ART-040); las entradas de ART-031..033 | ART-040 vuelve a `ausente` (o `pendiente_evidencia`) hasta que haya una corrida de stock. Registrar en ART-031..033 los hashes de §7.1 P1 antes de aprobarlos |
| HF-118 | framework | P2 | **Confirmado.** CUR-PT02 no tiene fila propia en `decisiones-y-abiertos.md`: solo aparece en la columna de C-CUR-09 (`:51`). La lista de CUR-PT (`:82-84`) salta de PT01 a PT06. La prueba de trazabilidad pasa porque encuentra el texto | `SKC/references/decisiones-y-abiertos.md:51, 82-84`; `processor:41, :108` | Agregar la fila «CUR-PT02 · API de `OxygenLookup.get(tabla, Map)` (oxygen-core fuera del workspace) · como `Util.getLookup` · verificar en el fork» |

### 7.8 Dictamen por artefacto

| Artefacto | Dictamen | Motivo |
|---|---|---|
| **ART-031** `src/main` (`6a248797…`) | **APROBADO** | Es reproducible e idéntico a la regeneración. Cumple la API de `CurationProcessor` y el orden de invocación de `Curator`. Implementa D-C01, `subscriberRelation`, las fechas en Bogotá, la `Ñ` y el original sin recorte tal como fijan ART-030 y ART-034. El P2 AUD-C-16 es del framework. La compilación sigue **no certificada** (F-01) y CUR-PT02 sigue abierto |
| **ART-032** `fragmentos` (`9c0ae574…`) | **APROBADO**, con dos condiciones de integración | El contenido es correcto y aditivo. La aprobación debe exigir HF-54 (una sola entrada para la 202) y AUD-C-14 (no duplicar `name` en el diccionario compartido). Las dos son `[PM]` del ingeniero al fusionar y no cambian el artefacto |
| **ART-033** `src/test` (`28ba87bf…`) | **APROBADO** | Cubre los 16 casos con el JSON completo, el gancho de `subscriberRelation` y las transformaciones, todo con datos sintéticos. La prueba con un `TaggedValidatedEvent` real queda para el fork (AUD-C9) |
| `MANIFEST.json` (`7faadd29…`) | **APROBADO** | Tiene 12 entradas, todos sus `sha256` son correctos y cubre todos los archivos |
| **ART-040** (`curation_stock`) | **AJUSTES** (en el registro) | No tiene contenido propio que auditar: el processor y el bloque sirven en stock sin cambios (§7.6). Pero el expediente lo da por `prevalidado` sin evidencia (AUD-C-17), y la etapa sigue bloqueada por RG-009 y los puntos 2 a 4 de §7.6 |

No hay P0. El único P1 (AUD-C-14) es de framework y se cubre con una condición de integración. La integración al fork sigue bloqueada por RG-015, y la certificación por RG-004, RG-012 y RG-014.

## 8. Re-auditoría por diferencia: la propuesta regenerada con 1.9.22 (HF-116..121)

Comparo con la versión auditada en §7, que regeneré en `SCR/f2` con 1.9.21. La versión actual la regeneré en `SCR/f3` con 1.9.22 (`VERSION`) y el mismo insumo, ART-030 v1.1.0 (`95944b72…`, recalculado). Las reglas no cambian: no corregí nada y solo escribí en este informe y en `SCR`.

### 8.1 Diferencia frente a la versión auditada

| Carpeta | Hash 1.9.21 (§7) | Hash 1.9.22 (recalculado) | Cambio (`diff -r SCR/f2 PRO`) |
|---|---|---|---|
| `src/main` (ART-031) | `6a248797…` | `d904d033bb4d…` (coincide) | Solo `Transformaciones.scala:40-41`: `s1 = Normalizer.normalize(s0, NFC).toUpperCase(Locale.ROOT)` (HF-121), más un comentario |
| `fragmentos` (ART-032) | `9c0ae574…` | `9c0ae574…` | Ninguno |
| `src/test` (ART-033) | `28ba87bf…` | `b902ef99601607c2…` (coincide) | Solo `TransformacionesSpec.scala:25-31`: una prueba nueva con `"Prueban" + "̃" + "ez"`, que da `PRUEBAÑEZ` con `conservarEnie = true` y `PRUEBANEZ` con `false` |
| `expected` | — | Igual (`diff -r SCR/f2/expected SCR/f3/expected` vacío) | Ninguno |
| `MANIFEST.json` | `7faadd29…` | `5c8401af45a3…` (coincide) | Solo los dos `sha256` de CUR-TPL-02 (`Transformaciones.scala`) y CUR-TPL-10 (`TransformacionesSpec.scala`). Todos los `sha256` coinciden con los archivos; `advertencias: []` |

La regeneración limpia en `SCR/f3` es idéntica a `PRO` (`diff -r` vacío). También repetí las demás verificaciones:

- `--solo-verificar`: OK, 16 eventos.
- `hocon_check`: OK en los dos fragmentos.
- `verificar-claves`: claves coherentes.
- Suite: `147 passed, 2 skipped` (seis pruebas nuevas de 1.9.22).
- `auditar-skills`: `AUDITORIA OK`.
- `check_hu53.py`: 85 de 86 comprobaciones pasan. La que falla es el mismo error de mi script de §3.1 V9.

### 8.2 NFC no cambia ningún valor esperado

- **Razón formal.** NFC y NFD son equivalencias canónicas, así que `NFD(NFC(s)) = NFD(s)`. Lo único que se interpone entre las dos normalizaciones es la protección de la `Ñ` precompuesta. Por eso el resultado solo puede cambiar si la entrada trae `N` o `n` seguida de U+0303. La referencia Python aplica el mismo NFC (`SKC/scripts/curation_reference.py:123`), así que `expected` y la prueba Scala siguen alineados.
- **Comprobación** (`SCR/scripts/nfc.py`):
  - La muestra de spec §15 (`EXP/fuentes/muestra/SISBEN_EXPERIAN_202601.20260205093000-0500.txt`), `HU`, `SPEC` y `FIX` ya están en NFC y no contienen U+0303.
  - En las 126 celdas de nombres, apellidos, departamento y municipio de la muestra (21 filas × 6 columnas), el resultado con la lógica de 1.9.21 es igual al de 1.9.22.
  - Los 16 eventos de `expected` no cambian, y los 8 escenarios de HU §5.3 siguen cumpliéndose (§8.1).
- **Corrección del caso límite.** La `Ñ` descompuesta ya se conserva: `nombre('PEÑA', True)` → `PEÑA`, y sin `conservarEnie` → `PENA`.

### 8.3 Runbook, checklist y aviso (HF-119, HF-120, HF-122)

| Corrección | Dónde | Estado |
|---|---|---|
| HF-119 (AUD-C-14): buscar cada `name` en el diccionario del fork y, si existe, conservar la entrada existente | `SKC/references/runbook-ejecucion.md:47` (paso 4: el motivo con `DomainDictionaryInternal.scala:47`, la regla, la lista no exhaustiva y `--dictionary-compartido`); `SKC/assets/checklist-entrega.md:41-44`; aviso en stderr de `render_templates.py:531-565` (reproducido: `ADVERTENCIA HF-119` con los siete nombres) | **Cumple** |
| HF-120 (AUD-C-15): ruta del CSV | `runbook-ejecucion.md:41-44` (el CSV va a la ruta del `file`; para el insumo v2, que no trae carpeta, en la raíz de `lookupHome`; si hay que moverlo, se cambia el insumo y se regenera) y `:81-82`; `checklist-entrega.md:56-57`. El ejemplo `…/sisben/…` de `dsl-config-reference.md:74` está rotulado como «Ejemplo histórico» y el runbook lo explica | **Cumple** |
| HF-122: el aviso no queda en `MANIFEST.json["advertencias"]` y `SKILL.md` no menciona HF-119 ni `--dictionary-compartido` | Confirmado: `advertencias: []` en `PRO/MANIFEST.json`, y no hay coincidencias en `SKC/SKILL.md` | Abierto (P2, framework). Como el manifiesto es lo que se entrega al Orquestador, el aviso se pierde si nadie lee stderr |

### 8.4 ¿Bastan el runbook y la checklist de 1.9.22 para las condiciones de integración?

**Sí, como procedimiento.** Las dos condiciones siguen siendo `[PM]` del ingeniero al fusionar: desde aquí no se pueden cerrar, porque el repositorio no tiene el inner ni el diccionario del fork.

- **HF-119.** La cubren el paso 4 del runbook, la casilla de la checklist (`:41-44`) y el aviso del generador.
  - Con `--dictionary-compartido <dictionary del fork>` el ingeniero obtiene los nombres que de verdad chocan.
  - Sin ese argumento, el aviso siempre sale con la lista conocida. Por eso la casilla «sin avisos HF-119 sin resolver» solo se puede marcar cuando el cruce se hizo con el diccionario real o cuando se buscaron a mano los siete nombres.
  - Hay un residuo (AUD-C-18). El `_generado_por` del fragmento, que es lo único que ve quien abre `PRO/fragmentos/colombia-domain-dictionary-inner.sisben.json`, sigue diciendo solo «no eliminar ni renombrar» y no «no duplicar». La plantilla `assets/templates/domain-dictionary.json.tpl:2` no cambió, lo que explica que `fragmentos` conserve su hash.
- **HF-54.** La cubren `SKC/SKILL.md:125` (guardarraíl 1) y la checklist (`:59-60`). El paso 3 del runbook (`runbook-ejecucion.md:41-44`) explica la ruta del CSV, pero no remite a HF-54 (AUD-C-18). Quien siga solo el runbook agregaría la segunda entrada de la 202.
- **Para que las condiciones queden registradas**, la aprobación de ART-032 debe citarlas igual que APR-014 (condición 4), con su verificación por el ingeniero.

### 8.5 Estado de los hallazgos de §7 y uno nuevo

| ID | Estado |
|---|---|
| AUD-C-14 (P1) / HF-119 | **Cerrado en el framework** (runbook, checklist y aviso). Queda como condición de integración `[PM]` de ART-032, con el residuo de AUD-C-18 |
| AUD-C-15 / HF-120 | **Cerrado** |
| AUD-C-16 / HF-121 | **Cerrado** (Scala, referencia y prueba) |
| AUD-C-17 | **Cerrado a medias.** ART-040 ya está `ausente` en `EXP/estado-ingesta.json`, pero ART-031..033 siguen sin `hash`. Hay que registrar `d904d033…`, `9c0ae574…` y `b902ef99…` antes de aprobarlos |
| HF-118 | La entrada de `hallazgos-framework.md:43` la marca corregida en 1.9.22. No forma parte del diff de la propuesta, porque las marcas `ASSUMPTION CUR-PT02` del processor no cambian |

| ID | Clasificación | Sev. | Hallazgo | Evidencia | Corrección |
|---|---|---|---|---|---|
| AUD-C-18 | framework | P2 | Las dos condiciones de integración no se ven en todos los lugares que lee el ingeniero: (1) el `_generado_por` del fragmento del diccionario no dice «si el `name` ya existe, no lo agregues»; (2) el paso 3 del runbook, sobre lookups, no remite a HF-54. Las dos reglas sí están en la checklist y en el `SKILL.md` | `SKC/assets/templates/domain-dictionary.json.tpl:2`; `PRO/fragmentos/colombia-domain-dictionary-inner.sisben.json` (`_generado_por`); `SKC/references/runbook-ejecucion.md:41-44` | Agregar al `_generado_por` «si un `name` ya existe en el dictionary del fork, conserva la existente (HF-119)». Agregar al paso 3 «si el `tableName` ya está en el inner (Validation, HF-54), deja una sola entrada equivalente». Juntarlo con HF-122 en el lote. El primer cambio altera el hash de `fragmentos`, así que obliga a regenerar y a hacer una re-auditoría por diferencia |

### 8.6 Dictamen por artefacto

| Artefacto | Dictamen | Motivo |
|---|---|---|
| **ART-031** `src/main` (`d904d033…`) | **APROBADO** | La única diferencia es la NFC de HF-121, que no cambia ningún valor esperado (§8.2) y corrige el caso límite. El resto es lo aprobado en §7.8. La compilación sigue **no certificada** (F-01) |
| **ART-032** `fragmentos` (`9c0ae574…`) | **APROBADO**, con sus dos condiciones de integración: HF-54 y HF-119 | Es byte a byte el artefacto de §7. Las condiciones son `[PM]` del ingeniero y están cubiertas por el runbook y la checklist de 1.9.22 (§8.4), con el residuo P2 de AUD-C-18 |
| **ART-033** `src/test` (`b902ef99…`) | **APROBADO** | Agrega la prueba de la `Ñ` descompuesta; lo demás no cambia |
| `MANIFEST.json` (`5c8401af…`) | **APROBADO** | Sus `sha256` son correctos y solo cambian los dos de CUR-TPL-02 y CUR-TPL-10. No registra el aviso HF-119 (HF-122, P2, framework) |
| **ART-040** | Sin cambio de dictamen de contenido | Ya está `ausente`, como pedía AUD-C-17. Sigue bloqueado por RG-009 y por los puntos 2 a 4 de §7.6 |

No quedan P0 ni P1 abiertos. Antes de aprobar ART-031..033 falta registrar sus hashes (AUD-C-17). La integración al fork sigue bloqueada por RG-015, y la certificación por RG-004, RG-012 y RG-014.

## 9. Curation Stock (ART-040) en el job compartido de Colombia (PA-017)

Esta sección parte de la decisión humana PA-017 (`EXP/estado-ingesta.json:1498`, BIT-0187):

- `accepted/` retiene todos los deltas, y con eso se cerró RG-009.
- `ACCEPTED_DIRECTORY` y `curatedDir` son compartidos con las otras fuentes de Colombia.
- `paths.lambdaSync.*` existe.

SISBEN no tiene Stock propio: aporta su processor (ART-031, `src/main` `d904d033…`, recalculado; aprobado con ese hash en APR-018) y su bloque `filePattern` (ART-032, `9c0ae574…`). Las reglas no cambian: no corregí nada y solo escribí en este informe y en `SCR`.

### 9.1 Selección de los aceptados de SISBEN

- `performStockCuration` llama a `curateAndSaveData(List(ACCEPTED_DIRECTORY/*), curatedDir/stock, archive = true, runMode = "stock")` (`CUR/SparkCurator.scala:137-151`). Lee todos los aceptados, de todas las fuentes, con un solo lector (`CUR/CuratorIOUtils.scala:37-40`).
- En `curateData`, cada partición elige el processor con `processorCache.getProcessor(event.lineage.fileName)` cada vez que cambia el nombre de archivo (`SparkCurator.scala:269-276`).
  - Stock **no** pasa por la comprobación por dataset de `:188` ni por `excludes` (`:182`); esas solo existen en flow.
  - La selección de SISBEN depende solo de que su `lineage.fileName` cumpla el `filePattern` de ART-032.
- **Confirmado.** Validation pone en `lineage.fileName` el nombre con extensión (`getName`, `SparkValidator.scala:244`), por ejemplo `SISBEN_EXPERIAN_202601.20260205093000-0500.txt`. Ese nombre cumple `.*SISBEN_EXPERIAN_\d{6}\.\d{14}[+-]\d{4}\.(txt|TXT)` (`SCR/scripts/fp.py`, columna `cur(lineage)`; `PRO/expected` lo usa en los 16 eventos).
- Un aceptado de **otra** fuente solo iría al processor de SISBEN si su nombre contuviera `SISBEN_EXPERIAN_<AAAAMM>.<14 dígitos>±<4>.txt`.
- **Dos puntos siguen sin verificar.**
  - Que la búsqueda de `OxygenProcessorCache` sea por coincidencia completa del patrón y qué hace si coinciden dos patrones: la clase está en oxygen-core, fuera de `Motor-Oxigen/` (`[P]`, el mismo supuesto que en flow).
  - Que ningún otro patrón del inner compartido capture los nombres de SISBEN, ni el de SISBEN los de otra fuente (PA-013; condición 3 de APR-006): `[PM]`.
- SISBEN no marca borrados (`inferDelete` deshabilitado, spec §10.3), así que ninguno de sus eventos va a `inferDeleteProcessor` (`:272-273`).

### 9.2 Excepciones del processor (RG-020)

En Stock, todas las fuentes se curan en un solo `Dataset` y una sola escritura. Si falla una tarea de forma irrecuperable, falla `curateAndSaveData`, y `:144-149` marca **todos** los datasets con error y lanza `OxygenException`. Ese es RG-020. Hay tres niveles de contención:

| Nivel | Qué contiene | Evidencia |
|---|---|---|
| Processor, por registro | `curar` envuelve todo el núcleo en `case NonFatal(e)` → registro vacío con `registro:ERROR_INTERNO` y log sin datos | `PRO/src/main/.../processor/SISBENCurationProcessor.scala:152-160` |
| Processor, gancho | `subscriberRelation` envuelve todo en `NonFatal` → valor copiado | `:71-85` |
| Processor, lookup | `cargarHomologacion` va dentro de `Try`, y si falla se usa la tabla embebida | `:111-120`; `homologacion` es `@transient lazy` (`:37-46`) |
| Motor, por evento | `curateTaggedEvent` va dentro de `try … case exception: Exception` → el evento se descarta con un `warn` y el job sigue | `SparkCurator.scala:277-284` |

**Confirmado para las excepciones.** Ninguna `Exception` del processor de SISBEN puede tumbar el Stock compartido:

- El núcleo nunca lanza.
- Fuera de `curar` solo quedan operaciones que no lanzan con datos válidos:
  - la lista de errores con nulos filtrados (`:88-89`);
  - `Option(event.lineage)` (`:90`);
  - la serialización Gson de un `LinkedHashMap` de tipos simples (`:94`; `SISBENCuratedEvent.scala:144-149`).
- Aunque alguna lanzara, el `catch` del motor en `:281` la contiene.
- Los campos que no se pueden serializar al hacer el broadcast del processor (`SparkCurator.scala:66`) son `@transient lazy`: el logger, la homologación y el `ThreadLocal` (`:31, :37, :58`).

**Lo que no queda contenido: queda un residuo de RG-020** (AUD-C-19).

- **`Error` en la JVM.** `NonFatal` no captura `LinkageError` (`NoClassDefFoundError`, `NoSuchMethodError`, `ExceptionInInitializerError`) ni `VirtualMachineError`, y el `catch` del motor solo captura `Exception`. Un fallo así se escapa, la tarea falla, Spark la reintenta y el job compartido cae. Tres causas posibles:
  - un error de inicialización de `SISBENCurationSpec`, `Transformaciones` o `Motivos` (`ZoneId.of`, regex, formateadores);
  - una versión de Gson o slf4j del fork distinta de la que asume el código (`new JsonParser().parse`, `SISBENAcceptedRecord.scala`);
  - una clase que falte en el JAR.

  Son fallos **deterministas**: aparecerían con el primer evento de SISBEN, ya en flow y en las pruebas del fork. Por eso la mitigación es compilar y probar en el fork y hacer una corrida de flow antes de entrar al Stock (F-01).
- **Al arrancar.** `SparkCurator` instancia **todos** los processors del inner al construirse (`:44`, `CuratorUtils.getProcessorMap`). Si el bloque de SISBEN está en el inner compartido y su clase no está en el JAR, se lanza `OxygenException("Unable to Cast …")` (`CuratorUtils.scala:21-25`) y **no arranca ni el Stock ni el Flow de ninguna fuente**. La mitigación es desplegar el JAR con la clase en la misma entrega en que entra el bloque, y revertir los dos juntos.
- **Al escribir.** La escritura de `TaggedCuratedEventWithMap` (`CuratorIOUtils.scala:56-77`, formato `writeFormat` del ambiente) mezcla los mapas de todas las fuentes. Que el formato acepte el `curatedRecordJson` de SISBEN (`Int`, `Long`, `String`, lista y `null`) solo se ve en una corrida `[PM]`.

### 9.3 `lambdaSync` (`performEventSyncFull`)

`performEventSyncFull` (`SparkCurator.scala:116-131`):

- archiva `lambdaSync.dataTarget` (`:122`);
- solo cura los archivos de `lambdaSync.dataSource`, la ruta de alta frecuencia, si hay `offsetSource` (`:118-128`);
- si falta `offsetSource`, lo registra en el log y lo salta (`:118-121`).

SISBEN es `batch` (spec §1) y sus aceptados nunca llegan a `lambdaSync.dataSource`, así que esta parte **no afecta a SISBEN**. El único contacto es indirecto: el processor de SISBEN está en el mismo `processorCacheBroadcast`, y un evento de alta frecuencia solo iría a él si su `lineage.fileName` cumpliera el patrón de SISBEN. Es el mismo punto `[PM]` de PA-013 (§9.1).

### 9.4 Evidencia diferida para aprobar `curation_stock`

El aprobador debe pedir, con datos sintéticos (`[A:OQ-07(a)]` para datos reales), estas cuatro evidencias:

1. **Una corrida del DAG `collection-stock` compartido** (`runMode = stock`) sobre un `ACCEPTED_DIRECTORY` de prueba que contenga:
   - los aceptados sintéticos de SISBEN de **al menos dos deltas**, por ejemplo el fixture de `FIX` en dos archivos con marcas de tiempo distintas;
   - los aceptados sintéticos de **otra fuente** de Colombia.

   Lo que debe mostrar:
   - **Sin error en el job.** No aparece «Full curation FAILED» y todos los datasets quedan en éxito (`:142-143`).
   - **Conteo.** En `curatedDir/stock` hay tantos eventos de SISBEN como aceptados en todos los deltas (no hay deduplicación, `:223-225`), con `eventType = 30` y el mismo `curatedRecordJson` que `PRO/expected` para los mismos eventos: omisión D-C01, `subscriberRelation`, fechas y `Ñ`.
   - **La otra fuente no cambia.** Su salida es igual, evento por evento, a la de una corrida de referencia **sin** el bloque de SISBEN.
   - **Archivado.** `curatedDir` anterior, incluido `flow/`, queda en `archivedDir/curated-archived-on-<ts>/` (`CuratorIOUtils.scala:42-54`).
2. **Un caso de aislamiento.** Un evento de SISBEN con `validatedRecordJson` ilegible o con un valor no transformable no tumba el job: sale con `registro:REGISTRO_ILEGIBLE` o `ERROR_INTERNO` y lo demás se cura.
3. **Prerrequisitos ya verificados:**
   - la compilación y `mvn test` del fork en verde (F-01), que también descartan los `LinkageError` de §9.2;
   - la evidencia de `curation_flow`;
   - el JAR desplegado con `SISBENCurationProcessor` en la misma entrega que el bloque.
4. **Un plan de reversión probado:** retirar del inner compartido el bloque `filePattern` de SISBEN **y** su entrada de lookup, sin tocar las demás fuentes (RG-020, mitigación).

Siguen como `[PM]` (los verifica el ingeniero en el fork):

- La forma en que `OxygenProcessorCache` busca por patrón, y que ningún patrón del inner compartido se solape con el de SISBEN (§9.1; PA-013).
- Que el formato de escritura del ambiente acepte el `curatedRecordJson` de SISBEN (§9.2).
- Que la omisión de las claves nulas se conserve al escribir y leer (`CON:65`; RG-015).
- HF-54 y HF-119 al fusionar en el inner compartido (§8.4).
- **Ruta de entrada a Pinning.** Con PA-017, `curatedDir` es compartido, y eso contradice `CON:58` y spec §14 (`s3://colombia-data/sisben/curation/curated/`, propia de SISBEN). Ver AUD-C-20.

### 9.5 Hallazgos

| ID | Clasificación | Sev. | Hallazgo | Evidencia | Corrección |
|---|---|---|---|---|---|
| AUD-C-19 | artefacto (ART-031) y riesgo | P2 | RG-020 queda **reducido pero no cerrado**. Las `Exception` se contienen en el processor y en el motor, pero un `LinkageError` o `VirtualMachineError` (inicialización, dependencias del fork) y la falta de la clase al arrancar tumbarían el Stock (y el Flow) de todas las fuentes. La mitigación de RG-020 solo cita «el processor captura NonFatal» | `SISBENCurationProcessor.scala:152-160, 71-85`; `SparkCurator.scala:44, 277-284, 144-149`; `CuratorUtils.scala:21-25`; `EXP/estado-ingesta.json:1677` | Ampliar la mitigación de RG-020: (a) compilar y probar en el fork y correr flow antes del Stock compartido; (b) desplegar el JAR y el bloque en la misma entrega, y revertirlos juntos; (c) la evidencia de §9.4. No hace falta cambiar ART-031. Envolver con `Throwable` iría contra la práctica y ocultaría fallos deterministas |
| AUD-C-20 | spec e insumo (ART-034) | P2 | PA-017 dice que `ACCEPTED_DIRECTORY` y `curatedDir` son compartidos, pero spec §14 da rutas propias de SISBEN (`…/sisben/acceptance/accepted/`, `…/sisben/curation/curated/`). ART-034 marca la ruta de entrada a Pinning `[C]` por spec §14 (`CON:58`). Las rutas de §14 son «solo lectura» y no cambian ningún valor desplegable, pero la ruta de Pinning y la de `evidencia_pipeline` ya no se pueden apoyar en §14 | `SPEC:352-367`; `CON:58`; `EXP/estado-ingesta.json:1498` (PA-017) | El dueño de la spec aclara §14: si esas son subcarpetas o prefijos dentro de los directorios compartidos, o si son de otro ambiente. Hasta entonces, la casilla de `CON:58` debe decir «`[PM]`: ruta del `curatedDir` compartido de Colombia (PA-017)». El Orquestador registra la discrepancia |

Estado de los hallazgos anteriores: **AUD-C-17 cerrado**. ART-031..033 están aprobados con sus hashes (`d904d033…`, `9c0ae574…`, `b902ef99…`; APR-018) y ART-040 está `ausente`. **RG-009 cerrado** por PA-017.

### 9.6 Dictamen de ART-040

**APROBADO por referencia, con evidencia diferida.** ART-040 no tiene contenido propio. En el Stock compartido, SISBEN usa el processor aprobado ART-031 (`d904d033…`) y su bloque ART-032 (`9c0ae574…`) sin cambios:

- la selección por `lineage.fileName` funciona con el patrón aprobado (§9.1);
- el processor no deja escapar excepciones por evento (§9.2);
- `lambdaSync` no lo afecta (§9.3).

La etapa `curation_stock` no se puede aprobar hasta tener la evidencia de §9.4. RG-020 (alto) sigue abierto, con la mitigación ampliada de AUD-C-19, y los puntos `[PM]` de §9.4 los verifica el ingeniero. ART-040 debe pasar de `ausente` a «aprobado por referencia (ART-031, ART-032)» con `evidencia_pipeline.observada = null` hasta la corrida. No quedan P0 ni P1.

**Aclaración de §9.6 (pedida por el coordinador).** Mi lectura es la **(1)**. §9.4 es el criterio de cierre de la evidencia diferida (`.kiro/skills/edf-orquestador/references/03-gobierno-riesgo-aprobacion.md` §3b): `curation_stock` se puede aprobar ya con evidencia diferida, porque su artefacto obligatorio, ART-040, está aprobado por referencia y §3b solo excluye `state_calculation`. Al aprobarla se abre RG-021 con §9.4 como criterio de cierre. Lo único que la distingue de las otras etapas es que el job es compartido: la corrida de §9.4 debe cerrar RG-021 y RG-020 **antes** de que el bloque de SISBEN entre en el inner compartido de producción, y esa es una condición de integración, no de aprobación.
