# Estado de la ingesta — SISBEN IV (`sisben`)

> Vista regenerada desde `estado-ingesta.json` el 2026-12-02T11:59:08-05:00. No se edita a mano: la fuente de verdad es el JSON.
> **Corrida autónoma: todas las aprobaciones son SIMULADAS** (SIM-DEV-01, SIM-PO-01). Las decisiones de `decisiones-externas/` son humanas (PO y dueño del job de Pinning) y así se registran.

| Campo | Valor |
|---|---|
| Etapa actual | `state_calculation` |
| Fuente oficial | mixto |
| reusePIN | `true` |
| Business Light Code | batch |
| Bitácora | 290 eventos, último BIT-0290 |

## Etapas

| # | Etapa | Estado | Riesgo | Artefactos aprobados | Aprobación | Transición |
|---|---|---|---|---|---|---|
| 0 | Analisis de Requerimiento y Contexto | `aprobada` | bajo | 4/4 | APR-006 | ✅ |
| 1 | Validation | `aprobada` | medio | 6/6 | APR-010 | ✅ |
| 2 | Acceptance | `aprobada` | medio | 4/4 | APR-016 | ✅ |
| 3 | Curation - Flow | `aprobada` | medio | 5/5 | APR-028 | ✅ |
| 4 | Curation - Stock | `aprobada` | medio | 1/1 | APR-027 | ✅ |
| 5 | Pinning | `aprobada` | alto | 2/4 | APR-032 | ✅ |
| 6 | Synthesis / Consistency | `aprobada` | alto | 3/3 | APR-035 | ✅ |
| 7 | State Calculation | `en_progreso` | critico | 3/4 | — | 🔒 |

## Artefactos

