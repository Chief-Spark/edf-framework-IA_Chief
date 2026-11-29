# Plan de ruta — SISBEN IV

| Campo | Valor |
|---|---|
| Ingesta | `sisben` |
| Versión / Fecha | 1.1.0 / 2026-11-29 (AUD-E0-01, 02: fila de Validation) |
| Fuentes | `contexto-ingesta.md` §1, §6, §7; `dependencias.md`; steering `06` §2; `edf-orquestador/references/04-contratos-por-skill.md` |

**Objetivo y alcance.** Propone el orden de las etapas, el insumo de cada una, su riesgo esperado y las preguntas que la frenan. No aprueba ni habilita transiciones: eso lo registra el Orquestador. Modos: Pinning, Synthesis y State Calculation en **modo Colombia** `[C]` (`contexto-ingesta.md` §1).

## 1. Ruta por etapa

| # | Etapa | Insumo que producirá `edf-analisis` | Skill que genera | Riesgo esperado (`06`) | Preguntas abiertas que la afectan | ¿Candidata a regla de corte? |
|---|---|---|---|---|---|:-:|
| 1 | Validation | `insumos/source-spec-validation.yaml`: Anexo A más cuatro desviaciones declaradas (D-01 reglas RA-02 a RA-04 en `archivo.nombre`; D-02 RV-SIS-05 `solo_ceros`; D-03 `supuestos_resueltos`; D-04 casos sintéticos del fixture). `--solo-verificar` OK; generación completa OK; muestra = spec §15. El Anexo A debe actualizarse (propuesta al dueño de la spec) | `edf-validation` | N2 | Ninguna. Riesgos RG-005 (registros de salida sin `Grupo`/`Nivel`) y RG-007 (volumen) | No (Aceptación) |
| 2 | Acceptance | `insumos/source-spec-acceptance.yaml` con `tipo_carga: delta`, umbral `0.90` parametrizable, `inferDelete` deshabilitado | `edf-acceptance` | N2 | PA-010 (no bloqueante). Riesgo RG-006 | No (Aceptación) |
| 3 | Curation (Flow y Stock) | `insumos/source-spec-curation.yaml` + `insumos/contrato-curation-pinning.md` | `edf-curation` | N2 (la frontera con Pinning toca claves de identidad: revisar con fricción N3, steering `11` §3) | **PA-008** (bloqueante). Riesgo RG-009 (Stock: retención de los deltas aceptados) | Sí |
| 4 | Pinning | `insumos/yaml-skill-pinning.yaml` en modo Colombia: solo verificación del job compartido; `reusePin` como valor vigente esperado `true`, sin escribirlo | `edf-pinning` | N3 | **PA-009** (bloqueante). Riesgos RG-002, RG-003, RG-004 | Sí |
| 5 | Synthesis | `insumos/yaml-skill-synthesis.yaml` en modo Colombia con `carga.tipo_carga: delta`, sin handlers propios (LFP por defecto), `shouldFilterDeletedEvents` en `false` | `edf-synthesis` | N3 | Ninguna propia. Riesgo RG-010 (QP frente a `NO_BLOQUEADO`) | Sí |
| 6 | State Calculation | `insumos/yaml-skill-statecalc.yaml` en modo Colombia: solo DERIVED (renombres con `aliases`), sin `CALCULATED` ni `where` (JDK 17), sección con separación por fuente | `edf-statecalc` | N4 | **PA-004, PA-005, PA-006, PA-007** (bloqueantes). Riesgo RG-008 | Sí (aprueba PO) |

## 2. Orden de cierre de preguntas abiertas

