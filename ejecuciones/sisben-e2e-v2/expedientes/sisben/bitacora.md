<!--
  BITÁCORA AUDITABLE — APPEND-ONLY (R4.1).
  Nunca se edita ni se borra una entrada previa. Una corrección es una entrada NUEVA
  que referencia a la anterior en el campo "Corrige".
  Prohibido registrar PII (R4.3 / GR-6): nombres de campo y reglas sí; valores de campos PII no.
  Retención: 24 meses desde el último evento como default del framework (OQ-T-3);
  prevalece la política de Experian si existe.
-->

# Bitácora de la ingesta — SISBEN IV (`sisben`)

Expediente: `estado-ingesta.json` · Vista: `estado-ingesta.md` · Skill: `edf-orquestador` v1.9.16

## Formato de evento

Cada evento es un bloque con los 5 campos obligatorios de R4.2 (**qué · quién · cuándo · por qué · resultado**) más trazabilidad.

Tipos de evento válidos: `inicio_expediente` · `interaccion` · `propuesta` · `aprobacion` · `rechazo` · `aprobacion_condicional` · `bloqueo` · `guardrail_invocado` · `regla_de_corte` · `sincronizacion_evidencia` · `pregunta_abierta` · `cierre_pregunta` · `riesgo` · `regeneracion_vista` · `correccion`

---

## BIT-0001 · `inicio_expediente`

| Campo | Valor |
|-------|-------|
| **Qué** | Creación del expediente de SISBEN IV desde la semilla: 8 etapas, 0 preguntas abiertas, 2 riesgos. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:03:54-05:00 |
| **Por qué** | Apertura de la ingesta. Compuerta de la etapa 0 superada (HU y spec presentes). Requisitos R2.1 a R2.3. |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | prompt 00 · R2.1, R2.3 |
| **Corrige** | — |

---

## BIT-0002 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-001: Pinning de SISBEN (spec §11 y R-24 1.0.2): ¿la «prioridad 2 por nombre con NearNeighborKeys» describe al ColombiaIdentityMatcher? |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:04:10-05:00 |
| **Por qué** | decisiones-externas/propuesta-correccion-spec-11.md §1-§5 |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0003 · `cierre_pregunta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-001 resuelta: Opción A: se corrige el texto de la spec (§11 y R-24, ya en 1.0.3) para describir el matcher real: mismo tipo (1 y 2 equivalentes), mismo número y nombre igual o parecido (Jaro-Winkler ≥ 0,75); el bloqueo es solo por número. No se cambia código, matcher ni configuración. identifying-attributes-new.json existe en bureau.colombia_innersource. |
| **Quién** | PO (humano) · decisiones-externas |
| **Cuándo** | 2026-11-29T12:04:10-05:00 |
| **Por qué** | Decisión humana: decisiones-externas/propuesta-correccion-spec-11.md §6 (6.1, 6.3, 6.4) |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0004 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-002: Herencia de PIN de SISBEN: ¿job propio con reusePin = false, job compartido de Colombia o reusePin = true con pinnedReferenceDir propio? |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:04:10-05:00 |
| **Por qué** | decisiones-externas/brief-herencia-pin.md §1-§5 |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0005 · `cierre_pregunta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-002 resuelta: Opción 2: SISBEN entra al job compartido de pinning de Colombia (innersource/pinning-common-application-inner.conf), con reusePin = true e identityMatcher = com.experian.edf.oxygen.pinning.extension.ColombiaIdentityMatcher. SISBEN no lleva configuración de pinning propia; opciones 1 y 3 descartadas. Riesgo: un nombre que no coincide ni parcialmente crea un PIN nuevo con el mismo documento; medirlo en demo. |
| **Quién** | Dueño del job de Pinning de Colombia (humano) · decisiones-externas |
| **Cuándo** | 2026-11-29T12:04:10-05:00 |
| **Por qué** | Decisión humana: decisiones-externas/brief-herencia-pin.md §6 (6.1-6.4) |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0006 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-003: R-26 (1.0.2): ¿cómo se cumple que la sección #sisben solo exista para los PIN del archivo vigente, si quien deja de venir no genera eventos? (opciones A inferDelete, B voidIndicator, C fuera de Oxygen, D enricher) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:04:10-05:00 |
| **Por qué** | decisiones-externas/Pregunta-R26.md §1-§6 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0007 · `cierre_pregunta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-003 resuelta: Ninguna opción: el archivo mensual es un delta (solo registros nuevos o modificados). Cada corte agrega o modifica; no quita. Quien no viene conserva lo último cargado hasta que un archivo posterior lo modifique o un proceso QP lo bloquee. Las salidas del DNP llegan como cambio de Estado (10, 40 a 91). QP (bloqueos permanentes o temporales) es otra ingesta, fuera de alcance. Restricción ya decidida: State Calculation corre en JDK 17 (sin CALCULATED ni where). HU/spec 1.0.3 lo recogen. |
| **Quién** | PO (humano) · decisiones-externas |
| **Cuándo** | 2026-11-29T12:04:10-05:00 |
| **Por qué** | Decisión humana: decisiones-externas/Pregunta-R26.md §7 (Num1-Num4) y §2 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0008 · `sincronizacion_evidencia`

| Campo | Valor |
|-------|-------|
| **Qué** | Fuentes de la ingesta: hu-sisben.md y spec-sisben.md 1.0.3, que incorporan PA-001..PA-003 (decisiones humanas) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:04:11-05:00 |
| **Por qué** | Las decisiones de decisiones-externas/ cambian R-02, R-24, R-26, §5.4, §5.6, §10.3, §11 y §13; la corrida parte de esa versión |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | prompt 00 · R2.1 |
| **Corrige** | — |

---

## BIT-0009 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:04:11-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0010 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-004: ¿#sisben debe publicar idEstado para que el XPM muestre una salida (Estado = 10, 40-91), o la salida solo se ve como actualización de los 6 atributos de §13? |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:18:51-05:00 |
| **Por qué** | Analista (edf-analisis), INT-001: R-02, R-26 y §13 de la spec 1.0.3 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0011 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-005: ¿Un registro con marca = 1 (EXCLUIDO DE PUBLICACION) llega a #sisben como cualquier otro, o es una salida que el XPM debe reflejar u ocultar? (R-02 lo cuenta como cambio de estado; el catálogo 203 lo define como MARCA; R-11: la marca no filtra) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:18:52-05:00 |
| **Por qué** | Analista (edf-analisis), INT-001 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0012 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-006: Sin where (JDK 17), ¿qué campo que solo emite SISBEN ordena la sección (plugin.recentBy con defaultValue), u otro mecanismo de separación por fuente que decida el PO? |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:18:52-05:00 |
| **Por qué** | Analista (edf-analisis), INT-001: spec §13; edf-statecalc 1.9.16 (HF-88) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0013 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-007: Sin where, un PIN sin eventos SISBEN recibe #sisben con nulos, pero §13 dice «para todo PIN con eventos SISBEN». ¿Es aceptable o se exige que no la reciban? |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:18:52-05:00 |
| **Por qué** | Analista (edf-analisis), INT-001 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0014 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-008: Si standardizedIdName queda nulo, ¿se publica null (spec §10.1/§10.4) o se omite la clave (steering 11 §3)? |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:18:52-05:00 |
| **Por qué** | Analista (edf-analisis), INT-001 |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0015 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-009: ¿Quién hace la validación BDIIREGI → PENDIENTE_VALIDACION_REGIS / compra RNEC (HU §5.4, spec §11)? No está en la condición de unión ni en el matcher. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:18:52-05:00 |
| **Por qué** | Analista (edf-analisis), INT-001 |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0016 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-010: Si Acceptance rechaza un delta (FQS < 0,90) o un registro, ¿el DNP reenvía esas novedades? Los archivos RT están fuera de alcance. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:18:52-05:00 |
| **Por qué** | Analista (edf-analisis), INT-001 |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0017 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-003 (alto, pinning): Mismo documento con un nombre que no coincide ni parcialmente → PIN nuevo duplicado (brief §6.3); medirlo en demo |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:18:52-05:00 |
| **Por qué** | Propuesto por el Analista (INT-001) |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0018 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-004 (alto, pinning): Verificación diferida del matcher de Colombia: su comportamiento es [P], leído en código fuera del repositorio y nunca ejecutado (references/03 §3e) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:18:52-05:00 |
| **Por qué** | Propuesto por el Analista (INT-001) |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0019 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-005 (medio, validation): Una salida sin Grupo/Nivel (ambos sev. 1) se rechazaría y no llegaría al XPM; ni la muestra ni el fixture tienen un Estado válido distinto de 0 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:18:52-05:00 |
| **Por qué** | Propuesto por el Analista (INT-001) |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | medio |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0020 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-006 (alto, acceptance): En un delta, una novedad rechazada no la repone el archivo siguiente (PA-010) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:18:52-05:00 |
| **Por qué** | Propuesto por el Analista (INT-001) |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0021 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-007 (medio, validation): ~28M registros por archivo (spec §1) es el tamaño de toda la población y no cuadra con un delta |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:18:52-05:00 |
| **Por qué** | Propuesto por el Analista (INT-001) |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | medio |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0022 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-008 (alto, state_calculation): Choques de nombres en el foundation y el calculation compartidos; NAMES/BEST NAME «sin cambios» depende de las claves que lea la configuración del fork |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:18:52-05:00 |
| **Por qué** | Propuesto por el Analista (INT-001) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0023 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:18:52-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0024 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-001..004 (analisis/) y ART-010 (insumos/source-spec-validation.yaml) registrados como prevalidados (INT-001); el evento faltó al registrarlos |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:32:50-05:00 |
| **Por qué** | Prompt 08 paso 6 (AUD-E0-10, HC-07) |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | — |
| **Artefactos** | ART-001, ART-002, ART-003, ART-004, ART-010 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0025 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-007: el texto del expediente afirma más que ART-001; redacción vigente: «El volumen de ~28 M registros por archivo de spec §1 parece el de toda la población y habría que confirmarlo frente a un archivo delta» |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:32:50-05:00 |
| **Por qué** | AUD-E0-09 |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | RG-007 |
| **Artefactos** | — |
| **Trazabilidad** | R4.1 |
| **Corrige** | BIT-0021 |

---

## BIT-0026 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-003 (alto, pinning): Mismo documento con un nombre que no coincide ni parcialmente: el job compartido crea un PIN nuevo con el mismo tipo y número (brief §6.3; HU §5.4). Identidad duplicada; incumple la certificación de unicidad 0 % (steering 07 §5.7) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:36:52-05:00 |
| **Por qué** | Analista (INT-003), AUD-E0-07 |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0027 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-009 (medio, curation_stock): Con carga delta, Curation Stock solo reconstruye el estado completo si entran todos los deltas aceptados desde el primero; si accepted/ no los retiene, una recuración pierde personas y su #sisben |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:36:52-05:00 |
| **Por qué** | Analista (INT-003), AUD-E0-07 |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | medio |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0028 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-010 (alto, synthesis): subscriberBlockStatus = NO_BLOQUEADO constante (spec §10.1) con LFP (§12): un delta posterior podría revertir un bloqueo de QP, incluso permanente, según dónde aplique QP el bloqueo |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:36:52-05:00 |
| **Por qué** | Analista (INT-003), AUD-E0-07 |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0029 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | origen de PA-005 y PA-007..PA-010 completado con las citas de fuente de sus fichas (analisis/contexto-ingesta.md) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:39:19-05:00 |
| **Por qué** | AUD-E0-14 (residuo de AUD-E0-10) |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 |
| **Corrige** | BIT-0011, BIT-0013, BIT-0014, BIT-0015, BIT-0016 |

---

## BIT-0030 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | BIT-0026 es la ampliación de RG-003 (certificación de unicidad y medición en demo), no un riesgo nuevo |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:39:19-05:00 |
| **Por qué** | AUD-E0-13 |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | RG-003 |
| **Artefactos** | — |
| **Trazabilidad** | R4.1 |
| **Corrige** | BIT-0017, BIT-0026 |

---

## BIT-0031 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-001 registrado como prevalidado (analisis/contexto-ingesta.md) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:39:19-05:00 |
| **Por qué** | Analista (INT-003): v1.1.0 tras AUD-E0-05..08; re-auditoría APROBADO (auditorias/analisis.md §11) |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | — |
| **Artefactos** | ART-001 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0032 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-002 registrado como prevalidado (analisis/mapeo-campos.md) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:39:19-05:00 |
| **Por qué** | Analista (INT-003): v1.1.0 tras AUD-E0-05..08; re-auditoría APROBADO (auditorias/analisis.md §11) |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | — |
| **Artefactos** | ART-002 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0033 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-003 registrado como prevalidado (analisis/dependencias.md) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:39:19-05:00 |
| **Por qué** | Analista (INT-003): v1.1.0 tras AUD-E0-05..08; re-auditoría APROBADO (auditorias/analisis.md §11) |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | — |
| **Artefactos** | ART-003 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0034 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-004 registrado como prevalidado (analisis/plan-de-ruta.md) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:39:19-05:00 |
| **Por qué** | Analista (INT-003): v1.1.0 tras AUD-E0-05..08; re-auditoría APROBADO (auditorias/analisis.md §11) |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | — |
| **Artefactos** | ART-004 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0035 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-010 registrado como prevalidado (insumos/source-spec-validation.yaml) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:39:19-05:00 |
| **Por qué** | Analista (INT-003): v1.1.0 (0b373e65…) con desviaciones D-01..D-04 respecto al Anexo A; --solo-verificar OK (22 campos, 29 códigos); generación 18 archivos; muestra = spec §15; checklist-entrega §1-§2; re-auditoría APROBADO |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | medio |
| **Artefactos** | ART-010 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0036 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Las versiones 1.1.0 de ART-001..004 y ART-010 (0b373e65…) reemplazan la entrega registrada en BIT-0024 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:39:19-05:00 |
| **Por qué** | AUD-E0-12 |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-001, ART-002, ART-003, ART-004, ART-010 |
| **Trazabilidad** | prompt 08 |
| **Corrige** | BIT-0024 |

---

## BIT-0037 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-001 (artefacto): ART-001..004 v1.1.0 (análisis de la etapa 0) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T12:41:43-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Dictamen §11.4 APROBADO para las cuatro v1.1.0, sin P0/P1 abiertos; AUD-E0-05..08 cerrados (§11.2). Análisis de etapa 0, N1 fija (steering 06 §2.2), fricción ligera, aprueba el Desarrollador (06 §4). Respetan PA-001..PA-003 (dictamen §6); las alternativas que reabrían PA-003 quedaron tachadas (AUD-E0-05). |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | bajo |
| **Artefactos** | ART-001, ART-002, ART-003, ART-004 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0038 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `analisis` → estado `aprobada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:41:43-05:00 |
| **Por qué** | Artefactos obligatorios aprobados (APR-001) |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0039 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-002 (contexto): Etapa analisis (etapa 0) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T12:41:43-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Los cuatro artefactos obligatorios están aprobados (APR-001). La etapa no tiene preguntas abiertas; el dictamen §4 y §10.3 dicen que ninguna pregunta frena la etapa 0. Etapa 0 N1 fija: sus bloqueantes bloquean, no elevan riesgo (references/03 §1). |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | bajo |
| **Artefactos** | ART-001, ART-002, ART-003, ART-004 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0040 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-003 (artefacto): ART-010 source-spec-validation.yaml v1.1.0 (insumo de Validation) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T12:41:43-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Dictamen §11.1 R1: el insumo solo difiere del Anexo A en D-01..D-04; R2..R4, V5, V7 y V9 pasan y la muestra da spec §15; AUD-E0-01..04 cerrados; §11.4 APROBADO. D-01 implementa spec §2 RA-02..04 y HU §5.1; D-02 HU R-18 y spec §3/§4 con el mismo código; D-03 solo supuestos_resueltos citados; D-04 solo fixture sintético. N2 (06 §2.1). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | medio |
| **Artefactos** | ART-010 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0041 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-004 (transicion): Transición analisis → validation |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T12:41:44-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Checklist: c1 cumple (analisis aprobada, APR-002); c2 cumple con esta aprobación; c3 cumple (única dependencia analisis; ART-010 aprobado, APR-003); c4 cumple: bloqueantes abiertas PA-004..007 (state_calculation), PA-008 (curation_flow), PA-009 (pinning); PA-010 no bloqueante; ninguna en analisis ni validation; c5 no aplica (sin pipeline, ruta null); c6 no aplica (medio). Sin elevadores (reusePin y umbral no cambian); 09 §5.1 sin fallos. |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | medio |
| **Artefactos** | ART-010 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0042 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `analisis` → estado `aprobada` · transicion_habilitada=True |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:41:51-05:00 |
| **Por qué** | Transición analisis → validation aprobada (APR-004; regla 7a: ref_aprobacion = aprobación de la transición) |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0043 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `validation` → estado `en_progreso` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:41:51-05:00 |
| **Por qué** | Transición habilitada (APR-004) |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0044 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:41:51-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0045 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | checklist_bloqueo de validation sin la clave 'notas', que el esquema no admite; c5 y c6 no aplican (ver APR-004) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:42:04-05:00 |
| **Por qué** | El validador rechazó el expediente: additional property 'notas' |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | prompt 02 |
| **Corrige** | BIT-0041 |

---