| Etapa | ID | Nombre | Estado | Hash |
|---|---|---|---|---|
| analisis | ART-001 | contexto-ingesta.md | `aprobado` | sha256:31209840ccfe |
| analisis | ART-002 | mapeo-campos.md (todos los campos) | `aprobado` | sha256:511b96edd25c |
| analisis | ART-003 | dependencias.md | `aprobado` | sha256:a562aeb9274f |
| analisis | ART-004 | plan-de-ruta.md | `aprobado` | sha256:736315a33e02 |
| validation | ART-010 | insumo: source-spec-validation.yaml (edf-analisis) | `aprobado` | sha256:541b1a70c7de |
| validation | ART-011 | SISBENValidationProcessor.scala + Spec, ValidatedEvent, FileMetadata | `aprobado` | sha256:e06dcdd49b52 |
| validation | ART-012 | Capa A: FieldSpec, FieldValidators, FieldValidatorsSpec | `aprobado` | sha256:e06dcdd49b52 |
| validation | ART-013 | SISBENValidationProcessorSpec + fixture y catalogos sinteticos + codigos-error-<fuente>.csv | `aprobado` | sha256:e06dcdd49b52 |
| validation | ART-014 | HOCON aditivo: validation-configs-<fuente>.conf, lookups-<fuente>.conf | `aprobado` | sha256:189a7f050511 |
| validation | ART-015 | manifest.json | `aprobado` | sha256:8b199c6f76bb |
| acceptance | ART-020 | insumo: source-spec-acceptance.yaml (edf-analisis) | `aprobado` | sha256:cdba97f1eb49 |
| acceptance | ART-021 | bloque HOCON de la ingesta (fileActions, recordAcceptance; umbral 0.90 parametrizable) | `aprobado` | sha256:b06b642ce422 |
| acceptance | ART-022 | condiciones con nombre (fileConditions[]) | `aprobado` | sha256:50f964b87537 |
| acceptance | ART-023 | AcceptanceExpressionsSpec + fixture de eventos validados sinteticos | `aprobado` | sha256:11776824555a |
| curation_flow | ART-030 | insumo: source-spec-curation.yaml (edf-analisis) | `aprobado` | sha256:95944b727dd7 |
| curation_flow | ART-031 | SISBENCurationProcessor + CuratedEvent + CurationSpec + lector del evento aceptado | `aprobado` | sha256:f99bae06439e |
| curation_flow | ART-032 | bloque HOCON (filePattern + processor), lookups, entradas del domain dictionary | `aprobado` | sha256:9c0ae574dc78 |
| curation_flow | ART-033 | fixture sintetico y tests de curation | `aprobado` | sha256:b902ef996016 |
| curation_flow | ART-034 | contrato Curation -> Pinning de la ingesta (steering 11 §4) | `aprobado` | sha256:632bee83868e |
| curation_stock | ART-040 | mismo processor de curation_flow corriendo en runMode stock (evidencia del DAG collection-stock) | `aprobado` | sha256:f99bae06439e |
| pinning | ART-050 | insumo: yaml-skill-pinning.yaml (edf-analisis) | `aprobado` | sha256:d5bc1fe01ee1 |
| pinning | ART-051 | SISBENIdentityMatcher.scala con la verificacion aritmetica del umbral (solo modo propio; no aplica en modo Colombia: se reutiliza el matcher compartido, edf-pinning SKILL «Modo Colombia») | `ausente` | — |
| pinning | ART-052 | identifying-attributes.json (solo modo propio; no aplica en modo Colombia: se reutiliza la lista compartida identifying-attributes-new.json) | `ausente` | — |
| pinning | ART-053 | bloque HOCON de la ingesta en modo Colombia: sin claves compartidas, solo la lista de verificacion de las claves compartidas en el conf de Colombia (matcher compartido y lista identifying-attributes-new.json referenciados), sin redefinirlas ni escribir reusePin (HF-57, HF-59) | `aprobado` | sha256:e473d34e9e1e |
| synthesis | ART-060 | insumo: yaml-skill-synthesis.yaml (edf-analisis) | `aprobado` | sha256:48fd844458cb |
| synthesis | ART-061 | entradas del GDD de la ingesta en modo Colombia: domaindictionary.json version 2 con los fields[] de la ingesta (handler LFP/LAP/EUC solo confirmados) para integrar en el GDD compartido de Colombia, sin duplicar ni modificar entradas existentes (HF-68) | `aprobado` | sha256:65d9e32a639a |
| synthesis | ART-062 | bloque HOCON de la ingesta en modo Colombia: lista de verificacion, solo comentarios VERIFICAR con las rutas HOCON completas de las claves compartidas de oxygen.stage.consistencyCheck en el conf de Colombia (diccionario, GDD, customRulesFile, dateType, checkFileTagEnabled, eventTypeList y lecturas .get sin valor por defecto), sin redefinirlas ni escribir claves (HF-68) | `aprobado` | sha256:5f2a95386788 |
| state_calculation | ART-070 | insumo: yaml-skill-statecalc.yaml (edf-analisis) | `aprobado` | sha256:411b2da5cfd1 |
| state_calculation | ART-071 | entradas fields[] de la ingesta en modo Colombia: campos Foundation solo DERIVED con aliases (JDK 17, sin CALCULATED; HF-88), sin repetir un name existente salvo la excepción HF-130 (SUP-APR-08) | `aprobado` | sha256:98c7292d2f4a |
| state_calculation | ART-072 | secciones de la ingesta en modo Colombia: CalculationSection para integrar en el statecalc-calculation compartido de Colombia, sin where ni CALCULATED (JDK 17), cada una con separacion por fuente sin where (plugin.recentBy con defaultValue [P], u otro mecanismo declarado como decision del PO) y sin repetir una seccion existente; groupBy plano (HF-77, HF-88) | `aprobado` | sha256:3faa17472a96 |
| state_calculation | ART-073 | CA1 en el XPM compartido de Colombia: Data Provisioning consulta la sección sisben; casos en el fork: PIN con eventos SISBEN (seis atributos), PIN sin eventos SISBEN (seis nulos, SUP-APR-06/08), PIN mixto (evento SISBEN más reciente por fechaActualizacionCns), aliasEnabled = true; el caso mixto lleva un evento de otra fuente MÁS RECIENTE (asOfPeriod) que el último de SISBEN (AUD-SC-07); precondición: propuestas/statecalc/lista-verificacion-fork.md (AUD-SC-08) | `ausente` | — |

## Aprobaciones