| Orden | Pregunta | Debe cerrarse antes de | Quién la cierra |
|---|---|---|---|
| 1 | PA-008 (`standardizedIdName` nulo) | Aprobar `source-spec-curation.yaml` y `contrato-curation-pinning.md` | Dueño de la spec y dueño del job de Pinning |
| 2 | PA-009 (BDIIREGI / RNEC) | Aprobar `yaml-skill-pinning.yaml` | Dueño del job de Pinning de Colombia |
| 3 | PA-006 (separación por fuente) | Aprobar `yaml-skill-statecalc.yaml` | PO |
| 4 | PA-007 (sección nula para otros PIN) | Ídem; depende del `[PM]` del XPM o Hydration | PO y dueño del XPM |
| 5 | PA-004 (`idEstado` en el XPM) | Ídem | PO |
| 6 | PA-005 (`marca = 1` en el XPM) | Ídem; conviene responderla junto con PA-004 | PO |
| 7 | PA-010 (reenvío de novedades rechazadas) | Antes de producción; no frena ninguna aprobación | PO con el DNP |

## 3. Patrones previos reutilizables

| Etapa | Patrón (ingesta de referencia) | Qué cambia para esta ingesta |
|---|---|---|
| Curation | Nombres curados y claves de identidad de MURIC (`edf-analisis/references/fuentes/curation-muric.md`) | SISBEN no usa bandera de fuente (`isMuric` no tiene equivalente); nombres de `spec-sisben.md §10.1` |
| Pinning | Lógica de `ColombiaIdentityMatcher` en MURIC (`edf-analisis/references/fuentes/pinning-muric.md`) | Sin bandera: la unión es por regla 2 (documento y nombre); SISBEN no trae dirección ni teléfono (`brief-herencia-pin.md §6.2`) |
| Todas | Corrida anterior `ejecuciones/sisben-e2e/` (spec 1.0.2) | Solo como forma: la 1.0.3 cambia carga (delta), Pinning (job compartido, `reusePin = true`) y State Calculation (JDK 17, sin corte vigente). No se copian valores |

## 4. Riesgos de la ruta

| ID | Riesgo | Etapa | Mitigación |
|---|---|---|---|
| RG-001 | Mapeo incompleto por specs ambiguas (semilla) | `analisis` | Detección de ambigüedades completa: 22 de 22 campos, PA-004 a PA-010 |
| RG-002 | `reusePIN` mal declarado (semilla) | `pinning` | Valor vigente esperado `true` `[C]` (PA-002); el bloque no escribe la clave (modo Colombia) |
| RG-003 | PIN nuevo duplicado por nombre que no coincide; incumple la unicidad 0 % de la certificación | `pinning` | Medición en demo, llevada a la certificación de cuatro dimensiones |
| RG-004 | Verificación diferida del matcher de Colombia | `pinning` | `[PM]` en el insumo; verificación en el fork |
| RG-005 | Registros de salida sin `Grupo`/`Nivel` rechazados | `validation` | Confirmación con el DNP; caso de prueba con `Estado` ≠ `0` |
| RG-006 | Novedad rechazada que el delta siguiente no repone | `acceptance` | PA-010; reporte de rechazados |
| RG-007 | Volumen de referencia incompatible con un delta | `validation` | Confirmación con el DNP |
| RG-008 | Choque de nombres en la configuración compartida de State Calculation | `state_calculation` | Lista de verificación del fork antes de ART-071 y ART-072 |
| RG-009 | Curation Stock sin todos los deltas aceptados | `curation_stock` | Retención de `accepted/` confirmada con plataforma |
| RG-010 | Un delta revierte un bloqueo de QP por la constante `NO_BLOQUEADO` | `synthesis` | Confirmar con QP y Data Provisioning dónde se aplica el bloqueo |

## Pendientes de este documento

| # | Pendiente | Estado |
|---|---|---|
| 1 | Fechas de la ruta | `[PM]` |

## Pie de trazabilidad

- Riesgo por etapa: steering `06` §2.1 y §2.2 (State Calculation N4 fijo). Insumos y skills: steering `00` §2; `edf-analisis/SKILL.md` modo 2.
- Última verificación de referencias: 2026-11-29.