## BIT-0046 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:42:04-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0047 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-011 registrado como prevalidado (propuestas/validation/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:46:58-05:00 |
| **Por qué** | Generador edf-validation (INT-007): --solo-verificar OK; 18 archivos + manifest; reproducible; verificar_hocon OK (pyhocon desde wheels); muestra = spec §15; checklist §1-§2; defecto TRUNCADA_23 reportado |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-011 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0048 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-012 registrado como prevalidado (propuestas/validation/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:46:59-05:00 |
| **Por qué** | Generador edf-validation (INT-007): --solo-verificar OK; 18 archivos + manifest; reproducible; verificar_hocon OK (pyhocon desde wheels); muestra = spec §15; checklist §1-§2; defecto TRUNCADA_23 reportado |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-012 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0049 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-013 registrado como prevalidado (propuestas/validation/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:46:59-05:00 |
| **Por qué** | Generador edf-validation (INT-007): --solo-verificar OK; 18 archivos + manifest; reproducible; verificar_hocon OK (pyhocon desde wheels); muestra = spec §15; checklist §1-§2; defecto TRUNCADA_23 reportado |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-013 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0050 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-014 registrado como prevalidado (propuestas/validation/propuesta/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:46:59-05:00 |
| **Por qué** | Generador edf-validation (INT-007): --solo-verificar OK; 18 archivos + manifest; reproducible; verificar_hocon OK (pyhocon desde wheels); muestra = spec §15; checklist §1-§2; defecto TRUNCADA_23 reportado |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-014 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0051 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-015 registrado como prevalidado (propuestas/validation/manifest.json) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:46:59-05:00 |
| **Por qué** | Generador edf-validation (INT-007): --solo-verificar OK; 18 archivos + manifest; reproducible; verificar_hocon OK (pyhocon desde wheels); muestra = spec §15; checklist §1-§2; defecto TRUNCADA_23 reportado |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-015 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0052 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:46:59-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0053 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-011: Archivo sin marca de tiempo (SISBEN_EXPERIAN_202601.txt): no cumple el filePattern de spec §2, el motor no lo procesa ni emite ERR_024 y queda en prepared/; HU R-01 y §5.1 se contradicen. ¿(a) se amplía el filePattern para que el processor lo rechace con ERR_024, o (b) se reescribe el escenario de HU §5.1? |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:58:04-05:00 |
| **Por qué** | Auditor de Validation (INT-008): AUD-V-03; hu-sisben.md:52, :122-125; spec-sisben.md:38, :52; SparkValidator.scala:176, :187-190 |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0054 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-012: Contador «REGISTROS MENORES DE EDAD» (HU §5.1, spec §5 RF-02 y §14): el motor descarta las filas filtradas sin contarlas y ningún artefacto lo produce. ¿De dónde sale el contador: reporting estándar con un indicador «filtrados» (menores + líneas vacías), una separación definida por la spec, o una extensión del motor? |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:58:04-05:00 |
| **Por qué** | Auditor de Validation (INT-008): AUD-V-04; hu-sisben.md:139-143; spec-sisben.md:113-118, :369-373; SparkValidator.scala:1127-1131 |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0055 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-014 registrado como prevalidado (propuestas/validation/env/application-conf/innersource/propuesta/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:58:04-05:00 |
| **Por qué** | Generador edf-validation (INT-007): --solo-verificar OK; 18 archivos + manifest; reproducible; verificar_hocon OK (pyhocon desde wheels); muestra = spec §15; checklist §1-§2; defecto TRUNCADA_23 reportado |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-014 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0056 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | ruta de ART-014 corregida a propuestas/validation/env/application-conf/innersource/propuesta/ (la de la semilla no existe) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:58:04-05:00 |
| **Por qué** | AUD-V-10 |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-014 |
| **Trazabilidad** | prompt 08 |
| **Corrige** | — |

---

## BIT-0057 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:58:04-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0058 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-011 y PA-012 pasan a no bloqueantes de la transición: bloquean la APROBACIÓN de la etapa validation (el aprobador las decide antes), no la entrada; ya hay artefactos generados |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:58:18-05:00 |
| **Por qué** | El validador (cond. 4) exige suspender la transición analisis → validation si son bloqueantes; el framework no distingue bloqueo de entrada y de cierre (HF-106) |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | BIT-0053, BIT-0054 |

---

## BIT-0059 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T12:58:19-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0060 · `cierre_pregunta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-011 resuelta: SUP-APR-02 [P]: opción (a). Se amplía el filePattern (desviación D-05 del insumo respecto a spec §2) para que el processor rechace con SISBEN_ERR_024 el archivo sin marca de tiempo (RA-01, HU §5.1 «no se lee ningún registro»); la regex de RA-01 no cambia; el patrón solo captura SISBEN_EXPERIAN_. Cambio sustantivo: §3c. Dueño real: el dueño de la spec, que confirma antes de integrar o certificar (si elige (b) se revierte por §3c). |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T13:00:22-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] INT-011 |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0061 · `cierre_pregunta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-012 resuelta en parte (sigue abierta, no bloqueante): el contador de menores es del reporting estándar, no de Validation; falta decidir cómo se separan menores y líneas vacías |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T13:00:22-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] INT-011: spec §14, HU R-27 |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 |
| **Corrige** | — |

---

## BIT-0062 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-011 (medio, validation): Contador «REGISTROS MENORES DE EDAD» sin fuente exacta en el reporting estándar: el motor no distingue menores de líneas vacías (PA-012) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:00:22-05:00 |
| **Por qué** | Condición 2 del aprobador en PA-012 (INT-011) |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | medio |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0063 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-010 vuelve a propuesto para la v1.2.0 (AUD-V-01: TRUNCADA_23 con columnas_extra; D-05: filePattern ampliado por PA-011/SUP-APR-02); el hash aprobado queda en APR-003 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:00:22-05:00 |
| **Por qué** | Cambio sustantivo de un insumo aprobado: references/03 §3c paso 1 |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-010 |
| **Trazabilidad** | references/03 §3c |
| **Corrige** | APR-003 |

---

## BIT-0064 · `bloqueo`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `analisis` → estado `aprobada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:00:22-05:00 |
| **Por qué** | §3c paso 2: se suspende la transición analisis → validation mientras ART-010 está en revisión (cond. 3) |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0065 · `bloqueo`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `validation` → estado `no_iniciada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:00:22-05:00 |
| **Por qué** | §3c paso 2 (regla 7b): validation vuelve a no_iniciada; ningún artefacto de validation se aprueba durante la suspensión; ART-011..015 se regeneran con la v1.2.0 |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0066 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:00:22-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0067 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-010 registrado como prevalidado (insumos/source-spec-validation.yaml) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:01:46-05:00 |
| **Por qué** | Analista (INT-012): v1.2.0 (541b1a70…): AUD-V-01 (columnas_extra) y D-05 (filePattern ampliado, SUP-APR-02); --solo-verificar OK; generación 18 archivos; solo cambia filePattern entre los desplegables; muestra = §15; fixture 26/26 |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | medio |
| **Artefactos** | ART-010 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0068 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-013: Con el filePattern ampliado (D-05), un archivo QP_SISBEN_EXPERIAN_AAAAMM.txt (si QP usara ese nombre) se seleccionaría como SISBEN y se rechazaría con ERR_024. ¿Cuál es el nombre de los archivos de QP, o se ancla el patrón a la ruta de entrada de spec §14? |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:05:52-05:00 |
| **Por qué** | Auditor de Validation (INT-013): AUD-V-13 |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0069 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-010 conserva el hash de la v1.1.0 (0b373e65…, APR-003) mientras está en revisión §3c; la v1.2.0 (541b1a70…) se registra con su aprobación |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:05:52-05:00 |
| **Por qué** | AUD-V-14; references/03 §3c paso 1 |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-010 |
| **Trazabilidad** | references/03 §3c |
| **Corrige** | — |

---

## BIT-0070 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:05:52-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0071 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Re-aprobación de ART-010 v1.2.0 por §3c (revisión sustantiva: filePattern desplegable) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:07:45-05:00 |
| **Por qué** | AUD-V-01 (TRUNCADA_23) y D-05 (PA-011, SUP-APR-02); re-auditoría APROBADO (auditorias/validation.md §9, INT-013) |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-010 |
| **Trazabilidad** | references/03 §3c paso 3 |
| **Corrige** | APR-003 |

---

## BIT-0072 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-005 (artefacto): Re-aprobación de ART-010 v1.2.0 (references/03 §3c) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T13:07:45-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Re-auditoría §9.1 APROBADO sin P0/P1 en el insumo; R2: solo cambian dos líneas no comentario; R4: entre los desplegables solo las tres filePattern; R7: el archivo sin marca recibe ERR_024; R9: RT_/EP_ siguen rechazados; R11 muestra = §15; R12 fixture 26/26; AUD-V-01 y AUD-V-03 cerrados en el insumo (§9.3). Mismo riesgo que APR-003 (medio). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | medio |
| **Artefactos** | ART-010 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c |
| **Corrige** | — |

---

## BIT-0073 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-006 (transicion): Nueva aprobación de la transición analisis → validation (references/03 §3c paso 4) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T13:07:45-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Checklist reevaluado: c1 cumple (APR-002; la etapa no se repite, §3c paso 4); c2 cumple con esta aprobación, posterior a APR-005 (huella §3c, regla 7g); c3 cumple (ART-010 v1.2.0 aprobado); c4 cumple (bloqueantes abiertas en state_calculation, curation_flow y pinning; PA-012/PA-013 no bloqueantes; PA-011 resuelta); c5 y c6 no aplican. AUD-V-12 cae fuera del insumo de Validation: frena el insumo de Acceptance (condición 2). |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | medio |
| **Artefactos** | ART-010 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c |
| **Corrige** | — |

---

## BIT-0074 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `analisis` → estado `aprobada` · transicion_habilitada=True |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:07:45-05:00 |
| **Por qué** | §3c paso 4: nueva aprobación de la transición (APR-006); regla 7a |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0075 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `validation` → estado `en_progreso` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:07:45-05:00 |
| **Por qué** | Transición re-habilitada (APR-006) |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0076 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:07:45-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0077 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-011 registrado como prevalidado (propuestas/validation/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:11:37-05:00 |
| **Por qué** | Generador edf-validation (INT-015, INT-016): regenerado con ART-010 v1.2.0 y framework 1.9.19; --solo-verificar sin avisos; reproducible; HOCON OK; muestra = spec §15; fixture 26/26; manifest a8acf157…, árbol f982aa58… |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-011 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0078 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-012 registrado como prevalidado (propuestas/validation/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:11:37-05:00 |
| **Por qué** | Generador edf-validation (INT-015, INT-016): regenerado con ART-010 v1.2.0 y framework 1.9.19; --solo-verificar sin avisos; reproducible; HOCON OK; muestra = spec §15; fixture 26/26; manifest a8acf157…, árbol f982aa58… |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-012 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0079 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-013 registrado como prevalidado (propuestas/validation/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:11:37-05:00 |
| **Por qué** | Generador edf-validation (INT-015, INT-016): regenerado con ART-010 v1.2.0 y framework 1.9.19; --solo-verificar sin avisos; reproducible; HOCON OK; muestra = spec §15; fixture 26/26; manifest a8acf157…, árbol f982aa58… |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-013 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0080 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-014 registrado como prevalidado (propuestas/validation/env/application-conf/innersource/propuesta/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:11:37-05:00 |
| **Por qué** | Generador edf-validation (INT-015, INT-016): regenerado con ART-010 v1.2.0 y framework 1.9.19; --solo-verificar sin avisos; reproducible; HOCON OK; muestra = spec §15; fixture 26/26; manifest a8acf157…, árbol f982aa58… |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-014 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0081 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-015 registrado como prevalidado (propuestas/validation/manifest.json) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:11:38-05:00 |
| **Por qué** | Generador edf-validation (INT-015, INT-016): regenerado con ART-010 v1.2.0 y framework 1.9.19; --solo-verificar sin avisos; reproducible; HOCON OK; muestra = spec §15; fixture 26/26; manifest a8acf157…, árbol f982aa58… |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-015 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0082 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:11:38-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0083 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-011 (medio, validation): Contador «REGISTROS MENORES DE EDAD» sin fuente exacta en el reporting estándar: el motor no distingue menores de líneas vacías (PA-012) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:14:39-05:00 |
| **Por qué** | Condiciones C1-C2 del auditor (AUD-V-04, INT-017) |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | medio |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0084 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | La propuesta de Validation que se aprueba es la regenerada con ART-010 v1.2.0 (APR-005) y el framework 1.9.19 (manifest a8acf157…, árbol f982aa58…); reemplaza la generación b798304 (v1.1.0, 1.9.17) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:16:00-05:00 |
| **Por qué** | Condición 3 del aprobador (INT-018): D-05, TRUNCADA_23, HF-104/105/108 |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-011, ART-012, ART-013, ART-014, ART-015 |
| **Trazabilidad** | prompt 08 |
| **Corrige** | — |

---

## BIT-0085 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-007 (artefacto): ART-011..015: propuesta de Validation regenerada con ART-010 v1.2.0 y 1.9.19 |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T13:16:00-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Re-auditoría §10.1 APROBADO a los cinco, sin P0/P1; Q2 reproducible byte a byte; Q3 18/18 hashes; Q4 muestra = spec §15; Q5 fixture 26/26; Q6 HOCON OK; Q7 245 pruebas. Frente a b798304 solo cambian D-05, TRUNCADA_23 y HF-104 (Q1). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | medio |
| **Artefactos** | ART-011, ART-012, ART-013, ART-014, ART-015 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0086 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `validation` → estado `pendiente_evidencia` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:16:00-05:00 |
| **Por qué** | Artefactos de Validation aprobados (APR-007); no hay pipeline en la corrida: se pide la aprobación con evidencia diferida (references/03 §3b paso 1). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0087 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-008 (contexto): Aprobación de la etapa validation con evidencia diferida (references/03 §3b paso 1) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T13:16:00-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Validation se aprueba con evidencia diferida: la corrida no tiene pipeline ni fork; evidencia_pipeline.observada queda null. Cumple §3b: ART-010 aprobado (APR-005) y ART-011..015 aprobados (APR-007). Re-auditoría §10.1: la etapa se puede aprobar; §10.4 baja AUD-V-04 a P2 con C1..C3. Sin preguntas bloqueantes en validation (PA-012, PA-013 no lo son). Aprueba el Desarrollador con justificación (N3, no N4; 06 §4). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | alto |
| **Artefactos** | ART-010, ART-011, ART-012, ART-013, ART-014, ART-015 |
| **Trazabilidad** | prompt 03 · R3.2 · §3b paso 1 |
| **Corrige** | — |

---

## BIT-0088 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-012 (alto, validation): Evidencia diferida de validation: aprobada sin ejecución de pipeline (observada null) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:16:00-05:00 |
| **Por qué** | APR-008, references/03 §3b paso 1 |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0089 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `validation` → estado `aprobada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:16:00-05:00 |
| **Por qué** | Aplica APR-008 (SIMULADO, SIM-DEV-01, INT-018): aprobada con evidencia diferida. |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0090 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:16:01-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0091 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-020 registrado como prevalidado (insumos/source-spec-acceptance.yaml) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:20:12-05:00 |
| **Por qué** | Analista (INT-020): v1.0.0 (a4592622…); tipo_carga delta; D-A01 filePattern = Validation v1.2.0; render --audit rc 0; simular_decision 6/6 y 2/2; muestra 910001 acepta 19; hocon_check OK; verificar-claves 1.9.20 coherente (12 nombres), control negativo X FILEPATTERN; suite 170 |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | medio |
| **Artefactos** | ART-020 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0092 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-014: Un delta sin novedades (o con todas sus filas filtradas) llega como errorInEmptyFileBody (SparkValidator.scala:615-627). ¿Se rechaza el archivo (a), o se acepta vacío agregando isEmptyBodyFile a accept (b)? HU R-22 y spec RQ-03 no definen el FQS sin registros; cambia accept, que se despliega. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:20:12-05:00 |
| **Por qué** | Analista (INT-020): HU R-22; spec RQ-03; SparkValidator.scala:615-627 |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0093 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-013 (medio, acceptance): Con carga delta, un mes sin novedades daría un rechazo de archivo en falso que se reportaría al DNP |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:20:12-05:00 |
| **Por qué** | Analista (INT-020) |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | medio |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0094 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:20:13-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0095 · `cierre_pregunta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-014 resuelta: SUP-APR-03 [P]: opción (a), Acceptance rechaza el archivo de cuerpo vacío (aceptar_cuerpo_vacio: false; accept sin cambios). Las fuentes no definen FQS 0/0 (HU R-21/R-22; spec RQ-02, RQ-03, RQ-05, §5); por PA-003 (a) y (b) no cambian los datos; (a) es el comportamiento del motor y conserva la alarma ante un error real de extracción; (b) cambiaría el criterio de aceptación (N3). Mismo trato si todas las filas son filtradas. Dueño real: el PO con el dueño de la spec; si elige (b), §3c con riesgo alto. |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T13:21:25-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] INT-022 |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0096 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-013 (medio, acceptance): Con carga delta, un mes sin novedades daría un rechazo de archivo en falso que se reportaría al DNP |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:21:25-05:00 |
| **Por qué** | Condición 3 de PA-014 (INT-022) |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | medio |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0097 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:21:25-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0098 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-015: ¿De dónde sale RPT_SISBEN_ACCEPTANCE_RECHAZADOS («registros con RQS 0»)? El motor reparte esos registros entre rejected/files/ y rejected/records/, y en esta última también van los duplicados con RQS 1. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:31:06-05:00 |
| **Por qué** | Auditor de Acceptance (INT-021): AUD-A-06; spec §14 |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0099 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-016: ¿El dueño de la spec registra en spec §8 el código de rechazo de archivo SISBEN_ACC_001 y la condición FQS_BAJO_UMBRAL_SISBEN (SUP-T2-002, convención del analista)? |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:31:07-05:00 |
| **Por qué** | Auditor de Acceptance (INT-021): AUD-A-07; spec §8 |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0100 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:31:07-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0101 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-020 registrado como prevalidado (insumos/source-spec-acceptance.yaml) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:33:00-05:00 |
| **Por qué** | Analista (INT-023): v1.1.0 (cdba97f1…): SUP-APR-03, AUD-A-05/08/09, caso solo menores; HOCON igual a v1.0.0; --audit rc 0; simular_decision 9/9 y 2/2; muestra acepta 19; hocon_check OK; verificar-claves coherente; suite 170 |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | medio |
| **Artefactos** | ART-020 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0102 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-014 (resuelta, BIT-0095) sale de la lista de preguntas de la etapa acceptance; la herramienta lo hace ahora al cerrar una pregunta (HC-08) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:35:13-05:00 |
| **Por qué** | AUD-A-11 |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 |
| **Corrige** | BIT-0095 |

---

## BIT-0103 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:35:13-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0104 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | preguntas_abiertas de acceptance: PA-010, PA-015 y PA-016 (no bloqueantes), para que la etapa muestre sus preguntas vigentes |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:36:32-05:00 |
| **Por qué** | AUD-A-11; condición 2 del aprobador (INT-026) |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 |
| **Corrige** | BIT-0102 |

---

## BIT-0105 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-009 (artefacto): ART-020 source-spec-acceptance.yaml v1.1.0 (insumo de Acceptance) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T13:36:32-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] §6.1: ningún valor desplegable cambia frente a la v1.0.0; HOCON igual byte a byte (§6.2); simulación 9/9 y 2/2; cruce HF-107 150/150 (condición 2 de APR-006 cumplida); verificar-claves coherente; fixture sintético sin PII. Re-auditoría §6.5 APROBADO sin P0/P1. |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | medio |
| **Artefactos** | ART-020 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0106 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-010 (transicion): Transición validation → acceptance con evidencia diferida de Validation (references/03 §3b paso 3) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T13:36:32-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Checklist: c1 cumple (APR-008, diferida); c2 con esta aprobación; c3 cumple (ART-020 aprobado, APR-009); c4 cumple (en validation PA-012/PA-013 y en acceptance PA-010/015/016, ninguna bloqueante; PA-014 resuelta); c5 cumple por §3b (observada null, RG-012 abierto); c6 cumple: Validation no se ejecutó en el pipeline y se avanza con evidencia diferida; impacto en otras ingestas: solo un bloque aditivo con filePattern limitado a SISBEN_EXPERIAN_ (QP en PA-013); reversión: retirar el bloque o §3c; no afectación estática por el cruce 150/150, dinámica pendiente en RG-012. Sin elevadores nuevos (reusePin y umbral 0.90 sin cambios). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | alto |
| **Artefactos** | ART-020 |
| **Trazabilidad** | prompt 03 · R3.2 · §3b paso 3 |
| **Corrige** | — |

---

## BIT-0107 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `validation` → estado `aprobada` · transicion_habilitada=True |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:36:33-05:00 |
| **Por qué** | Transición validation → acceptance aprobada (APR-010, diferida); regla 7a |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0108 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `acceptance` → estado `en_progreso` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:36:33-05:00 |
| **Por qué** | Transición habilitada (APR-010) |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0109 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:36:33-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0110 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-021 registrado como prevalidado (propuestas/acceptance/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:40:56-05:00 |
| **Por qué** | Generador edf-acceptance (INT-027): --audit rc 0; simular_decision 9/9 y 2/2; hocon_check OK; verificar-claves coherente; suite 177; reproducible; sin 0.95/0.94 en .conf |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | ART-021 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0111 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-022 registrado como prevalidado (propuestas/acceptance/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:40:56-05:00 |
| **Por qué** | Generador edf-acceptance (INT-027): --audit rc 0; simular_decision 9/9 y 2/2; hocon_check OK; verificar-claves coherente; suite 177; reproducible; sin 0.95/0.94 en .conf |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | ART-022 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0112 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-023 registrado como prevalidado (propuestas/acceptance/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:40:56-05:00 |
| **Por qué** | Generador edf-acceptance (INT-027): --audit rc 0; simular_decision 9/9 y 2/2; hocon_check OK; verificar-claves coherente; suite 177; reproducible; sin 0.95/0.94 en .conf |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | ART-023 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0113 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-021 registrado como prevalidado (propuestas/acceptance/hocon/sisben-acc-tpl-01-acceptance-block.conf) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:40:56-05:00 |
| **Por qué** | Generador edf-acceptance (INT-027): --audit rc 0; simular_decision 9/9 y 2/2; hocon_check OK; verificar-claves coherente; suite 177; reproducible; sin 0.95/0.94 en .conf |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | ART-021 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0114 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-022 registrado como prevalidado (propuestas/acceptance/hocon/sisben-acc-tpl-02-file-conditions.conf) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:40:56-05:00 |
| **Por qué** | Generador edf-acceptance (INT-027): --audit rc 0; simular_decision 9/9 y 2/2; hocon_check OK; verificar-claves coherente; suite 177; reproducible; sin 0.95/0.94 en .conf |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | ART-022 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0115 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-023 registrado como prevalidado (propuestas/acceptance/src/test/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:40:56-05:00 |
| **Por qué** | Generador edf-acceptance (INT-027): --audit rc 0; simular_decision 9/9 y 2/2; hocon_check OK; verificar-claves coherente; suite 177; reproducible; sin 0.95/0.94 en .conf |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | ART-023 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0116 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | rutas de ART-021..023 precisadas a los archivos que genera la skill (hocon/…-01, hocon/…-02, src/test/); los eventos propuesta repetidos de esta precisión no son entregas nuevas |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:40:56-05:00 |
| **Por qué** | Tabla ART → archivos del generador (INT-027) |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | ART-021, ART-022, ART-023 |
| **Trazabilidad** | prompt 08 |
| **Corrige** | — |

---

## BIT-0117 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:40:56-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0118 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Hash de ART-023 con la receta del aprobador: find src/test -type f / LC_ALL=C sort / xargs sha256sum / sha256sum desde propuestas/acceptance/ (b9f283ea…), no el de la herramienta |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:46:52-05:00 |
| **Por qué** | Condición 1 de la consulta 7 (INT-029), AUD-A-13 |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | ART-023 |
| **Trazabilidad** | prompt 08 |
| **Corrige** | — |

---

## BIT-0119 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-011 (artefacto): ART-021..023: propuesta de Acceptance generada desde ART-020 v1.1.0 con 1.9.21 |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T13:46:52-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Auditoría §7.1 APROBADO a los tres, sin P0/P1; F1 reproducible y sin diferencias; F2 9/9 y 2/2; F6 150/150 (HF-107); F5 verificar-claves coherente; §7.3 cubre HU §5.2 y el marcador del archivo sin marca hasta rejected/files/; F8 fixtures sintéticos sin PII. |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | medio |
| **Artefactos** | ART-021, ART-022, ART-023 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0120 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Condición 5 de APR-009 precisada: SUP-T2-001, SUP-T2-002 y SUP-T2-003 (en comentarios, HF-110) se copian en la entrega con su dueño y marcador (los tres están en la entrega del generador, INT-027) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:46:52-05:00 |
| **Por qué** | AUD-A-12; condición 2 de APR-011 |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R4.1 |
| **Corrige** | APR-009 |

---

## BIT-0121 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `acceptance` → estado `pendiente_evidencia` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:46:52-05:00 |
| **Por qué** | Artefactos de Acceptance aprobados (APR-011); no hay pipeline: se pide la aprobación con evidencia diferida (references/03 §3b paso 1). |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0122 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-012 (contexto): Aprobación de la etapa acceptance con evidencia diferida (references/03 §3b paso 1) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T13:46:52-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Acceptance se aprueba con evidencia diferida: la corrida no tiene pipeline ni fork; observada null. Cumple §3b: ART-020 aprobado (APR-009) y ART-021..023 aprobados (APR-011). La auditoría §7 no deja P0/P1; sin preguntas bloqueantes en acceptance. Aprueba el Desarrollador con justificación (N3, no N4). |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | alto |
| **Artefactos** | ART-020, ART-021, ART-022, ART-023 |
| **Trazabilidad** | prompt 03 · R3.2 · §3b paso 1 |
| **Corrige** | — |

---

## BIT-0123 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-014 (alto, acceptance): Evidencia diferida de acceptance: aprobada sin ejecución de pipeline (observada null) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:46:52-05:00 |
| **Por qué** | APR-012, references/03 §3b paso 1 |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0124 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `acceptance` → estado `aprobada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:46:52-05:00 |
| **Por qué** | Aplica APR-012 (SIMULADO, SIM-DEV-01, INT-029): aprobada con evidencia diferida. |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0125 · `cierre_pregunta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-008 resuelta: SUP-APR-04 [P], opción (a): la clave standardizedId* nula se omite (parametros.omitir_si_nulas sobre todas las standardizedId*); las demás claves de §10.1 siguen saliendo con null (§10.4). Se aparta de spec §10.1/§10.4.3 y HU §5.3 en el caso límite de las cuatro partes del nombre nulas. Base: steering 11 §3 [C] («nunca null»), PA-001/PA-002 (job compartido; nombre ausente → PIN nuevo, RG-003), comportamiento-colombia-matcher §5 [P] (un null explícito detendría el job compartido de todas las fuentes), precedente RG-019 de la corrida 1. Dueños reales: el dueño de la spec y el dueño del job de Pinning de Colombia; si eligen (b), se reabre como bloqueante de curation_flow y pinning y escala por N3/N4. |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T13:46:52-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] INT-029 |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0126 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-015 (alto, curation_flow): Desviación de spec §10.1: standardizedIdName nulo omitido (SUP-APR-04) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:46:52-05:00 |
| **Por qué** | Condición 2 de PA-008 (INT-029) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0127 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:46:52-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0128 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-030 registrado como prevalidado (insumos/source-spec-curation.yaml) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:53:31-05:00 |
| **Por qué** | Analista (INT-030): v1.0.0; D-C01 omitir_si_nulas (SUP-APR-04); --solo-verificar OK (33 campos); generación 12 artefactos; hocon OK; suite 141; verificar-claves coherente; fixture con nombre vacío y HOMOLOGACION_PENDIENTE |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | medio |
| **Artefactos** | ART-030 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0129 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-034 registrado como prevalidado (insumos/contrato-curation-pinning.md) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:53:31-05:00 |
| **Por qué** | Analista (INT-030): v1.0.0; D-C01 omitir_si_nulas (SUP-APR-04); --solo-verificar OK (33 campos); generación 12 artefactos; hocon OK; suite 141; verificar-claves coherente; fixture con nombre vacío y HOMOLOGACION_PENDIENTE |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | ART-034 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0130 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T13:53:31-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0131 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-015 (alto, curation_flow): Desviación de spec §10.1: las claves standardizedIdType y standardizedIdName nulas se omiten (SUP-APR-04, D-C01); standardizedIdType es nulo con HOMOLOGACION_PENDIENTE |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:04:25-05:00 |
| **Por qué** | AUD-C-02 (INT-031) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0132 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-030 registrado como prevalidado (insumos/source-spec-curation.yaml) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:06:30-05:00 |
| **Por qué** | Analista (INT-032): v1.1.0 tras AUD-C-01..08; ningún desplegable cambia (fragmentos y src/main idénticos); --solo-verificar OK (16 eventos); hocon OK; verificar-claves coherente; suite 141 |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | medio |
| **Artefactos** | ART-030 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0133 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-034 registrado como prevalidado (insumos/contrato-curation-pinning.md) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:06:30-05:00 |
| **Por qué** | Analista (INT-032): v1.1.0 tras AUD-C-01..08; ningún desplegable cambia (fragmentos y src/main idénticos); --solo-verificar OK (16 eventos); hocon OK; verificar-claves coherente; suite 141 |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | ART-034 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0134 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-002 mapeo-campos.md v1.1.1 (d318bb9a…): D5 pasa de [A:PA-008] a [P] SUP-APR-04 (D-C01); revisión §3d de un artefacto de etapa aprobada; sigue aprobado con el hash de APR-001 hasta su nueva aprobación (regla 7e) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:06:30-05:00 |
| **Por qué** | AUD-C-09 (INT-031, INT-032) |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | — |
| **Artefactos** | ART-002 |
| **Trazabilidad** | references/03 §3d paso 1 |
| **Corrige** | — |

---

## BIT-0135 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:06:30-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0136 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3d de ART-002: v1.1.2 (511b96ed…) reemplaza la v1.1.0 aprobada en APR-001 (739291c8…); la v1.1.1 (d318bb9a…) nunca se aprobó |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:11:13-05:00 |
| **Por qué** | AUD-C-09, AUD-C-12 y AUD-C-13: marcadores de PA-008 → SUP-APR-04 (D-C01, RG-015); adenda de auditorias/curation.md §6.5 |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | — |
| **Artefactos** | ART-002 |
| **Trazabilidad** | references/03 §3d |
| **Corrige** | APR-001 |

---

## BIT-0137 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-013 (artefacto): Nueva aprobación de ART-002 v1.1.2 (references/03 §3d) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T14:11:13-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Adenda §6.5 APROBADO: solo cambian :6, :76 y :87, ningún mapeo; [A:PA-008] ya solo aparece en el historial de la cabecera; AUD-C-09 y AUD-C-12 cerrados. Mismo riesgo que APR-001 (bajo). |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | bajo |
| **Artefactos** | ART-002 |
| **Trazabilidad** | prompt 03 · R3.2 · §3d |
| **Corrige** | — |

---

## BIT-0138 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-014 (artefacto): ART-030 source-spec-curation.yaml v1.1.0 (insumo de Curation) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T14:11:13-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] D-C01 toca la llave de identidad y la frontera con el job compartido de Pinning: N3 (references/03 §1), criterio más alto (06 §2); coherente con ART-034 y RG-015. §6.1: ningún desplegable cambia frente a la v1.0.0; R1..R8 pasan (verificar-claves 34 claves coherentes). Impacto en otras ingestas: ninguno (aditivo); reversión: §3c; no afectación estática por verificar-claves, dinámica en RG-004 y RG-015. |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | ART-030 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0139 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-015 (artefacto): ART-034 contrato-curation-pinning.md v1.1.0 |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T14:11:13-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] §6.5 APROBADO; P1 AUD-C-01 cerrado (CON:22-24 coincide con INS:16); AUD-C-07 y AUD-C-08 cerrados; solo cambian marcadores y texto, las citas siguen correctas. N3: contrato de identidad con el job compartido (06 §2.1). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | ART-034 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0140 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-016 (transicion): Transición acceptance → curation_flow con evidencia diferida de Acceptance (references/03 §3b paso 3) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T14:11:14-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Checklist: c1 cumple (APR-012, diferida); c2 con esta aprobación; c3 cumple (ART-030 APR-014 y ART-034 APR-015 aprobados); c4 cumple (curation_flow sin preguntas abiertas, PA-008 resuelta; PA-010/015/016 de acceptance no bloqueantes; bloqueantes en pinning y state_calculation); c5 por §3b (RG-014 abierto); c6: Acceptance no se ejecutó en el pipeline; impacto en otras ingestas: bloque y lookups aditivos, el riesgo de omisión en el job compartido está en RG-015; reversión: §3c sobre ART-030 y ART-034; no afectación estática por verificar-claves, dinámica en RG-004, RG-014 y RG-015. Sin elevadores nuevos. |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | alto |
| **Artefactos** | ART-030, ART-034 |
| **Trazabilidad** | prompt 03 · R3.2 · §3b paso 3 |
| **Corrige** | — |

---

## BIT-0141 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `acceptance` → estado `aprobada` · transicion_habilitada=True |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:11:14-05:00 |
| **Por qué** | Transición acceptance → curation_flow aprobada (APR-016, diferida); regla 7a |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0142 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `curation_flow` → estado `en_progreso` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:11:14-05:00 |
| **Por qué** | Transición habilitada (APR-016) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0143 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:11:14-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0144 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-031 registrado como prevalidado (propuestas/curation/src/main/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:15:11-05:00 |
| **Por qué** | Generador edf-curation (INT-036): --solo-verificar OK; 12 artefactos; hocon OK; verificar-claves 34 coherentes; suite 141; reproducible; HU §5.3 8/8; Spec = expected 16/16 |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | ART-031 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0145 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-032 registrado como prevalidado (propuestas/curation/fragmentos/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:15:11-05:00 |
| **Por qué** | Generador edf-curation (INT-036): --solo-verificar OK; 12 artefactos; hocon OK; verificar-claves 34 coherentes; suite 141; reproducible; HU §5.3 8/8; Spec = expected 16/16 |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | ART-032 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0146 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-033 registrado como prevalidado (propuestas/curation/src/test/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:15:11-05:00 |
| **Por qué** | Generador edf-curation (INT-036): --solo-verificar OK; 12 artefactos; hocon OK; verificar-claves 34 coherentes; suite 141; reproducible; HU §5.3 8/8; Spec = expected 16/16 |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | ART-033 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0147 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-040 registrado como prevalidado (propuestas/curation/src/main/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:15:11-05:00 |
| **Por qué** | Generador edf-curation (INT-036): --solo-verificar OK; 12 artefactos; hocon OK; verificar-claves 34 coherentes; suite 141; reproducible; HU §5.3 8/8; Spec = expected 16/16 |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | — |
| **Artefactos** | ART-040 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0148 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:15:11-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0149 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-040 vuelve a ausente: no tiene archivos propios (stock usa el processor de ART-031) y le falta la evidencia de curation_stock (retención de accepted/, curatedDir propio, lambdaSync, DAG collection-stock) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:20:30-05:00 |
| **Por qué** | AUD-C-17 (INT-037) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | — |
| **Artefactos** | ART-040 |
| **Trazabilidad** | prompt 08 |
| **Corrige** | — |

---

## BIT-0150 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:20:30-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0151 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-031 registrado como prevalidado (propuestas/curation/src/main/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:31:37-05:00 |
| **Por qué** | Generador edf-curation (INT-040): regenerado con 1.9.22; solo cambian Transformaciones (NFC), su Spec y MANIFEST; verificaciones OK; suite 147; HU §5.3 y casos de identidad 16/16; aviso HF-119 de 7 nombres comunes |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | ART-031 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0152 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-032 registrado como prevalidado (propuestas/curation/fragmentos/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:31:37-05:00 |
| **Por qué** | Generador edf-curation (INT-040): regenerado con 1.9.22; solo cambian Transformaciones (NFC), su Spec y MANIFEST; verificaciones OK; suite 147; HU §5.3 y casos de identidad 16/16; aviso HF-119 de 7 nombres comunes |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | ART-032 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0153 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-033 registrado como prevalidado (propuestas/curation/src/test/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:31:37-05:00 |
| **Por qué** | Generador edf-curation (INT-040): regenerado con 1.9.22; solo cambian Transformaciones (NFC), su Spec y MANIFEST; verificaciones OK; suite 147; HU §5.3 y casos de identidad 16/16; aviso HF-119 de 7 nombres comunes |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | ART-033 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0154 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-023 regenerado con 1.9.22 (revisión §3d): solo cambia la cita SparkAcceptor.scala:190-198 → :193-200 en dos comentarios del Spec; árbol src/test 11776824…; sigue aprobado con el hash de APR-011 hasta su nueva aprobación (regla 7e) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:31:49-05:00 |
| **Por qué** | HF-113 (1.9.22, c4aead3); INT-039 |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | ART-023 |
| **Trazabilidad** | references/03 §3d paso 1 |
| **Corrige** | — |

---

## BIT-0155 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3d de ART-023: regenerado con 1.9.22; dos comentarios del Spec (:251, :306) citan SparkAcceptor.scala:193-200; árbol 11776824… reemplaza b9f283ea… (APR-011) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:36:41-05:00 |
| **Por qué** | HF-113 (1.9.22, c4aead3); re-auditoría APROBADO (auditorias/acceptance.md §8, INT-041) |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | ART-023 |
| **Trazabilidad** | references/03 §3d |
| **Corrige** | APR-011 |

---

## BIT-0156 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-017 (artefacto): Nueva aprobación de ART-023 regenerado con 1.9.22 (references/03 §3d) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T14:36:41-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] §8.1: solo cambian dos líneas de comentario; .conf y fixture sin cambios; regeneración limpia sin diferencias; §8.2: simulación 9/9 y 2/2 con la misma salida que §7; cruce HF-107 150/150. Mismo riesgo que APR-011 (medio). |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | medio |
| **Artefactos** | ART-023 |
| **Trazabilidad** | prompt 03 · R3.2 · §3d |
| **Corrige** | — |

---

## BIT-0157 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Hashes de ART-031..033 con la receta del aprobador (find <carpeta> -type f / LC_ALL=C sort / xargs sha256sum / sha256sum desde propuestas/curation/): src/main d904d033…, fragmentos 9c0ae574…, src/test b902ef99…; riesgo por artefacto alto/alto/medio |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:36:41-05:00 |
| **Por qué** | AUD-C-17; condición 1 de la consulta 9 (INT-043) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | ART-031, ART-032, ART-033 |
| **Trazabilidad** | prompt 08 |
| **Corrige** | — |

---

## BIT-0158 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-018 (artefacto): ART-031..033: propuesta de Curation regenerada con 1.9.22 desde ART-030 v1.1.0 |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T14:36:41-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] §8.6: los tres APROBADOS; el único cambio frente a §7.8 es el NFC de HF-121 y §8.2 muestra que no cambia ningún valor esperado. §7.2-§7.3: API de CurationProcessor y D-C01 (evt-0006 sin standardizedIdName, evt-0007 sin standardizedIdType). Riesgo por el criterio más alto: ART-031 alto (llave de identidad), ART-032 alto (dictionary compartido), ART-033 medio. Impacto en otras ingestas: solo el dictionary compartido (condición 3); reversión: retirar los fragmentos aditivos o §3c. |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | ART-031, ART-032, ART-033 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0159 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `curation_flow` → estado `pendiente_evidencia` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:36:41-05:00 |
| **Por qué** | Artefactos de Curation flow aprobados (APR-018); no hay pipeline: se pide la aprobación con evidencia diferida (references/03 §3b paso 1). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0160 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-019 (contexto): Aprobación de la etapa curation_flow con evidencia diferida (references/03 §3b paso 1) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T14:36:41-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Curation flow se aprueba con evidencia diferida: sin pipeline ni fork. Cumple §3b: ART-030, ART-034 y ART-031..033 aprobados (APR-014, APR-015, APR-018). Sin preguntas bloqueantes en curation_flow; auditoría §8.6 sin P0/P1. Aprueba el Desarrollador con justificación (N3). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | ART-030, ART-031, ART-032, ART-033, ART-034 |
| **Trazabilidad** | prompt 03 · R3.2 · §3b paso 1 |
| **Corrige** | — |

---

## BIT-0161 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-016 (alto, curation_flow): Evidencia diferida de curation_flow: aprobada sin ejecución de pipeline (observada null) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:36:41-05:00 |
| **Por qué** | APR-019, references/03 §3b paso 1 |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0162 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `curation_flow` → estado `aprobada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:36:41-05:00 |
| **Por qué** | Aplica APR-019 (SIMULADO, SIM-DEV-01, INT-043): aprobada con evidencia diferida. |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0163 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-017: Plataforma (Experian / Cloud Engineering): (1) ¿acceptance/accepted/ retiene todos los deltas, sin expiración? (2) ¿ACCEPTED_DIRECTORY y curatedDir del ambiente son los propios de SISBEN de spec §14 (el archivado de stock mueve todo curatedDir)? (3) ¿existe la configuración lambdaSync en el ambiente de stock? |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:36:41-05:00 |
| **Por qué** | Escalamiento del aprobador SIM-DEV-01 (INT-043), condición 2 de la decisión 3; RG-009; auditorias/curation.md §7.6; CuratorIOUtils.scala:42-54 |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0164 · `bloqueo`

| Campo | Valor |
|-------|-------|
| **Qué** | curation_stock sigue no_iniciada y ART-040 ausente (camino b): bloqueada por RG-009 y por los puntos 2-4 de curation.md §7.6; escalamiento a plataforma (PA-017) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T14:36:41-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] §3b no se cumple (ART-040 no existe ni está aprobado); §3e no basta (si curatedDir fuera compartido, la corrida de stock movería la salida curada de otras fuentes, N3). Cuando se resuelva PA-009, el Desarrollador real puede pasar a §3e con riesgo alto: auditar ART-040 por referencia a ART-031 y verificar 1-3 antes de cualquier corrida de collection-stock |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | — |
| **Artefactos** | ART-040 |
| **Trazabilidad** | references/03 §3b, §3e |
| **Corrige** | — |

---

## BIT-0165 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:36:41-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0166 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-017 con bloquea: aprobacion: la transición acceptance → curation_stock no se aprobó (curation_stock no_iniciada por el bloqueo de BIT-0164), pero el expediente tiene una sola marca de transición habilitada por etapa (acceptance), que ya cubre curation_flow (HF-124) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:37:06-05:00 |
| **Por qué** | El validador (cond. 4) rechazaba PA-017 como bloqueante de entrada |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 · references/03 §3f |
| **Corrige** | BIT-0163 |

---

## BIT-0167 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:37:06-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0168 · `cierre_pregunta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-009 resuelta: SUP-APR-05 [P]: dependencia externa al alcance de Pinning de SISBEN (PA-002: job compartido, sin configuración ni matcher propios); la hace el job compartido de Colombia o un proceso fuera de EDF; verificación diferida (§3e): en ART-050 y ART-053 queda [PM], nunca [C], con una línea de verificación en el fork; no se genera código. Dueños reales: el dueño del job de Pinning de Colombia y el PO. Si SISBEN tiene que hacerla, pregunta bloqueante y decisión de alcance del PO. |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T14:39:36-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] INT-044 |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0169 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-017 (alto, pinning): Verificación diferida de BDIIREGI/RNEC (SUP-APR-05): no se sabe qué proceso hace la validación contra Registraduría (HU §5.4, spec §11) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:39:36-05:00 |
| **Por qué** | Condición 2 de PA-009 (INT-044) |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0170 · `cierre_pregunta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-004 resuelta: Resuelta con las fuentes [SIMULADO · PO]: no se publica idEstado; la sección lleva los seis atributos de spec §13 (HU §5.6) y R-26 se cumple con ellos (la salida actualiza el registro); retirar o anular la sección queda excluido por PA-003. Consecuencia aceptada: una persona con Estado 10 o 40..91 sigue mostrando grupo y nivel. El PO real la confirma antes de producción; si pide idEstado, es un cambio de spec §13 y §3c (N4). |
| **Quién** | PO (simulado) · `SIM-PO-01` |
| **Cuándo** | 2026-11-29T14:39:36-05:00 |
| **Por qué** | [SIMULADO · PO SIM-PO-01] INT-044 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0171 · `cierre_pregunta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-005 resuelta: Resuelta con las fuentes [SIMULADO · PO]: el registro con marca = 1 llega como cualquier otro; el XPM no lo refleja ni lo oculta (HU R-11: la marca no filtra; catálogo 203: código 1 de tipo MARCA; R-26: las salidas son cambios de Estado; §13 no incluye la marca). Ocultarlo exigiría where o código (excluidos por JDK 17 y PA-003); si el PO real lo exige, es decisión de alcance ([A:CQ-006]). |
| **Quién** | PO (simulado) · `SIM-PO-01` |
| **Cuándo** | 2026-11-29T14:39:36-05:00 |
| **Por qué** | [SIMULADO · PO SIM-PO-01] INT-044 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0172 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-018 (alto, state_calculation): Un registro que el DNP marca como excluido de publicación (marca = 1) es visible en el XPM (PA-005) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:39:36-05:00 |
| **Por qué** | Condición 1 de PA-005 (INT-044) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0173 · `cierre_pregunta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-006 resuelta: Resuelta con la spec [SIMULADO · PO]: plugin.recentBy = fechaActualizacionCns (DERIVED LONG, defaultValue "0") en MOST_RECENT_VALUE: es la As-Of-Date (spec §3 pos. 22; guard-rail asOfDate = FECHA_ACTUALIZACION_CNS), obligatoria con sev. 1 (SISBEN_ERR_022, sin NPE en MostRecentValue.scala:22), el criterio de duplicados de §6 y un nombre propio de SISBEN (fechaCorte es genérico y viene del archivo). [PM] ninguna otra fuente emite fechaActualizacionCns; [P] empates con la misma fecha en deltas posteriores, se miden en la demo. El PO real confirma el campo. |
| **Quién** | PO (simulado) · `SIM-PO-01` |
| **Cuándo** | 2026-11-29T14:39:36-05:00 |
| **Por qué** | [SIMULADO · PO SIM-PO-01] INT-044 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0174 · `cierre_pregunta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-007 resuelta: SUP-APR-06 [P] [SIMULADO · PO]: se acepta que un PIN sin eventos SISBEN reciba #sisben con sus seis atributos en null (se aparta de spec §13 y HU §5.6; evitarlo exige where, inexistente en JDK 17, o código, [A:CQ-006]). Una sección con todo nulo significa «sin información SISBEN»: en un PIN con eventos SISBEN, grupoSisben y nivelSisben nunca son nulos (sev. 1). [PM] si el XPM o Hydration descartan las secciones todo nulas y cómo las presenta Data Provisioning. El dueño de la spec corrige §13 y HU §5.6 cuando lo confirme el PO real; si exige que no la reciban, es alcance y la etapa se bloquea. |
| **Quién** | PO (simulado) · `SIM-PO-01` |
| **Cuándo** | 2026-11-29T14:39:36-05:00 |
| **Por qué** | [SIMULADO · PO SIM-PO-01] INT-044 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0175 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:39:36-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0176 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-050 registrado como prevalidado (insumos/yaml-skill-pinning.yaml) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:46:34-05:00 |
| **Por qué** | Analista (INT-045): verificar-insumo-pinning OK; render_bloque_colombia --verificar --insumo BLOQUE OK (14 VERIFICAR); verificar-claves coherente |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | alto |
| **Artefactos** | ART-050 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0177 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-060 registrado como prevalidado (insumos/yaml-skill-synthesis.yaml) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:46:34-05:00 |
| **Por qué** | Analista (INT-045): verificar-artefactos-etapa synthesis --modo colombia --insumo ARTEFACTOS OK (prueba en el scratchpad); verificar-claves coherente |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | alto |
| **Artefactos** | ART-060 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0178 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-070 registrado como prevalidado (insumos/yaml-skill-statecalc.yaml) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:46:34-05:00 |
| **Por qué** | Analista (INT-045): verificar-artefactos-etapa statecalc --modo colombia ARTEFACTOS OK con avisos [PM]; control negativo sin defaultValue da NPE; verificar-claves coherente; desviación D-S01 (SUP-APR-06); propone PA-018 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | critico |
| **Artefactos** | ART-070 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0179 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-018: El defaultValue "0" del campo de orden (fechaActualizacionCns) se aplica también a su alias (FoundationStateCalculator.scala:54-58, :103-105): un PIN sin eventos SISBEN sale con cinco nulos y fechaModificacion = 0 (1970). ¿(a) se acepta el 0 como «sin información», (b) Curation publica una clave propia solo para el orden (cambia spec §10.1, §3c) o (c) se ordena por otra clave de SISBEN no publicada (no hay otra obligatoria y propia)? |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:46:34-05:00 |
| **Por qué** | Analista (INT-045): ART-070; FoundationStateCalculator.scala:54-58, :103-105; PA-006, PA-007 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0180 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T14:46:34-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0181 · `cierre_pregunta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-018 resuelta: SUP-APR-07 [P], opción (b): Curation publica una clave técnica propia de SISBEN, ordenSisben (LONG = fechaActualizacionCns en epoch ms; nombre a fijar por el dueño de la spec), solo para ordenar; State Calculation usa plugin.recentBy: ordenSisben (DERIVED LONG, defaultValue "0", sin alias, fuera de la sección) y fechaModificacion queda alias de fechaActualizacionCns sin defaultValue: un PIN sin eventos SISBEN recibe seis nulos. Base en el motor [P]: MOST_RECENT_VALUE devuelve solo los campos de la sección (MostRecentValue.scala:20-24); un DERIVED lee la clave de su name (FoundationFunctions.scala:24-35); el alias hereda el defaultValue (FoundationStateCalculator.scala:103-105). Implica §3c de Curation (ART-030 v1.2.0), §3d de ART-002 y la entrada en el GDD; ART-034 no cambia. Condición: el §3c no empieza hasta la revisión del auditor de State Calculation; si hay una alternativa sin cambio en Curation, se prefiere. Dueños reales: el PO y el dueño de la spec (§10.1, §13); si rechazan la clave, queda (a) con decisión escrita del PO real. |
| **Quién** | PO (simulado) · `SIM-PO-01` |
| **Cuándo** | 2026-11-29T16:12:29-05:00 |
| **Por qué** | [SIMULADO · PO SIM-PO-01] INT-049 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0182 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-019 (alto, state_calculation): Desviación de spec §10.1 y §13: clave técnica ordenSisben solo para ordenar la sección (SUP-APR-07, PA-018) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:12:29-05:00 |
| **Por qué** | Condiciones 1, 3 y 4 de PA-018 (INT-049) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0183 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:12:29-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0184 · `cierre_pregunta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-018 resuelta: SUP-APR-08 [P], alternativa (A) (reemplaza a SUP-APR-07, que queda [S]): dos DERIVED que leen la misma clave fechaActualizacionCns (LONG): uno con defaultValue "0" y sin alias, solo para plugin.recentBy; otro sin defaultValue con aliases [fechaModificacion], que es el que selecciona la sección. Con un evento de otra fuente, el primero escribe 0 y el segundo no escribe nada ni su alias (FoundationStateCalculator.scala:52-58, :103-105 [P]): seis nulos y ningún 0 en la sección; el orden sigue por la As-Of-Date (PA-006). No cambian Curation, la etapa 0 ni Synthesis (no se agrega ordenSisben; sin §3c). Condición: el framework cambia antes la regla de no repetir name (HF-130) con una excepción estrecha y su prueba; si no, se vuelve a decidir entre (B) y SUP-APR-07. aliasEnabled = true pasa a ser precondición crítica de ART-073. Dueños reales: el PO y el dueño del framework. |
| **Quién** | PO (simulado) · `SIM-PO-01` |
| **Cuándo** | 2026-11-29T16:18:46-05:00 |
| **Por qué** | [SIMULADO · PO SIM-PO-01] INT-050 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0185 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-019 (alto, state_calculation): Dos entradas DERIVED con el mismo name (fechaActualizacionCns) para separar el campo de orden del publicado (SUP-APR-08, PA-018): comportamiento [P] leído en el motor y no ejecutado; depende de la excepción HF-130 y de aliasEnabled = true |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:18:46-05:00 |
| **Por qué** | SUP-APR-08 reemplaza a SUP-APR-07 (INT-050) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0186 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:18:46-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0187 · `cierre_pregunta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-017 resuelta: Decisión humana del usuario (2026-11-29): (1) acceptance/accepted/ retiene todos los deltas, sin expiración; (2) ACCEPTED_DIRECTORY y curatedDir son compartidos con las otras fuentes de Colombia; (3) el Stock de Colombia corre hoy, así que la configuración paths.lambdaSync.* existe. Consecuencia: SISBEN entra al job de Curation Stock compartido de Colombia (sin Stock propio, como en Pinning, PA-002): performStockCuration recura todo ACCEPTED_DIRECTORY/* con el processor de cada fuente (selección por lineage.fileName) y archiva todo curatedDir (SparkCurator.scala:137-151; CuratorIOUtils.scala:42-48), que es el comportamiento actual del job; SISBEN solo aporta su processor y su bloque filePattern (ART-031, ART-032). lambdaSync (performEventSyncFull, SparkCurator.scala:116-131) es la sincronización de la ruta de alta frecuencia; SISBEN es batch y no la usa. |
| **Quién** | Usuario (humano) · Desarrollador de la ingesta |
| **Cuándo** | 2026-11-29T16:37:35-05:00 |
| **Por qué** | Respuesta del usuario en la conversación (decisión humana real), sobre el escalamiento de INT-043 |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0188 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-009 (medio, curation_stock): Con carga delta, Curation Stock solo reconstruye el estado completo si entran todos los deltas aceptados desde el primero; si accepted/ no los retiene, una recuración pierde personas y su #sisben |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:37:36-05:00 |
| **Por qué** | PA-017 respondida por el usuario |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | medio |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0189 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-020 (alto, curation_stock): SISBEN entra al Curation Stock compartido de Colombia: una excepción no controlada del processor de SISBEN haría fallar la curación completa de todas las fuentes («Full curation FAILED», SparkCurator.scala:144-149) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:37:36-05:00 |
| **Por qué** | Consecuencia de PA-017 (Stock compartido) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0190 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | El bloqueo de curation_stock (BIT-0164) queda sin causa: PA-017 resuelta por el usuario y RG-009 cerrado; la etapa se trata como participación en el Stock compartido de Colombia |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:37:36-05:00 |
| **Por qué** | Decisión humana PA-017 |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | references/03 §3b |
| **Corrige** | BIT-0164 |

---

## BIT-0191 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-050 registrado como prevalidado (insumos/yaml-skill-pinning.yaml) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:37:36-05:00 |
| **Por qué** | Analista (INT-052): v1.1.0 (e8f79eee…) tras AUD-P-01..06; verificar-insumo-pinning OK (0 errores HF-125); render_bloque_colombia BLOQUE OK; verificar-claves coherente |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | alto |
| **Artefactos** | ART-050 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0192 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-060 registrado como prevalidado (insumos/yaml-skill-synthesis.yaml) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:37:36-05:00 |
| **Por qué** | Analista (INT-052): v1.1.0 (5b68e09d…) tras AUD-S-02..07; verificar-artefactos-etapa synthesis --modo colombia OK; verificar-claves coherente (HF-132) |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | alto |
| **Artefactos** | ART-060 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0193 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-070 registrado como prevalidado (insumos/yaml-skill-statecalc.yaml) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:37:36-05:00 |
| **Por qué** | Analista (INT-052): v1.1.0 (411b2da5…) con SUP-APR-08 (dos DERIVED fechaActualizacionCns), aliasEnabled precondición crítica; verificar-artefactos-etapa statecalc OK (HF-130); control negativo HF-128 da hallazgo |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | critico |
| **Artefactos** | ART-070 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0194 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-034 contrato-curation-pinning.md v1.1.1 (4d1cac10…): cita de ART-030 v1.1.0 y pendiente BDIIREGI [PM] (RG-017, SUP-APR-05); revisión no sustantiva propuesta (§3d-bis); sigue aprobado con el hash de APR-015 hasta su nueva aprobación |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:37:36-05:00 |
| **Por qué** | AUD-P-07 (INT-046, INT-052) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | ART-034 |
| **Trazabilidad** | references/03 §3d-bis paso 1 |
| **Corrige** | — |

---

## BIT-0195 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-010 (alto, state_calculation): subscriberBlockStatus = NO_BLOQUEADO constante (spec §10.1) con LFP (§12): un delta posterior podría revertir un bloqueo de QP, incluso permanente, según dónde aplique QP el bloqueo |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:37:36-05:00 |
| **Por qué** | AUD-S-05: el sintético es por suscriptor y relación; el riesgo principal está en State Calculation y Data Provisioning |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0196 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Nombre de ART-073 actualizado a los casos de SUP-APR-06/08 (sin el texto heredado de la semilla) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:37:36-05:00 |
| **Por qué** | AUD-SC-06 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | ART-073 |
| **Trazabilidad** | prompt 08 |
| **Corrige** | — |

---

## BIT-0197 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:37:36-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0198 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-010 sale de la lista de riesgos de synthesis y entra en la de state_calculation, coherente con su etapa_afectada (HC-09) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:40:30-05:00 |
| **Por qué** | Observación del auditor de Synthesis (INT-055) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | RG-010 |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 |
| **Corrige** | BIT-0195 |

---

## BIT-0199 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:40:30-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0200 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-040 registrado como prevalidado (propuestas/curation/src/main/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:40:43-05:00 |
| **Por qué** | Auditor de Curation (INT-057): ART-040 por referencia a ART-031 (d904d033…) y ART-032 (9c0ae574…) en el Stock compartido de Colombia (PA-017); selección por lineage.fileName (SparkCurator.scala:269-276); NonFatal capturado; lambdaSync no aplica |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | — |
| **Artefactos** | ART-040 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0201 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-020 (alto, curation_stock): SISBEN entra al Curation Stock compartido de Colombia: una excepción no controlada del processor de SISBEN haría fallar la curación completa de todas las fuentes («Full curation FAILED», SparkCurator.scala:144-149) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:40:43-05:00 |
| **Por qué** | AUD-C-19 (INT-057) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0202 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:40:43-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0203 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3d-bis de ART-034 (v1.1.0 → v1.1.1): cita de ART-030 v1.1.0 y pendiente BDIIREGI [PM] (RG-017, SUP-APR-05) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:44:54-05:00 |
| **Por qué** | AUD-P-07; re-auditoría pinning.md §6.2 (INT-054) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | ART-034 |
| **Trazabilidad** | references/03 §3d-bis |
| **Corrige** | APR-015 |

---

## BIT-0204 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-020 (artefacto): Re-aprobación de ART-034 v1.1.1 (references/03 §3d-bis) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T16:44:54-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] pinning.md §6.2: (a) ningún valor desplegable (el bloque generado con v1.1.0 y v1.1.1 es idéntico); (b) solo metadatos y citas; (c) cumple por la excepción HF-83: el [PM] copia el estado ya registrado para ese hecho en RG-017 y SUP-APR-05 (PA-009 resuelta, BIT-0168) y la decisión conserva su marcador; (d) RG-017 no es dependencia nueva: es la de PA-009 convertida en riesgo. Mismo riesgo que APR-015 (alto). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | ART-034 |
| **Trazabilidad** | prompt 03 · R3.2 · §3d-bis |
| **Corrige** | — |

---

## BIT-0205 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-040 aprobado por referencia: hash = el de ART-031 (d904d033…, APR-018); sin contenido propio |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:44:54-05:00 |
| **Por qué** | Decisión 2a de la consulta 13 (INT-058) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | — |
| **Artefactos** | ART-040 |
| **Trazabilidad** | prompt 08 |
| **Corrige** | — |

---

## BIT-0206 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-021 (artefacto): ART-040: SISBEN en el Curation Stock compartido de Colombia (por referencia a ART-031/ART-032) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T16:44:55-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] curation.md §9.6 APROBADO por referencia; §9.1-§9.3: la selección por lineage.fileName funciona, ninguna Exception del processor se escapa (SparkCurator.scala:277-284) y lambdaSync no afecta a SISBEN. N3: job compartido de todas las fuentes de Colombia (06 §2.1). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | alto |
| **Artefactos** | ART-040 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0207 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-022 (transicion): Transición acceptance → curation_stock con evidencia diferida de Acceptance (references/03 §3b paso 3) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T16:44:55-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Checklist: c1 cumple (APR-012); c2 con esta aprobación, que por HF-124 habilita la arista hacia curation_stock; c3 cumple (ART-030 aprobado, APR-014); c4 cumple (PA-017 resuelta por decisión humana; curation_stock sin preguntas; PA-010/015/016 no bloqueantes); c5 por §3b (RG-014 abierto); c6: impacto en otras ingestas: Stock compartido, riesgo en RG-020; reversión: retirar el bloque y la entrada de lookup de SISBEN del inner; sin elevadores nuevos. |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | alto |
| **Artefactos** | ART-030, ART-040 |
| **Trazabilidad** | prompt 03 · R3.2 · §3b paso 3 |
| **Corrige** | — |

---

## BIT-0208 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `curation_stock` → estado `en_progreso` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:44:55-05:00 |
| **Por qué** | Transición acceptance → curation_stock aprobada (APR-022); ART-040 aprobado por referencia (APR-021) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0209 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-023 (artefacto): ART-050 yaml-skill-pinning.yaml v1.1.0 (insumo de Pinning, modo Colombia) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T16:44:55-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] pinning.md §6 APROBADO, sin P0/P1; AUD-P-01..06 cerrados; verificar-insumo-pinning.py OK y el control negativo detecta el defecto anterior; el bloque tiene 0 líneas activas y respeta PA-002. |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | alto |
| **Artefactos** | ART-050 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0210 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-024 (artefacto): ART-060 yaml-skill-synthesis.yaml v1.1.0 (insumo de Synthesis, modo Colombia) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T16:44:55-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] synthesis.md §6.6 APROBADO, sin P0/P1; 34 entradas LFP; R5 verificar-claves coherente (124 citas), State Calculation lee fechaActualizacionCns y está en el GDD; controles HF-132..134 funcionan (R3, R4, R6, R7). |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | alto |
| **Artefactos** | ART-060 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0211 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-025 (artefacto): ART-070 yaml-skill-statecalc.yaml v1.1.0 (insumo de State Calculation, N4) |
| **Quién** | PO (simulado) · `SIM-PO-01` |
| **Cuándo** | 2026-11-29T16:44:55-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-PO-01] statecalc.md §7.1 APROBADO; AUD-SC-01..06 y F1..F4 cerrados; verificador en modo Colombia ARTEFACTOS OK; los controles negativos n5, n6, n8 y n9 confirman que la excepción HF-130 es estrecha; JDK 17 sin CALCULATED ni where y la separación por fuente con recentBy (PA-003, PA-006). |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | critico |
| **Artefactos** | ART-070 |
| **Trazabilidad** | prompt 03 · R3.2 · N4 |
| **Corrige** | — |

---

## BIT-0212 · `guardrail_invocado`

| Campo | Valor |
|-------|-------|
| **Qué** | Escalamiento N4: la aprobación de ART-070 (APR-026) es del PO SIMULADO; la integración al fork, la certificación y producción requieren la ratificación del PO real o del Aprobador designado (ART-070, PA-004..PA-007, PA-018, SUP-APR-06/08) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:44:55-05:00 |
| **Por qué** | Condición 1 de APR-026; references/03 §6, evento 10 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | ART-070 |
| **Trazabilidad** | references/03 §6 |
| **Corrige** | — |

---

## BIT-0213 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:44:55-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0214 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | BIT-0211 cita la aprobación de ART-070 como APR-026; es APR-025 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:45:08-05:00 |
| **Por qué** | Error de numeración en el registro |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | ART-070 |
| **Trazabilidad** | R4.1 |
| **Corrige** | BIT-0211 |

---

## BIT-0215 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:45:08-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0216 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `curation_stock` → estado `pendiente_evidencia` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:45:56-05:00 |
| **Por qué** | ART-040 aprobado por referencia (APR-021); no hay pipeline: aprobación con evidencia diferida (references/03 §3b paso 1); el auditor confirma que §9.4 es el criterio de cierre (INT-059). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0217 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-026 (contexto): Aprobación de la etapa curation_stock con evidencia diferida (references/03 §3b paso 1) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T16:45:56-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Curation stock se aprueba con evidencia diferida: sin pipeline ni fork. Su único artefacto obligatorio, ART-040, está aprobado por referencia (APR-021); §3b solo excluye state_calculation; sin preguntas bloqueantes. Lo distinto es que el job es compartido: RG-021 y RG-020 son condición de integración, no de aprobación (curation.md §9). Riesgo alto con justificación escrita. |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | alto |
| **Artefactos** | ART-040 |
| **Trazabilidad** | prompt 03 · R3.2 · §3b paso 1 |
| **Corrige** | — |

---

## BIT-0218 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-021 (alto, curation_stock): Evidencia diferida de curation_stock: SISBEN aprobado en el Stock compartido sin ejecución de pipeline (observada null) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:45:56-05:00 |
| **Por qué** | APR-026, references/03 §3b paso 1 |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0219 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `curation_stock` → estado `aprobada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:45:56-05:00 |
| **Por qué** | Aplica APR-026 (SIMULADO, SIM-DEV-01, INT-058/INT-059): aprobada con evidencia diferida. |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0220 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-027 (transicion): Transición curation_flow + curation_stock → pinning con evidencia diferida (references/03 §3b paso 3) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T16:45:56-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Checklist: c1 cumple (curation_flow APR-019 y curation_stock APR-026); c2 con esta aprobación; c3 cumple (dependencias aprobadas; ART-050 aprobado, APR-023); c4 cumple (pinning, curation_flow y curation_stock sin preguntas abiertas; PA-009 resuelta, SUP-APR-05); c5 por §3b (RG-016 y RG-021 abiertos); c6: impacto en otras ingestas: job compartido de Pinning de Colombia sin configuración propia de SISBEN; reversión: retirar a SISBEN de la entrada del job; no afectación pendiente en RG-003 y RG-004. |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | alto |
| **Artefactos** | ART-050 |
| **Trazabilidad** | prompt 03 · R3.2 · §3b paso 3 |
| **Corrige** | — |

---

## BIT-0221 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `curation_flow` → estado `aprobada` · transicion_habilitada=True |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:45:56-05:00 |
| **Por qué** | Transición hacia pinning aprobada (APR-027, diferida); regla 7a |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0222 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `curation_stock` → estado `aprobada` · transicion_habilitada=True |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:45:57-05:00 |
| **Por qué** | Transición hacia pinning aprobada (APR-027, diferida); regla 7a |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0223 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `pinning` → estado `en_progreso` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:45:57-05:00 |
| **Por qué** | Transición habilitada (APR-027) |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0224 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:45:57-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0225 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-028 (transicion): Transición curation_flow → pinning (misma decisión que APR-027, registrada por arista; references/03 §3b paso 3) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T16:46:07-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Pinning depende de curation_flow y de curation_stock; la regla 7a exige que el ref_aprobacion de cada etapa previa sea una transición desde ella, así que la misma decisión de APR-027 se registra también para la arista curation_flow → pinning. Checklist idéntico al de APR-027. |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | ART-050 |
| **Trazabilidad** | prompt 03 · R3.2 · §3b paso 3 |
| **Corrige** | — |

---

## BIT-0226 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `curation_flow` → estado `aprobada` · transicion_habilitada=True |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:46:07-05:00 |
| **Por qué** | La transición desde curation_flow es APR-028 (regla 7a) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | BIT-0221 |

---

## BIT-0227 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:46:07-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0228 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-034 v1.1.2 (cbef63b1…): la ruta de entrada a Pinning pasa de [C] (spec §14) a [PM] (curatedDir compartido, PA-017); revisión no sustantiva propuesta (§3d-bis); sigue aprobado con el hash de APR-020 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:47:33-05:00 |
| **Por qué** | AUD-C-20 (INT-061) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | ART-034 |
| **Trazabilidad** | references/03 §3d-bis paso 1 |
| **Corrige** | — |

---

## BIT-0229 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-053 registrado como prevalidado (propuestas/pinning/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:48:05-05:00 |
| **Por qué** | Generador edf-pinning (INT-060): render_bloque_colombia --verificar --insumo BLOQUE OK; pyhocon {}; 0 líneas activas; reproducible; 13 VERIFICAR; verificar-insumo-pinning y verificar-claves OK; sha256 4ad85381… |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | alto |
| **Artefactos** | ART-053 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0230 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:48:05-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0231 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3d-bis de ART-034 (v1.1.1 → v1.1.2): ruta de entrada a Pinning [C] → [PM] (curatedDir compartido, PA-017) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:52:56-05:00 |
| **Por qué** | AUD-C-20; condición 4 de APR-020; re-auditoría pinning.md §7.3 (INT-062) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | ART-034 |
| **Trazabilidad** | references/03 §3d-bis |
| **Corrige** | APR-020 |

---

## BIT-0232 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-029 (artefacto): Re-aprobación de ART-034 v1.1.2 (references/03 §3d-bis) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T16:52:56-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] pinning.md §7.3: (a) ningún valor desplegable cambia (bloque idéntico con v1.1.1 y v1.1.2, F1); (b) solo metadatos y la cita de una casilla; (c) cumple por la excepción HF-83: el [C] anterior calificaba la evidencia citada (spec §14) y el [PM] copia un estado ya registrado en la condición 4 de APR-020 y en PA-017 (decisión humana, BIT-0187); ninguna decisión cambia de marcador; (d) sin dependencias nuevas: PA-017 resuelta y ningún riesgo nuevo citado. Mismo riesgo que APR-015/APR-020 (alto). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | ART-034 |
| **Trazabilidad** | prompt 03 · R3.2 · §3d-bis |
| **Corrige** | — |

---

## BIT-0233 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-030 (artefacto): ART-053: bloque de verificación de Pinning en modo Colombia |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T16:52:56-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] pinning.md §7.2 APROBADO, sin P0/P1; F1 reproducible byte a byte desde ART-050 y ART-034; F2-F3 BLOQUE OK, insumo de Pinning OK y claves coherentes; F4-F7 0 líneas activas y marcadores según HF-125; respeta PA-002. |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | alto |
| **Artefactos** | ART-053 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0234 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `pinning` → estado `pendiente_evidencia` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:52:56-05:00 |
| **Por qué** | ART-050 y ART-053 aprobados (APR-023, APR-030); no hay pipeline: aprobación con evidencia diferida (references/03 §3b paso 1). |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0235 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-031 (contexto): Aprobación de la etapa pinning con evidencia diferida (references/03 §3b paso 1) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T16:52:56-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Pinning se aprueba con evidencia diferida: sin pipeline ni fork. Cumple §3b: ART-050 (APR-023) y ART-053 (APR-030) aprobados; sin preguntas bloqueantes en pinning. Aprueba el Desarrollador con justificación (N3, 06 §4). |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | alto |
| **Artefactos** | ART-050, ART-053 |
| **Trazabilidad** | prompt 03 · R3.2 · §3b paso 1 |
| **Corrige** | — |

---

## BIT-0236 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-022 (alto, pinning): Evidencia diferida de pinning: SISBEN aprobado en el job compartido de Pinning de Colombia sin ejecución (observada null) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:52:56-05:00 |
| **Por qué** | APR-031, references/03 §3b paso 1 |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0237 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `pinning` → estado `aprobada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:52:57-05:00 |
| **Por qué** | Aplica APR-031 (SIMULADO, SIM-DEV-01, INT-063): aprobada con evidencia diferida. |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0238 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-032 (transicion): Transición pinning → synthesis con evidencia diferida (references/03 §3b paso 3) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T16:52:57-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Checklist: c1 cumple (APR-031); c2 con esta aprobación; c3 cumple (ART-060 aprobado, APR-024); c4 cumple (pinning y synthesis sin preguntas; PA-010/012/013/015/016 no bloqueantes); c5 por §3b (RG-022 abierto); c6: Pinning no se ejecutó; impacto en otras ingestas: Synthesis compartida, SISBEN solo agrega entradas LFP al GDD sin duplicar nombres; reversión: retirar las entradas de SISBEN o §3c; no afectación estática por verificar-claves, dinámica en RG-022. |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | alto |
| **Artefactos** | ART-060 |
| **Trazabilidad** | prompt 03 · R3.2 · §3b paso 3 |
| **Corrige** | — |

---

## BIT-0239 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `pinning` → estado `aprobada` · transicion_habilitada=True |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:52:57-05:00 |
| **Por qué** | Transición pinning → synthesis aprobada (APR-032, diferida); regla 7a |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0240 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `synthesis` → estado `en_progreso` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:52:57-05:00 |
| **Por qué** | Transición habilitada (APR-032) |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0241 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:52:57-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0242 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-061 registrado como prevalidado (propuestas/synthesis/domaindictionary.json) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:55:45-05:00 |
| **Por qué** | Generador edf-synthesis (INT-064): plantillas llenadas desde ART-060 v1.1.0 (la skill no trae generador); verificar-artefactos-etapa synthesis --modo colombia OK; verificar-claves coherente; reproducible; 0 duplicados, 0 handler null, 0 claves compartidas activas |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | — |
| **Artefactos** | ART-061 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0243 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-062 registrado como prevalidado (propuestas/synthesis/consistency-application-block.sisben.conf) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:55:45-05:00 |
| **Por qué** | Generador edf-synthesis (INT-064): plantillas llenadas desde ART-060 v1.1.0 (la skill no trae generador); verificar-artefactos-etapa synthesis --modo colombia OK; verificar-claves coherente; reproducible; 0 duplicados, 0 handler null, 0 claves compartidas activas |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | alto |
| **Artefactos** | ART-062 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0244 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T16:55:46-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0245 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-033 (artefacto): ART-061 (GDD de la ingesta) y ART-062 (bloque de verificación) de Synthesis en modo Colombia |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T17:00:18-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] synthesis.md §7.6 APROBADO a los dos, sin P0/P1; P2 reproducibles; P4 ARTEFACTOS OK en modo Colombia; GDD de 34 LFP sin handler con las seis claves y el recentBy de State Calculation (P6); ART-062 sin líneas activas (P9) con las 15 VERIFICAR; sin PII (P10). N3: GDD y conf compartidos de Colombia. |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | alto |
| **Artefactos** | ART-061, ART-062 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0246 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `synthesis` → estado `pendiente_evidencia` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T17:00:18-05:00 |
| **Por qué** | ART-060, ART-061 y ART-062 aprobados (APR-024, APR-033); no hay pipeline: aprobación con evidencia diferida (references/03 §3b paso 1). |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0247 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-034 (contexto): Aprobación de la etapa synthesis con evidencia diferida (references/03 §3b paso 1) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T17:00:18-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Synthesis se aprueba con evidencia diferida: sin pipeline ni fork. Cumple §3b: ART-060 (APR-024), ART-061 y ART-062 (APR-033) aprobados; sin preguntas bloqueantes en synthesis. Aprueba el Desarrollador con justificación (N3). |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | alto |
| **Artefactos** | ART-060, ART-061, ART-062 |
| **Trazabilidad** | prompt 03 · R3.2 · §3b paso 1 |
| **Corrige** | — |

---

## BIT-0248 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-023 (alto, synthesis): Evidencia diferida de synthesis: SISBEN aprobado en la Synthesis compartida de Colombia sin ejecución (observada null) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T17:00:18-05:00 |
| **Por qué** | APR-034, references/03 §3b paso 1 |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0249 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `synthesis` → estado `aprobada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T17:00:18-05:00 |
| **Por qué** | Aplica APR-034 (SIMULADO, SIM-DEV-01, INT-066): aprobada con evidencia diferida. |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0250 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-035 (transicion): Transición synthesis → state_calculation (N4) |
| **Quién** | PO (simulado) · `SIM-PO-01` |
| **Cuándo** | 2026-11-29T17:00:18-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-PO-01] Checklist: c1 cumple (APR-034); c2 con esta aprobación; c3 cumple (ART-070 aprobado, APR-025); c4 cumple (synthesis y state_calculation sin preguntas; PA-004..007 y PA-018 resueltas como decisiones simuladas); c5 por §3b (RG-023 abierto; §3b admite la evidencia diferida de la etapa N y excluye aprobar state_calculation con ella); c6: riesgo crítico, actor PO; impacto en otras ingestas: foundation y calculation compartidos (RG-008); reversión: retirar las entradas de SISBEN; no afectación: ART-073 en el fork. |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | critico |
| **Artefactos** | ART-070 |
| **Trazabilidad** | prompt 03 · R3.2 · N4 |
| **Corrige** | — |

---

## BIT-0251 · `guardrail_invocado`

| Campo | Valor |
|-------|-------|
| **Qué** | Escalamiento N4: la transición synthesis → state_calculation (APR-035) la aprueba el PO SIMULADO; solo habilita generar y auditar ART-071/072; la integración, la certificación y producción requieren al PO real o al Aprobador designado |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T17:00:18-05:00 |
| **Por qué** | Condición 1 de APR-035; references/03 §6, evento 10 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | references/03 §6 |
| **Corrige** | — |

---

## BIT-0252 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `synthesis` → estado `aprobada` · transicion_habilitada=True |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T17:00:18-05:00 |
| **Por qué** | Transición synthesis → state_calculation aprobada (APR-035, N4 simulado); regla 7a |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0253 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `state_calculation` → estado `en_progreso` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T17:00:18-05:00 |
| **Por qué** | Transición habilitada (APR-035) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0254 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T17:00:19-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0255 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-071 registrado como prevalidado (propuestas/statecalc/statecalc-foundation-local.json) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T17:03:22-05:00 |
| **Por qué** | Generador edf-statecalc (INT-067): plantillas llenadas desde ART-070 v1.1.0 (la skill no trae generador); verificar-artefactos-etapa statecalc --modo colombia OK con la excepción HF-130; controles negativos where, CALCULATED y HF-128 con hallazgo; reproducible; verificar-claves coherente; cruce P6 contra el GDD generado OK |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | ART-071 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0256 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-072 registrado como prevalidado (propuestas/statecalc/statecalc-calculation-local.json) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T17:03:22-05:00 |
| **Por qué** | Generador edf-statecalc (INT-067): plantillas llenadas desde ART-070 v1.1.0 (la skill no trae generador); verificar-artefactos-etapa statecalc --modo colombia OK con la excepción HF-130; controles negativos where, CALCULATED y HF-128 con hallazgo; reproducible; verificar-claves coherente; cruce P6 contra el GDD generado OK |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | critico |
| **Artefactos** | ART-072 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0257 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Nombre de ART-071 actualizado (solo DERIVED con aliases; excepción HF-130), sin el «CALCULATED» heredado de la semilla anterior a HF-93 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T17:03:22-05:00 |
| **Por qué** | Defecto reportado por el generador (INT-067) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | ART-071 |
| **Trazabilidad** | prompt 08 |
| **Corrige** | — |

---

## BIT-0258 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-019 (alto, state_calculation): Dos entradas DERIVED con el mismo name (fechaActualizacionCns) para separar el campo de orden del publicado (SUP-APR-08, PA-018): comportamiento [P] leído en el motor y no ejecutado; depende de la excepción HF-130 y de aliasEnabled = true |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T17:03:22-05:00 |
| **Por qué** | Evidencia del generador (INT-067) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0259 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T17:03:22-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0260 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-073 con el caso mixto discriminante (evento de otra fuente más reciente que el último de SISBEN) y la lista del fork en propuestas/statecalc/lista-verificacion-fork.md (11 puntos del insumo + HF-131 + plan B) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T17:07:26-05:00 |
| **Por qué** | AUD-SC-07, AUD-SC-08 (INT-068) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | ART-073 |
| **Trazabilidad** | prompt 08 |
| **Corrige** | — |

---

## BIT-0261 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-019 (alto, state_calculation): Dos entradas DERIVED con el mismo name (fechaActualizacionCns) para separar el campo de orden del publicado (SUP-APR-08, PA-018): comportamiento [P] leído en el motor y no ejecutado; depende de la excepción HF-130 y de aliasEnabled = true |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T17:07:26-05:00 |
| **Por qué** | AUD-SC (INT-068): plan B de HF-131 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0262 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T17:07:26-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0263 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-036 (artefacto): ART-071: entradas fields[] de SISBEN para el foundation compartido (N4) |
| **Quién** | PO (simulado) · `SIM-PO-01` |
| **Cuándo** | 2026-11-29T17:08:35-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-PO-01] statecalc.md §8.1 APROBADO; reproduce ART-070 v1.1.0 y SUP-APR-08; verificador en modo Colombia ARTEFACTOS OK; controles negativos n1-n5 y n7 con hallazgo; cruce P6 con el GDD OK. |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | critico |
| **Artefactos** | ART-071 |
| **Trazabilidad** | prompt 03 · R3.2 · N4 |
| **Corrige** | — |

---

## BIT-0264 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-037 (artefacto): ART-072: sección sisben del calculation compartido (N4) |
| **Quién** | PO (simulado) · `SIM-PO-01` |
| **Cuándo** | 2026-11-29T17:08:35-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-PO-01] §8.1 APROBADO; JSON válido; la sección reproduce ART-070; verificador y controles negativos con el resultado esperado; HF-131 no bloquea (§8.4): el fallo ruidoso es lo probable y el silencioso lo detecta ART-073 con el caso discriminante. |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | critico |
| **Artefactos** | ART-072 |
| **Trazabilidad** | prompt 03 · R3.2 · N4 |
| **Corrige** | — |

