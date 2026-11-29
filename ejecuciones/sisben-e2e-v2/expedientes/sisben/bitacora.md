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