| ID | Tipo | Desde → hacia | Decisión | Actor | Riesgo | Bitácora |
|---|---|---|---|---|---|---|
| APR-001 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | bajo | BIT-0037 |
| APR-002 | contexto | — → — | aprobada | Desarrollador `SIM-DEV-01` | bajo | BIT-0039 |
| APR-003 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | medio | BIT-0040 |
| APR-004 | transicion | analisis → validation | aprobada | Desarrollador `SIM-DEV-01` | medio | BIT-0041 |
| APR-005 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | medio | BIT-0072 |
| APR-006 | transicion | analisis → validation | aprobada | Desarrollador `SIM-DEV-01` | medio | BIT-0073 |
| APR-007 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | medio | BIT-0085 |
| APR-008 | contexto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0087 |
| APR-009 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | medio | BIT-0105 |
| APR-010 | transicion | validation → acceptance | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0106 |
| APR-011 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | medio | BIT-0119 |
| APR-012 | contexto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0122 |
| APR-013 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | bajo | BIT-0137 |
| APR-014 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0138 |
| APR-015 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0139 |
| APR-016 | transicion | acceptance → curation_flow | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0140 |
| APR-017 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | medio | BIT-0156 |
| APR-018 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0158 |
| APR-019 | contexto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0160 |
| APR-020 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0204 |
| APR-021 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0206 |
| APR-022 | transicion | acceptance → curation_stock | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0207 |
| APR-023 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0209 |
| APR-024 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0210 |
| APR-025 | artefacto | — → — | aprobada | PO `SIM-PO-01` | critico | BIT-0211 |
| APR-026 | contexto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0217 |
| APR-027 | transicion | curation_stock → pinning | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0220 |
| APR-028 | transicion | curation_flow → pinning | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0225 |
| APR-029 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0232 |
| APR-030 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0233 |
| APR-031 | contexto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0235 |
| APR-032 | transicion | pinning → synthesis | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0238 |
| APR-033 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0245 |
| APR-034 | contexto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0247 |
| APR-035 | transicion | synthesis → state_calculation | aprobada | PO `SIM-PO-01` | critico | BIT-0250 |
| APR-036 | artefacto | — → — | aprobada | PO `SIM-PO-01` | critico | BIT-0263 |
| APR-037 | artefacto | — → — | aprobada | PO `SIM-PO-01` | critico | BIT-0264 |
| APR-038 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0273 |
| APR-039 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0275 |
| APR-040 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0277 |
| APR-041 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0279 |
| APR-042 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0281 |
| APR-043 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | medio | BIT-0285 |
| APR-044 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0287 |
| APR-045 | artefacto | — → — | aprobada | Desarrollador `SIM-DEV-01` | alto | BIT-0289 |

## Preguntas abiertas