---

## BIT-0265 · `guardrail_invocado`

| Campo | Valor |
|-------|-------|
| **Qué** | Escalamiento N4: ART-071 y ART-072 (APR-036, APR-037) los aprueba el PO SIMULADO; la integración al fork, la certificación y producción requieren al PO real o al Aprobador designado |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T17:08:35-05:00 |
| **Por qué** | Condición 1 de APR-036 y APR-037; references/03 §6, evento 10 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | ART-071, ART-072 |
| **Trazabilidad** | references/03 §6 |
| **Corrige** | — |

---

## BIT-0266 · `bloqueo`

| Campo | Valor |
|-------|-------|
| **Qué** | state_calculation termina la corrida en en_progreso, con transicion_habilitada = false y sin aprobación tipo contexto: pendiente de la prueba de entrada de HF-131, ART-073 (CA1 en el XPM compartido), la lista del fork completa (propuestas/statecalc/lista-verificacion-fork.md) y la certificación de cuatro dimensiones (06 §6) |
| **Quién** | PO (simulado) · `SIM-PO-01` |
| **Cuándo** | 2026-11-29T17:08:35-05:00 |
| **Por qué** | [SIMULADO · PO SIM-PO-01] INT-069: §3b no aplica a N4 y falta un artefacto obligatorio (ART-073); la aprobación de la etapa es solo del PO real o del Aprobador designado, con la ratificación de APR-025, APR-035..APR-037, PA-004..PA-007, PA-018, SUP-APR-06 y SUP-APR-08; sin regla de corte |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | ART-073 |
| **Trazabilidad** | references/03 §3b, §4 |
| **Corrige** | — |

