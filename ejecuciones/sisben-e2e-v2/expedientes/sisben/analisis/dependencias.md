# Dependencias — SISBEN IV

| Campo | Valor |
|---|---|
| Ingesta | `sisben` |
| Versión / Fecha | 1.1.0 / 2026-11-29 (AUD-E0-07: retención de `accepted/` y Data Provisioning) |
| Fuentes | `fuentes/spec-sisben.md` 1.0.3; `fuentes/hu-sisben.md` 1.0.3; `decisiones-externas/` (PA-001..PA-003); steering `07`; `edf-statecalc/references/modo-colombia.md` |

**Objetivo y alcance.** Lista lo que la ingesta necesita de fuera de sus artefactos: catálogos, configuración compartida, decisiones de personas y lo que pasa entre etapas. Columna `Bloquea`: «sí» si la etapa no puede aprobarse sin resolverla. Dueño `[PM]` cuando las fuentes no lo nombran.

## 1. Dependencias de datos y catálogos

| # | Dependencia | Tipo (catálogo / tabla / lookup / otra fuente) | Etapa que la necesita | Dueño | Estado | Bloquea |
|---|---|---|---|---|---|:-:|
| 1 | `102_DANE_DIVIPOLA_STATES_CODES_NH` (`cod_dpto;nom_dpto`, llave `cod_dpto`; los 33 departamentos DANE) | catálogo | Validation | Collibra → S3 (carga); contenido DANE. Responsable nominal `[PM]` | `[C]` contenido y columnas (`spec-sisben.md §9.1`) · `[PM]` carga en el ambiente | No (pruebas con filas sintéticas del Anexo A) |
| 2 | `2_DANE_DIVIPOLA_CITIES_CODES_NH` (`cod_mpio;nom_mpio;cod_dpto`, llave `cod_mpio`) | catálogo | Validation | Collibra → S3; contenido DANE. `[PM]` | `[C]` (`spec-sisben.md §9.2`) · `[PM]` carga | No |
| 3 | `201_SISBEN_ZONES_NH` (clase; contenido completo) | catálogo | Validation | Collibra → S3. `[PM]` | `[C]` (`spec-sisben.md §9.3`) · `[PM]` carga | No |
| 4 | `202_SISBEN_PROCESS_ID_TYPE_HO` (tipo de documento y homologación Experian; contenido completo) | catálogo | Validation, Curation | Collibra → S3. `[PM]` | `[C]` (`spec-sisben.md §9.4`) · `[PM]` carga | No |
| 5 | `234_SISBEN_GROUP_SUBGROUP_NH` (grupos; contenido completo) | catálogo | Validation | Collibra → S3. `[PM]` | `[C]` (`spec-sisben.md §9.5`) · `[PM]` carga | No |
| 6 | `203_SISBEN_RECORD_STATUS_AND_MARK_NH` (estado y marca; contenido completo) | catálogo | Validation | Collibra → S3. `[PM]` | `[C]` (`spec-sisben.md §9.6`) · `[PM]` carga | No |
| 7 | Tipo documental Experian para el salvoconducto de refugiado (tipo SISBEN `7`) | otra fuente (catálogo Experian) | Validation (hoy rechaza con `SISBEN_ERR_023`) | Experian | `[A:OQ-TR-2b]` (steering `07` §5.7) | No: mientras no exista, el registro se rechaza por regla `[C]` (`hu-sisben.md` R-17) |
| 8 | Registraduría (`BDIIREGI`) y compra nocturna RNEC para cédulas sin coincidencia | otra fuente / proceso | Pinning | Dueño del job de Pinning de Colombia `[PM]` | `[A:PA-009]` | Sí (Pinning) |
| 9 | Proceso QP (eliminaciones lógicas y bloqueos, permanentes o temporales) | otra ingesta | Ninguna de esta ingesta (fuera de alcance) | `[PM]` | `[C]` fuera de alcance (`hu-sisben.md §2`; `Pregunta-R26.md §7` Num3, Num4) | No |
| 10 | Reenvío por el DNP de novedades rechazadas (archivos `RT` fuera de alcance) | otra fuente (DNP) | Acceptance (operación) | DNP / PO `[PM]` | `[A:PA-010]` | No |

## 2. Dependencias de configuración y ambiente

