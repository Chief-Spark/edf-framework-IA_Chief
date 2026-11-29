# Estado de la ingesta — SISBEN IV (`sisben`)

> Vista regenerada desde `estado-ingesta.json` el 2026-11-29T12:04:11-05:00. No se edita a mano: la fuente de verdad es el JSON.
> **Corrida autónoma: todas las aprobaciones son SIMULADAS** (SIM-DEV-01, SIM-PO-01). Las decisiones de `decisiones-externas/` son humanas (PO y dueño del job de Pinning) y así se registran.

| Campo | Valor |
|---|---|
| Etapa actual | `analisis` |
| Fuente oficial | mixto |
| reusePIN | `true` |
| Business Light Code | batch |
| Bitácora | 9 eventos, último BIT-0009 |

## Etapas

| # | Etapa | Estado | Riesgo | Artefactos aprobados | Aprobación | Transición |
|---|---|---|---|---|---|---|
| 0 | Analisis de Requerimiento y Contexto | `no_iniciada` | bajo | 0/4 | — | 🔒 |
| 1 | Validation | `no_iniciada` | medio | 0/6 | — | 🔒 |
| 2 | Acceptance | `no_iniciada` | medio | 0/4 | — | 🔒 |
| 3 | Curation - Flow | `no_iniciada` | medio | 0/5 | — | 🔒 |
| 4 | Curation - Stock | `no_iniciada` | medio | 0/1 | — | 🔒 |
| 5 | Pinning | `no_iniciada` | alto | 0/4 | — | 🔒 |
| 6 | Synthesis / Consistency | `no_iniciada` | alto | 0/3 | — | 🔒 |
| 7 | State Calculation | `no_iniciada` | critico | 0/4 | — | 🔒 |

## Artefactos