---

## BIT-0267 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T17:08:36-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0268 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T17:18:57-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0269 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-050 yaml-skill-pinning.yaml v1.2.0 (d5bc1fe0…): alineación con el framework 1.9.24; revisión no sustantiva propuesta (§3d-bis); sigue aprobado con su hash anterior hasta la nueva aprobación |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T18:47:41-05:00 |
| **Por qué** | HF-138, AUD-P-11, AUD-P-14, AUD-P-15 (INT-071) |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | — |
| **Artefactos** | ART-050 |
| **Trazabilidad** | references/03 §3d-bis paso 1 |
| **Corrige** | — |

---

## BIT-0270 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-060 yaml-skill-synthesis.yaml v1.2.0 (48fd8444…): alineación con el framework 1.9.24; revisión no sustantiva propuesta (§3d-bis); sigue aprobado con su hash anterior hasta la nueva aprobación |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T18:47:41-05:00 |
| **Por qué** | pendientes RG-010 y gdd-nombres-existentes, AUD-S-08, AUD-S-10 (INT-071) |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | — |
| **Artefactos** | ART-060 |
| **Trazabilidad** | references/03 §3d-bis paso 1 |
| **Corrige** | — |

---

## BIT-0271 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-034 contrato-curation-pinning.md v1.1.3 (632bee83…): alineación con el framework 1.9.24; revisión no sustantiva propuesta (§3d-bis); sigue aprobado con su hash anterior hasta la nueva aprobación |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T18:47:41-05:00 |
| **Por qué** | HF-142, AUD-P-16 (INT-071) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | ART-034 |
| **Trazabilidad** | references/03 §3d-bis paso 1 |
| **Corrige** | — |

---

## BIT-0272 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3d-bis de ART-050 (v1.1.0 → v1.2.0): alineación con 1.9.24 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T18:53:57-05:00 |
| **Por qué** | HF-138, AUD-P-11, AUD-P-14, AUD-P-15; re-auditoría pinning.md §8 (INT-074) |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | — |
| **Artefactos** | ART-050 |
| **Trazabilidad** | references/03 §3d-bis |
| **Corrige** | APR-023 |

---

## BIT-0273 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-038 (artefacto): Re-aprobación de ART-050 v1.2.0 (references/03 §3d-bis) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T18:53:57-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] pinning.md §8: (a) ningún valor desplegable cambia (ART-053 sigue vacío sin comentarios, G5; ruta_pinned no llega a ningún artefacto, G8); (b) solo registro de cambios, versión, textos de regla y citas; (c) cumple por la excepción HF-83: el [PM] de ruta_pinned copia lo aprobado en ART-060 :188 de la versión de APR-024 (5b68e09d…), la condición 4 de APR-032 y la condición 4 de APR-030; la decisión (no escribir rutas propias) conserva su marcador; PA-017 solo como analogía; (d) sin dependencias nuevas (PA-017 y PA-002 resueltas, BIT-0187, RG-004 ya citado). Mismo riesgo que APR-023 (alto). |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | alto |
| **Artefactos** | ART-050 |
| **Trazabilidad** | prompt 03 · R3.2 · §3d-bis |
| **Corrige** | — |

---

## BIT-0274 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3d-bis de ART-034 (v1.1.2 → v1.1.3) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T18:53:57-05:00 |
| **Por qué** | HF-142, AUD-P-16; re-auditoría pinning.md §8 |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | ART-034 |
| **Trazabilidad** | references/03 §3d-bis |
| **Corrige** | APR-029 |

---

## BIT-0275 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-039 (artefacto): Re-aprobación de ART-034 v1.1.3 (references/03 §3d-bis) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T18:53:57-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] pinning.md §8: (a) ningún valor desplegable cambia (bloque idéntico con v1.1.2 y v1.1.3, G3; verificar-claves coherente con las dos, G7); (b) solo versión, registro de cambios y citas (:23-31 por HF-142; RG-004; curatedDir compartido (PA-017)); (c) cumple sin excepción: :60 y :68 siguen [PM] y agregar el RG es lo que pide HF-125; (d) RG-004 ya era dependencia del contrato y de APR-015. Mismo riesgo que APR-029 (alto). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | ART-034 |
| **Trazabilidad** | prompt 03 · R3.2 · §3d-bis |
| **Corrige** | — |

---

## BIT-0276 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3d de ART-053: regenerado con ART-050 v1.2.0 y ART-034 v1.1.3 en 1.9.24 (HF-141); cierra AUD-P-14 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T18:53:57-05:00 |
| **Por qué** | Alineación con 1.9.24 (INT-073, INT-074) |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | — |
| **Artefactos** | ART-053 |
| **Trazabilidad** | references/03 §3d |
| **Corrige** | APR-030 |

---

## BIT-0277 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-040 (artefacto): Nueva aprobación de ART-053 regenerado con 1.9.24 (references/03 §3d) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T18:53:57-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] G3: regeneración desde cero idéntica, también con el contrato v1.1.2; solo cambian comentarios (cabecera, ajuste a 78 columnas, pendiente de curatedDir con PA-017). Mismo riesgo que APR-030 (alto). |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | alto |
| **Artefactos** | ART-053 |
| **Trazabilidad** | prompt 03 · R3.2 · §3d |
| **Corrige** | — |

---

## BIT-0278 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3d-bis de ART-060 (v1.1.0 → v1.2.0): alineación con 1.9.24 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T18:53:58-05:00 |
| **Por qué** | HF-146, HF-147, AUD-S-08, AUD-S-10; re-auditoría synthesis.md §8 (INT-074) |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | — |
| **Artefactos** | ART-060 |
| **Trazabilidad** | references/03 §3d-bis |
| **Corrige** | APR-024 |

---

## BIT-0279 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-041 (artefacto): Re-aprobación de ART-060 v1.2.0 (references/03 §3d-bis) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T18:53:58-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] synthesis.md §8.4: (a) ningún valor desplegable cambia (ART-061 idéntico, ART-062 sin líneas activas, Q3); (b) las filas nuevas de pendientes_de_configuracion repiten pendientes que ya estaban, con el mismo marcador; (c) cumple por la excepción HF-83 en el sentido de la regla: el [P] de domain copia la condición 2 de APR-033 (aprobación vigente) y la decisión conserva el [P] que ya tenía; (d) sin dependencias nuevas (RG-010 y gdd-nombres-existentes ya estaban); riesgo alto, no crítico. Salvedad: se acepta la lectura por propósito porque §3c suspendería dos etapas sin cambiar nada desplegable (HF-80). Mismo riesgo que APR-024 (alto). |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | alto |
| **Artefactos** | ART-060 |
| **Trazabilidad** | prompt 03 · R3.2 · §3d-bis |
| **Corrige** | — |

---

## BIT-0280 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3d de ART-062: generado con render_synthesis_colombia.py (HF-146) y la regla de HF-147 (cierra AUD-S-09); generacion.json 6175178a… |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T18:53:58-05:00 |
| **Por qué** | Alineación con 1.9.24 (INT-073, INT-074) |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | — |
| **Artefactos** | ART-062 |
| **Trazabilidad** | references/03 §3d |
| **Corrige** | APR-033 |

---

## BIT-0281 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-042 (artefacto): Nueva aprobación de ART-062 generado con el script de la skill 1.9.24 (references/03 §3d) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-11-29T18:53:58-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] §8 APROBADO, sin P0/P1; ART-062 sin líneas activas y con la regla corregida de shouldFilterDeletedEvents (:63-67); Q5-Q6: verificar-claves cruza contra el GDD generado (HF-144 corregido); el supuesto domain es inocuo en modo Colombia y ya está declarado donde lo lee el aprobador. Mismo riesgo que APR-033 (alto). |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | alto |
| **Artefactos** | ART-062 |
| **Trazabilidad** | prompt 03 · R3.2 · §3d |
| **Corrige** | — |

---

## BIT-0282 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Condición 2 de APR-033 modificada: el supuesto domain [P] queda declarado en ART-060 v1.2.0 (INS:46) y en la entrega; la cabecera de ART-062 queda pendiente de HF-151 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T18:53:58-05:00 |
| **Por qué** | Condición 2 de APR-042 (INT-075) |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | — |
| **Artefactos** | ART-062 |
| **Trazabilidad** | R4.1 |
| **Corrige** | APR-033 |

---

## BIT-0283 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-11-29T18:53:58-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0284 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3d de ART-011 (y ART-012, ART-013, ART-015, que comparten la ruta propuestas/validation/): SISBENValidationProcessor.scala:97 con interpolación s"..." (HF-153, framework 1.9.25); manifest.json con el hash nuevo del processor |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T11:58:53-05:00 |
| **Por qué** | Primera compilación real en Experian (HF-153); re-auditoría AUD-HF153 APROBADO CON OBSERVACIONES |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-011, ART-012, ART-013, ART-015 |
| **Trazabilidad** | references/03 §3d |
| **Corrige** | APR-007 |

---

## BIT-0285 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-043 (artefacto): Nueva aprobación de ART-011, ART-012, ART-013 y ART-015 con HF-153 (references/03 §3d) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-02T11:58:53-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] AUD-HF153 APROBADO CON OBSERVACIONES: solo cambia la llamada al logger de SISBENValidationProcessor.scala:97 (un argumento, ya compilaba; se pasa a interpolación por consistencia). Texto del log y comportamiento iguales; sin PII; ningún insumo ni valor desplegable cambia. Mismo riesgo que APR-007 (medio). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | medio |
| **Artefactos** | ART-011, ART-012, ART-013, ART-015 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0286 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3d de ART-031 (y ART-040, misma ruta propuestas/curation/src/main/): en SISBENCurationProcessor.scala solo se reemplazó lo que genera CUR-TPL-06 en las llamadas al logger (:42-45 y :160, interpolación s"...", HF-153, 1.9.25); MANIFEST.json con el hash nuevo del processor. No es una regeneración completa: la deriva previa de ART-032 (_generado_por con HF-123) y de MANIFEST.advertencias (HF-119) no se toca (AUD-HF153-02) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T11:59:07-05:00 |
| **Por qué** | La primera compilación real en Experian falló por llamadas SLF4J ambiguas (HF-153); re-auditoría AUD-HF153 APROBADO CON OBSERVACIONES |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | ART-031, ART-040 |
| **Trazabilidad** | references/03 §3d |
| **Corrige** | APR-018 |

---

## BIT-0287 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-044 (artefacto): Nueva aprobación de ART-031 con HF-153 (references/03 §3d) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-02T11:59:07-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] AUD-HF153 APROBADO CON OBSERVACIONES: solo cambian las dos llamadas al logger de SISBENCurationProcessor (warn y error con dos marcadores {}, ambiguas en Scala y causa del BUILD FAILURE) a interpolación; texto del log igual, sin PII; flujo, valores y códigos sin cambio; ningún insumo ni valor desplegable cambia (ART-030 y ART-032 intactos). Mismo riesgo que APR-018 (alto). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | ART-031 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0288 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3d de ART-040 (curation_stock): mismo código que ART-031 con HF-153 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T11:59:08-05:00 |
| **Por qué** | ART-040 comparte la ruta y el hash de ART-031 |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | — |
| **Artefactos** | ART-040 |
| **Trazabilidad** | references/03 §3d |
| **Corrige** | APR-021 |

---

