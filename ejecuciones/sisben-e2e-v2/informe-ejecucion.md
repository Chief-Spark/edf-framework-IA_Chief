# Informe de la corrida autónoma v2 de SISBEN (E2E)

Esta es la segunda ejecución de la ingesta SISBEN de punta a punta, desde cero. Hay dos diferencias con la primera corrida (`ejecuciones/sisben-e2e/`):

- **Fuentes:** `hu-sisben.md` y `spec-sisben.md` 1.0.3. Esta versión incorpora las decisiones humanas de `decisiones-externas/`: archivo delta, job de Pinning compartido con `reusePin = true`, matcher real de Colombia y JDK 17.
- **Framework:** la fusión 1.9.16 junta lo útil de la rama paralela del usuario con el 1.9.15. Las auditorías de esta corrida llevaron el framework hasta la **1.9.24**.

Datos de la corrida:

- **Rama:** `claude/busy-hawking-imdf99`.
- **Sin Kiro:** el Orquestador se emuló con `herramientas/orquestador_e2e.py`, y el validador se corrió después de cada cambio.
- **Datos:** solo sintéticos. No se compiló Scala ni Java y no se usó PowerShell.

> **Las aprobaciones son SIMULADAS** (Desarrollador `SIM-DEV-01`; PO `SIM-PO-01` para N4) y no reemplazan la aprobación humana real. Las **decisiones humanas reales** son PA-001..PA-003 (`decisiones-externas/`) y PA-017 (respuesta del usuario sobre Curation Stock). Quedan registradas como tales.

## 1. Resultado por etapa

| Etapa | Estado final | Aprobación | Evidencia diferida |
|---|---|---|---|
| 0 · `analisis` | aprobada | APR-002 (N1); ART-002 v1.1.2 por §3d (APR-013) | No aplica |
| 1 · `validation` | aprobada | APR-008 (alto) | RG-012 |
| 2 · `acceptance` | aprobada | APR-012 (alto); ART-023 por §3d con 1.9.22 (APR-017) | RG-014 |
| 3a · `curation_flow` | aprobada | APR-019 (alto) | RG-016 |
| 3b · `curation_stock` | aprobada | APR-026 (alto): SISBEN entra al **Stock compartido** de Colombia (PA-017, humana) | RG-021 |
| 4 · `pinning` | aprobada | APR-031 (alto): job compartido, bloque solo de verificación | RG-022 |
| 5 · `synthesis` | aprobada | APR-034 (alto) | RG-023 |
| 6 · `state_calculation` | **en_progreso** | ART-070..072 aprobados por el PO simulado (APR-025, APR-036, APR-037, N4) | No aplica (N4). Falta ART-073 |

**State Calculation** tiene sus tres artefactos de configuración aprobados, pero la etapa no se aprueba en esta corrida, por tres motivos:

- ART-073 (CA1 en el XPM compartido) solo se puede hacer en el fork.
- §3b no admite evidencia diferida en N4.
- La aprobación de la etapa es del PO real o del Aprobador designado.

La precondición de ART-073 está en `expedientes/sisben/propuestas/statecalc/lista-verificacion-fork.md`. Lo más crítico de esa lista: `aliasEnabled = true` y una prueba de entrada que confirme que `plugin.recentBy` se deserializa (HF-131). *Superado por AJ-004: la sección ya no lleva `plugin` y lo más crítico es `aliasEnabled = true` y la forma de lista de la sección (ver §9).*

## 2. Qué cambió frente a la primera corrida por las decisiones de los `.md`

| Tema | Corrida 1 (1.0.2) | Corrida 2 (1.0.3 y decisiones) |
|---|---|---|
| Tipo de carga | Carga completa; R-26 pedía quitar `#sisben` a quien no viniera | **Delta**: nada se borra por ausencia, las salidas llegan por `Estado` y QP queda fuera de alcance (PA-003). `inferDelete` y `shouldFilterDeletedEvents` están prohibidos con delta (HF-89..91) |
| Pinning | `reusePin = false` en un job propio, con dudas | **Job compartido** con `reusePin = true` heredado, sin configuración propia (PA-002); matcher real documentado (PA-001, HF-84) |
| State Calculation | Bloqueada: el filtro de vigencia exigía `where` (Nashorn) | **JDK 17** sin `where` ni `CALCULATED`; separación por fuente con `plugin.recentBy` (HF-88, PA-006); seis nulos para un PIN sin eventos SISBEN (SUP-APR-06/08, HF-130). Llega a tener sus artefactos aprobados. *Superado por AJ-004 (§9): el ambiente sí ejecuta `where` (PA-019) y el orden es `asOfPeriod`, sin `plugin`* |
| Curation Stock | Aprobada por referencia | **Stock compartido** de Colombia (PA-017): sin Stock propio y con riesgo de tumbar el job de todas las fuentes (RG-020) |