- PA-001 (resuelta, no bloqueante): Pinning de SISBEN (spec §11 y R-24 1.0.2): ¿la «prioridad 2 por nombre con NearNeighborKeys» describe al ColombiaIdentityMatcher?
- PA-002 (resuelta, no bloqueante): Herencia de PIN de SISBEN: ¿job propio con reusePin = false, job compartido de Colombia o reusePin = true con pinnedReferenceDir propio?
- PA-003 (resuelta, no bloqueante): R-26 (1.0.2): ¿cómo se cumple que la sección #sisben solo exista para los PIN del archivo vigente, si quien deja de venir no genera eventos? (opciones A inferDelete, B voidIndicator, C fuera de Oxygen, D enricher)
- PA-004 (resuelta, bloqueante): ¿#sisben debe publicar idEstado para que el XPM muestre una salida (Estado = 10, 40-91), o la salida solo se ve como actualización de los 6 atributos de §13?
- PA-005 (resuelta, bloqueante): ¿Un registro con marca = 1 (EXCLUIDO DE PUBLICACION) llega a #sisben como cualquier otro, o es una salida que el XPM debe reflejar u ocultar? (R-02 lo cuenta como cambio de estado; el catálogo 203 lo define como MARCA; R-11: la marca no filtra)
- PA-006 (resuelta, bloqueante): Sin where (JDK 17), ¿qué campo que solo emite SISBEN ordena la sección (plugin.recentBy con defaultValue), u otro mecanismo de separación por fuente que decida el PO?
- PA-007 (resuelta, bloqueante): Sin where, un PIN sin eventos SISBEN recibe #sisben con nulos, pero §13 dice «para todo PIN con eventos SISBEN». ¿Es aceptable o se exige que no la reciban?
- PA-008 (resuelta, bloqueante): Si standardizedIdName queda nulo, ¿se publica null (spec §10.1/§10.4) o se omite la clave (steering 11 §3)?
- PA-009 (resuelta, bloqueante): ¿Quién hace la validación BDIIREGI → PENDIENTE_VALIDACION_REGIS / compra RNEC (HU §5.4, spec §11)? No está en la condición de unión ni en el matcher.
- PA-010 (abierta, no bloqueante): Si Acceptance rechaza un delta (FQS < 0,90) o un registro, ¿el DNP reenvía esas novedades? Los archivos RT están fuera de alcance.
- PA-011 (resuelta, no bloqueante): Archivo sin marca de tiempo (SISBEN_EXPERIAN_202601.txt): no cumple el filePattern de spec §2, el motor no lo procesa ni emite ERR_024 y queda en prepared/; HU R-01 y §5.1 se contradicen. ¿(a) se amplía el filePattern para que el processor lo rechace con ERR_024, o (b) se reescribe el escenario de HU §5.1?
- PA-012 (abierta, no bloqueante): Contador «REGISTROS MENORES DE EDAD» (HU §5.1, spec §5 RF-02 y §14): el motor descarta las filas filtradas sin contarlas y ningún artefacto lo produce. ¿De dónde sale el contador: reporting estándar con un indicador «filtrados» (menores + líneas vacías), una separación definida por la spec, o una extensión del motor?
- PA-013 (abierta, no bloqueante): Con el filePattern ampliado (D-05), un archivo QP_SISBEN_EXPERIAN_AAAAMM.txt (si QP usara ese nombre) se seleccionaría como SISBEN y se rechazaría con ERR_024. ¿Cuál es el nombre de los archivos de QP, o se ancla el patrón a la ruta de entrada de spec §14?
- PA-014 (resuelta, bloqueante): Un delta sin novedades (o con todas sus filas filtradas) llega como errorInEmptyFileBody (SparkValidator.scala:615-627). ¿Se rechaza el archivo (a), o se acepta vacío agregando isEmptyBodyFile a accept (b)? HU R-22 y spec RQ-03 no definen el FQS sin registros; cambia accept, que se despliega.
- PA-015 (abierta, no bloqueante): ¿De dónde sale RPT_SISBEN_ACCEPTANCE_RECHAZADOS («registros con RQS 0»)? El motor reparte esos registros entre rejected/files/ y rejected/records/, y en esta última también van los duplicados con RQS 1.
- PA-016 (abierta, no bloqueante): ¿El dueño de la spec registra en spec §8 el código de rechazo de archivo SISBEN_ACC_001 y la condición FQS_BAJO_UMBRAL_SISBEN (SUP-T2-002, convención del analista)?
- PA-017 (resuelta, bloqueante): Plataforma (Experian / Cloud Engineering): (1) ¿acceptance/accepted/ retiene todos los deltas, sin expiración? (2) ¿ACCEPTED_DIRECTORY y curatedDir del ambiente son los propios de SISBEN de spec §14 (el archivado de stock mueve todo curatedDir)? (3) ¿existe la configuración lambdaSync en el ambiente de stock?
- PA-018 (resuelta, bloqueante): El defaultValue "0" del campo de orden (fechaActualizacionCns) se aplica también a su alias (FoundationStateCalculator.scala:54-58, :103-105): un PIN sin eventos SISBEN sale con cinco nulos y fechaModificacion = 0 (1970). ¿(a) se acepta el 0 como «sin información», (b) Curation publica una clave propia solo para el orden (cambia spec §10.1, §3c) o (c) se ordena por otra clave de SISBEN no publicada (no hay otra obligatoria y propia)?

## Riesgos