## BIT-0289 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-045 (artefacto): Nueva aprobación de ART-040 con HF-153 (references/03 §3d) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-02T11:59:08-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Mismo cambio y mismo dictamen que APR-044 (AUD-HF153): solo las llamadas al logger del processor que entra al Stock compartido. No cambia nada que afecte a RG-020. Mismo riesgo que APR-021 (alto). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | alto |
| **Artefactos** | ART-040 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0290 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T11:59:08-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0291 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-019: ¿El ambiente de State Calculation de Experian ejecuta `where` (filtro JavaScript por sección)? PA-003 y spec §13:347 partían de «JDK 17 sin Nashorn: no se usan campos CALCULATED ni filtros where». |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:27:56-05:00 |
| **Por qué** | Usuario (INT-083): el aggregate MURIC del ambiente corre con where; traza-ajustes-experian.md AJ-004 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0292 · `cierre_pregunta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-019 resuelta: Decisión humana del usuario, AJ-004, 2026-12-02: SÍ. El ambiente de State Calculation de Experian ejecuta where (el aggregate MURIC del equipo corre con where sobre su bandera de fuente). Corrige la premisa técnica de PA-003 y de spec §13:347; la decisión de alcance de PA-003 sigue (el corte agrega o modifica, no quita). Diseño que fija el usuario: where sobre la bandera isSISBEN (ya existe en el foundation compartido; la emite Curation), aggregate sin domain, groupBy [tipoDocumento, numeroDocumento] con los dos en select, foundation con la forma del compartido y archivos statecalc-foundation-sisben.json y statecalc-aggregate-sisben.json. Decisión humana del usuario, AJ-004 (AUD-SC3C-01), 2026-12-03: sin plugin.recentBy; orden por asOfPeriod, el defecto del motor, como MURIC. El framework sigue sin generar CALCULATED (HF-155). Las desviaciones D-S02 y D-S03 van a la spec 1.0.4 y al PO real (RG-024). |
| **Quién** | Usuario (humano) · Desarrollador de la ingesta |
| **Cuándo** | 2026-12-02T19:27:56-05:00 |
| **Por qué** | Respuesta del usuario en la conversación (decisión humana real, no simulada): INT-083 (2026-12-02) e INT-084 (2026-12-03); traza-ajustes-experian.md AJ-004 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0293 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-003: su premisa técnica («JDK 17 sin Nashorn: sin where ni CALCULATED», Pregunta-R26.md §2; spec §13:347) queda corregida por PA-019 (el ambiente ejecuta where). Su decisión de alcance sigue: el archivo es delta, el corte agrega o modifica y no quita; no se filtra por vigencia ni se retira la sección (ART-070 v1.2.0, alcance.no_genera) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:27:56-05:00 |
| **Por qué** | Decisión humana del usuario, AJ-004 (PA-019, INT-083); AUD-DELTA-01 (INT-088) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | ART-070 |
| **Trazabilidad** | R4.1 · traza AJ-004 |
| **Corrige** | PA-003 (BIT-0007) |

---

## BIT-0294 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-006: queda superado el MECANISMO (plugin.recentBy = fechaActualizacionCns, DERIVED LONG con defaultValue "0"): la sección ordena por asOfPeriod, el defecto del motor (MostRecentValue.scala:17, :29), sin plugin. Sigue la INTENCIÓN (el registro más reciente): asOfPeriod sale del asOfDate = FECHA_ACTUALIZACION_CNS (insumos/source-spec-validation.yaml:92; spec §3 guard-rails). fechaActualizacionCns sigue en el foundation y se publica como fechaModificacion |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:27:56-05:00 |
| **Por qué** | Decisión humana del usuario, AJ-004 (AUD-SC3C-01), 2026-12-03 (INT-084); AUD-SC3C-08; AUD-DELTA-01 (INT-088) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | ART-070, ART-072 |
| **Trazabilidad** | R4.1 · traza AJ-004 |
| **Corrige** | PA-006 (BIT-0173) |

---

## BIT-0295 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-007 / SUP-APR-06 [SIMULADO]: sin objeto por PA-019. Con where y groupBy un PIN sin eventos SISBEN recibe la sección como lista vacía [P] (CalculationStateCalculator.scala:130-142), no la sección con seis nulos; D-S01 queda [S]. La forma de lista y la lista vacía pasan a RG-024 (Hydration y Data Provisioning) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:27:56-05:00 |
| **Por qué** | PA-019 (decisión humana del usuario, AJ-004); AUD-SC3C-08 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | ART-070 |
| **Trazabilidad** | R4.1 · traza AJ-004 |
| **Corrige** | PA-007 (BIT-0174) |

---

## BIT-0296 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-018 / SUP-APR-08 [SIMULADO]: sin objeto por PA-019. Con where no hay campo de orden con defaultValue: queda una sola entrada fechaActualizacionCns LONG con aliases [fechaModificacion] y sin defaultValue; la excepción HF-130 ya no se usa en SISBEN |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:27:56-05:00 |
| **Por qué** | PA-019 (decisión humana del usuario, AJ-004); AUD-SC3C-08 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | ART-070, ART-071 |
| **Trazabilidad** | R4.1 · traza AJ-004 |
| **Corrige** | PA-018 (BIT-0184) |

---

## BIT-0297 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-019 (alto, state_calculation): Dos entradas DERIVED con el mismo name (fechaActualizacionCns) para separar el campo de orden del publicado (SUP-APR-08, PA-018): comportamiento [P] leído en el motor y no ejecutado; depende de la excepción HF-130 y de aliasEnabled = true |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:27:56-05:00 |
| **Por qué** | PA-019 y decisión humana del usuario AJ-004 (AUD-SC3C-01), 2026-12-03; AUD-SC3C-04 (INT-087, INT-084) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0298 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-024 (alto, state_calculation): Desviaciones de la spec 1.0.3 en State Calculation sin la spec 1.0.4 ni la ratificación del PO real: D-S02 (where sobre isSISBEN; spec §13:347 dice que no se usan filtros where) y D-S03 (groupBy [tipoDocumento, numeroDocumento], los dos en select y la sección como LISTA con un elemento por documento; un PIN sin eventos SISBEN recibe la lista vacía). Hydration y Data Provisioning no han confirmado que aceptan la forma de lista ni la lista vacía (spec §13 describe un objeto con seis atributos) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:27:56-05:00 |
| **Por qué** | PA-019 y AJ-004 (INT-083); AUD-SC3C-02; paquete-confirmacion-po.md §3 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0299 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3c de ART-030 (v1.1.0 → v1.2.0, sha256:758beb6d…): parametros.bandera_fuente = isSISBEN [C]. El processor publica isSISBEN = true (BOOLEAN) en cada evento curado, también en el registro vacío de último recurso; entra en ClavesPublicadas, expected/ y el fragmento del domain dictionary. Cambia un valor desplegable: §3c, no §3d-bis. ART-030 vuelve a propuesto; el hash aprobado (95944b72…) queda en APR-014 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:26-05:00 |
| **Por qué** | Decisión humana del usuario, AJ-004 (INT-083); HF-157 (1.9.27); AUD-CUR3C (INT-085) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | ART-030 |
| **Trazabilidad** | references/03 §3c paso 1 |
| **Corrige** | APR-014 |

---

## BIT-0300 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3c de ART-034 (v1.1.3 → v1.1.4, sha256:31ae7fa7…): el evento curado publica la bandera BOOLEAN isSISBEN; no es clave del matcher de Colombia (pendiente #5 [PM]: que identifying-attributes-new.json, IdentityAttributesKey y doesMatch no la lean). Va con la §3c de ART-030 (misma transición). El hash aprobado (632bee83…) queda en APR-039 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:27-05:00 |
| **Por qué** | AUD-CUR3C-01 (P1, INT-085); decisión humana del usuario, AJ-004 (INT-083) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | ART-034 |
| **Trazabilidad** | references/03 §3c paso 1 |
| **Corrige** | APR-039 |

---

## BIT-0301 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3c de ART-060 (v1.2.0 → v1.4.0, sha256:696654fd…; v1.3.0 no se aprobó): GDD versión 1 con entradas {name, fieldType, handler}, handler LFP explícito y sin description (AJ-003, HF-154), 35 campos con isSISBEN Boolean LFP (AJ-004, HF-157) y los pendientes [PM] version-gdd-compartido y reglas-consistencia-tipos. Cambian valores desplegables (ART-061): §3c, no §3d-bis. El hash aprobado queda en APR-024 (5b68e09d…) y APR-041 (48fd8444…) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:27-05:00 |
| **Por qué** | Decisiones humanas del usuario AJ-003 (INT-082) y AJ-004 (INT-083); HF-154 (1.9.26); AUD-SYN3C (INT-086) |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | — |
| **Artefactos** | ART-060 |
| **Trazabilidad** | references/03 §3c paso 1 |
| **Corrige** | APR-024, APR-041 |

---

## BIT-0302 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3c de ART-070 (v1.1.0 → v1.2.0, sha256:2342bc79…): ambiente.soporta_where con evidencia humana (PA-019); where sobre isSISBEN; groupBy [tipoDocumento, numeroDocumento] con los dos en select; sin plugin (orden asOfPeriod, decisión del 2026-12-03); una sola entrada fechaActualizacionCns sin defaultValue (SUP-APR-08 sin objeto); archivos statecalc-foundation-sisben.json y statecalc-aggregate-sisben.json (HF-156); texto genérico sobre el foundation compartido (AUD-DELTA-04) y caso «nullnull» (AUD-DELTA-05). Insumo crítico: §3c sin excepción. El hash aprobado (411b2da5…) queda en APR-025 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:27-05:00 |
| **Por qué** | Decisión humana del usuario, AJ-004, 2026-12-02 y 2026-12-03 (PA-019, INT-083, INT-084); AUD-SC3C (INT-087); AUD-DELTA (INT-088) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | ART-070 |
| **Trazabilidad** | references/03 §3c paso 1 |
| **Corrige** | APR-025 |

---

## BIT-0303 · `bloqueo`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `acceptance` → estado `aprobada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:27-05:00 |
| **Por qué** | §3c paso 2 (regla 7b, condición 3): ART-030 v1.2.0 y ART-034 v1.1.4, insumos de curation_flow, volvieron a propuesto. transicion_habilitada es por etapa (HF-124): se suspenden APR-016 (acceptance → curation_flow) y APR-022 (acceptance → curation_stock). La etapa acceptance no cambió y sigue aprobada (APR-012) |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0304 · `bloqueo`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `curation_flow` → estado `no_iniciada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:27-05:00 |
| **Por qué** | §3c paso 2, regla 7b: su dependencia acceptance quedó sin transición habilitada. Se suspende APR-028 (curation_flow → pinning). Su insumo y sus artefactos cambian (AJ-004): la etapa se vuelve a aprobar (la aprobación APR-019 queda como histórica) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0305 · `bloqueo`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `curation_stock` → estado `no_iniciada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:27-05:00 |
| **Por qué** | §3c paso 2, regla 7b: su dependencia acceptance quedó sin transición habilitada (HF-124). Se suspende APR-027 (curation_stock → pinning). ART-040 es el processor de ART-031 regenerado: la etapa se vuelve a aprobar (APR-026 queda como histórica) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0306 · `bloqueo`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `pinning` → estado `no_iniciada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:27-05:00 |
| **Por qué** | §3c paso 2, regla 7b: sus dependencias curation_flow y curation_stock quedaron sin transición habilitada. Se suspende APR-032 (pinning → synthesis). ART-050 y ART-053 no cambian: siguen aprobados con sus hashes (regla 7e) |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0307 · `bloqueo`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `synthesis` → estado `no_iniciada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:27-05:00 |
| **Por qué** | §3c paso 2, regla 7b: su dependencia pinning quedó sin transición habilitada y su insumo ART-060 v1.4.0 está en propuesto. Se suspende APR-035 (synthesis → state_calculation) |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0308 · `bloqueo`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `state_calculation` → estado `no_iniciada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:27-05:00 |
| **Por qué** | §3c paso 2, regla 7b: su dependencia synthesis quedó sin transición habilitada y su insumo ART-070 v1.2.0 está en propuesto. No se aprueba ningún artefacto de la etapa mientras dure la suspensión |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0309 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3c de ART-031, ART-032 y ART-033: regenerados con ART-030 v1.2.0 (HF-157; 1.9.27-1.9.28). ART-031: SISBENCuratedEvent y SISBENCurationSpec publican isSISBEN = true y la cuentan en ClavesPublicadas; ART-032: entrada isSISBEN en el fragmento del domain dictionary; ART-033: SISBENCurationProcessorSpec comprueba la bandera, también en el registro ilegible (AUD-CUR3C-05). Fuera de las rutas registradas cambian también MANIFEST.json (a9703e98…) y expected/ (8fb780ac…). Hashes con la receta del orquestador (AUD-CUR3C-04) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:27-05:00 |
| **Por qué** | AJ-004 (INT-083); AUD-CUR3C APROBADO CON OBSERVACIONES (INT-085); AUD-DELTA Curation APROBADO (INT-088) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | ART-031, ART-032, ART-033 |
| **Trazabilidad** | references/03 §3c paso 2 |
| **Corrige** | APR-018, APR-044 |

---

## BIT-0310 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-031 registrado como prevalidado (propuestas/curation/src/main/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:27-05:00 |
| **Por qué** | Generador edf-curation (render_templates.py, 1.9.27-1.9.28) con ART-030 v1.2.0: --solo-verificar OK; isSISBEN = true en los 16 eventos esperados; advertencia HF-119 con la bandera (AUD-CUR3C-03); AUD-CUR3C (INT-085) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | ART-031 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0311 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-032 registrado como prevalidado (propuestas/curation/fragmentos/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:28-05:00 |
| **Por qué** | Generador edf-curation (render_templates.py, 1.9.27-1.9.28) con ART-030 v1.2.0: --solo-verificar OK; isSISBEN = true en los 16 eventos esperados; advertencia HF-119 con la bandera (AUD-CUR3C-03); AUD-CUR3C (INT-085) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | ART-032 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0312 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-033 registrado como prevalidado (propuestas/curation/src/test/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:28-05:00 |
| **Por qué** | Generador edf-curation (render_templates.py, 1.9.27-1.9.28) con ART-030 v1.2.0: --solo-verificar OK; isSISBEN = true en los 16 eventos esperados; advertencia HF-119 con la bandera (AUD-CUR3C-03); AUD-CUR3C (INT-085) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | medio |
| **Artefactos** | ART-033 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0313 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3c de ART-040 (curation_stock): mismo processor que ART-031, regenerado con ART-030 v1.2.0 (isSISBEN); mismo hash que ART-031 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:28-05:00 |
| **Por qué** | ART-040 comparte la ruta y el hash de ART-031 (INT-085) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | — |
| **Artefactos** | ART-040 |
| **Trazabilidad** | references/03 §3c paso 2 |
| **Corrige** | APR-021, APR-045 |

---

## BIT-0314 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-040 registrado como prevalidado (propuestas/curation/src/main/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:28-05:00 |
| **Por qué** | Generador edf-curation: mismo processor que ART-031 (isSISBEN), runMode stock; AUD-CUR3C (INT-085) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | alto |
| **Artefactos** | ART-040 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0315 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3c de ART-061 y ART-062: regenerados con ART-060 v1.4.0 (render_synthesis_colombia.py, 1.9.28). ART-061: domaindictionary.json "version": 1 con 35 entradas {name, fieldType, handler} (LFP explícito, isSISBEN Boolean; HF-154). ART-062: sigue sin líneas activas; cabecera con el insumo v1.4.0 y pendientes [PM] version-gdd-compartido, reglas-consistencia-tipos y nombres que solo difieren en mayúsculas. generacion.json 3d7cf1ee… |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:28-05:00 |
| **Por qué** | AJ-003 (INT-082) y AJ-004 (INT-083); AUD-SYN3C (INT-086); AUD-DELTA Synthesis APROBADO (INT-088) |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | — |
| **Artefactos** | ART-061, ART-062 |
| **Trazabilidad** | references/03 §3c paso 2 |
| **Corrige** | APR-033, APR-042 |

---

## BIT-0316 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-061 registrado como prevalidado (propuestas/synthesis/domaindictionary.json) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:28-05:00 |
| **Por qué** | Generador edf-synthesis (render_synthesis_colombia.py, 1.9.28) con ART-060 v1.4.0: verificar-artefactos-etapa synthesis --modo colombia OK; verificar-claves coherente (cruce del fieldType del GDD generado, AUD-SYN3C-05); AUD-SYN3C (INT-086) |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | alto |
| **Artefactos** | ART-061 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0317 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-062 registrado como prevalidado (propuestas/synthesis/consistency-application-block.sisben.conf) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:28-05:00 |
| **Por qué** | Generador edf-synthesis (render_synthesis_colombia.py, 1.9.28) con ART-060 v1.4.0: 0 líneas activas; verificador synthesis --modo colombia OK; AUD-SYN3C (INT-086) |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | alto |
| **Artefactos** | ART-062 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0318 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-071: ruta y nombre nuevos (HF-156, AJ-004): propuestas/statecalc/statecalc-foundation-sisben.json, ocho entradas DERIVED con description y sin defaultValue (cb9c0f5d…). El archivo aprobado statecalc-foundation-local.json (APR-036, 98c7292d…) se borró de propuestas/statecalc/ en 552a48c; su hash queda en APR-036 y su contenido en git |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:28-05:00 |
| **Por qué** | AJ-004 (INT-083, INT-084); AUD-SC3C (INT-087); AUD-DELTA (INT-088) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | ART-071 |
| **Trazabilidad** | references/03 §3c paso 2 |
| **Corrige** | APR-036 |

---

## BIT-0319 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-071 registrado como prevalidado (propuestas/statecalc/statecalc-foundation-sisben.json) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:28-05:00 |
| **Por qué** | Generador edf-statecalc (render_statecalc_colombia.py --foundation-compartido, 1.9.28) con ART-070 v1.2.0: verificador statecalc --modo colombia ARTEFACTOS OK; idéntico al de 8fee022 tras AUD-DELTA-04/05; generacion.json 1ba01e6a…; AUD-SC3C (INT-087) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | critico |
| **Artefactos** | ART-071 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0320 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-072: ruta y nombre nuevos (HF-156, AJ-004): propuestas/statecalc/statecalc-aggregate-sisben.json, raíz solo calculations, sección sisben con where sobre isSISBEN, groupBy [tipoDocumento, numeroDocumento] y sin plugin (7cdc6e7f…). El archivo aprobado statecalc-calculation-local.json (APR-037, 3faa1747…) se borró de propuestas/statecalc/ en 552a48c (renombrado); su hash queda en APR-037 y su contenido en git |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:28-05:00 |
| **Por qué** | AJ-004 (INT-083, INT-084); AUD-SC3C (INT-087); AUD-DELTA (INT-088) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | ART-072 |
| **Trazabilidad** | references/03 §3c paso 2 |
| **Corrige** | APR-037 |

---

## BIT-0321 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-072 registrado como prevalidado (propuestas/statecalc/statecalc-aggregate-sisben.json) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:28-05:00 |
| **Por qué** | Generador edf-statecalc (render_statecalc_colombia.py --foundation-compartido, 1.9.28) con ART-070 v1.2.0: verificador statecalc --modo colombia ARTEFACTOS OK; idéntico al de 8fee022 tras AUD-DELTA-04/05; AUD-SC3C (INT-087) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | critico |
| **Artefactos** | ART-072 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0322 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-073 (sigue ausente: es la prueba en el fork): ruta propuestas/statecalc/lista-verificacion-fork.md (precondición, 485e353b…) y nombre con los casos del diseño con where: PIN solo SISBEN, PIN mixto con evento de otra fuente más reciente, PIN con dos documentos, PIN sin SISBEN (lista vacía), empate de asOfPeriod y registro con isSISBEN sin documento (llave «nullnull», AUD-DELTA-05). Salen el caso mixto discriminante de recentBy y los seis nulos (RG-019 sin objeto) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:29:28-05:00 |
| **Por qué** | AJ-004 (INT-083, INT-084); AUD-SC3C-10 (INT-087); AUD-DELTA-05 (INT-088) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | ART-073 |
| **Trazabilidad** | R4.1 · prompt 08 |
| **Corrige** | — |

---

## BIT-0323 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-046 (artefacto): Re-aprobación de ART-030 v1.2.0 (references/03 §3c paso 3) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-02T19:32:42-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] AUD-CUR3C APROBADO CON OBSERVACIONES (INT-085) y AUD-DELTA Curation APROBADO (INT-088): frente a v1.1.0 solo cambia parametros.bandera_fuente = isSISBEN [C] (decisión humana del usuario, AJ-004, INT-083; HF-157); campos_curados, catálogo y fixture de entrada iguales; --solo-verificar OK y verificar-claves coherente. Cambia un valor desplegable (el processor publica la clave): §3c, no §3d-bis; la transición acceptance → curation_flow está suspendida (BIT-0303) y se re-aprueba después. N3 por el criterio más alto (06 §2): toca el evento curado que consume el job compartido de Pinning; mismo riesgo que APR-014 (alto). Impacto en otras ingestas: ninguno (clave aditiva de SISBEN); reversión: §3c retirando la bandera. |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | alto |
| **Artefactos** | ART-030 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c |
| **Corrige** | — |

---

## BIT-0324 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-047 (artefacto): Re-aprobación de ART-034 v1.1.4 (references/03 §3c paso 3) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-02T19:32:43-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] AUD-CUR3C-01 (P1) aplicado (ae2ef50): el contrato declara que el evento curado publica la bandera BOOLEAN isSISBEN y que no es clave del matcher de Colombia (pendiente #5 [PM]); AUD-DELTA Curation APROBADO (INT-088); verificar-claves coherente. Va por §3c con ART-030 (misma transición suspendida, BIT-0303). Mismo riesgo que APR-015 y APR-039 (alto): contrato de identidad con el job compartido (06 §2.1). |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | alto |
| **Artefactos** | ART-034 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c |
| **Corrige** | — |

---

## BIT-0325 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-048 (transicion): Re-aprobación de la transición acceptance → curation_flow (references/03 §3c paso 4) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-02T19:32:43-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Checklist reevaluado (prompt 02): c1 cumple (acceptance aprobada, APR-012; no cambió y §3c paso 4 no la repite); c2 con esta aprobación; c3 cumple (ART-030 v1.2.0, APR-046, y ART-034 v1.1.4, APR-047, aprobados); c4 cumple (curation_flow sin preguntas abiertas; PA-019 resuelta por decisión humana; PA-010/015/016 de acceptance no bloqueantes); c5 por §3b: acceptance aprobada con evidencia diferida (RG-014 abierto); c6: impacto en otras ingestas: bandera aditiva de SISBEN en el evento curado; reversión: §3c sobre ART-030 y ART-034; no afectación estática por verificar-claves, dinámica en RG-015 y RG-016. Re-aprueba APR-016 tras la suspensión de BIT-0303. |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | alto |
| **Artefactos** | ART-030, ART-034 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c |
| **Corrige** | — |

---

## BIT-0326 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-049 (artefacto): Nueva aprobación de ART-031, ART-032 y ART-033 regenerados con ART-030 v1.2.0 (§3c) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-02T19:32:43-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] AUD-CUR3C APROBADO CON OBSERVACIONES (INT-085) y AUD-DELTA Curation APROBADO (INT-088): la única diferencia es la bandera isSISBEN = true en cada evento curado, también en el registro vacío de último recurso (ART-031), su entrada en el fragmento del domain dictionary (ART-032) y su comprobación en el Spec, también en el registro ilegible (ART-033, AUD-CUR3C-05); flujo, valores curados, códigos y omisión D-C01 sin cambio. Riesgo por el criterio más alto, como APR-018: ART-031 alto (llave de identidad), ART-032 alto (dictionary compartido), ART-033 medio. Impacto en otras ingestas: solo el dictionary compartido (AUD-CUR3C-03); reversión: retirar los fragmentos aditivos o §3c. |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | alto |
| **Artefactos** | ART-031, ART-032, ART-033 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c |
| **Corrige** | — |

---

## BIT-0327 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-016 (alto, curation_flow): Evidencia diferida de curation_flow: aprobada sin ejecución de pipeline (observada null) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:32:43-05:00 |
| **Por qué** | Re-aprobación de curation_flow por §3c (AJ-004, AUD-CUR3C, INT-085) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0328 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-050 (contexto): Re-aprobación de la etapa curation_flow con evidencia diferida (references/03 §3b, §3d paso 4) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-02T19:32:43-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Curation flow se re-aprueba con evidencia diferida: sin pipeline ni fork. Cumple §3b: ART-030 (APR-046), ART-034 (APR-047) y ART-031..033 (APR-049) aprobados; sin preguntas bloqueantes en curation_flow; AUD-CUR3C sin P0 y con su P1 aplicado (INT-085); AUD-DELTA Curation APROBADO (INT-088). Cambió la salida de la etapa (la bandera isSISBEN, AJ-004), por eso se repite su aprobación (§3d paso 4). Aprueba el Desarrollador con justificación (N3). |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | alto |
| **Artefactos** | ART-030, ART-031, ART-032, ART-033, ART-034 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0329 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-051 (artefacto): Nueva aprobación de ART-040 (processor de ART-031 en runMode stock) por §3c |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-02T19:32:43-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Mismo cambio y mismo dictamen que APR-049 (AUD-CUR3C, INT-085): el processor que entra al Stock compartido publica isSISBEN = true en el mismo flujo, sin ninguna excepción nueva: no cambia nada que afecte a RG-020. Mismo riesgo que APR-021 y APR-045 (alto). N3: job compartido de todas las fuentes de Colombia (06 §2.1). |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | alto |
| **Artefactos** | ART-040 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c |
| **Corrige** | — |

---

## BIT-0330 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-052 (transicion): Re-aprobación de la transición acceptance → curation_stock (references/03 §3c paso 4) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-02T19:32:43-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Checklist reevaluado: c1 cumple (APR-012); c2 con esta aprobación, que por HF-124 rehabilita la arista hacia curation_stock (re-aprueba APR-022 tras BIT-0303); c3 cumple (ART-030 v1.2.0 aprobado, APR-046; ART-040 aprobado, APR-051); c4 cumple (curation_stock sin preguntas; PA-017 resuelta por decisión humana; PA-010/015/016 no bloqueantes); c5 por §3b (RG-014 abierto); c6: impacto en otras ingestas: Stock compartido, riesgo en RG-020; reversión: retirar el bloque y la entrada de lookup de SISBEN del inner; sin elevadores nuevos. |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | alto |
| **Artefactos** | ART-030, ART-040 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c |
| **Corrige** | — |

---

## BIT-0331 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-053 (contexto): Re-aprobación de la etapa curation_stock con evidencia diferida (references/03 §3b, §3d paso 4) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-02T19:32:43-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Curation stock se re-aprueba con evidencia diferida: sin pipeline ni fork. Su único artefacto obligatorio, ART-040, está aprobado (APR-051) con el processor que publica isSISBEN; sin preguntas bloqueantes. Cambió la salida del processor (la bandera), por eso se repite la aprobación de la etapa (§3d paso 4). Como en APR-026, RG-021 y RG-020 son condición de integración, no de aprobación (curation.md §9). Riesgo alto con justificación escrita. |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | alto |
| **Artefactos** | ART-040 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0332 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-054 (transicion): Re-aprobación de la transición curation_flow → pinning (§3c paso 4, regla 7a) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-02T19:32:44-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Checklist reevaluado: c1 cumple (curation_flow APR-050 y curation_stock APR-053, con evidencia diferida); c2 con esta aprobación y la de la otra arista (regla 7a, una por arista, HF-140); c3 cumple (ART-050 aprobado, APR-023/APR-038, sin cambios: hash d5bc1fe0… intacto); c4 cumple (pinning, curation_flow y curation_stock sin preguntas abiertas; PA-009 y PA-017 resueltas); c5 por §3b (RG-016 y RG-021 abiertos); c6: impacto en otras ingestas: job compartido de Pinning de Colombia sin configuración propia de SISBEN; isSISBEN no es clave del matcher (ART-034 v1.1.4, pendiente #5 [PM]); reversión: retirar a SISBEN de la entrada del job; no afectación pendiente en RG-003 y RG-004. Re-aprueba APR-028 tras BIT-0304; la arista curation_stock → pinning es APR-055. |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | ART-050 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c |
| **Corrige** | — |

---

## BIT-0333 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-055 (transicion): Re-aprobación de la transición curation_stock → pinning (§3c paso 4, regla 7a) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-02T19:32:44-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Checklist reevaluado: c1 cumple (curation_flow APR-050 y curation_stock APR-053, con evidencia diferida); c2 con esta aprobación y la de la otra arista (regla 7a, una por arista, HF-140); c3 cumple (ART-050 aprobado, APR-023/APR-038, sin cambios: hash d5bc1fe0… intacto); c4 cumple (pinning, curation_flow y curation_stock sin preguntas abiertas; PA-009 y PA-017 resueltas); c5 por §3b (RG-016 y RG-021 abiertos); c6: impacto en otras ingestas: job compartido de Pinning de Colombia sin configuración propia de SISBEN; isSISBEN no es clave del matcher (ART-034 v1.1.4, pendiente #5 [PM]); reversión: retirar a SISBEN de la entrada del job; no afectación pendiente en RG-003 y RG-004. Re-aprueba APR-027 tras BIT-0305; misma decisión que APR-054 (arista curation_flow → pinning). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | alto |
| **Artefactos** | ART-050 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c |
| **Corrige** | — |

---

## BIT-0334 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-022 (alto, pinning): Evidencia diferida de pinning: SISBEN aprobado en el job compartido de Pinning de Colombia sin ejecución (observada null) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:32:44-05:00 |
| **Por qué** | Re-aprobación de pinning tras §3c en cadena (AJ-004, INT-085) |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0335 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-056 (contexto): Re-aprobación de la etapa pinning con evidencia diferida (references/03 §3b) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-02T19:32:44-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Pinning se re-aprueba con evidencia diferida: sin pipeline ni fork. ART-050 y ART-053 no cambian (hashes intactos, regla 7e: ART-050 d5bc1fe0…; ART-053 e473d34e…, el sha256 de su único archivo, receta de APR-040); sin preguntas bloqueantes en pinning. Se repite la aprobación porque §3c en cadena devolvió la etapa a no_iniciada (BIT-0306), no porque cambie su alcance: SISBEN sigue en el job compartido (PA-002) y isSISBEN no es clave del matcher (ART-034 v1.1.4, AUD-CUR3C-01). Aprueba el Desarrollador con justificación (N3, 06 §4). |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | alto |
| **Artefactos** | ART-050, ART-053 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0336 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-057 (artefacto): Re-aprobación de ART-060 v1.4.0 (references/03 §3c paso 3) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-02T19:32:44-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] AUD-SYN3C APROBADO CON OBSERVACIONES (INT-086; siete P3, AUD-SYN3C-01..05 aplicados en 1.9.28) y AUD-DELTA Synthesis APROBADO (INT-088): GDD versión 1 con {name, fieldType, handler}, handler LFP explícito y sin description (decisión humana AJ-003, INT-082; HF-154) y 35 campos con isSISBEN Boolean LFP (AJ-004, HF-157); el fieldType de cada entrada coincide con el tipo_salida de Curation (verificar-claves, AUD-SYN3C-05). Cambia un valor desplegable (ART-061): §3c, con la transición pinning → synthesis suspendida (BIT-0306) y re-aprobada después. Mismo riesgo que APR-024 y APR-041 (alto); no es crítico. |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | alto |
| **Artefactos** | ART-060 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c |
| **Corrige** | — |

---

## BIT-0337 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-058 (transicion): Re-aprobación de la transición pinning → synthesis (references/03 §3c paso 4) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-02T19:32:44-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Checklist reevaluado: c1 cumple (APR-056); c2 con esta aprobación (re-aprueba APR-032 tras BIT-0306); c3 cumple (ART-060 v1.4.0 aprobado, APR-057); c4 cumple (pinning y synthesis sin preguntas; PA-010/012/013/015/016 no bloqueantes); c5 por §3b (RG-022 abierto); c6: impacto en otras ingestas: Synthesis compartida, SISBEN solo agrega 35 entradas LFP al GDD sin duplicar nombres; reversión: retirar las entradas de SISBEN o §3c; no afectación estática por verificar-claves, dinámica en RG-022 y RG-023. |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | alto |
| **Artefactos** | ART-060 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c |
| **Corrige** | — |

---

## BIT-0338 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-059 (artefacto): Nueva aprobación de ART-061 y ART-062 regenerados con ART-060 v1.4.0 (§3c) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-02T19:32:45-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] AUD-SYN3C APROBADO CON OBSERVACIONES (INT-086) y AUD-DELTA Synthesis APROBADO (INT-088): ART-061 reproduce ART-060 v1.4.0 ("version": 1, 35 entradas {name, fieldType, handler}, LFP explícito, isSISBEN Boolean); verificar-artefactos-etapa synthesis --modo colombia OK; verificar-claves coherente, con el cruce del fieldType del GDD generado (AUD-SYN3C-05); ART-062 sigue sin líneas activas, con los pendientes [PM] nuevos solo en comentarios. Mismo riesgo que APR-033 y APR-042 (alto). N3: GDD y conf compartidos de Colombia. |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | alto |
| **Artefactos** | ART-061, ART-062 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c |
| **Corrige** | — |

---

## BIT-0339 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-023 (alto, synthesis): Evidencia diferida de synthesis: SISBEN aprobado en la Synthesis compartida de Colombia sin ejecución (observada null) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:32:45-05:00 |
| **Por qué** | Re-aprobación de synthesis por §3c (AJ-003, AJ-004; AUD-SYN3C, INT-086) |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0340 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-060 (contexto): Re-aprobación de la etapa synthesis con evidencia diferida (references/03 §3b, §3d paso 4) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-02T19:32:45-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Synthesis se re-aprueba con evidencia diferida: sin pipeline ni fork. Cumple §3b: ART-060 (APR-057), ART-061 y ART-062 (APR-059) aprobados; sin preguntas bloqueantes en synthesis. Cambió el GDD (forma y versión por AJ-003; isSISBEN por AJ-004), por eso se repite la aprobación de la etapa (§3d paso 4). Aprueba el Desarrollador con justificación (N3). |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | alto |
| **Artefactos** | ART-060, ART-061, ART-062 |
| **Trazabilidad** | prompt 03 · R3.2 |
| **Corrige** | — |

---

## BIT-0341 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-061 (artefacto): Re-aprobación de ART-070 v1.2.0 (references/03 §3c paso 3; N4) |
| **Quién** | PO (simulado) · `SIM-PO-01` |
| **Cuándo** | 2026-12-02T19:32:45-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-PO-01] AUD-SC3C APROBADO CON CONDICIONES (INT-087): su P1 AUD-SC3C-01 se cerró al quitar plugin por la decisión humana del 2026-12-03 (INT-084) y AUD-SC3C-02..10 están aplicados; AUD-DELTA APROBADO CON OBSERVACIONES (INT-088): DELTA-02..05 aplicados y DELTA-01 cumplido (PA-019; corrección de PA-006, BIT-0294). El insumo expresa decisiones humanas reales (PA-019, AJ-004): where sobre isSISBEN, groupBy [tipoDocumento, numeroDocumento] en select, aggregate sin domain y sin plugin (orden asOfPeriod); verificador statecalc --modo colombia --foundation-compartido ARTEFACTOS OK; verificar-claves coherente. Insumo crítico: §3c sin excepción (transición synthesis → state_calculation suspendida en BIT-0307 y re-aprobada después). |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | critico |
| **Artefactos** | ART-070 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c · escalamiento N4 (references/03 §6, evento 10) |
| **Corrige** | — |

---

## BIT-0342 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-062 (transicion): Re-aprobación de la transición synthesis → state_calculation (§3c paso 4; N4) |
| **Quién** | PO (simulado) · `SIM-PO-01` |
| **Cuándo** | 2026-12-02T19:32:45-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-PO-01] Checklist reevaluado: c1 cumple (APR-060); c2 con esta aprobación (re-aprueba APR-035 tras BIT-0307); c3 cumple (ART-070 v1.2.0 aprobado, APR-061); c4 cumple (synthesis y state_calculation sin preguntas abiertas; PA-019 resuelta por decisión humana; PA-004 y PA-005 resueltas como decisiones simuladas); c5 por §3b (RG-023 abierto; §3b admite la evidencia diferida de la etapa N y excluye aprobar state_calculation con ella); c6: riesgo crítico, actor PO; impacto en otras ingestas: foundation y calculation compartidos (RG-008); reversión: retirar las entradas de SISBEN; no afectación: ART-073 en el fork. |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | critico |
| **Artefactos** | ART-070 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c · escalamiento N4 (references/03 §6, evento 10) |
| **Corrige** | — |

---

## BIT-0343 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-063 (artefacto): Nueva aprobación de ART-071 statecalc-foundation-sisben.json (§3c; N4) |
| **Quién** | PO (simulado) · `SIM-PO-01` |
| **Cuándo** | 2026-12-02T19:32:45-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-PO-01] AUD-SC3C (INT-087) y AUD-DELTA (INT-088): reproduce ART-070 v1.2.0: ocho DERIVED (tipoDocumento, numeroDocumento y los seis de spec §13; dos con aliases), con description, sin defaultValue ni CALCULATED y con el domain del compartido; isSISBEN no se re-declara (existe en el compartido como BOOLEAN, HF-156); cruce con el foundation compartido de referencia sin choques, tampoco por mayúsculas (HF-159); verificador ARTEFACTOS OK; idéntico byte a byte tras AUD-DELTA-04 y -05. |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | critico |
| **Artefactos** | ART-071 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c · escalamiento N4 (references/03 §6, evento 10) |
| **Corrige** | — |

---

## BIT-0344 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-064 (artefacto): Nueva aprobación de ART-072 statecalc-aggregate-sisben.json (§3c; N4) |
| **Quién** | PO (simulado) · `SIM-PO-01` |
| **Cuándo** | 2026-12-02T19:32:45-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-PO-01] AUD-SC3C (INT-087) y AUD-DELTA (INT-088): reproduce ART-070 v1.2.0: sección sisben MOST_RECENT_VALUE con select de ocho campos, groupBy [tipoDocumento, numeroDocumento], where `return (field.containsKey('isSISBEN') && field.isSISBEN)` (forma exacta de HF-155) y sin plugin (orden asOfPeriod, que el motor pone en todo registro, FoundationStateCalculator.scala:50: sin NPE posible); raíz solo calculations; verificador ARTEFACTOS OK; idéntico byte a byte tras AUD-DELTA-04 y -05. |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | critico |
| **Artefactos** | ART-072 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c · escalamiento N4 (references/03 §6, evento 10) |
| **Corrige** | — |

---

## BIT-0345 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-02T19:32:56-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---

## BIT-0346 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-020: Tipo de documento: la tabla 202_SISBEN_PROCESS_ID_TYPE_HO del ambiente trae la codificación del SISBEN anterior [contenido real retirado del repositorio público, AUD-C5-09], distinta de la de spec §9.4. Reutilizarla tal cual homologaría un registro civil como cédula. ¿Cómo se resuelve? |
| **Quién** | Usuario (humano) |
| **Cuándo** | 2026-12-02T23:30:42-05:00 |
| **Por qué** | Cruce de etapa 0 contra el CSV real (usuario, 2026-12-03; copia de pruebas del innersource); traza AJ-005; HF-167 |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0347 · `pregunta_abierta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-021: Estado y marca: la tabla 203_SISBEN_RECORD_STATUS_AND_MARK_NH del ambiente no tiene los estados 40, 41, 69 y 70 ni la marca 20 de spec §3, y 42, 60 y 61 significan otra cosa. Validar contra ella rechazaría registros válidos según la spec. ¿Cómo se validan ID_ESTADO e ID_MARCA? |
| **Quién** | Usuario (humano) |
| **Cuándo** | 2026-12-02T23:30:42-05:00 |
| **Por qué** | Cruce de etapa 0 contra el CSV real (usuario, 2026-12-03); traza AJ-005; HF-167 |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0348 · `cierre_pregunta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-020 resuelta: None |
| **Quién** | Usuario (humano) |
| **Cuándo** | 2026-12-02T23:30:47-05:00 |
| **Por qué** | Respuesta del aprobador simulado con cita a las fuentes. |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0349 · `cierre_pregunta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-021 resuelta: None |
| **Quién** | Usuario (humano) |
| **Cuándo** | 2026-12-02T23:30:47-05:00 |
| **Por qué** | Respuesta del aprobador simulado con cita a las fuentes. |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0350 · `cierre_pregunta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-020 resuelta: Decisión humana del usuario (PO de la corrida), 2026-12-03: tabla PROPIA de SISBEN IV con la misma cabecera de la 202 (name;code/text;abbreviation;type id homologated;file type;description; llave code/text) y las 9 filas de spec §9.4. Primero se eligió agregar filas SISBEN_IV a la 202; el orquestador corrigió su recomendación al verificar que el SISBEN anterior consulta la 202 solo por code/text y toma la primera coincidencia (IdType.scala:22, SISBENValidator.scala:98; LookupUtil.getLookup devuelve todas las filas): cambiaría según el orden del archivo y aceptaría códigos que hoy rechaza. El usuario eligió entonces la tabla propia. Nombre provisional SISBEN_IV_PROCESS_ID_TYPE_HO [PM] (lo asigna el dueño de catálogos/Collibra); se registra en validation-lookup.conf y en el inner de curation. El SISBEN anterior no cambia. |
| **Quién** | Usuario (humano) |
| **Cuándo** | 2026-12-02T23:52:18-05:00 |
| **Por qué** | Corrección (AUD-C5-01, HC-11): BIT-0348/BIT-0349 quedaron con respuesta None por un defecto de la herramienta de la corrida, y su «Por qué» decía aprobador simulado. La respuesta es la decisión humana del usuario (AskUserQuestion, 2026-12-03), no del aprobador simulado. |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0351 · `cierre_pregunta`

| Campo | Valor |
|-------|-------|
| **Qué** | PA-021 resuelta: Decisión humana del usuario (PO de la corrida), 2026-12-03: ID_ESTADO e ID_MARCA se validan solo con el dominio de spec §3 (ya en el insumo), sin consultar la 203. Desviación declarada de spec §9.6 (D-08); la 203 no se toca. |
| **Quién** | Usuario (humano) |
| **Cuándo** | 2026-12-02T23:52:18-05:00 |
| **Por qué** | Corrección (AUD-C5-01, HC-11): BIT-0348/BIT-0349 quedaron con respuesta None por un defecto de la herramienta de la corrida, y su «Por qué» decía aprobador simulado. La respuesta es la decisión humana del usuario (AskUserQuestion, 2026-12-03), no del aprobador simulado. |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.1 · condición 4 |
| **Corrige** | — |

---

## BIT-0352 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-025 (alto, validation): La tabla propia SISBEN_IV_PROCESS_ID_TYPE_HO (PA-020) no está dada de alta en el ambiente: su nombre es provisional [PM] (lo asigna el dueño de catálogos / Collibra) y su CSV no está en el lookupHome. La registran el bloque de configs/validation-lookup.conf (Validation) y la lista oxygen.lookups del inner de Curation, y homologa standardizedIdType, clave de identidad del job de Pinning. Si falta, Validation no encuentra la tabla y Curation cae sin error a su tabla embebida (AUD-C5-05) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:08-05:00 |
| **Por qué** | Condición de AUD-V5-04 y AUD-C5-06 (auditorias/validation-aj005.md, curation-aj005.md) y decisión humana PA-020 (BIT-0350): la tabla nueva existe solo en la propuesta. Ningún riesgo abierto cubre los catálogos del ambiente: se abre uno nuevo |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0353 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-026 (alto, synthesis): La entrega de Synthesis y State Calculation depende del destino contra el que se generó: Synthesis omite 5 entradas del GDD (standardizedIdType, standardizedIdNumber, standardizedIdName, subscriberBlockStatus, isSISBEN) porque existen iguales en el GDD de la copia del Docker (sha256 37f8dfa7…), y State Calculation no re-declara isSISBEN porque existe en el foundation compartido de esa copia (6c8bfb51…). Si el destino real (fork de Bitbucket u otra versión de la rama) no las tiene iguales, Synthesis no las copia, el where descarta todos los registros y cada PIN recibe "sisben": [] sin aviso (AUD-SS5-02) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:08-05:00 |
| **Por qué** | Condición de AUD-SS5-02 (auditorias/synthesis-statecalc-aj005.md): las omisiones se decidieron contra una copia concreta. RG-008 trata de nombres que chocan, no de entradas omitidas que falten: se abre uno nuevo y se cita desde RG-023 |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0354 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-027 (medio, validation): Las pruebas Scala generadas serían las primeras de la rama de Validation (no tiene src/test/): pom.xml compila las pruebas (testCompile) aunque build_validation.sh use -DskipTests, y usan scalatestplus-junit 1.0.0-M2 con scalatest 3.2.15, una combinación que la rama nunca compiló. Un error de compilación rompería el JAR de Validation de todas las fuentes (AUD-V5-12) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:08-05:00 |
| **Por qué** | AUD-V5-12 (P3, auditorias/validation-aj005.md) y condición de AUD-C5 (compilar contra la rama, curation-aj005.md §1 punto 4). RG-020 trata una excepción en tiempo de ejecución del Stock compartido, no el build: se abre uno nuevo |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | medio |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0355 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3c de ART-010 (v1.2.0 → v1.3.0, sha256:284a42f1…): motor colombia-java17 con paquete propio sisbeniv y clases SisbenIv (HF-160..166); D-06 columnas reales de los catálogos (HF-161, HF-167); D-07 regla prefijo_de_codigo para RV-SIS-03 (HF-168); D-08 ID_ESTADO e ID_MARCA solo con el dominio de spec §3 (PA-021); D-09 tabla propia SISBEN_IV_PROCESS_ID_TYPE_HO [PM] con la cabecera de la 202 y las filas de spec §9.4 (PA-020); contenido_para_ambiente de la tabla nueva (HF-172); fixture con los tipos 5 y 8 (AUD-V5-08). Cambian valores desplegables (HOCON, clases, catálogos): §3c. ART-010 vuelve a propuesto; el hash aprobado (541b1a70…) queda en APR-005 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:31-05:00 |
| **Por qué** | AJ-005: decisiones humanas PA-020 y PA-021 (BIT-0350, BIT-0351) y cruce de catálogos con el CSV real; AUD-V5 APROBADO CON CONDICIONES (auditorias/validation-aj005.md), AUD-V5-02 (§3c sin registrar) |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-010 |
| **Trazabilidad** | references/03 §3c paso 1 |
| **Corrige** | APR-005 |

---

## BIT-0356 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión de ART-020 (v1.1.0 → v1.2.0, sha256:dcaad746…): solo agrega el bloque motor (perfil colombia-java17, HF-169) para que el generador escriba entrega/ hacia configs-colombia/acceptance-application.conf. Ninguna regla, condición, umbral ni expresión cambia; ART-021 y ART-022 regenerados son idénticos byte a byte. Dictamen del Orquestador: NO aplica §3d-bis; va por §3c (falla (a)-(c): motor no es prueba, comentario, cita ni metadato inerte, produce un desplegable nuevo, entrega/, y fija un destino que crea la lista fileConditions en un archivo que no la tenía; además la cadena desde Validation ya suspende validation → acceptance). ART-020 vuelve a propuesto; el hash aprobado (cdba97f1…) queda en APR-009 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:31-05:00 |
| **Por qué** | AJ-005, HF-169 (framework 1.10.2); el insumo se declaraba «§3d-bis candidata» y el Orquestador dictamina §3c (references/03 §3d-bis (a)-(c)) |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | ART-020 |
| **Trazabilidad** | references/03 §3c paso 1; §3d-bis |
| **Corrige** | APR-009 |

---

## BIT-0357 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3c de ART-030 (v1.2.0 → v1.3.0, sha256:5d9ef979…): motor colombia-java17, paquete propio sisbeniv (SisbenIvCurationProcessor y eventos sisbeniv), contrato_entrada derivado del insumo de Validation (HF-162), nombres_comunes con 3 desviaciones de spec §10.1 (HF-164); D-C02 homologación con la tabla propia SISBEN_IV_PROCESS_ID_TYPE_HO y columnas reales code/text → type id homologated (PA-020, HF-167); filas del catálogo iguales a las de Validation (HF-172); referencias de AUD-C5-07. Los valores curados y el fixture no cambian (expected/ idéntico). Cambian clases, paquetes y la configuración desplegable: §3c. ART-030 vuelve a propuesto; el hash aprobado (758beb6d…) queda en APR-046 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:32-05:00 |
| **Por qué** | AJ-005 (PA-020, BIT-0350); AUD-C5 APROBADO CON CONDICIONES (auditorias/curation-aj005.md), AUD-C5-02 |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | ART-030 |
| **Trazabilidad** | references/03 §3c paso 1 |
| **Corrige** | APR-046 |

---

## BIT-0358 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3d de ART-034 (1.1.4 → 1.1.5, sha256:30df0df1…): solo texto. La homologación de standardizedIdType se describe con la tabla propia SISBEN_IV_PROCESS_ID_TYPE_HO y sus columnas reales (code/text → type id homologated; PA-020) y la fuente pasa a source-spec-curation.yaml v1.3.0. Mismos valores homologados (spec §9.4): ninguna clave, tipo, normalización ni fila de §1 cambia. Sigue aprobado con el hash anterior (31ae7fa7…, APR-047) hasta su nueva aprobación (references/03 §3d paso 1) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:32-05:00 |
| **Por qué** | AUD-C5-07 (e) (auditorias/curation-aj005.md); AJ-005, PA-020 |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | ART-034 |
| **Trazabilidad** | references/03 §3d paso 1 |
| **Corrige** | APR-047 |

---

## BIT-0359 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3c de ART-060 (v1.4.0 → v1.5.0, sha256:62ec495a…): motor colombia-java17 y gdd_destino = configs-colombia/colombia-domain-dictionary-inner.json con domain creditBureau (antes sisben [P], queda [S]); advertenciasCuracion pasa a fieldType Complex (HF-163); el generador omite las 5 entradas que ya existen iguales en el GDD destino (ART-061 pasa de 35 a 30) y escribe entrega.json con requiere_existentes (HF-174); textos de AUD-SS5-05. Cambian valores desplegables (domain, fieldType, número de entradas): §3c. ART-060 vuelve a propuesto; el hash aprobado (696654fd…) queda en APR-057 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:32-05:00 |
| **Por qué** | AJ-005 (HF-163); AUD-SS5 Synthesis APROBADO CON CONDICIONES (auditorias/synthesis-statecalc-aj005.md), AUD-SS5-03 |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | — |
| **Artefactos** | ART-060 |
| **Trazabilidad** | references/03 §3c paso 1 |
| **Corrige** | APR-057 |

---

## BIT-0360 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3c de ART-070 (v1.2.0 → v1.3.0, sha256:93aad54d…): solo agrega motor (perfil colombia-java17) para que el generador escriba entrega.json (campos del foundation hacia statecalcAlpha-js-foundation-stage.json con requiere_existentes isSISBEN, aggregate a configs-colombia/ y la cadena después de statecalc-aggregate-muric.json; HF-174, HF-175). Ningún campo, sección, where, groupBy ni select cambia; ART-071 y ART-072 regenerados son idénticos. Insumo crítico: §3c sin excepción (references/03 §3d-bis, último párrafo). ART-070 vuelve a propuesto; el hash aprobado (2342bc79…) queda en APR-061 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:32-05:00 |
| **Por qué** | AJ-005 (HF-163); AUD-SS5 State Calculation APROBADO CON OBSERVACIONES (auditorias/synthesis-statecalc-aj005.md), AUD-SS5-03 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | ART-070 |
| **Trazabilidad** | references/03 §3c paso 1 |
| **Corrige** | APR-061 |

---

## BIT-0361 · `bloqueo`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `analisis` → estado `aprobada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:42-05:00 |
| **Por qué** | §3c paso 2 (regla 7b, condición 3): ART-010 v1.3.0, insumo de validation, volvió a propuesto (BIT-0355). Se suspende APR-006 (analisis → validation). La etapa analisis no cambió y sigue aprobada (APR-002) |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0362 · `bloqueo`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `validation` → estado `no_iniciada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:42-05:00 |
| **Por qué** | §3c paso 2, regla 7b: su dependencia analisis quedó sin transición habilitada y su insumo ART-010 está en propuesto. Se suspende APR-010 (validation → acceptance). Ningún artefacto de validation se aprueba durante la suspensión; ART-011..015 se regeneraron con ART-010 v1.3.0 (rutas sisbeniv) y la etapa se vuelve a aprobar (APR-008 queda como histórica) |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0363 · `bloqueo`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `acceptance` → estado `no_iniciada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:42-05:00 |
| **Por qué** | §3c paso 2, regla 7b: su dependencia validation quedó sin transición habilitada y su insumo ART-020 v1.2.0 está en propuesto (BIT-0356). transicion_habilitada es por etapa (HF-124): se suspenden APR-048 (acceptance → curation_flow) y APR-052 (acceptance → curation_stock). La etapa se vuelve a aprobar (APR-012 queda como histórica) |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0364 · `bloqueo`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `curation_flow` → estado `no_iniciada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:42-05:00 |
| **Por qué** | §3c paso 2, regla 7b: su dependencia acceptance quedó sin transición habilitada y su insumo ART-030 v1.3.0 está en propuesto (BIT-0357). Se suspende APR-054 (curation_flow → pinning). La etapa se vuelve a aprobar (APR-050 queda como histórica) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0365 · `bloqueo`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `curation_stock` → estado `no_iniciada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:42-05:00 |
| **Por qué** | §3c paso 2, regla 7b: su dependencia acceptance quedó sin transición habilitada (HF-124). Se suspende APR-055 (curation_stock → pinning). ART-040 es el processor de ART-031 regenerado (sisbeniv): la etapa se vuelve a aprobar (APR-053 queda como histórica) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0366 · `bloqueo`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `pinning` → estado `no_iniciada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:43-05:00 |
| **Por qué** | §3c paso 2, regla 7b: sus dependencias curation_flow y curation_stock quedaron sin transición habilitada. Se suspende APR-058 (pinning → synthesis). ART-050 y ART-053 no cambian (AJ-005 no los toca): siguen aprobados con sus hashes (regla 7e) |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0367 · `bloqueo`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `synthesis` → estado `no_iniciada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:43-05:00 |
| **Por qué** | §3c paso 2, regla 7b: su dependencia pinning quedó sin transición habilitada y su insumo ART-060 v1.5.0 está en propuesto (BIT-0359). Se suspende APR-062 (synthesis → state_calculation) |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0368 · `bloqueo`