| Etapa | ID | Nombre | Estado | Hash |
|---|---|---|---|---|
| analisis | ART-001 | contexto-ingesta.md | `ausente` | — |
| analisis | ART-002 | mapeo-campos.md (todos los campos) | `ausente` | — |
| analisis | ART-003 | dependencias.md | `ausente` | — |
| analisis | ART-004 | plan-de-ruta.md | `ausente` | — |
| validation | ART-010 | insumo: source-spec-validation.yaml (edf-analisis) | `ausente` | — |
| validation | ART-011 | SISBENValidationProcessor.scala + Spec, ValidatedEvent, FileMetadata | `ausente` | — |
| validation | ART-012 | Capa A: FieldSpec, FieldValidators, FieldValidatorsSpec | `ausente` | — |
| validation | ART-013 | SISBENValidationProcessorSpec + fixture y catalogos sinteticos + codigos-error-<fuente>.csv | `ausente` | — |
| validation | ART-014 | HOCON aditivo: validation-configs-<fuente>.conf, lookups-<fuente>.conf | `ausente` | — |
| validation | ART-015 | manifest.json | `ausente` | — |
| acceptance | ART-020 | insumo: source-spec-acceptance.yaml (edf-analisis) | `ausente` | — |
| acceptance | ART-021 | bloque HOCON de la ingesta (fileActions, recordAcceptance; umbral 0.90 parametrizable) | `ausente` | — |
| acceptance | ART-022 | condiciones con nombre (fileConditions[]) | `ausente` | — |
| acceptance | ART-023 | AcceptanceExpressionsSpec + fixture de eventos validados sinteticos | `ausente` | — |
| curation_flow | ART-030 | insumo: source-spec-curation.yaml (edf-analisis) | `ausente` | — |
| curation_flow | ART-031 | SISBENCurationProcessor + CuratedEvent + CurationSpec + lector del evento aceptado | `ausente` | — |
| curation_flow | ART-032 | bloque HOCON (filePattern + processor), lookups, entradas del domain dictionary | `ausente` | — |
| curation_flow | ART-033 | fixture sintetico y tests de curation | `ausente` | — |
| curation_flow | ART-034 | contrato Curation -> Pinning de la ingesta (steering 11 §4) | `ausente` | — |
| curation_stock | ART-040 | mismo processor de curation_flow corriendo en runMode stock (evidencia del DAG collection-stock) | `ausente` | — |
| pinning | ART-050 | insumo: yaml-skill-pinning.yaml (edf-analisis) | `ausente` | — |
| pinning | ART-051 | SISBENIdentityMatcher.scala con la verificacion aritmetica del umbral (solo modo propio; no aplica en modo Colombia: se reutiliza el matcher compartido, edf-pinning SKILL «Modo Colombia») | `ausente` | — |
| pinning | ART-052 | identifying-attributes.json (solo modo propio; no aplica en modo Colombia: se reutiliza la lista compartida identifying-attributes-new.json) | `ausente` | — |
| pinning | ART-053 | bloque HOCON de la ingesta en modo Colombia: sin claves compartidas, solo la lista de verificacion de las claves compartidas en el conf de Colombia (matcher compartido y lista identifying-attributes-new.json referenciados), sin redefinirlas ni escribir reusePin (HF-57, HF-59) | `ausente` | — |
| synthesis | ART-060 | insumo: yaml-skill-synthesis.yaml (edf-analisis) | `ausente` | — |
| synthesis | ART-061 | entradas del GDD de la ingesta en modo Colombia: domaindictionary.json version 2 con los fields[] de la ingesta (handler LFP/LAP/EUC solo confirmados) para integrar en el GDD compartido de Colombia, sin duplicar ni modificar entradas existentes (HF-68) | `ausente` | — |
| synthesis | ART-062 | bloque HOCON de la ingesta en modo Colombia: lista de verificacion, solo comentarios VERIFICAR con las rutas HOCON completas de las claves compartidas de oxygen.stage.consistencyCheck en el conf de Colombia (diccionario, GDD, customRulesFile, dateType, checkFileTagEnabled, eventTypeList y lecturas .get sin valor por defecto), sin redefinirlas ni escribir claves (HF-68) | `ausente` | — |
| state_calculation | ART-070 | insumo: yaml-skill-statecalc.yaml (edf-analisis) | `ausente` | — |
| state_calculation | ART-071 | entradas fields[] de la ingesta en modo Colombia: campos Foundation para integrar en el statecalc-foundation compartido de Colombia, sin repetir un name ni alias existente (un nombre duplicado gana para todas las fuentes), DERIVED con name = clave curada publicada, CALCULATED solo sobre campos Foundation declarados (HF-77) | `ausente` | — |
| state_calculation | ART-072 | secciones de la ingesta en modo Colombia: CalculationSection para integrar en el statecalc-calculation compartido de Colombia, sin where ni CALCULATED (JDK 17), cada una con separacion por fuente sin where (plugin.recentBy con defaultValue [P], u otro mecanismo declarado como decision del PO) y sin repetir una seccion existente; groupBy plano (HF-77, HF-88) | `ausente` | — |
| state_calculation | ART-073 | CA1 en el XPM compartido de Colombia: Data Provisioning consulta la seccion de la ingesta; precondicion: lista de verificacion del fork (nombres existentes, modo delta deltaMode/deltaModeAccountLevel/doesComputeXpm: un PIN sin cambios conserva su XPM anterior, aliasEnabled, JDK y Nashorn OQ-TR-2) y casos de PIN de otra fuente sin la seccion (HF-77) | `ausente` | — |

## Aprobaciones

| ID | Tipo | Desde → hacia | Decisión | Actor | Riesgo | Bitácora |
|---|---|---|---|---|---|---|

## Preguntas abiertas

- PA-001 (resuelta, no bloqueante): Pinning de SISBEN (spec §11 y R-24 1.0.2): ¿la «prioridad 2 por nombre con NearNeighborKeys» describe al ColombiaIdentityMatcher?
- PA-002 (resuelta, no bloqueante): Herencia de PIN de SISBEN: ¿job propio con reusePin = false, job compartido de Colombia o reusePin = true con pinnedReferenceDir propio?
- PA-003 (resuelta, no bloqueante): R-26 (1.0.2): ¿cómo se cumple que la sección #sisben solo exista para los PIN del archivo vigente, si quien deja de venir no genera eventos? (opciones A inferDelete, B voidIndicator, C fuera de Oxygen, D enricher)

## Riesgos

| ID | Nivel | Etapa | Estado | Descripción |
|---|---|---|---|---|
| RG-001 | alto | analisis | abierto | El analisis produce un mapeo incompleto por specs ambiguas; el contexto defectuoso se arrastra a las etapas siguientes. |
| RG-002 | alto | pinning | abierto | reusePIN mal declarado en una ingesta nueva corrompe la asignacion de PIN. |