| # | Dependencia (clave HOCON, feature, ruta S3, JAR) | Etapa | Dueño | Estado | Bloquea |
|---|---|---|---|---|:-:|
| 1 | Rutas S3 de solo lectura bajo `s3://colombia-data/sisben/` (entrada, validados, aceptados, rechazados, curados `flow/` y `stock/`, pinned, sintetizados, XPM, logs) | Todas | Plataforma `[PM]` | `[C]` (`spec-sisben.md §14`) | No |
| 2 | Bloque aditivo de la ingesta en `validation-common-application-inner.conf` (nombre del inner a confirmar en el fork, steering `10`) y lookups | Validation | Equipo del fork de Colombia `[PM]` | `[C]` patrón (steering `07` §6) · `[PM]` nombre en el fork | No |
| 3 | Bloque de Acceptance con umbral `0.90` parametrizable y regla de registro; `contextualOverride.inferDelete` deshabilitado | Acceptance | Equipo del fork `[PM]` | `[C]` (`spec-sisben.md §7`, §10.3) | No |
| 4 | Bloque de Curation (`filePattern` + processor) y entradas del domain dictionary | Curation | Equipo del fork `[PM]` | `[C]` (steering `07` §6; `spec-sisben.md §10`) | No |
| 5 | Job compartido de Pinning de Colombia: `innersource/pinning-common-application-inner.conf`, `reusePin = true`, `identityMatcher = com.experian.edf.oxygen.pinning.extension.ColombiaIdentityMatcher` | Pinning | Dueño del job de Pinning de Colombia | `[C]` valor vigente esperado (`brief-herencia-pin.md §6.1`; `spec-sisben.md §11`) · `[PM]` verificación en el fork | No (verificación, no escritura) |
| 6 | `identifying-attributes-new.json` (`bureau.colombia_innersource`, `env/application-conf/pinning/`) con `standardizedIdType`, `standardizedIdNumber`, `standardizedIdName` | Pinning | Dueño del job de Pinning | `[C]` (`propuesta-correccion-spec-11.md §6.3`; `spec-sisben.md §11`) | No |
| 7 | Comportamiento del código de `ColombiaIdentityMatcher` (reglas, bloqueo, umbral 0,75, `null` explícito) | Pinning | Dueño del job de Pinning | `[P]` (`comportamiento-colombia-matcher.md`) · verificación diferida (RG-004) | Sí (Pinning) |
| 8 | GDD compartido de Colombia (`colombia-domain-dictionary-inner.json`), diccionario de consistencia y claves de `oxygen.stage.consistencyCheck`; `shouldFilterDeletedEvents` en `false` | Synthesis | Equipo del fork `[PM]` | `[C]` comportamiento por defecto (`spec-sisben.md §10.3`, §12) · `[PM]` rutas HOCON en el fork | No |
| 9 | Foundation y calculation compartidos de Colombia: nombres existentes de campos, alias y secciones (incluidos los que leen NAMES, BEST NAME, IDENTIFICATIONS y BEST IDENTIFICATIONS) | State Calculation | Equipo del fork `[PM]` | `[PM]` (RG-008) | Sí (State Calculation) |
| 10 | `aliasEnabled = true` si la sección publica nombres distintos de la clave curada (`fechaEncuesta` ← `fechaDigitacion`, `fechaModificacion` ← `fechaActualizacionCns`) | State Calculation | Equipo del fork `[PM]` | `[C]` los renombres (`spec-sisben.md §13`) · `[PM]` el valor en el fork | Sí (State Calculation) |
| 11 | Modo delta del fork (`deltaMode`, `deltaModeAccountLevel`, `doesComputeXpm`): con delta, un PIN sin cambios conserva su XPM anterior | State Calculation | Equipo del fork `[PM]` | `[PM]` (`modo-colombia.md` §4) | No: R-26 se cumple con o sin modo delta del motor `[P]` |
| 12 | Runtime JDK 17 de State Calculation (sin Nashorn) | State Calculation | Experian | `[C]` (`spec-sisben.md §13`; `Pregunta-R26.md §2`) | No |
| 13 | Descarte de secciones con todos sus valores nulos en el XPM o en Hydration | State Calculation | Equipo del XPM / Hydration `[PM]` | `[A:PA-007]` | Sí (State Calculation) |
| 14 | Reporting estándar de EDF (`Log_Sisben`, `RPT_SISBEN_*`) | Transversal | Plataforma `[PM]` | `[C]` fuera de las skills (`spec-sisben.md §14`; `hu-sisben.md` R-27) | No |
| 15 | Retención de `s3://colombia-data/sisben/acceptance/accepted/`: todos los deltas aceptados, sin expiración, para que Curation Stock reconstruya el estado completo | Curation Stock | Plataforma `[PM]` | `[C]` ruta (`spec-sisben.md §14`) · `[PM]` política de retención (RG-009) | Sí (Curation Stock) |
| 16 | Data Provisioning, consulta online y batch de `#sisben`, y dónde aplica QP sus bloqueos frente a `subscriberBlockStatus = NO_BLOQUEADO` | State Calculation (CA1), Synthesis | Dueño de Data Provisioning y dueño de QP `[PM]` | `[C]` consulta online y batch (`hu-sisben.md §5.6`) · `[PM]` aplicación de bloqueos (RG-010) | No |