| Campo | Valor |
|-------|-------|
| **Qué** | Etapa `state_calculation` → estado `no_iniciada` · transicion_habilitada=False |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:43-05:00 |
| **Por qué** | §3c paso 2, regla 7b: su dependencia synthesis quedó sin transición habilitada y su insumo ART-070 v1.3.0 está en propuesto (BIT-0360). No se aprueba ningún artefacto de la etapa mientras dure la suspensión |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R3.2 · prompt 02 |
| **Corrige** | — |

---

## BIT-0369 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3c de ART-011..015: regenerados con ART-010 v1.3.0 (framework 1.10.1-1.10.3) en el paquete propio sisbeniv con clases SisbenIv* (el SISBEN existente de la rama convive). Rutas más precisas, porque propuestas/validation/ ahora también contiene entrega/ (ART-016 nuevo): ART-011 → propuestas/validation/src/main/ (SisbenIvValidationProcessor, SisbenIvSpec, SisbenIvValidatedEvent, SisbenIvFileMetadata); ART-012 → src/main/…/sisbeniv/common/ (FieldSpec, FieldValidators con prefijo_de_codigo, HF-168); ART-013 → src/test/ (SisbenIvValidationProcessorSpec, FieldValidatorsSpec, fixture con tipos 5 y 8, catálogos sintéticos con columnas reales y SISBEN_IV_PROCESS_ID_TYPE_HO.csv); ART-014 → validation-configs-sisbeniv.conf y lookups-sisbeniv.conf (referencia; se integra con entrega/, HF-163); ART-015 manifest.json (cubre también docs/codigos-error-sisbeniv.csv por sha256). Los hashes aprobados (ART-011..013 e06dcdd4… sobre la carpeta completa, ART-014 189a7f05…, ART-015 8b199c6f…) quedan en APR-007 y APR-043 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:58-05:00 |
| **Por qué** | AJ-005 (PA-020, PA-021; HF-160..168, HF-172); AUD-V5 (auditorias/validation-aj005.md); AUD-V5-02 |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-011, ART-012, ART-013, ART-014, ART-015 |
| **Trazabilidad** | references/03 §3c paso 2 |
| **Corrige** | APR-007, APR-043 |