| ID | Nivel | Etapa | Estado | Descripción |
|---|---|---|---|---|
| RG-001 | alto | analisis | abierto | El analisis produce un mapeo incompleto por specs ambiguas; el contexto defectuoso se arrastra a las etapas siguientes. |
| RG-002 | alto | pinning | abierto | reusePIN mal declarado en una ingesta nueva corrompe la asignacion de PIN. |
| RG-003 | alto | pinning | abierto | Mismo documento con un nombre que no coincide ni parcialmente: el job compartido crea un PIN nuevo con el mismo tipo y número (brief §6.3; HU §5.4). Identidad duplicada; incumple la certificación de unicidad 0 % (steering 07 §5.7) |
| RG-004 | alto | pinning | abierto | Verificación diferida del matcher de Colombia: su comportamiento es [P], leído en código fuera del repositorio y nunca ejecutado (references/03 §3e) |
| RG-005 | medio | validation | abierto | Una salida sin Grupo/Nivel (ambos sev. 1) se rechazaría y no llegaría al XPM; ni la muestra ni el fixture tienen un Estado válido distinto de 0 |
| RG-006 | alto | acceptance | abierto | En un delta, una novedad rechazada no la repone el archivo siguiente (PA-010) |
| RG-007 | medio | validation | abierto | El volumen de ~28 M registros por archivo de spec §1 parece el de toda la población y habría que confirmarlo frente a un archivo delta (AUD-E0-09) |
| RG-008 | alto | state_calculation | abierto | Choques de nombres en el foundation y el calculation compartidos; NAMES/BEST NAME «sin cambios» depende de las claves que lea la configuración del fork |
| RG-009 | medio | curation_stock | cerrado | Con carga delta, Curation Stock solo reconstruye el estado completo si entran todos los deltas aceptados desde el primero; si accepted/ no los retiene, una recuración pierde personas y su #sisben |
| RG-010 | alto | state_calculation | abierto | subscriberBlockStatus = NO_BLOQUEADO constante (spec §10.1) con LFP (§12): un delta posterior podría revertir un bloqueo de QP, incluso permanente, según dónde aplique QP el bloqueo |
| RG-011 | medio | validation | abierto | Contador «REGISTROS MENORES DE EDAD» sin fuente exacta en el reporting estándar: el motor no distingue menores de líneas vacías (PA-012) |
| RG-012 | alto | validation | abierto | Evidencia diferida de validation: aprobada sin ejecución de pipeline (observada null) |
| RG-013 | medio | acceptance | abierto | Con carga delta, un mes sin novedades daría un rechazo de archivo en falso que se reportaría al DNP |
| RG-014 | alto | acceptance | abierto | Evidencia diferida de acceptance: aprobada sin ejecución de pipeline (observada null) |
| RG-015 | alto | curation_flow | abierto | Desviación de spec §10.1: las claves standardizedIdType y standardizedIdName nulas se omiten (SUP-APR-04, D-C01); standardizedIdType es nulo con HOMOLOGACION_PENDIENTE |
| RG-016 | alto | curation_flow | abierto | Evidencia diferida de curation_flow: aprobada sin ejecución de pipeline (observada null) |
| RG-017 | alto | pinning | abierto | Verificación diferida de BDIIREGI/RNEC (SUP-APR-05): no se sabe qué proceso hace la validación contra Registraduría (HU §5.4, spec §11) |
| RG-018 | alto | state_calculation | abierto | Un registro que el DNP marca como excluido de publicación (marca = 1) es visible en el XPM (PA-005) |
| RG-019 | alto | state_calculation | abierto | Dos entradas DERIVED con el mismo name (fechaActualizacionCns) para separar el campo de orden del publicado (SUP-APR-08, PA-018): comportamiento [P] leído en el motor y no ejecutado; depende de la excepción HF-130 y de aliasEnabled = true |
| RG-020 | alto | curation_stock | abierto | SISBEN entra al Curation Stock compartido de Colombia: una excepción no controlada del processor de SISBEN haría fallar la curación completa de todas las fuentes («Full curation FAILED», SparkCurator.scala:144-149) |
| RG-021 | alto | curation_stock | abierto | Evidencia diferida de curation_stock: SISBEN aprobado en el Stock compartido sin ejecución de pipeline (observada null) |
| RG-022 | alto | pinning | abierto | Evidencia diferida de pinning: SISBEN aprobado en el job compartido de Pinning de Colombia sin ejecución (observada null) |
| RG-023 | alto | synthesis | abierto | Evidencia diferida de synthesis: SISBEN aprobado en la Synthesis compartida de Colombia sin ejecución (observada null) |