## 3. Dictámenes de auditoría

Todos los auditores fueron independientes y no veían el razonamiento del generador. Los informes están en `auditorias/<etapa>.md`.

| Etapa | Primer dictamen | Motivo principal | Final |
|---|---|---|---|
| Análisis e insumo de Validation | AJUSTES | El Anexo A de la spec no traía las reglas de fecha del nombre y la regla de ceros era una lista literal (AUD-E0-01/02 → HF-100) | APROBADO |
| Validation | AJUSTES | TRUNCADA_23 se generaba con 22 columnas (HF-101); un archivo sin marca de tiempo no recibía ERR_024 (PA-011 → D-05, por §3c) | APROBADO |
| Acceptance | AJUSTES | Delta sin novedades (PA-014); `filePattern` coherente con Validation (HF-107) | APROBADO |
| Curation | AJUSTES | Omisión de las `standardizedId*` nulas (PA-008 / SUP-APR-04); Ñ descompuesta (HF-121); diccionario compartido (HF-119) | APROBADO |
| Pinning | AJUSTES | Marcado `[C]` sobre comportamiento no ejecutado (AUD-P-01 → HF-125) | APROBADO |
| Synthesis | AJUSTES | Citas y pendientes; GDD frente a State Calculation (HF-132) | APROBADO |
| State Calculation | AJUSTES | `defaultValue "0"` visible como fecha de 1970 (PA-018); alternativa sin tocar Curation (SUP-APR-08, HF-130) | APROBADO (N4 simulado) |

## 4. Hallazgos del framework corregidos

Son 67 hallazgos, de HF-84 a HF-150, en `hallazgos-framework.md`. Cada uno se corrigió con su prueba de regresión.

| Versión | Qué corrige, lo principal |
|---|---|
| 1.9.16 | Fusión: matcher de Colombia, JDK 17 sin `where` ni `CALCULATED`, `tipo_carga` delta, fuentes «Full Load» marcadas `[S]`, QP (HF-84..92) |
| 1.9.17 | Semilla, `reusePIN` según el tipo de job, BDIIREGI, plantillas de análisis y checklist de Validation en el Modo 2 (HF-93..100) |
| 1.9.18 | Validation: fixture contra `esperado`, avisos, pruebas generadas; preguntas `bloquea: entrada\|aprobacion` (HF-101..106) |
| 1.9.19 | Ruta portable del insumo en el manifiesto (HF-108) |
| 1.9.20 | `verificar-claves` cruza el `filePattern` de Validation con el de Acceptance (HF-107) |
| 1.9.21 | Acceptance: cuerpo vacío decidido por el insumo, supuestos del analista, selección por `filePattern` (HF-109..111) |
| 1.9.22 | Acceptance, Análisis y Curation: diccionario compartido, ruta de lookup, NFC (HF-112..121) |
| 1.9.23 | Excepción estrecha de `name` repetido (HF-130); State Calculation contra el GDD (HF-132); marcado de Pinning; condición 4 por transición (HF-122..135) |
| 1.9.24 | Lote de cierre (HF-136..150), descrito en §7 |

También se corrigió la herramienta de la corrida (HC-06..10):
- versión, spec y `reuse_pin`;
- evento `propuesta`;
- preguntas cerradas y riesgos movidos de etapa;
- generadores guardados en `herramientas/`.

## 5. Decisiones simuladas que deben confirmar personas reales

| Decisión | Supuesto | Dueño |
|---|---|---|
| SUP-APR-01 | Si el cuerpo de la spec y la HU difieren de los literales del Anexo A, prevalecen el cuerpo y la HU (D-01..D-04 de Validation) | Dueño de la spec |
| SUP-APR-02 (PA-011) | El `filePattern` se amplía para que el archivo sin marca reciba ERR_024 (D-05, D-A01) | Dueño de la spec |
| SUP-APR-03 (PA-014) | Un delta con cuerpo vacío se rechaza | PO y dueño de la spec |
| SUP-APR-04 (PA-008) | Las `standardizedId*` nulas se omiten (RG-015) | Dueño de la spec y dueño del job de Pinning |
| SUP-APR-05 (PA-009) | BDIIREGI/RNEC es una dependencia externa a Pinning de SISBEN (RG-017) | Dueño del job de Pinning y PO |
| PA-004..PA-007 | Sin `idEstado`; `marca = 1` visible (RG-018); orden por `fechaActualizacionCns`; sección con nulos para un PIN sin SISBEN | PO real (N4) |
| SUP-APR-06/08 (PA-007, PA-018) | Seis nulos sin 0, con dos DERIVED `fechaActualizacionCns` (RG-019) | PO real (N4) y dueño del framework |
| PA-012 (parcial) | El contador de menores es del reporting estándar (RG-011) | PO, dueño del reporting y dueño de la spec |
| SUP-T2-001..003 | Supuestos del insumo de Acceptance | PO / dueño de la spec / Desarrollador |