---

## BIT-0370 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-011 registrado como prevalidado (propuestas/validation/src/main/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:58-05:00 |
| **Por qué** | Generador edf-validation (render_templates.py, 1.10.3) con ART-010 v1.3.0: --solo-verificar OK; regeneración en el scratchpad idéntica byte a byte a propuestas/validation/ (orquestador, 2026-12-03); verificar-inventario-integracion OK (HF-165, HF-167); AUD-V5 APROBADO CON CONDICIONES (auditorias/validation-aj005.md) |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | medio |
| **Artefactos** | ART-011 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0371 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-012 registrado como prevalidado (propuestas/validation/src/main/scala/com/experian/edf/oxygen/validation/source/sisbeniv/common/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:58-05:00 |
| **Por qué** | Generador edf-validation (render_templates.py, 1.10.3) con ART-010 v1.3.0: --solo-verificar OK; regeneración en el scratchpad idéntica byte a byte a propuestas/validation/ (orquestador, 2026-12-03); verificar-inventario-integracion OK (HF-165, HF-167); AUD-V5 APROBADO CON CONDICIONES (auditorias/validation-aj005.md) |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | medio |
| **Artefactos** | ART-012 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0372 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-013 registrado como prevalidado (propuestas/validation/src/test/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:59-05:00 |
| **Por qué** | Generador edf-validation (render_templates.py, 1.10.3) con ART-010 v1.3.0: --solo-verificar OK; regeneración en el scratchpad idéntica byte a byte a propuestas/validation/ (orquestador, 2026-12-03); verificar-inventario-integracion OK (HF-165, HF-167); AUD-V5 APROBADO CON CONDICIONES (auditorias/validation-aj005.md) |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | medio |
| **Artefactos** | ART-013 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0373 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-014 registrado como prevalidado (propuestas/validation/env/application-conf/innersource/propuesta/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:59-05:00 |
| **Por qué** | Generador edf-validation (render_templates.py, 1.10.3) con ART-010 v1.3.0: --solo-verificar OK; regeneración en el scratchpad idéntica byte a byte a propuestas/validation/ (orquestador, 2026-12-03); verificar-inventario-integracion OK (HF-165, HF-167); AUD-V5 APROBADO CON CONDICIONES (auditorias/validation-aj005.md) |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | medio |
| **Artefactos** | ART-014 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0374 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-015 registrado como prevalidado (propuestas/validation/manifest.json) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:59-05:00 |
| **Por qué** | Generador edf-validation (render_templates.py, 1.10.3) con ART-010 v1.3.0: --solo-verificar OK; regeneración en el scratchpad idéntica byte a byte a propuestas/validation/ (orquestador, 2026-12-03); verificar-inventario-integracion OK (HF-165, HF-167); AUD-V5 APROBADO CON CONDICIONES (auditorias/validation-aj005.md) |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | medio |
| **Artefactos** | ART-015 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0375 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-016 registrado como prevalidado (propuestas/validation/entrega/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:08:59-05:00 |
| **Por qué** | Generador edf-validation (render_templates.py, 1.10.3) con ART-010 v1.3.0: --solo-verificar OK; regeneración en el scratchpad idéntica byte a byte a propuestas/validation/ (orquestador, 2026-12-03); verificar-inventario-integracion OK (HF-165, HF-167); AUD-V5 APROBADO CON CONDICIONES (auditorias/validation-aj005.md) |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | medio |
| **Artefactos** | ART-016 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0376 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3c de ART-021..023: regenerados con ART-020 v1.2.0, idénticos byte a byte a los aprobados (ART-021 b06b642c… y ART-022 50f964b8…, mismos sha256; ART-023 sin commits en src/test/ desde APR-017). ART-023 se registra ahora con la receta única del orquestador sobre la carpeta (--hash-de, AUD-CUR3C-04): 6c0613db…; el 11776824… de APR-017 se calculó con otra receta y no se compara con este. La única novedad es entrega/ (ART-024 nuevo, HF-169). Quedan prevalidados hasta su nueva aprobación (§3c paso 2: ningún artefacto de la etapa queda aprobado con el insumo anterior) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:08-05:00 |
| **Por qué** | AJ-005, HF-169 (framework 1.10.2); dictamen §3c de ART-020 (BIT-0356) |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | — |
| **Artefactos** | ART-021, ART-022, ART-023 |
| **Trazabilidad** | references/03 §3c paso 2 |
| **Corrige** | APR-011, APR-017 |

---

## BIT-0377 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-021 registrado como prevalidado (propuestas/acceptance/hocon/sisben-acc-tpl-01-acceptance-block.conf) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:08-05:00 |
| **Por qué** | Generador edf-acceptance (render_templates.py, 1.10.2-1.10.3) con ART-020 v1.2.0: regeneración en el scratchpad idéntica byte a byte a propuestas/acceptance/ (orquestador, 2026-12-03); hocon/ y src/test/ iguales a los aprobados (ART-021 b06b642c…, ART-022 50f964b8…; src/test/ sin cambios desde APR-017); solo se agrega entrega/ (HF-169) |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | medio |
| **Artefactos** | ART-021 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0378 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-022 registrado como prevalidado (propuestas/acceptance/hocon/sisben-acc-tpl-02-file-conditions.conf) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:08-05:00 |
| **Por qué** | Generador edf-acceptance (render_templates.py, 1.10.2-1.10.3) con ART-020 v1.2.0: regeneración en el scratchpad idéntica byte a byte a propuestas/acceptance/ (orquestador, 2026-12-03); hocon/ y src/test/ iguales a los aprobados (ART-021 b06b642c…, ART-022 50f964b8…; src/test/ sin cambios desde APR-017); solo se agrega entrega/ (HF-169) |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | medio |
| **Artefactos** | ART-022 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0379 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-023 registrado como prevalidado (propuestas/acceptance/src/test/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:08-05:00 |
| **Por qué** | Generador edf-acceptance (render_templates.py, 1.10.2-1.10.3) con ART-020 v1.2.0: regeneración en el scratchpad idéntica byte a byte a propuestas/acceptance/ (orquestador, 2026-12-03); hocon/ y src/test/ iguales a los aprobados (ART-021 b06b642c…, ART-022 50f964b8…; src/test/ sin cambios desde APR-017); solo se agrega entrega/ (HF-169) |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | medio |
| **Artefactos** | ART-023 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0380 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-024 registrado como prevalidado (propuestas/acceptance/entrega/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:08-05:00 |
| **Por qué** | Generador edf-acceptance (render_templates.py, 1.10.2-1.10.3) con ART-020 v1.2.0: regeneración en el scratchpad idéntica byte a byte a propuestas/acceptance/ (orquestador, 2026-12-03); hocon/ y src/test/ iguales a los aprobados (ART-021 b06b642c…, ART-022 50f964b8…; src/test/ sin cambios desde APR-017); solo se agrega entrega/ (HF-169) |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | medio |
| **Artefactos** | ART-024 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0381 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3c de ART-031..033: regenerados con ART-030 v1.3.0 en el paquete propio sisbeniv. ART-031 (src/main/): SisbenIvCurationProcessor (curation.extension.processor.sisbeniv) y SisbenIvCuratedEvent, SisbenIvAcceptedRecord, SisbenIvCurationSpec (curation.common.event.sisbeniv), clases base e imports de la rama, constante EVENT_TYPE.SISBEN, homologación por SISBEN_IV_PROCESS_ID_TYPE_HO (code/text → type id homologated) y sobrescrituras de HF-170; ART-032 (fragmentos/): referencia con perfil (HF-171), *.sisbeniv.*; ART-033 (src/test/): SisbenIvCurationProcessorSpec, TransformacionesSpec y lookups/SISBEN_IV_PROCESS_ID_TYPE_HO.csv igual al de Validation (HF-172). Valores curados sin cambio. Los hashes aprobados (c410bc15…, e2a5b7c8…, 5948c261…) quedan en APR-049 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:22-05:00 |
| **Por qué** | AJ-005 (PA-020; HF-160..167, HF-170..172); AUD-C5 (auditorias/curation-aj005.md), AUD-C5-02 |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | — |
| **Artefactos** | ART-031, ART-032, ART-033 |
| **Trazabilidad** | references/03 §3c paso 2 |
| **Corrige** | APR-049 |

---

## BIT-0382 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-031 registrado como prevalidado (propuestas/curation/src/main/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:22-05:00 |
| **Por qué** | Generador edf-curation (render_templates.py, 1.10.1-1.10.3) con ART-030 v1.3.0: regeneración en el scratchpad idéntica byte a byte a propuestas/curation/ (orquestador, 2026-12-03); 16 eventos esperados idénticos a los de v1.2.0 (expected/ sin cambio); HF-170 (readAcceptedEvent y curationService sobrescritos), HF-171 (fragmentos/ como referencia), HF-172 (CSV de la tabla nueva en entrega/); AUD-C5 APROBADO CON CONDICIONES (auditorias/curation-aj005.md) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | ART-031 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0383 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-032 registrado como prevalidado (propuestas/curation/fragmentos/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:22-05:00 |
| **Por qué** | Generador edf-curation (render_templates.py, 1.10.1-1.10.3) con ART-030 v1.3.0: regeneración en el scratchpad idéntica byte a byte a propuestas/curation/ (orquestador, 2026-12-03); 16 eventos esperados idénticos a los de v1.2.0 (expected/ sin cambio); HF-170 (readAcceptedEvent y curationService sobrescritos), HF-171 (fragmentos/ como referencia), HF-172 (CSV de la tabla nueva en entrega/); AUD-C5 APROBADO CON CONDICIONES (auditorias/curation-aj005.md) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | ART-032 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0384 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-033 registrado como prevalidado (propuestas/curation/src/test/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:23-05:00 |
| **Por qué** | Generador edf-curation (render_templates.py, 1.10.1-1.10.3) con ART-030 v1.3.0: regeneración en el scratchpad idéntica byte a byte a propuestas/curation/ (orquestador, 2026-12-03); 16 eventos esperados idénticos a los de v1.2.0 (expected/ sin cambio); HF-170 (readAcceptedEvent y curationService sobrescritos), HF-171 (fragmentos/ como referencia), HF-172 (CSV de la tabla nueva en entrega/); AUD-C5 APROBADO CON CONDICIONES (auditorias/curation-aj005.md) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | medio |
| **Artefactos** | ART-033 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0385 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-035 registrado como prevalidado (propuestas/curation/entrega/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:23-05:00 |
| **Por qué** | Generador edf-curation (render_templates.py, 1.10.1-1.10.3) con ART-030 v1.3.0: regeneración en el scratchpad idéntica byte a byte a propuestas/curation/ (orquestador, 2026-12-03); 16 eventos esperados idénticos a los de v1.2.0 (expected/ sin cambio); HF-170 (readAcceptedEvent y curationService sobrescritos), HF-171 (fragmentos/ como referencia), HF-172 (CSV de la tabla nueva en entrega/); AUD-C5 APROBADO CON CONDICIONES (auditorias/curation-aj005.md) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | ART-035 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0386 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3c de ART-040 (curation_stock): mismo processor que ART-031, regenerado con ART-030 v1.3.0 en el paquete sisbeniv; misma ruta y mismo hash que ART-031. El hash aprobado (c410bc15…) queda en APR-051 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:23-05:00 |
| **Por qué** | ART-040 comparte la ruta y el hash de ART-031; AUD-C5 (auditorias/curation-aj005.md) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | — |
| **Artefactos** | ART-040 |
| **Trazabilidad** | references/03 §3c paso 2 |
| **Corrige** | APR-051 |

---

## BIT-0387 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-040 registrado como prevalidado (propuestas/curation/src/main/) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:23-05:00 |
| **Por qué** | Generador edf-curation: mismo processor que ART-031 (sisbeniv), runMode stock; AUD-C5 (auditorias/curation-aj005.md) |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | alto |
| **Artefactos** | ART-040 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0388 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3c de ART-061 y ART-062: regenerados con ART-060 v1.5.0 contra el GDD destino del Docker. ART-061: domaindictionary.json "version": 1, domain creditBureau, 30 entradas {name, fieldType, handler}; se omiten 5 que existen iguales en el GDD destino (standardizedIdType, standardizedIdNumber, standardizedIdName, subscriberBlockStatus, isSISBEN; generacion.json omitidos_por_existir, gdd_destino_sha256, HF-174); advertenciasCuracion Complex. ART-062: sigue sin líneas activas; cabecera con «sus 30 entradas» y los VERIFICAR del GDD destino. Los hashes aprobados (27fd6777…, 7c11d5b4…) quedan en APR-059. Después de AUD-SS5 cambió ART-062 (c5eff9e7… → 2e4a1e62…) y entrega.json (91584764… → d49e6799…) por HF-173/HF-174 (1.10.3, dba817b): son las correcciones de AUD-SS5-01 y -02 |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:41-05:00 |
| **Por qué** | AJ-005 (HF-163); AUD-SS5 (auditorias/synthesis-statecalc-aj005.md), AUD-SS5-03 |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | — |
| **Artefactos** | ART-061, ART-062 |
| **Trazabilidad** | references/03 §3c paso 2 |
| **Corrige** | APR-059 |

---

## BIT-0389 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-061 registrado como prevalidado (propuestas/synthesis/domaindictionary.json) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:41-05:00 |
| **Por qué** | Generador edf-synthesis (render_synthesis_colombia.py, 1.10.3) con ART-060 v1.5.0 y --gdd-destino (GDD del Docker, sha256 37f8dfa7…): verificar-artefactos-etapa synthesis --modo colombia ARTEFACTOS OK; verificar-claves --dir insumos «claves coherentes» (HF-173, lee omitidos_por_existir); AUD-SS5 Synthesis APROBADO CON CONDICIONES (auditorias/synthesis-statecalc-aj005.md) |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | alto |
| **Artefactos** | ART-061 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0390 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-062 registrado como prevalidado (propuestas/synthesis/consistency-application-block.sisben.conf) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:41-05:00 |
| **Por qué** | Generador edf-synthesis (render_synthesis_colombia.py, 1.10.3) con ART-060 v1.5.0 y --gdd-destino (GDD del Docker, sha256 37f8dfa7…): verificar-artefactos-etapa synthesis --modo colombia ARTEFACTOS OK; verificar-claves --dir insumos «claves coherentes» (HF-173, lee omitidos_por_existir); AUD-SS5 Synthesis APROBADO CON CONDICIONES (auditorias/synthesis-statecalc-aj005.md) |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | alto |
| **Artefactos** | ART-062 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0391 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-063 registrado como prevalidado (propuestas/synthesis/entrega.json) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:41-05:00 |
| **Por qué** | Generador edf-synthesis (render_synthesis_colombia.py, 1.10.3) con ART-060 v1.5.0 y --gdd-destino (GDD del Docker, sha256 37f8dfa7…): verificar-artefactos-etapa synthesis --modo colombia ARTEFACTOS OK; verificar-claves --dir insumos «claves coherentes» (HF-173, lee omitidos_por_existir); AUD-SS5 Synthesis APROBADO CON CONDICIONES (auditorias/synthesis-statecalc-aj005.md) |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | alto |
| **Artefactos** | ART-063 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0392 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Revisión §3c de ART-071 y ART-072: regenerados con ART-070 v1.3.0, idénticos byte a byte a los aprobados (cb9c0f5d…, 7cdc6e7f…). Quedan prevalidados hasta su nueva aprobación por el PO simulado (§3c paso 2; N4). La única novedad es entrega.json (ART-074 nuevo): ffe3ba569… auditado (AUD-SS5) → 19ac5a82… con requiere_existentes isSISBEN BOOLEAN (HF-174), aliases y comparar_si_existe type (HF-175), correcciones de AUD-SS5-02 y AUD-SS5-07. ART-073 sigue ausente (prueba en el fork); su precondición lista-verificacion-fork.md se actualizó con lo confirmado en el Docker (AUD-SS5-06: Graal.js, isSISBEN en el GDD, aliasEnabled y domain [C] en el Docker, [PM] en el fork) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:41-05:00 |
| **Por qué** | AJ-005 (HF-163); AUD-SS5 (auditorias/synthesis-statecalc-aj005.md), AUD-SS5-03 y AUD-SS5-06 |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | ART-071, ART-072, ART-073 |
| **Trazabilidad** | references/03 §3c paso 2 |
| **Corrige** | APR-063, APR-064 |

---

## BIT-0393 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-071 registrado como prevalidado (propuestas/statecalc/statecalc-foundation-sisben.json) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:41-05:00 |
| **Por qué** | Generador edf-statecalc (render_statecalc_colombia.py --foundation-compartido, 1.10.3) con ART-070 v1.3.0: ART-071 y ART-072 idénticos byte a byte a los aprobados (APR-063, APR-064); verificador statecalc --modo colombia con el foundation y los 22 aggregates del Docker ARTEFACTOS OK (AUD-SS5 §3.1); AUD-SS5 State Calculation APROBADO CON OBSERVACIONES (auditorias/synthesis-statecalc-aj005.md) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | critico |
| **Artefactos** | ART-071 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0394 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-072 registrado como prevalidado (propuestas/statecalc/statecalc-aggregate-sisben.json) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:42-05:00 |
| **Por qué** | Generador edf-statecalc (render_statecalc_colombia.py --foundation-compartido, 1.10.3) con ART-070 v1.3.0: ART-071 y ART-072 idénticos byte a byte a los aprobados (APR-063, APR-064); verificador statecalc --modo colombia con el foundation y los 22 aggregates del Docker ARTEFACTOS OK (AUD-SS5 §3.1); AUD-SS5 State Calculation APROBADO CON OBSERVACIONES (auditorias/synthesis-statecalc-aj005.md) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | critico |
| **Artefactos** | ART-072 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0395 · `propuesta`

| Campo | Valor |
|-------|-------|
| **Qué** | ART-074 registrado como prevalidado (propuestas/statecalc/entrega.json) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:42-05:00 |
| **Por qué** | Generador edf-statecalc (render_statecalc_colombia.py --foundation-compartido, 1.10.3) con ART-070 v1.3.0: ART-071 y ART-072 idénticos byte a byte a los aprobados (APR-063, APR-064); verificador statecalc --modo colombia con el foundation y los 22 aggregates del Docker ARTEFACTOS OK (AUD-SS5 §3.1); AUD-SS5 State Calculation APROBADO CON OBSERVACIONES (auditorias/synthesis-statecalc-aj005.md) |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | critico |
| **Artefactos** | ART-074 |
| **Trazabilidad** | prompt 08 · paso 6 |
| **Corrige** | — |

---

## BIT-0396 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | Errata de BIT-0392: el sha256 auditado de propuestas/statecalc/entrega.json es ff3ba569… (auditorias/synthesis-statecalc-aj005.md §1), no «ffe3ba569…». El resto del evento no cambia |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:09:47-05:00 |
| **Por qué** | La bitácora es de solo anexar: el error de transcripción se corrige con un evento nuevo |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | ART-074 |
| **Trazabilidad** | — |
| **Corrige** | BIT-0392 |

---

## BIT-0397 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-065 (artefacto): Re-aprobación de ART-010 v1.3.0 (references/03 §3c paso 3) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:09:58-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] AUD-V5 APROBADO CON CONDICIONES (auditorias/validation-aj005.md): D-06..D-09 se sostienen y RV-SIS-03 con prefijo_de_codigo es equivalente (§3.1). Condiciones cumplidas antes de este registro: AUD-V5-01 (P1) con PA-020 y PA-021 cerradas con la decisión humana del usuario (BIT-0350, BIT-0351; HC-11); AUD-V5-02 con el §3c de BIT-0355; AUD-V5-03 con la regla 7h (1.10.3, HF-175); AUD-V5-04 con el CSV de la tabla nueva en entrega/ (HF-172); AUD-V5-05..08 aplicados en el insumo (cita de D-07, cabeceras con [PM], marcas de la cabecera, tipos 5 y 8 en el fixture). Qué cambió: paquete sisbeniv, columnas reales, tabla propia, dominio sin la 203. Regla: HF-160..168 y decisiones humanas PA-020/PA-021. Alternativa descartada por el usuario: agregar filas SISBEN_IV a la 202 (el SISBEN anterior la consulta solo por code/text y toma la primera coincidencia). Qué se rompe si está mal: rechazos de Validation (ERR_004/006/021/023/028) o homologación equivocada; prueba asociada: SisbenIvValidationProcessorSpec y FieldValidatorsSpec con el fixture (ART-013). Mismo riesgo que APR-003 y APR-005 (medio, N2: catálogo propio nuevo). |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | medio |
| **Artefactos** | ART-010 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c paso 3 |
| **Corrige** | — |

---

## BIT-0398 · `correccion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-065, condición 1: el sha256 de ART-010 v1.3.0 se había transcrito mal (solo los 16 primeros caracteres eran correctos); el valor es sha256:284a42f1bf2970825fdc618e8a9378f004ef197c03411e001b182c347acc2017, el mismo que registra ART-010 con --hash-de. Se corrigió en estado-ingesta.json a mano: orquestador_e2e.py no tiene subcomando para editar las condiciones de una aprobación ya registrada |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:10:10-05:00 |
| **Por qué** | Error de transcripción del orquestador al redactar la condición; la decisión de APR-065 no cambia |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | — |
| **Artefactos** | ART-010 |
| **Trazabilidad** | — |
| **Corrige** | APR-065 |

---

## BIT-0399 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-066 (transicion): Re-aprobación de la transición analisis → validation (references/03 §3c paso 4) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:10:29-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Checklist reevaluado (prompt 02): c1 cumple (analisis aprobada, APR-002; no cambió y §3c paso 4 no la repite); c2 con esta aprobación (re-aprueba APR-006 tras BIT-0361); c3 cumple (ART-010 v1.3.0 aprobado, APR-065); c4 cumple (PA-020 y PA-021 resueltas por decisión humana del usuario, BIT-0350 y BIT-0351; PA-012 y PA-013 de validation no bloqueantes); c5 no aplica (analisis no corre en el pipeline); c6: riesgo medio, sin elevadores (reusePIN y umbral sin cambio). Qué cambia en validation: paquete sisbeniv, columnas reales, tabla propia SISBEN_IV_PROCESS_ID_TYPE_HO y dominio sin la 203 (AUD-V5, auditorias/validation-aj005.md). Mismo riesgo que APR-004 y APR-006. |
| **Resultado** | `aplicado` |
| **Etapa** | `analisis` |
| **Riesgo** | medio |
| **Artefactos** | ART-010 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c paso 4 |
| **Corrige** | — |

---

## BIT-0400 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-067 (artefacto): Nueva aprobación de ART-011..015 regenerados con ART-010 v1.3.0 (paquete sisbeniv) y de ART-016 entrega/ (nuevo) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:10:42-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] AUD-V5 APROBADO CON CONDICIONES (auditorias/validation-aj005.md): sin código copiado de la rama (V9), contenido de la tabla nueva = spec §9.4, bloque de lookups correcto (lista oxygen.lookups, CSVLookupProcessor, índice code/text, sin repetir la tabla; §3.2) y entrega con los destinos correctos (§3.5). Correcciones aplicadas después: el CSV de la tabla nueva entra en entrega/catalogos/ con contenido_para_ambiente (AUD-V5-04, HF-172, dba817b), el fixture cubre los tipos 5 y 8 (AUD-V5-08) y el verificar de entrega.json nombra las tablas a copiar. El orquestador regeneró la etapa en el scratchpad con 1.10.3: idéntica byte a byte. Qué se rompe si está mal: rechazo o aceptación indebida de registros; prueba asociada: SisbenIvValidationProcessorSpec (26+ casos) y FieldValidatorsSpec (ART-013). Mismo riesgo que APR-007 y APR-043 (medio). |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | medio |
| **Artefactos** | ART-011, ART-012, ART-013, ART-014, ART-015, ART-016 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c paso 4 |
| **Corrige** | — |

---

## BIT-0401 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-012 (alto, validation): Evidencia diferida de validation: aprobada sin ejecución de pipeline (observada null) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:10:55-05:00 |
| **Por qué** | Re-aprobación de validation por §3c (AJ-005, AUD-V5): el criterio (d) nombra la clase nueva SisbenIv y se agrega (f) con la tabla propia y el runner |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0402 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-068 (contexto): Re-aprobación de la etapa validation con evidencia diferida (references/03 §3b, §3d paso 4) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:10:55-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Validation se re-aprueba con evidencia diferida: sin pipeline ni fork, observada null. Cumple §3b: ART-010 (APR-065) y ART-011..016 (APR-067) aprobados; sin preguntas bloqueantes en validation (PA-020 y PA-021 resueltas por decisión humana; PA-012 y PA-013 no bloqueantes). AUD-V5 APROBADO CON CONDICIONES (auditorias/validation-aj005.md) con su P1 y sus P2 de corrida cerrados (AUD-V5-01..04). Cambió la salida de la etapa (paquete, catálogos, tabla propia, dominio sin la 203), por eso se repite su aprobación (§3d paso 4). Impacto en otras ingestas: el SISBEN anterior convive (paquete propio) y la 202 y la 203 no se tocan; la tabla nueva y el bloque de lookups son aditivos. Reversión: retirar los elementos de entrega/ y la tabla del lookupHome. Aprueba el Desarrollador con justificación (alto por evidencia diferida). |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | alto |
| **Artefactos** | ART-010, ART-011, ART-012, ART-013, ART-014, ART-015, ART-016 |
| **Trazabilidad** | prompt 03 · R3.2 · §3b, §3d paso 4 |
| **Corrige** | — |

---

## BIT-0403 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-069 (artefacto): Re-aprobación de ART-020 v1.2.0 por §3c, no por §3d-bis (dictamen del Orquestador, BIT-0356) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:11:10-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Frente a v1.1.0 solo se agrega motor (perfil colombia-java17, HF-169; framework 1.10.2): ninguna regla, condición, umbral (0.90) ni expresión cambia, y el orquestador comprobó que ART-021 y ART-022 regenerados tienen el mismo sha256 que los aprobados y que src/test/ no cambió desde APR-017. Aun así no es §3d-bis: (a) aparece un desplegable nuevo, entrega/ (dos elementos que se insertan en configs-colombia/acceptance-application.conf); (b) motor no es prueba, fixture, comentario, cita ni metadato inerte: decide adónde va la configuración; (c) cambia el alcance de despliegue: la entrega crea la lista fileConditions dentro de oxygen.stage.acceptance, que ese archivo no tenía (crear_si_falta, HF-169). Además, la cadena §3c desde Validation ya suspendió validation → acceptance (BIT-0362, BIT-0363): §3d-bis no evitaría ninguna cascada, y la transición se re-aprueba después de esta aprobación (regla 7g sin marcador). Qué se rompe si está mal: la condición FQS no se aplica en el Docker o duplica otra; prueba asociada: SISBENAcceptanceExpressionsSpec (ART-023) y simular_decision. Mismo riesgo que APR-009 (medio). |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | medio |
| **Artefactos** | ART-020 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c paso 3 |
| **Corrige** | — |

---

## BIT-0404 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-070 (transicion): Re-aprobación de la transición validation → acceptance (references/03 §3c paso 4) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:11:10-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Checklist reevaluado (prompt 02): c1 cumple (validation aprobada con evidencia diferida, APR-068); c2 con esta aprobación (re-aprueba APR-010 tras BIT-0362); c3 cumple (ART-020 v1.2.0 aprobado, APR-069); c4 cumple (validation y acceptance sin preguntas bloqueantes; PA-010, PA-015 y PA-016 no bloqueantes); c5 por §3b: validation aprobada con evidencia diferida (RG-012 abierto); c6: riesgo alto por el elevador de evidencia diferida, con justificación. Impacto en otras ingestas: la entrega agrega a configs-colombia/acceptance-application.conf la lista fileConditions con una sola condición de SISBEN (reasonCode único, HF-169) y un elemento de configs; las demás fuentes no se tocan. Reversión: retirar los dos elementos. No afectación: la regeneración es idéntica salvo entrega/. Mismo riesgo que APR-010. |
| **Resultado** | `aplicado` |
| **Etapa** | `validation` |
| **Riesgo** | alto |
| **Artefactos** | ART-020 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c paso 4 |
| **Corrige** | — |

---

## BIT-0405 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-071 (artefacto): Nueva aprobación de ART-021..023 (idénticos) y de ART-024 entrega/ (nuevo), regenerados con ART-020 v1.2.0 |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:11:25-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Sin auditoría nueva de contenido porque ART-021..023 son idénticos byte a byte a los aprobados en APR-011 y APR-017 (auditorias/acceptance.md): el orquestador lo comprobó (mismos sha256 de ART-021 y ART-022; src/test/ sin commits desde APR-017; regeneración en el scratchpad idéntica). ART-024 es la entrega de HF-169: elemento de configs de sisben y condición FQS_BAJO_UMBRAL_SISBEN (umbral 0.90 de ART-021), insertados en configs-colombia/acceptance-application.conf, el archivo que lee el Docker (pipeline.yaml; inventario-rama-integracion.yaml), con crear_si_falta para fileConditions y reasonCode único; el motor de la rama la lee (DatasetAcceptanceConfig.scala:3, SparkDatasetAcceptor.scala:284; evidencia del insumo). Qué se rompe si está mal: la condición no llega al Docker o se duplica; prueba asociada: tests/test_regresion_hf169.py del framework (18) y SISBENAcceptanceExpressionsSpec. Mismo riesgo que APR-011 (medio). |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | medio |
| **Artefactos** | ART-021, ART-022, ART-023, ART-024 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c |
| **Corrige** | — |

---

## BIT-0406 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-014 (alto, acceptance): Evidencia diferida de acceptance: aprobada sin ejecución de pipeline (observada null) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:11:26-05:00 |
| **Por qué** | Re-aprobación de acceptance por §3c en cadena (AJ-005, HF-169); sin cambio de su criterio de cierre: la entrega a configs-colombia/acceptance-application.conf entra en (a) y (d) |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0407 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-072 (contexto): Re-aprobación de la etapa acceptance con evidencia diferida (references/03 §3b) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:11:26-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Acceptance se re-aprueba con evidencia diferida: sin pipeline ni fork, observada null. Cumple §3b: ART-020 (APR-069) y ART-021..024 (APR-071) aprobados; sin preguntas bloqueantes en acceptance (PA-010, PA-015 y PA-016 no bloqueantes). Se repite porque la cadena §3c desde Validation la devolvió a no_iniciada (BIT-0363), no porque cambie su decisión: reglas, condición y umbral 0.90 iguales; solo se agrega la entrega al archivo que lee el Docker (HF-169). Impacto en otras ingestas: lista fileConditions nueva en un archivo compartido, con una sola condición de SISBEN. Reversión: retirar los dos elementos. Aprueba el Desarrollador con justificación. |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | alto |
| **Artefactos** | ART-020, ART-021, ART-022, ART-023, ART-024 |
| **Trazabilidad** | prompt 03 · R3.2 · §3b |
| **Corrige** | — |

---

## BIT-0408 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-073 (artefacto): Re-aprobación de ART-030 v1.3.0 (references/03 §3c paso 3) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:11:41-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] AUD-C5 APROBADO CON CONDICIONES (auditorias/curation-aj005.md): los 16 eventos esperados son idénticos a los de v1.2.0; la homologación por la tabla nueva da exactamente spec §9.4 (también el 7 y PPT); clases base, imports y constante EVENT_TYPE.SISBEN de la rama, sin choque de FQCN ni de rutas (también en Windows); contrato V→C derivado del insumo de Validation v1.3.0 (22 claves, mismo orden). Condiciones cumplidas: AUD-C5-01 (P1) con PA-020/PA-021 registradas (BIT-0350, BIT-0351); AUD-C5-02 con este §3c (BIT-0357, BIT-0381); AUD-C5-09 (contenido real de la 202 retirado de los archivos; la bitácora no se reescribe); AUD-C5-03 con HF-170 y AUD-C5-04 con HF-171 (1.10.3); AUD-C5-06 con un solo CSV para las dos etapas (HF-172); AUD-C5-07 en el insumo. Cambia la configuración desplegable y el paquete: §3c. Impacto en otras ingestas: lista oxygen.lookups e inner de Curation compartidos, solo elementos nuevos (filePattern y tableName únicos). Reversión: retirar los elementos de entrega/. Mismo riesgo que APR-014 y APR-046 (alto). |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | alto |
| **Artefactos** | ART-030 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c paso 3 |
| **Corrige** | — |

---

## BIT-0409 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-074 (artefacto): Nueva aprobación de ART-034 v1.1.5 por §3d (solo texto) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:11:41-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Revisión §3d (BIT-0358), no §3c ni §3d-bis: el contrato Curation → Pinning solo describe la homologación de standardizedIdType con la tabla propia SISBEN_IV_PROCESS_ID_TYPE_HO y sus columnas reales (code/text → type id homologated; decisión humana PA-020) y cita source-spec-curation.yaml v1.3.0 (AUD-C5-07 (e)). Mismos valores homologados (spec §9.4: 1→10, 2→7, 3→1, 4→4, 5→8, 6→5, 7 pendiente, 8→9, PPT→11); ninguna clave, tipo, normalización ni fila de §1 cambia; verificar-claves --dir insumos «claves coherentes». Es un artefacto de insumos/: la transición acceptance → curation_flow está suspendida (BIT-0363) y se re-aprueba después de esta aprobación (regla 7g sin marcador). Mismo riesgo que APR-015, APR-039 y APR-047 (alto): contrato de identidad con el job compartido (06 §2.1). |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | alto |
| **Artefactos** | ART-034 |
| **Trazabilidad** | prompt 03 · R3.2 · §3d paso 3 |
| **Corrige** | — |

---

## BIT-0410 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-075 (transicion): Re-aprobación de la transición acceptance → curation_flow (references/03 §3c paso 4) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:11:58-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Checklist reevaluado (prompt 02): c1 cumple (acceptance aprobada con evidencia diferida, APR-072); c2 con esta aprobación (re-aprueba APR-048 tras BIT-0363); c3 cumple (ART-030 v1.3.0, APR-073, y ART-034 v1.1.5, APR-074, aprobados); c4 cumple (curation_flow sin preguntas abiertas; PA-020 resuelta por decisión humana; PA-010, PA-015 y PA-016 de acceptance no bloqueantes); c5 por §3b (RG-014 abierto); c6: alto con justificación. Impacto en otras ingestas: inner de Curation y lista oxygen.lookups compartidos, solo elementos nuevos; el SISBEN anterior convive en su paquete y sigue con la 202. Reversión: retirar los elementos de entrega/ y la tabla del lookupHome. No afectación: expected/ idéntico (8fb780ac…). Mismo riesgo que APR-016 y APR-048. |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | alto |
| **Artefactos** | ART-030, ART-034 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c paso 4 |
| **Corrige** | — |

---

## BIT-0411 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-076 (artefacto): Nueva aprobación de ART-031..033 regenerados con ART-030 v1.3.0 (sisbeniv) y de ART-035 entrega/ (nuevo) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:11:58-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] AUD-C5 APROBADO CON CONDICIONES (auditorias/curation-aj005.md): código correcto (§1, §3.2), 16 eventos esperados idénticos, homologación = spec §9.4, entrega/ con los dos elementos en las listas correctas del inner (configs después de MuricCurationProcessor; lookups al final de oxygen.lookups) y patrones sin choque. Correcciones posteriores a la auditoría (1.10.3, dba817b): HF-170 (ART-031 sobrescribe readAcceptedEvent y curationService con la forma del processor existente de la rama; AUD-C5-03), HF-171 (ART-032 queda como referencia: con perfil se integra desde entrega/; AUD-C5-04) y HF-172 (ART-033 y ART-035 llevan el mismo CSV que Validation; AUD-C5-06). El orquestador regeneró la etapa con 1.10.3: idéntica byte a byte; expected/ sin cambio (8fb780ac…). Qué se rompe si está mal: homologación de standardizedIdType (clave de identidad) o fallo del job compartido; prueba asociada: SisbenIvCurationProcessorSpec y TransformacionesSpec (ART-033). Mismo riesgo que APR-018 y APR-049 (alto). |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | alto |
| **Artefactos** | ART-031, ART-032, ART-033, ART-035 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c |
| **Corrige** | — |

---

## BIT-0412 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-016 (alto, curation_flow): Evidencia diferida de curation_flow: aprobada sin ejecución de pipeline (observada null) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:12:13-05:00 |
| **Por qué** | Re-aprobación de curation_flow por §3c (AJ-005, AUD-C5): (d) nombra las clases SisbenIv y la rama de compilación; (e) cambia la 202 por la tabla propia |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0413 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-077 (contexto): Re-aprobación de la etapa curation_flow con evidencia diferida (references/03 §3b, §3d paso 4) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:12:13-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Curation flow se re-aprueba con evidencia diferida: sin pipeline ni fork. Cumple §3b: ART-030 (APR-073), ART-034 (APR-074) y ART-031..033 y ART-035 (APR-076) aprobados; sin preguntas bloqueantes en curation_flow. AUD-C5 APROBADO CON CONDICIONES (auditorias/curation-aj005.md) con su P1 y sus P2 cerrados (AUD-C5-01..04, -06, -07, -09). Cambió la implementación y la integración (paquete sisbeniv, tabla propia, entrega/), no los valores curados; se repite la aprobación porque cambió el insumo y la cadena la devolvió a no_iniciada (§3d paso 4). Impacto en otras ingestas: inner y lookups compartidos, solo elementos nuevos. Reversión: retirar los elementos de entrega/. Aprueba el Desarrollador con justificación (N3). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | ART-030, ART-031, ART-032, ART-033, ART-034, ART-035 |
| **Trazabilidad** | prompt 03 · R3.2 · §3b, §3d paso 4 |
| **Corrige** | — |

---

## BIT-0414 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-078 (artefacto): Nueva aprobación de ART-040 (processor de ART-031, sisbeniv, en runMode stock) por §3c |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:12:25-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Mismo cambio y mismo dictamen que APR-076 (AUD-C5, auditorias/curation-aj005.md): el processor que entra al Stock compartido es SisbenIvCurationProcessor en su paquete propio, con HF-170, la misma homologación y los mismos eventos curados; captura NonFatal por evento como antes, sin ninguna excepción nueva: no cambia nada que afecte a RG-020. Mismo riesgo que APR-021, APR-045 y APR-051 (alto). N3: job compartido de todas las fuentes de Colombia (06 §2.1). |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | alto |
| **Artefactos** | ART-040 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c |
| **Corrige** | — |

---

## BIT-0415 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-079 (transicion): Re-aprobación de la transición acceptance → curation_stock (references/03 §3c paso 4) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:12:25-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Checklist reevaluado: c1 cumple (APR-072); c2 con esta aprobación, que por HF-124 rehabilita la arista hacia curation_stock (re-aprueba APR-052 tras BIT-0363); c3 cumple (ART-030 v1.3.0 aprobado, APR-073; ART-040 aprobado, APR-078); c4 cumple (curation_stock sin preguntas; PA-017 resuelta; PA-010, PA-015 y PA-016 no bloqueantes); c5 por §3b (RG-014 abierto); c6: impacto en otras ingestas: Stock compartido, riesgo en RG-020; reversión: retirar el bloque y la entrada de lookup de SISBEN del inner; sin elevadores nuevos. Mismo riesgo que APR-022 y APR-052. |
| **Resultado** | `aplicado` |
| **Etapa** | `acceptance` |
| **Riesgo** | alto |
| **Artefactos** | ART-030, ART-040 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c paso 4 |
| **Corrige** | — |

---

## BIT-0416 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-080 (contexto): Re-aprobación de la etapa curation_stock con evidencia diferida (references/03 §3b, §3d paso 4) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:12:25-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Curation stock se re-aprueba con evidencia diferida: sin pipeline ni fork. Su único artefacto obligatorio, ART-040, está aprobado (APR-078) con el processor sisbeniv; sin preguntas bloqueantes. Cambió el processor (paquete propio, HF-170, tabla propia), no su salida: se repite la aprobación porque la cadena §3c la devolvió a no_iniciada (BIT-0365, §3d paso 4). Como en APR-026 y APR-053, RG-021 y RG-020 son condición de integración, no de aprobación (curation.md §9). Riesgo alto con justificación escrita. |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | alto |
| **Artefactos** | ART-040 |
| **Trazabilidad** | prompt 03 · R3.2 · §3b, §3d paso 4 |
| **Corrige** | — |

---

## BIT-0417 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-081 (transicion): Re-aprobación de la transición curation_flow → pinning (§3c paso 4, regla 7a) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:12:41-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Checklist reevaluado: c1 cumple (curation_flow APR-077 y curation_stock APR-080, con evidencia diferida); c2 con esta aprobación y la de la otra arista (regla 7a, una por arista, HF-140); c3 cumple (ART-050 aprobado, APR-023/APR-038, sin cambios en AJ-005: hash d5bc1fe0… intacto); c4 cumple (pinning, curation_flow y curation_stock sin preguntas abiertas; PA-009 y PA-017 resueltas); c5 por §3b (RG-016 y RG-021 abiertos); c6: impacto en otras ingestas: job compartido de Pinning de Colombia sin configuración propia de SISBEN; standardizedIdType sale de la tabla propia con los mismos valores de spec §9.4 (ART-034 v1.1.5, PA-020) e isSISBEN no es clave del matcher; reversión: retirar a SISBEN de la entrada del job; no afectación pendiente en RG-003 y RG-004. Re-aprueba APR-054 tras BIT-0364; la arista curation_stock → pinning es APR-082. |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_flow` |
| **Riesgo** | alto |
| **Artefactos** | ART-050 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c paso 4, regla 7a |
| **Corrige** | — |

---

## BIT-0418 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-082 (transicion): Re-aprobación de la transición curation_stock → pinning (§3c paso 4, regla 7a) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:12:41-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Checklist reevaluado: c1 cumple (curation_flow APR-077 y curation_stock APR-080, con evidencia diferida); c2 con esta aprobación y la de la otra arista (regla 7a, una por arista, HF-140); c3 cumple (ART-050 aprobado, APR-023/APR-038, sin cambios en AJ-005: hash d5bc1fe0… intacto); c4 cumple (pinning, curation_flow y curation_stock sin preguntas abiertas; PA-009 y PA-017 resueltas); c5 por §3b (RG-016 y RG-021 abiertos); c6: impacto en otras ingestas: job compartido de Pinning de Colombia sin configuración propia de SISBEN; standardizedIdType sale de la tabla propia con los mismos valores de spec §9.4 (ART-034 v1.1.5, PA-020) e isSISBEN no es clave del matcher; reversión: retirar a SISBEN de la entrada del job; no afectación pendiente en RG-003 y RG-004. Re-aprueba APR-055 tras BIT-0365; misma decisión que APR-081 (arista curation_flow → pinning). |
| **Resultado** | `aplicado` |
| **Etapa** | `curation_stock` |
| **Riesgo** | alto |
| **Artefactos** | ART-050 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c paso 4, regla 7a |
| **Corrige** | — |

---

## BIT-0419 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-022 (alto, pinning): Evidencia diferida de pinning: SISBEN aprobado en el job compartido de Pinning de Colombia sin ejecución (observada null) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:12:42-05:00 |
| **Por qué** | Re-aprobación de pinning tras §3c en cadena (AJ-005); sin cambio de su criterio de cierre 1-6 |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0420 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-083 (contexto): Re-aprobación de la etapa pinning con evidencia diferida (references/03 §3b) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:12:42-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Pinning se re-aprueba con evidencia diferida: sin pipeline ni fork. ART-050 y ART-053 no cambian (AJ-005 no los toca; hashes intactos, regla 7e: ART-050 d5bc1fe0…; ART-053 e473d34e…, sha256 de su único archivo, receta de APR-040); sin preguntas bloqueantes en pinning. Se repite la aprobación porque §3c en cadena devolvió la etapa a no_iniciada (BIT-0366), no porque cambie su alcance: SISBEN sigue en el job compartido (PA-002), standardizedIdType llega con los mismos valores (tabla propia con el contenido de spec §9.4; ART-034 v1.1.5) e isSISBEN no es clave del matcher. Aprueba el Desarrollador con justificación (N3, 06 §4). |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | alto |
| **Artefactos** | ART-050, ART-053 |
| **Trazabilidad** | prompt 03 · R3.2 · §3b |
| **Corrige** | — |

---

## BIT-0421 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-084 (artefacto): Re-aprobación de ART-060 v1.5.0 (references/03 §3c paso 3) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:12:54-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] AUD-SS5 Synthesis APROBADO CON CONDICIONES (auditorias/synthesis-statecalc-aj005.md): domain creditBureau es el del GDD que lee el Docker (único archivo que lee el motor); las 5 entradas omitidas existen en ese GDD con el mismo fieldType y sin handler (= LFP); Complex es un tipo que el motor acepta para listas; nada en pipeline.yaml impide la lectura. Condiciones: AUD-SS5-01 cerrada en el framework (HF-173: verificar-claves lee omitidos_por_existir; el orquestador lo corrió: «claves coherentes»); AUD-SS5-02 corregida en el framework (HF-174: gdd_destino_sha256 y requiere_existentes) y como condición de la corrida en RG-026; AUD-SS5-03 con este §3c (BIT-0359, BIT-0388); AUD-SS5-05 aplicada en el insumo (30 entradas, [C] en el Docker y [PM] en el fork, cita ASTUtil.scala:562). Cambian valores desplegables (domain, fieldType, entradas): §3c. Mismo riesgo que APR-024, APR-041 y APR-057 (alto); no es crítico. |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | alto |
| **Artefactos** | ART-060 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c paso 3 |
| **Corrige** | — |

---

## BIT-0422 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-085 (transicion): Re-aprobación de la transición pinning → synthesis (references/03 §3c paso 4) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:12:54-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Checklist reevaluado: c1 cumple (APR-083); c2 con esta aprobación (re-aprueba APR-058 tras BIT-0366); c3 cumple (ART-060 v1.5.0 aprobado, APR-084); c4 cumple (pinning y synthesis sin preguntas bloqueantes; PA-010, PA-012, PA-013, PA-015 y PA-016 no bloqueantes); c5 por §3b (RG-022 abierto); c6: impacto en otras ingestas: GDD compartido de Colombia; SISBEN agrega 30 entradas al final de fields sin duplicar nombres y omite las 5 que ya existen iguales (requiere_existentes, HF-174); reversión: retirar las 30 entradas o §3c; no afectación estática por verificar-claves, dinámica en RG-022, RG-023 y RG-026. |
| **Resultado** | `aplicado` |
| **Etapa** | `pinning` |
| **Riesgo** | alto |
| **Artefactos** | ART-060 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c paso 4 |
| **Corrige** | — |

---

## BIT-0423 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-086 (artefacto): Nueva aprobación de ART-061 y ART-062 regenerados con ART-060 v1.5.0 y de ART-063 entrega.json (nuevo) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:13:13-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] AUD-SS5 Synthesis APROBADO CON CONDICIONES (auditorias/synthesis-statecalc-aj005.md): la regeneración con --gdd-destino da domaindictionary.json y entrega.json idénticos; verificar-artefactos-etapa synthesis --modo colombia ARTEFACTOS OK; la entrega inserta 30 entradas al final de fields sin duplicar ningún name de SISBEN y lo que pide verificar ya está en el conf (eventTypeList con sisben, shouldFilterDeletedEvents). Después de la auditoría cambiaron ART-062 (cabecera) y ART-063 (requiere_existentes con las 5 omitidas, gdd_destino_sha256 en generacion.json) por HF-173 y HF-174 (1.10.3, dba817b): son las correcciones de AUD-SS5-01 y -02, sin cambiar ninguna entrada de ART-061. El orquestador repitió verificar-artefactos-etapa (ARTEFACTOS OK) y verificar-claves (claves coherentes). Qué se rompe si está mal: el sintetizado no lleva los campos de SISBEN o la bandera, y la sección sale vacía; prueba asociada: la corrida de RG-023. Mismo riesgo que APR-033 y APR-059 (alto). N3: GDD compartido de Colombia. |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | alto |
| **Artefactos** | ART-061, ART-062, ART-063 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c |
| **Corrige** | — |

---

## BIT-0424 · `riesgo`

| Campo | Valor |
|-------|-------|
| **Qué** | RG-023 (alto, synthesis): Evidencia diferida de synthesis: SISBEN aprobado en la Synthesis compartida de Colombia sin ejecución (observada null) |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:13:13-05:00 |
| **Por qué** | Re-aprobación de synthesis por §3c (AJ-005, AUD-SS5): (4) cita RG-026 y (7)-(9) recogen lo confirmado en la copia del Docker (AUD-SS5-05) |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | alto |
| **Artefactos** | — |
| **Trazabilidad** | R3.4 · riesgos |
| **Corrige** | — |

---

## BIT-0425 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-087 (contexto): Re-aprobación de la etapa synthesis con evidencia diferida (references/03 §3b, §3d paso 4) |
| **Quién** | Desarrollador (simulado) · `SIM-DEV-01` |
| **Cuándo** | 2026-12-03T00:13:13-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-DEV-01] Synthesis se re-aprueba con evidencia diferida: sin pipeline ni fork. Cumple §3b: ART-060 (APR-084) y ART-061..063 (APR-086) aprobados; sin preguntas bloqueantes en synthesis. AUD-SS5 Synthesis APROBADO CON CONDICIONES con AUD-SS5-01 y -02 corregidas en el framework (HF-173, HF-174), -03 con este registro y -02 como condición en RG-026. Cambió el GDD (domain, fieldType de advertenciasCuracion, 30 entradas) y su entrega, por eso se repite la aprobación de la etapa (§3d paso 4). Impacto en otras ingestas: GDD compartido, solo entradas nuevas al final. Reversión: retirar las 30 entradas. Aprueba el Desarrollador con justificación (N3). |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | alto |
| **Artefactos** | ART-060, ART-061, ART-062, ART-063 |
| **Trazabilidad** | prompt 03 · R3.2 · §3b, §3d paso 4 |
| **Corrige** | — |

---

## BIT-0426 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-088 (artefacto): Re-aprobación de ART-070 v1.3.0 (references/03 §3c paso 3; N4) |
| **Quién** | PO (simulado) · `SIM-PO-01` |
| **Cuándo** | 2026-12-03T00:13:36-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-PO-01] AUD-SS5 State Calculation APROBADO CON OBSERVACIONES (auditorias/synthesis-statecalc-aj005.md), solo P3: frente a v1.2.0 (APR-061) solo se agrega motor (perfil colombia-java17) para que el generador escriba entrega.json; ningún campo, sección, where, groupBy ni select cambia, y ART-071 y ART-072 regenerados son idénticos. La auditoría confirmó en la copia del Docker: isSISBEN existe en el foundation compartido como BOOLEAN y Curation la emite; aliasEnabled = true; el where corre con Graal.js como el de MURIC; el aggregate se inserta después de statecalc-aggregate-muric.json sin cambiar el domain del merge. Correcciones aplicadas: AUD-SS5-06 (lista del fork actualizada), AUD-SS5-07 (HF-175: alias y type en la entrega), AUD-SS5-02 (HF-174: requiere_existentes isSISBEN). Insumo crítico: §3c sin excepción, con la transición synthesis → state_calculation suspendida (BIT-0367) y re-aprobada después. |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | critico |
| **Artefactos** | ART-070 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c paso 3 |
| **Corrige** | — |

---

## BIT-0427 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-089 (transicion): Re-aprobación de la transición synthesis → state_calculation (§3c paso 4; N4) |
| **Quién** | PO (simulado) · `SIM-PO-01` |
| **Cuándo** | 2026-12-03T00:13:36-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-PO-01] Checklist reevaluado: c1 cumple (APR-087); c2 con esta aprobación (re-aprueba APR-062 tras BIT-0367); c3 cumple (ART-070 v1.3.0 aprobado, APR-088); c4 cumple (synthesis y state_calculation sin preguntas abiertas; PA-019 resuelta por decisión humana; PA-004 y PA-005 resueltas como decisiones simuladas); c5 por §3b (RG-023 abierto; §3b admite la evidencia diferida de la etapa N y excluye aprobar state_calculation con ella); c6: riesgo crítico, actor PO; impacto en otras ingestas: foundation y calculation compartidos (RG-008), la entrega solo agrega 8 entradas, un aggregate nuevo y su cadena; reversión: retirar las entradas, el archivo y la cadena; no afectación: ART-073 en el fork. |
| **Resultado** | `aplicado` |
| **Etapa** | `synthesis` |
| **Riesgo** | critico |
| **Artefactos** | ART-070 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c paso 4 |
| **Corrige** | — |

---

## BIT-0428 · `aprobacion`

| Campo | Valor |
|-------|-------|
| **Qué** | APR-090 (artefacto): Nueva aprobación de ART-071 y ART-072 (idénticos) y de ART-074 entrega.json (nuevo), regenerados con ART-070 v1.3.0 (N4) |
| **Quién** | PO (simulado) · `SIM-PO-01` |
| **Cuándo** | 2026-12-03T00:13:37-05:00 |
| **Por qué** | [SIMULADO · aprobador SIM-PO-01] AUD-SS5 State Calculation APROBADO CON OBSERVACIONES (auditorias/synthesis-statecalc-aj005.md): ART-071 y ART-072 son idénticos byte a byte a los aprobados en APR-063 y APR-064 (mismos sha256); el verificador statecalc --modo colombia con el foundation y los 22 aggregates del Docker da ARTEFACTOS OK; ninguno de los 8 name ni de los 2 alias existe en el compartido; la sección sisben no existe en ningún aggregate. ART-074 inserta las 8 entradas en el foundation compartido, copia el aggregate y agrega la cadena después de statecalc-aggregate-muric.json; tras la auditoría (ff3ba569…) ganó requiere_existentes isSISBEN BOOLEAN (HF-174, AUD-SS5-02) y aliases y comparar_si_existe type (HF-175, AUD-SS5-07): un destino sin la bandera o con un alias repetido hace fallar la entrega en lugar de dar la sección vacía. Qué se rompe si está mal: secciones o nombres compartidos pisados, o sisben vacía para todo PIN; prueba asociada: ART-073 en el fork. |
| **Resultado** | `aplicado` |
| **Etapa** | — |
| **Riesgo** | critico |
| **Artefactos** | ART-071, ART-072, ART-074 |
| **Trazabilidad** | prompt 03 · R3.2 · §3c |
| **Corrige** | — |

---

## BIT-0429 · `regeneracion_vista`

| Campo | Valor |
|-------|-------|
| **Qué** | Regeneración de estado-ingesta.md desde el JSON. |
| **Quién** | Orquestador (emulado) · `ORQ-E2E` |
| **Cuándo** | 2026-12-03T00:13:42-05:00 |
| **Por qué** | La vista se regenera tras cada cambio de estado (R2.2). |
| **Resultado** | `aplicado` |
| **Etapa** | `state_calculation` |
| **Riesgo** | — |
| **Artefactos** | — |
| **Trazabilidad** | R2.2 |
| **Corrige** | — |

---