## 3. Dependencias de personas y decisiones

| # | Decisión pendiente | Quién decide (`06` §4) | Fecha límite | Pregunta abierta |
|---|---|---|---|---|
| 1 | Visibilidad del estado (`idEstado`) en `#sisben` | PO (riesgo N4) | Antes de aprobar el insumo de State Calculation `[PM]` | PA-004 |
| 2 | Tratamiento de `marca = 1` (excluido de publicación) en el XPM | PO | Ídem | PA-005 |
| 3 | Campo o mecanismo de separación por fuente de `#sisben` | PO | Ídem | PA-006 |
| 4 | Sección `#sisben` nula para PIN sin eventos SISBEN | PO y dueño del XPM | Ídem | PA-007 |
| 5 | Publicar u omitir `standardizedIdName` nulo | Dueño de la spec y dueño del job de Pinning | Antes de aprobar el insumo de Curation `[PM]` | PA-008 |
| 6 | Validación contra Registraduría (BDIIREGI) | Dueño del job de Pinning de Colombia | Antes de aprobar el insumo de Pinning `[PM]` | PA-009 |
| 7 | Reenvío de novedades rechazadas en un delta | PO con el DNP | Antes de producción `[PM]` | PA-010 (no bloqueante) |

Decisiones ya tomadas, que no son dependencias abiertas: matcher y condición de unión (PA-001), job compartido con `reusePin = true` (PA-002), delta sin borrado y salidas por cambio de estado (PA-003) `[C]` (BIT-0003, BIT-0005, BIT-0007).

## 4. Dependencias entre etapas

| # | De | A | Qué se pasa | Estado |
|---|---|---|---|---|
| 1 | Análisis | Acceptance, Synthesis | `tipo_carga: delta` (de `contexto-ingesta.md` §1): `source-spec-acceptance.yaml` (`tipo_carga`) y `yaml-skill-synthesis.yaml` (`carga.tipo_carga`); prohíbe `inferDelete` y `shouldFilterDeletedEvents = true` | `[C]` (`spec-sisben.md §10.3`; HF-89) |
| 2 | Validation | Acceptance | `diagnostico_validation` del insumo de Acceptance sale de `source-spec-validation.yaml`; regla de registro y umbral (`handoff_acceptance`) | `[C]` (`spec-sisben.md` Anexo A) |
| 3 | Validation | Curation | Códigos sev. 3 (`SISBEN_INC_*`) por campo, que Curation publica estandarizados o anula con advertencia | `[C]` (`spec-sisben.md §10.4`) |
| 4 | Curation | Pinning | `standardizedIdType`, `standardizedIdNumber`, `standardizedIdName` con los nombres literales de `mapeo-campos.md` §2; nunca `null` | `[C]` nombres · `[A:PA-008]` el nombre nulo |
| 5 | Curation | State Calculation | Claves curadas que leen los DERIVED de la sección (`grupoSisben`, `nivelSisben`, `fechaDigitacion`, `fechaActualizacionCns`, `codDepartamentoSisben`, `codMunicipioSisben`) | `[C]` (`spec-sisben.md §10.1`, §13) |
| 6 | Pinning (job compartido) | Synthesis | Salida HC del job compartido de Colombia (`-pin-hc`) | `[C]` patrón (steering `07` §4) · `[PM]` en el fork |
| 7 | Synthesis | State Calculation | Valor más reciente por campo (LFP por defecto); un PIN que no viene en el corte conserva lo anterior | `[C]` (`spec-sisben.md §12`, §13) |

## Pendientes de este documento

| # | Pendiente | Estado |
|---|---|---|
| 1 | Dueños nominales de catálogos, fork y plataforma | `[PM]` |
| 2 | Fechas límite de las decisiones | `[PM]` |

## Pie de trazabilidad

- Fuentes: `spec-sisben.md` §1, §7, §9 a §14; `hu-sisben.md` §2, R-17, R-24 a R-27; `decisiones-externas/` (tres documentos); steering `06`, `07`, `10`, `11`; `edf-statecalc/references/modo-colombia.md`; `edf-pinning/references/comportamiento-colombia-matcher.md`.
- Última verificación de referencias: 2026-11-29.