## 6. Lo que queda para el fork, la plataforma y el PO real

| Riesgo o pregunta | Se cierra con |
|---|---|
| RG-012, 014, 016, 021, 022, 023 | Evidencia diferida de cada etapa: DAG sobre datos sintéticos, conteos, compilación, pruebas y Zephyr, en ese orden (prompt 05) |
| RG-020, RG-021 | Stock compartido: corrida de `collection-stock` con SISBEN y otra fuente, evento ilegible y reversión probada, **antes** de integrar al inner de producción |
| RG-004, RG-017, RG-003 | Verificación del matcher y de la lista del fork, proceso BDIIREGI, medición de PIN duplicados |
| RG-015, RG-019, RG-008, RG-018, RG-010 | Omisión de claves nulas, prueba de entrada de `recentBy` y ART-073, choques de nombres, `marca = 1` visible, bloqueos de QP frente a `NO_BLOQUEADO` |
| PA-010, 012, 013, 015, 016 | Preguntas no bloqueantes para el PO, el DNP, plataforma y el dueño de la spec |
| State Calculation | Ratificación del PO real de APR-025, APR-035..037 y PA-004..007/018; ART-073; certificación de 4 dimensiones |
| Spec 1.0.3 | Llevar D-01..D-05 al Anexo A; aclarar las rutas de §14 frente a PA-017 (AUD-C-20); confirmar SUP-APR-01..08 |

## 7. Verificación final (framework 1.9.24)

```
validation: 238 passed, 7 skipped
acceptance: 181 passed, 1 skipped
curation: 150 passed, 2 skipped
tests: 363 passed, 1 skipped
auditar-skills: AUDITORIA OK
validar-expediente --cruzado (v2 y corrida 1): EXPEDIENTE VALIDO
verificar-claves (insumos v2): RESULTADO: claves coherentes.
verificar-insumo-pinning (insumos v2): 1 error (HF-138, ver abajo)
```

**Cambios del lote 1.9.24 que no alteran lo aprobado.** Las aprobaciones se hicieron con el framework vigente en su momento. Lo que sigue queda para la próxima revisión, que no reabre la corrida:

| Artefacto | Qué cambia con 1.9.24 | Cómo se trata |
|---|---|---|
| ART-050 (insumo de Pinning) | El control nuevo de HF-138 da error: `instruccion_generacion.contenido_a_escribir.estado` marca `[C]` una regla sin cita | En la próxima versión, junto con AUD-P-11/14/15, por §3d-bis. Antes de integrar al fork |
| ART-053 (bloque de Pinning) | HF-141 parte 3 líneas de comentario | Se regenera con la nueva ART-050 por §3d (solo comentarios) |
| ART-062 (bloque de Synthesis) | Cambian la cabecera (script y hash), la línea de carga, la verificación de `shouldFilterDeletedEvents` (HF-147) y el pie, que ahora se arma con los pendientes del insumo. Ya no aparecen RG-010 ni «gdd-nombres-existentes», porque el insumo no los lista | En la próxima versión de ART-060 se agregan esos pendientes (con AUD-S-08/10); luego se regenera ART-062 por §3d |
| ART-034 (contrato) | Cita `PinningIOUtils.scala:23-30`; según el código es `:23-31` (HF-142) | Va en la próxima versión, junto con AUD-P-16, por §3d-bis |
| ART-061, ART-071, ART-072 | Sin cambios: salen idénticos byte a byte con los generadores nuevos de las skills | — |

**Adenda: alineado con 1.9.24.** Los pendientes de la tabla anterior ya se resolvieron con re-auditoría por diferencia y nueva aprobación (simulada), sin suspender transiciones ni volver a aprobar etapas:

| Artefacto | Revisión | Aprobación |
|---|---|---|
| ART-050 v1.2.0 | §3d-bis: HF-138, AUD-P-11/14/15 | APR-038 |
| ART-034 v1.1.3 | §3d-bis: HF-142, AUD-P-16 | APR-039 |
| ART-053 | §3d: solo cambian comentarios | APR-040 |
| ART-060 v1.2.0 | §3d-bis: HF-146/147, AUD-S-08/10 | APR-041 |
| ART-062 | §3d: generado con el script de la skill | APR-042 |

`verificar-insumo-pinning` da 0 errores. Quedan para la próxima versión, todos P2/P3:
- AUD-P-17;
- AUD-S-12;
- HF-151, por el que la cabecera de ART-062 todavía no declara el supuesto `domain`;
- HF-152.

## 8. Trazabilidad

| Archivo | Contenido |
|---|---|
| `decisiones-externas/` | Los tres documentos de decisión humana de origen |
| `expedientes/sisben/bitacora.md` | 268 eventos append-only (BIT-0001..BIT-0268) |
| `expedientes/sisben/estado-ingesta.json` | 37 aprobaciones, 18 preguntas, 23 riesgos |
| `registro-interacciones.md` | 70 interacciones con agentes y con el usuario (INT-001..INT-070) |
| `auditorias/` | Siete informes de auditoría |
| `hallazgos-framework.md` | HF-84..HF-150 y HC-06..HC-10, cada uno con su commit |
| `herramientas/` | Orquestador emulado y generadores de Synthesis y State Calculation de la corrida |

## 9. Adenda: AJ-002 a AJ-004 (2026-12-02 y 2026-12-03)

Después del cierre, los artefactos se entregaron a los repos del motor y el ambiente de Experian trajo tres ajustes. El detalle está en `traza-ajustes-experian.md`. Lo anterior de este informe queda como historia de la corrida.

| Ajuste | Qué cambió | Framework | Gobierno |
|---|---|---|---|
| AJ-002 | Llamadas al logger que no compilaban en Scala (HF-153) | 1.9.25 | §3d: APR-043 a APR-045 |
| AJ-003 | GDD de Synthesis `{name, fieldType, handler}`, handler LFP explícito, sin `description`, `"version": 1` (decisión humana, HF-154) | 1.9.26, 1.9.28 | §3c en cadena (abajo) |
| AJ-004 | El ambiente **sí ejecuta `where`** (PA-019, decisión humana): sección `sisben` con `where` sobre `isSISBEN`, `groupBy [tipoDocumento, numeroDocumento]`, aggregate sin `domain` y, por la decisión del 2026-12-03, **sin `plugin.recentBy`**: el orden es `asOfPeriod`. Curation emite la bandera `isSISBEN` (HF-155 a HF-159) | 1.9.27, 1.9.28 | §3c en cadena (abajo) |

**Qué deja sin objeto AJ-004.** La separación por fuente sin `where` (`plugin.recentBy` con `defaultValue`, HF-88), los seis nulos para un PIN sin SISBEN (PA-007 / SUP-APR-06), las dos entradas `fechaActualizacionCns` (PA-018 / SUP-APR-08, HF-130) y RG-019, también su parte HF-131. PA-006 cambia de mecanismo pero conserva la intención (el registro más reciente). Con `groupBy` la sección es una **lista** con un elemento por documento y un PIN sin SISBEN recibe la lista vacía: eso, con el `where`, se aparta de spec §13 y queda en RG-024 hasta la spec 1.0.4, el PO real y la confirmación de Hydration y Data Provisioning.

**Revisión §3c en cadena (aprobaciones simuladas).** Se suspendieron las transiciones desde acceptance (APR-016 y APR-022), curation_flow, curation_stock, pinning y synthesis, y las etapas siguientes volvieron a `no_iniciada`. Luego se re-aprobaron en orden, con las auditorías AUD-CUR3C, AUD-SYN3C, AUD-SC3C y la re-auditoría por diferencia AUD-DELTA: APR-046 a APR-060 (SIM-DEV-01, alto) y APR-061 a APR-064 (SIM-PO-01, N4 simulada: no habilita integrar, certificar ni producción). ART-050 y ART-053 de Pinning no cambiaron. State Calculation sigue `en_progreso`: falta ART-073 en el fork, cuya precondición es `propuestas/statecalc/lista-verificacion-fork.md`. Lo más crítico de esa lista ahora: `aliasEnabled = true`, que el `where` corra en el runtime del fork y que Hydration y Data Provisioning acepten la lista.

**Expediente al cierre de la adenda:** 64 aprobaciones, 19 preguntas (PA-019 es decisión humana real), 24 riesgos (22 abiertos), 345 eventos de bitácora (BIT-0001 a BIT-0345) e interacciones hasta INT-089. Validador: EXPEDIENTE VÁLIDO.
