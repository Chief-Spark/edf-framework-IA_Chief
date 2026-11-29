# Auditoría de la etapa 0 (`analisis`) y del insumo de Validation — SISBEN, corrida v2

| Campo | Valor |
|---|---|
| Versión | 1.0.0 |
| Fecha | 2026-11-29 |
| Estado | Dictamen del auditor independiente (INT-002). No aprueba: la aprobación la registra el Orquestador |
| Auditor | Auditor independiente de la etapa 0 (agente). No participó en INT-001 |
| Framework | EDF/Oxygen 1.9.16 (`VERSION`) |
| Fuentes | `expedientes/sisben/fuentes/hu-sisben.md` 1.0.3 y `spec-sisben.md` 1.0.3 (únicas fuentes de la ingesta); muestra `fuentes/muestra/`; `decisiones-externas/` (PA-001..PA-003, decisiones humanas); `.kiro/skills/edf-analisis/` (SKILL, references, plantillas); `.kiro/skills/edf-validation/` (SKILL, `assets/checklist-entrega.md`, generador); steering `00`, `04` a `08`, `11`; `edf-statecalc/references/modo-colombia.md`; `edf-pinning/references/`; `Motor-Oxigen/` (solo lectura) |

Rutas relativas a `ejecuciones/sisben-e2e-v2/` salvo que empiecen por `.kiro/`, `tools/` o `Motor-Oxigen/`. `EXP` = `expedientes/sisben`. El scratchpad del auditor es `/tmp/claude-0/-home-user-edf-framework-IA-Chief/17fd989e-8dfc-5ea8-ad37-44be188bb6cf/scratchpad/v2-aud-e0/` (`SCR`).

**Objetivo y alcance.** Revisar desde cero lo que entregó el analista en INT-001 y decidir si cada artefacto se puede aprobar. Cubre los artefactos, las preguntas y los riesgos nuevos, el respeto de las decisiones humanas y los defectos del framework HF-93..HF-99. No corrige nada: las correcciones se proponen.

Escala de severidad: **P0** = el artefacto produce un resultado incorrecto que nadie detectaría o rompe un guardrail; **P1** = una regla de la HU o la spec no queda implementada o una regla del framework se incumple, y hay que corregirlo antes de aprobar; **P2** = mejora o corrección menor que no cambia ningún valor desplegable.

## 1. Alcance

| ID | Artefacto | Ruta | Estado en el expediente | Auditado contra |
|---|---|---|---|---|
| ART-001 | `contexto-ingesta.md` | `EXP/analisis/contexto-ingesta.md` | `prevalidado` | HU, spec, `decisiones-externas/`, plantilla, steering `04` §4.3, `05` §3, `deteccion-ambiguedades.md` |
| ART-002 | `mapeo-campos.md` | `EXP/analisis/mapeo-campos.md` | `prevalidado` | spec §3, §10.1, §11, §12; steering `07` §3, §5.1; plantilla |
| ART-003 | `dependencias.md` | `EXP/analisis/dependencias.md` | `prevalidado` | spec §9 a §14; HU §2, §5; plantilla |
| ART-004 | `plan-de-ruta.md` | `EXP/analisis/plan-de-ruta.md` | `prevalidado` | steering `06` §2; plantilla; `edf-orquestador/references/04` |
| ART-010 | `source-spec-validation.yaml` | `EXP/insumos/source-spec-validation.yaml` | `prevalidado` | spec §2 a §9, §15 y Anexo A; HU §4.1 a §4.4 y §5.1; `edf-validation/SKILL.md`; `checklist-entrega.md`; generador y prevalidador |
| PA-004..PA-010 | Preguntas propuestas | `EXP/estado-ingesta.json:630-712`; fichas en ART-001 §6 | `abierta` | `deteccion-ambiguedades.md` §3, §4, §7; steering `00` §6 |
| RG-003..RG-008 | Riesgos propuestos | `EXP/estado-ingesta.json:731-778`; ART-001 §7 | `abierto` | steering `06` §2; fuentes |
| PA-001..PA-003 | Decisiones humanas | `decisiones-externas/` | `resuelta` | Solo se verifica que se respetan |
| HF-93..HF-99 | Defectos del framework | `hallazgos-framework.md:18-24` | `pendiente` | Archivos citados en cada HF |

## 2. Dictamen por artefacto

| ID | Dictamen | Motivo | Hallazgos |
|---|---|---|---|
| ART-001 | **AJUSTES** | Completo, citado y con el checklist de `04` §4.3 marcado con evidencia. Hay que retirar alternativas que reabren PA-003 o violan R-26, reformular PA-004, agregar las consecuencias del delta que faltan y reflejar AUD-E0-01/02 (la regla 3 y el gate de §6 dan por implementadas RA-02..RA-04) | AUD-E0-01, 02, 05, 06, 07, 08 |
| ART-002 | **APROBADO** | 22 de 22 campos y 10 del proceso, nueve dimensiones, PII según R-28 y spec §10.1, nombres curados literales de §10.1. Una sola corrección menor de marcador (D1), que no cambia ningún valor | AUD-E0-08 |
| ART-003 | **APROBADO** | Dependencias con dueño o `[PM]`, columna `Bloquea` coherente con las preguntas. Se recomienda agregar dos dependencias (P2), sin efecto en la aprobación | AUD-E0-07 |
| ART-004 | **AJUSTES** | Consecuencia de AUD-E0-01/02: la fila 1 dice que el insumo está listo y que ninguna pregunta afecta a Validation. El resto (orden de cierre, riesgo N2 a N4, modo Colombia) es correcto | AUD-E0-01, 02 |
| ART-010 | **AJUSTES** | El cuerpo es idéntico al Anexo A (verificado con `diff`) y pasa `--solo-verificar`, pero no implementa RA-02, RA-03 y RA-04 y deja pasar como válidos números de documento formados solo por ceros. Además, no declara `supuestos_resueltos`. Incumple tres puntos de `checklist-entrega.md` | AUD-E0-01, 02, 03, 04 |

Ningún hallazgo es P0. Los dos P1 de artefacto (AUD-E0-01 y AUD-E0-02) caen en el insumo de Validation, que se aprueba junto con la etapa 0 (`deteccion-ambiguedades.md` §4). Por eso **la etapa 0 no está lista para aprobar** hasta corregir ART-010. La corrección no necesita una pregunta abierta: la HU y la spec son explícitas (steering `00` §6). Basta una desviación declarada respecto al Anexo A.

## 3. Verificaciones ejecutadas por el auditor

| # | Verificación | Comando (desde la raíz del repositorio) | Resultado |
|---|---|---|---|
| V1 | Insumo = Anexo A | `diff` del bloque `yaml` del Anexo A (`spec-sisben.md:397-568`) contra el insumo | Solo difiere la cabecera de comentarios (líneas 1-22). Cuerpo idéntico |
| V2 | Esquema y reglas del generador | `python3 .kiro/skills/edf-validation/scripts/render_templates.py --spec EXP/insumos/source-spec-validation.yaml --solo-verificar` | `source-spec OK (22 campos, 29 códigos).` rc 0 |
| V3 | Generación completa | `… render_templates.py --spec … --out SCR/gen-validation/` | 18 archivos, rc 0. `manifest.json`: 17 supuestos abiertos. `SISBENSpec.scala:177-179`: `periodoNoFuturo = false`, `recepcionNoFutura = false`, `recepcionDesdeInicioPeriodo = false` |
| V4 | Prevalidación de la muestra frente a spec §15 | `python3 .kiro/skills/edf-validation/scripts/prevalidar_archivo.py --spec … --archivo EXP/fuentes/muestra/SISBEN_EXPERIAN_202601.20260205093000-0500.txt --hoy 2026-11-17 --detalle` (con y sin `--lookups`) | 21 registros, 1 filtrado, 20 validados, 1 con sev. 1 (línea 21, `SISBEN_ERR_016`), 0 duplicados, RQS 0.95, acepta 19. **Coincide con §15** |
| V5 | RA-03 con el insumo actual | V4 con `--hoy 2026-01-15` (recepción 2026-02-05, posterior a la fecha de referencia) | `VALIDADO`: el archivo **no** se rechaza (debería dar `SISBEN_ERR_024`, `spec-sisben.md:54`) |
| V6 | Variante con las reglas de fecha del nombre | Insumo + `periodo_no_futuro`, `recepcion_no_futura`, `recepcion_desde_inicio_periodo` (`SCR/prueba-reglas-nombre.yaml`) | `--solo-verificar` OK; 18 archivos y 3 pruebas nuevas; muestra = §15 con `--hoy` 2026-11-17 y 2026-11-29; con `--hoy 2026-01-15` → `MARCADOR` (rechazo del archivo) |
| V7 | Solo ceros con el insumo actual | Archivo sintético `SCR/casos/` (registro base de la muestra con `num_documento` `0000`, `00 00`, 16 ceros, `  000`) | `0000` y `  000` → `SISBEN_ERR_029`; `00 00` y 16 ceros → **sin ningún código** (RQS 1) |
| V8 | Variante completa | V6 + `RV-SIS-05` como `tipo: solo_ceros` + `supuestos_resueltos` (F-07, F-09, F-11, F-14, VAL-SP07) (`SCR/prueba-completa.yaml`) | `--solo-verificar` OK; los cuatro casos de V7 → `SISBEN_ERR_029`; muestra = §15; supuestos abiertos del manifiesto: 12 |
| V9 | Duplicados con ceros a la izquierda (HU §5.1) | Archivo sintético `SCR/casos-dup/` (`1000000199` el 01/01/2026, `0001000000199` el 15/01/2026) | La línea del 01/01 queda `OxygenDuplicate`, la del 15/01 se conserva: cumple R-19. El fixture del Anexo A no prueba este caso (AUD-E0-04) |
| V10 | BOM inicial | Muestra con BOM UTF-8 (`SCR/casos-bom/`) | Header válido, 20 validados: cumple R-03 con `encoding: null` |
| V11 | Compuerta de la etapa 0 | `python3 tools/verificar-insumos-etapa0.py --id sisben --raiz ejecuciones/sisben-e2e-v2` | `OK: la ingesta sisben tiene la HU y la spec de Confluence.` rc 0 |
| V12 | Coherencia de claves | `python3 tools/verificar-claves.py --dir EXP/insumos` | `Aún no hay source-spec-curation.yaml ni insumos aguas abajo: nada que cruzar.` rc 0 (esperado en esta etapa) |
| V13 | Expediente y bitácora | `python3 tools/validar-expediente.py EXP/estado-ingesta.json --cruzado EXP/bitacora.md` | Esquema 1.1.0 OK; 23 eventos crecientes; ninguna transición habilitada sin aprobación. rc 0 |
| V14 | Valores copiados de ejemplos | Números de 6+ dígitos de los cuatro documentos frente a los de `.kiro/skills/*/assets/examples/sisben/` y steering `11` §5 | Ninguna coincidencia. Los valores citados salen de la HU y la spec. El insumo no se parece al ejemplo de `edf-validation` (224 líneas de diferencia) |
| V15 | PII | Lectura completa de los cinco artefactos y de la bitácora | Solo nombres de campo, códigos y valores sintéticos de la HU y la spec. Sin PII |

No se usaron `git`, `mvn`, `java` ni PowerShell. No se modificó ningún archivo fuera de este informe y del scratchpad.

## 4. Preguntas PA-004..PA-010

| PA | Etapa / bloqueante propuestos | Veredicto | Comentario |
|---|---|---|---|
| PA-004 | `state_calculation` / sí | **Se mantiene, con ajuste** (AUD-E0-05, 06) | La spec §13 sí responde (seis atributos) y HU R-26 se cumple con ellos («actualizan el registro»). No es una contradicción (patrón 2): es una consecuencia de producto N4 que el PO debe confirmar. Que sea bloqueante es defendible («en la duda, bloqueante»). Hay que sacarla de §4 y quitar la alternativa (c) |
| PA-005 | `state_calculation` / sí | **Se mantiene** | Hay una tensión real dentro de la HU: R-02 cuenta «excluido de publicación» como cambio de estado, el catálogo 203 lo define como `MARCA` y R-11 dice que la marca no filtra. Hay que quitar o marcar la alternativa (c) |
| PA-006 | `state_calculation` / sí | **Se mantiene** | La spec no nombra el campo de orden. `modo-colombia.md` §3 dice que sale de la spec o del PO. La alternativa (d) viola R-26 (AUD-E0-05) |
| PA-007 | `state_calculation` / sí | **Se mantiene** | Bien sustentada en `modo-colombia.md` §2 (`CalculationStateCalculator.scala:146-163`). Depende de un `[PM]` del fork |
| PA-008 | `curation_flow` / sí | **Se mantiene** | La tensión entre la spec (§10.1 «nulo») y steering `11` §3 (clave ausente, nunca `null`) es real. Precedente: en la corrida anterior quedó como desviación aceptada RG-019 (`comportamiento-colombia-matcher.md` §5). Conviene citarlo en la ficha |
| PA-009 | `pinning` / sí | **Se mantiene** | Correcta: ni la condición de unión ni el matcher incluyen BDIIREGI (`decisiones-pendientes.md:27`) |
| PA-010 | `acceptance` / no | **Se mantiene** | Bien acotada: no cambia el insumo de Acceptance, cambia la operación |
| Falta | — | **Ninguna pregunta falta** | Lo que falta en Validation (AUD-E0-01/02) lo responden la HU y la spec. Es una corrección del insumo, no una pregunta. Las dos consecuencias del delta que faltan (AUD-E0-07) son riesgos, no preguntas |

Ninguna pregunta tiene `etapa_afectada` ∈ {`analisis`, `validation`}: el gate de la etapa 0 queda supeditado solo a corregir ART-010.

## 5. Riesgos RG-003..RG-008

| RG | Nivel / etapa | Veredicto | Comentario |
|---|---|---|---|
| RG-003 | alto / `pinning` | Correcto, ampliar | Agregar el efecto sobre la certificación de unicidad 0 % por la llave de identidad (steering `07:146`): un PIN nuevo con el mismo documento la incumple |
| RG-004 | alto / `pinning` | Correcto | Coincide con `comportamiento-colombia-matcher.md:15-18` |
| RG-005 | medio / `validation` | Correcto | Confirmado: los 21 registros de la muestra tienen `Estado = 0` (V14) |
| RG-006 | alto / `acceptance` | Correcto | Va con PA-010 |
| RG-007 | medio / `validation` | Correcto en ART-001; redacción del JSON a corregir | `estado-ingesta.json:765` lo da por hecho («es el tamaño de toda la población y no cuadra»). `contexto-ingesta.md:228` plantea las dos lecturas. Debe quedar la segunda (AUD-E0-09) |
| RG-008 | alto / `state_calculation` | Correcto | Coincide con `modo-colombia.md` §1 |
| Faltan | — | Dos riesgos | Curation Stock con delta y QP frente a `subscriberBlockStatus` constante (AUD-E0-07) |

## 6. Decisiones humanas PA-001..PA-003

| Decisión | ¿Se respeta? | Evidencia |
|---|---|---|
| PA-001 (opción A: condición de unión del matcher) | Sí | `contexto-ingesta.md:31`; `mapeo-campos.md:18`; ninguna «prioridad 2» |
| PA-002 (job compartido, `reusePin = true`, sin configuración propia) | Sí | `contexto-ingesta.md:25`; `plan-de-ruta.md:18` («valor vigente esperado `true`, sin escribirlo»); `dependencias.md:34` |
| PA-003 (delta, sin borrado por ausencia, salidas por `Estado`, QP fuera de alcance; JDK 17) | Sí en lo que afirman los artefactos; **no** en tres alternativas de las fichas | `contexto-ingesta.md:27-29, 34`; ningún `inferDelete` ni `shouldFilterDeletedEvents = true`. Las alternativas PA-004 (c), PA-005 (c) y PA-006 (d) reabren lo decidido (AUD-E0-05) |

## 7. Consecuencias del delta por etapa

| Etapa | Consecuencia | ¿Recogida? | Dónde |
|---|---|---|---|
| Validation | Duplicados solo dentro del archivo; volumen del delta | Sí | R-19; RG-007 |
| Validation | Las salidas (`Estado` ≠ 0) deben traer `Grupo` y `Nivel` | Sí | RG-005 |
| Acceptance | Sin `inferDelete` ni borrado explícito; `tipo_carga: delta` | Sí | `contexto-ingesta.md:29`; `dependencias.md:32, 63` |
| Acceptance | Una novedad rechazada no la repone el archivo siguiente | Sí | PA-010, RG-006 |
| Curation Flow | Sin cambios por el delta | Sí | — |
| **Curation Stock** | Al recurar en stock deben entrar **todos** los deltas aceptados. Retirar un archivo de aceptación es la única forma de quitar información (`decisiones-externas/Pregunta-R26.md:81`) | **No** | AUD-E0-07 |
| Pinning | `reusePin = true` es coherente con el delta; RG-003 | Sí | PA-002 |
| **Synthesis** | `shouldFilterDeletedEvents = false`; LFP | Sí | `contexto-ingesta.md:29` |
| **Synthesis** | Con LFP, la constante `subscriberBlockStatus = NO_BLOQUEADO` de cada delta podría revertir un bloqueo de QP | **No** | AUD-E0-07 |
| State Calculation | El PIN que no viene conserva su sección; `deltaMode` del fork | Sí | R-26; `dependencias.md:40` |
| State Calculation | La salida no es visible en `#sisben` | Sí | PA-004 |

## 8. Hallazgos

| ID | Clasificación | Severidad | Hallazgo | Evidencia | Corrección propuesta |
|---|---|---|---|---|---|
| AUD-E0-01 | insumo (origen: spec, Anexo A) | **P1** | El insumo no implementa RA-02 (periodo futuro), RA-03 (recepción futura) ni RA-04 (recepción anterior al periodo). El generador las implementa solo con las claves de la 1.9.2 en `archivo.nombre`, y el Anexo A no las trae. Además, el insumo declara «Desviaciones: ninguna» y dice cubrir spec §2 a §9. Un archivo con recepción futura se valida (V5). El escenario de la HU «Periodo futuro o recepción anterior al periodo se rechaza» fallaría | `spec-sisben.md:53-55`; `hu-sisben.md:127-129`; `EXP/insumos/source-spec-validation.yaml:4, 14, 46-51`; `.kiro/skills/edf-validation/SKILL.md:101`; `.kiro/skills/edf-validation/assets/checklist-entrega.md:24-25`; `SCR/gen-validation/…/config/SISBENSpec.scala:177-179`; V5, V6 | Agregar `periodo_no_futuro: true`, `recepcion_no_futura: true` y `recepcion_desde_inicio_periodo: true` en `archivo.nombre`, como desviación declarada en la cabecera (causa: spec §2 RA-02..RA-04 y HU §5.1). Verificado en V6. Avisar al dueño de la spec para que actualice el Anexo A. Ajustar `contexto-ingesta.md` (regla 3 y nota del gate) y `plan-de-ruta.md:15` |
| AUD-E0-02 | insumo (origen: spec, Anexo A) | **P1** | `RV-SIS-05` va como lista literal de 1 a 15 ceros. Un `num_documento` con espacios internos (`00 00`) o con más de 15 ceros pasa **sin ningún código** (RQS 1), contra HU R-18 y spec §3 pos. 15 («primero se quitan espacios»). Aguas abajo queda un `standardizedIdNumber` vacío: regla 0 del matcher, PIN nuevo | `hu-sisben.md:79`; `spec-sisben.md:84, 107`; `EXP/insumos/source-spec-validation.yaml:87`; `.kiro/skills/edf-validation/SKILL.md:102`; `checklist-entrega.md:25` (AUD-V-03); `comportamiento-colombia-matcher.md:49-50`; V7, V8 | Reemplazar la regla por `{id: RV-SIS-05, tipo: solo_ceros, campo: NUM_DOCUMENTO, codigo: SISBEN_ERR_029, severidad: "1", causa: DOCUMENTO_CERO}`, como desviación declarada. Verificado en V8. Avisar al dueño de la spec |
| AUD-E0-03 | insumo | P2 | Sin `supuestos_resueltos`: el manifiesto deja abiertos 17 `ASSUMPTION`, y la spec ya fija F-07 (§2, siempre `REGULAR`), F-09 (§8, `SISBEN_ERR_026`), F-11 (§2 RA-01, RA-05; §7 RQ-05), F-14 (§6), VAL-SP03 (§6, «sin tipo o sin número no se agrupa») y VAL-SP07 (§2, `fileAsOfDate`) | `SCR/gen-validation/manifest.json`; `checklist-entrega.md:9-10`; `.kiro/skills/edf-validation/SKILL.md:103` | Declararlos en `supuestos_resueltos` con su cita (V8 lo verifica con cinco; agregar VAL-SP03). Evaluar F-12 con spec §9 |
| AUD-E0-04 | spec | P2 | El fixture del Anexo A no prueba cuatro escenarios de HU §5.1: periodo futuro o recepción fuera de rango, fila con 23 columnas (solo hay 10), duplicado con ceros a la izquierda (la HU usa `0001000000199`, el fixture repite el número normalizado) y un registro válido con `Estado` ≠ 0 (RG-005). La cabecera de verificación de la spec cita `render-templates.jar`, deprecado desde la 1.4.0 | `hu-sisben.md:127-137, 216-220`; `EXP/insumos/source-spec-validation.yaml:191-193`; `spec-sisben.md:12`; `.kiro/skills/edf-validation/scripts/DEPRECADOS.md`; V9 | Proponer al dueño de la spec casos con `columnas: 23`, `grupo_duplicado`, `nombres_invalidos` y un `Estado = 10` válido, más la actualización de la cabecera. No bloquea: V9 muestra que el comportamiento ya es correcto |
| AUD-E0-05 | artefacto (ART-001) | P2 | Hay alternativas presentadas al PO que contradicen decisiones registradas. PA-004 (c) y PA-005 (c), «retirar o anular la sección», reabren PA-003 («no quita información»; «correspondería a un QP»). PA-006 (d), «aceptar la sección con nulos cuando el evento más reciente es de otra fuente», viola R-26 y el escenario «Persona que no viene en el corte» | `EXP/analisis/contexto-ingesta.md:130, 144, 158`; `decisiones-externas/Pregunta-R26.md:77, 98`; `hu-sisben.md:97, 335-337` | Quitar esas alternativas o marcarlas «excluida por PA-003» o «incompatible con R-26». Las preguntas del JSON no cambian |
| AUD-E0-06 | artefacto (ART-001) | P2 | PA-004 aparece como contradicción (§4 #1, patrón 2). La spec §13 la responde y R-26 se cumple con los seis atributos (steering `00` §6; `deteccion-ambiguedades.md` §7: «un dato que la fuente sí da y que parece raro»). Es una confirmación de producto N4 | `EXP/analisis/contexto-ingesta.md:92, 124`; `spec-sisben.md:335-346`; `.kiro/steering/00-framework-edf.md:97`; `deteccion-ambiguedades.md:129` | Sacarla de §4, cambiar el patrón (1 o 6) y explicar que sigue bloqueante por N4 y por la regla de la duda. Opcional: registrarla además como riesgo de State Calculation |
| AUD-E0-07 | artefacto (ART-001, ART-003) | P2 | Faltan dos consecuencias del delta y una del RG-003. (a) **Curation Stock**: la recuración debe incluir todos los deltas aceptados; depende de la retención de `acceptance/accepted/`. La etapa `curation_stock` no tiene ningún riesgo. (b) **QP frente a Synthesis**: Curation publica `subscriberBlockStatus = NO_BLOQUEADO` como constante y LFP toma el evento más reciente; un delta posterior podría revertir un bloqueo de QP, incluso uno permanente. (c) RG-003 frente a la certificación de unicidad. Falta también la dependencia de Data Provisioning (online y batch) | `decisiones-externas/Pregunta-R26.md:81, 89-92`; `spec-sisben.md:279, 329-333`; `EXP/estado-ingesta.json:399`; `.kiro/steering/07-contratos-frontera.md:146`; `hu-sisben.md:347-348` | Proponer RG-009 (`curation_stock`, medio: retención de los deltas aceptados) y RG-010 (`synthesis`, alto: interacción de QP con la constante, a confirmar con el dueño de QP; no bloquea porque QP está fuera de alcance). Ampliar la mitigación de RG-003. Agregar en `dependencias.md` la retención de `accepted/` y Data Provisioning |
| AUD-E0-08 | artefacto (ART-001, ART-002) | P2 | Marcadores. En `mapeo-campos.md` D1, la columna `Estado` lleva `[P]`, que no es «`[C]` o lista de marcadores abiertos», y el efecto «nulo con advertencia `ARCHIVO_NO_RECONOCIDO`» choca con «Siempre presente». En `contexto-ingesta.md:34` hay consecuencias abiertas dentro de una fila `[C]` sin `[A:PA-006]` ni `[A:PA-007]` junto al hecho. La inferencia de `:129` va sin marcador | `EXP/analisis/mapeo-campos.md:54`; `.kiro/skills/edf-analisis/assets/templates/mapeo-campos.md.tpl:15`; `.kiro/skills/edf-analisis/SKILL.md:37`; `.kiro/steering/05-convenciones.md:50` | D1: efecto `—` (RA-01 garantiza el nombre) o `[A:sin-clasificar]`, y `Estado` `[C]`. En `:34`, poner los marcadores junto a cada consecuencia |
| AUD-E0-09 | framework (Orquestador emulado) | P2 | El texto de RG-007 en el expediente afirma más que el artefacto | `EXP/estado-ingesta.json:765`; `EXP/analisis/contexto-ingesta.md:228` | Corregir con un evento `correccion` que use la redacción de ART-001 |
| AUD-E0-10 | framework (herramienta de la corrida) | P2 | El registro de ART-001..004 y ART-010 como `prevalidado` no dejó ningún evento `propuesta` en la bitácora, contra el paso 6 del prompt 08. `cmd_artefacto` no escribe evento y `validar-expediente.py` no lo detecta. INT-001 cita BIT-0010..0022, que son solo preguntas y riesgos. `origen` de PA-005, PA-007..PA-010 sin cita de fuente | `.kiro/skills/edf-orquestador/prompts/08-registrar-artefactos.md:23`; `herramientas/orquestador_e2e.py:138-160`; `EXP/bitacora.md:175-392`; `EXP/estado-ingesta.json:644, 668-704` | HC-07: que `cmd_artefacto` agregue el evento `propuesta`. Registrar ahora un `BIT` `propuesta` para los cinco artefactos. Completar `origen` con las citas de las fichas |
| AUD-E0-11 | framework | **P1** | Es la causa de AUD-E0-01/02 y la propongo como **HF-100**. La verificación de Validation en `edf-analisis` Modo 2 se queda en `--solo-verificar`, que da OK con las reglas de fecha del nombre inactivas y con la lista literal de ceros. Los puntos de `checklist-entrega.md` §1-§2 (AUD-V-02, AUD-V-03, AUD-V-08) no figuran en la verificación del analista. El insumo se dio por verificado y no implementa reglas explícitas de la spec | `.kiro/skills/edf-analisis/SKILL.md:101`; `checklist-entrega.md:9-10, 24-25`; V2 frente a V5 y V7 | En `edf-analisis` Modo 2 paso 4, aplicar `checklist-entrega.md` §1-§2 al insumo y copiar un anexo de spec con las claves vigentes que la spec exija, como desviación declarada. En `render_templates.py --solo-verificar`, avisar cuando el regex tiene grupos `periodo` y `marca_tiempo` sin ninguna regla de fecha activa, y cuando un `valor_con_codigo_propio` solo lista ceros. Regresión: el insumo de esta corrida |

## 9. Defectos del framework HF-93..HF-99

| HF | Severidad propuesta | Veredicto | Evidencia verificada | Nota |
|---|---|---|---|---|
| HF-93 | P1 | **Confirmado (P1), con ampliación** | `.kiro/skills/edf-orquestador/templates/estado-ingesta.seed.json:504`: «CALCULATED solo sobre campos Foundation declarados (HF-77)», contra «nunca CALCULATED» (`modo-colombia.md:5`; steering `07:148`). `:521`: «JDK y Nashorn OQ-TR-2», cuando OQ-TR-2 está cerrada para la generación (steering `07:148`) | Ampliación: `:521` también pide «casos de PIN de otra fuente sin la sección». Sin `where`, el motor les da la sección con nulos (`modo-colombia.md:23`). Es justo lo que pregunta PA-007. Copiado en `EXP/estado-ingesta.json:546, 563` |
| HF-94 | P1 | **Confirmado (P1)** | `.kiro/steering/02-lexico-edf.md:152` («`false` para una ingesta nueva», `[C]`); `03-pipeline.md:121` (`[C]`); `07-contratos-frontera.md:127`; `edf-orquestador/prompts/00-iniciar-ingesta.md:24` («`false` en ingesta nueva») | Steering `00` §6 deja ganar a la spec solo cuando el steering deja el punto abierto. Aquí el steering lo da `[C]` y choca con PA-002. `comportamiento-colombia-matcher.md:129` ya lo limita a SISBEN, pero el steering no |
| HF-95 | P2 | **Confirmado (P2), con ampliación** | `.kiro/steering/07-contratos-frontera.md:126` (`[C]`, «validación binaria contra Registraduría»); `edf-pinning/references/decisiones-pendientes.md:27` (sin implementación, pendiente) | La misma afirmación `[C]` está en `02-lexico-edf.md:150` y `03-pipeline.md:83`. Es la base de PA-009 |
| HF-96 | P2 | **Confirmado (P2)** | `.kiro/skills/edf-analisis/references/deteccion-ambiguedades.md:116-117`: pasos 7a (tipo de carga) y 7b (matcher), sin paso para JDK 17 o modo Colombia de State Calculation | El analista encontró PA-006 y PA-007 sin el paso, leyendo `modo-colombia.md`. El riesgo es de reproducibilidad (`04` §1) |
| HF-97 | P2 | **Confirmado (P2)** | `contexto-ingesta.md.tpl:49` (4 columnas, contra las 7 de `04-reglas-analisis.md:139-149`, ID `SUP-<tipo>-<NNN>`); `:59` (sin nivel ni `etapa_afectada`, que el expediente sí exige en `riesgos[]`) | Además, las tablas de riesgos y de plan de las plantillas no tienen `Estado` ni `Fuente` (steering `05` §8). Esto explica parte de AUD-E0-08 |
| HF-98 | P2 | **Confirmado (P2)** | `mapeo-campos.md.tpl:9, 27`: una fila por campo de la fuente, sin sección para los campos que agrega el proceso, que steering `07-contratos-frontera.md:44-46` (§2.1) manda declarar | El analista lo resolvió con una §2 propia, que sí aporta |
| HF-99 | P2 | **Confirmado (P2)** | `.kiro/skills/edf-analisis/SKILL.md:105-106` indica `<ingesta-id>` sin `--dir`; `tools/verificar-claves.py:4-7` y `tools/verificar-insumo-pinning.py:4-10` documentan `--dir` | No hay falso verde: sin `--dir`, las herramientas salen con rc 2 y una pista (HF-70). El mismo vacío está en `prompts/08-registrar-artefactos.md` (paso 7, `validar-expedientes.py <id>`) |
| HF-100 (nuevo) | P1 | Propuesto | AUD-E0-11 | — |
| HC-07 (nuevo) | — | Propuesto | AUD-E0-10 | Herramienta de la corrida |

## 10. Resultado para el Orquestador

1. ART-010 vuelve al analista con AUD-E0-01, 02 y 03. El fixture (AUD-E0-04) se propone al dueño de la spec y no frena esta etapa.
2. ART-001 y ART-004 vuelven con AUD-E0-05 a 08. ART-002 y ART-003 se pueden aprobar tal como están. Sus P2 se corrigen en la misma iteración.
3. Las preguntas PA-004..PA-010 se mantienen con su `etapa_afectada` y su `bloqueante`. Ninguna frena la etapa 0.
4. Se proponen dos riesgos nuevos (RG-009 `curation_stock`, RG-010 `synthesis`) y una corrección de RG-007.
5. Se confirman HF-93..HF-99. Se proponen HF-100 (P1) y HC-07.

Después de corregir, hay que repetir V2, V4, V5 y V7 con el insumo nuevo. El resultado esperado es el de V6 y V8, con la muestra igual a §15.

## 11. Re-auditoría por diferencia (2026-11-29)

Alcance: lo que cambió tras AUD-E0-01..08. Son ART-010 v1.1.0 (`sha256 0b373e6536aafa9f130c632410b33adcc4c6cc610ce29039a65e59ce4825700c`, verificado), ART-001 v1.1.0, ART-002 a ART-004 v1.1.0, RG-003 ampliado, RG-009 y RG-010 nuevos, y BIT-0024 a BIT-0028. HF-93..HF-100 no se esperan (1.9.17). Salidas en `SCR/reaud/`.

### 11.1 Verificaciones repetidas

| # | Verificación | Resultado |
|---|---|---|
| R1 | Diferencia del cuerpo frente al Anexo A | Solo las desviaciones D-01 a D-04, que la cabecera declara con su causa (`source-spec-validation.yaml:15-28`). Ningún otro cambio |
| R2 | `render_templates.py --solo-verificar` | `source-spec OK (22 campos, 29 códigos).` rc 0 |
| R3 | Generación completa en `SCR/reaud/gen/` | 18 archivos, rc 0. `SISBENSpec.scala`: las tres reglas de fecha del nombre en `true`; `SoloCeros(id = "RV-SIS-05", …)`. Pruebas nuevas: las tres reglas de fecha, `nombres_invalidos`, `TRUNCADA_23`, `ESTADO_10` y `DUP_RECIENTE` con ceros a la izquierda. Supuestos abiertos del manifiesto: 10 (antes 17); los siete de D-03 salen como `RESUELTO` |
| R4 | Prevalidación de la muestra (`--hoy` 2026-11-17 y 2026-11-29; con BOM) | 21 / 1 filtrado / 20 validados / 1 con sev. 1 / 0 duplicados / RQS 0.95 / 19 aceptados: **= spec §15** |
| V5 | Recepción futura (`--hoy 2026-01-15`) | `MARCADOR`: archivo rechazado. Además, `RT_SISBEN_EXPERIAN_…` → `MARCADOR` |
| V7 | Solo ceros (`0000`, `00 00`, 16 ceros, `  000`) | Los cuatro dan `SISBEN_ERR_029` |
| V9 | Duplicado `1000000199` / `0001000000199` | El del 01/01/2026 queda `OxygenDuplicate`, el del 15/01/2026 se conserva |
| R5 | `verificar-insumos-etapa0.py`, `verificar-claves.py --dir`, `validar-expediente.py --cruzado` | OK / nada que cruzar (rc 0) / esquema OK, 28 eventos, ninguna transición sin aprobación |

### 11.2 Cierre de los hallazgos

| Hallazgo | Estado | Evidencia |
|---|---|---|
| AUD-E0-01 | **Cerrado** | D-01; R3; V5 |
| AUD-E0-02 | **Cerrado** | D-02; R3; V7 |
| AUD-E0-03 | **Cerrado** | D-03 (F-07, F-09, F-11, F-12, F-14, VAL-SP03, VAL-SP07); R3 |
| AUD-E0-04 | **Cerrado en el insumo**; queda llevarlo a la spec | D-04; R3; `contexto-ingesta.md:258` deja el `[PM]` para el dueño de la spec |
| AUD-E0-05 | **Cerrado** | `contexto-ingesta.md:131, 145, 159`: las alternativas quedan tachadas y marcadas «excluida por PA-003» o «incompatible con R-26» |
| AUD-E0-06 | **Cerrado** | `contexto-ingesta.md:90, 125-126`: PA-004 sale de §4, pasa a patrón 1 y sigue bloqueante con su justificación |
| AUD-E0-07 | **Cerrado** | RG-009 y RG-010 (`contexto-ingesta.md:231-232`; JSON; BIT-0027, BIT-0028); RG-003 ampliado; `dependencias.md:44-45`; `plan-de-ruta.md:17, 19, 54-55` |
| AUD-E0-08 | **Cerrado** | `mapeo-campos.md:54` (D1 `[C]`, efecto `—`); `contexto-ingesta.md:34, 130` |
| AUD-E0-09 | **Cerrado** | BIT-0025 (`correccion` de BIT-0021); `estado-ingesta.json` RG-007 |
| AUD-E0-10 | **Cerrado en parte** | BIT-0024 y `orquestador_e2e.py` (HC-07) cerrados. Siguen sin cita de fuente `origen` de PA-005 y PA-007 a PA-010 (AUD-E0-14) |
| AUD-E0-11 | En corrección en el framework (HF-100, 1.9.17) | No afecta el dictamen de los artefactos |

### 11.3 Hallazgos nuevos

| ID | Clasificación | Severidad | Hallazgo | Evidencia | Corrección propuesta |
|---|---|---|---|---|---|
| AUD-E0-12 | framework (registro del Orquestador) | P2 | Las versiones 1.1.0 no quedaron registradas. `prevalidacion.reportada_por` de ART-010 sigue diciendo «Anexo A byte a byte», y el archivo ya tiene cuatro desviaciones. BIT-0024 registra la entrega de INT-001, no la corregida. Ninguna herramienta lo detecta | `EXP/estado-ingesta.json` (ART-010, `prevalidacion`); `EXP/bitacora.md:413-429`; prompt 08 pasos 3 y 6 | Antes del evento de aprobación, volver a registrar ART-001..004 y ART-010 v1.1.0 con su prevalidación real (R2 a R4, V5, V7, V9) y un `propuesta` por la nueva versión. La aprobación debe llevar el hash `0b373e65…` |
| AUD-E0-13 | framework (registro del Orquestador) | P2 | La ampliación de RG-003 se registró como `riesgo` nuevo (BIT-0026, sin `Corrige`), no como `correccion` de BIT-0017. La bitácora deja dos eventos de alta para el mismo ID | `EXP/bitacora.md:447-463`; regla append-only (`bitacora.md:3-4`) | Agregar un `correccion` que corrija BIT-0026 y BIT-0017 y diga que es la ampliación de RG-003 por AUD-E0-07 |
| AUD-E0-14 | framework (registro del Orquestador) | P2 | Es el residuo de AUD-E0-10: `origen` de PA-005, PA-007, PA-008, PA-009 y PA-010 sigue sin cita de fuente | `EXP/estado-ingesta.json:644, 668, 680, 692, 704` | Completar con las citas de las fichas de `contexto-ingesta.md` §6 mediante un `correccion` |

### 11.4 Dictamen por artefacto (re-auditoría)

| ID | Versión | Dictamen |
|---|---|---|
| ART-001 `contexto-ingesta.md` | 1.1.0 | **APROBADO** |
| ART-002 `mapeo-campos.md` | 1.1.0 | **APROBADO** |
| ART-003 `dependencias.md` | 1.1.0 | **APROBADO** |
| ART-004 `plan-de-ruta.md` | 1.1.0 | **APROBADO** |
| ART-010 `source-spec-validation.yaml` | 1.1.0 (`0b373e65…`) | **APROBADO** |

No hay P0 ni P1 abiertos en los artefactos. La etapa 0 y el insumo de Validation pueden someterse a aprobación. Antes, el Orquestador debe registrar las versiones 1.1.0 (AUD-E0-12). AUD-E0-13 y AUD-E0-14 son P2 de bitácora y no condicionan la aprobación.

## Pendientes de este documento

| # | Pendiente | Estado |
|---|---|---|
| 1 | ~~Re-auditoría de ART-010, ART-001 y ART-004 tras la corrección~~ Hecha (§11) | `[C]` |
| 1b | Registro de las versiones 1.1.0 y correcciones de bitácora (AUD-E0-12 a 14) | `[PM]` (Orquestador) |
| 2 | Decisión sobre RG-009, RG-010, HF-100 y HC-07 | `[PM]` (Desarrollador) |
| 3 | Compilación y ejecución del processor generado | Fuera de alcance (F-01); no certificada |

## Pie de trazabilidad

- Fuentes leídas completas: `hu-sisben.md` y `spec-sisben.md` 1.0.3, la muestra (22 líneas), los tres documentos de `decisiones-externas/`, `estado-ingesta.json`, `bitacora.md`, `hallazgos-framework.md`, `registro-interacciones.md`, los cinco artefactos auditados, `edf-analisis` (SKILL, `deteccion-ambiguedades.md`, cuatro plantillas), `edf-validation/SKILL.md` y `checklist-entrega.md`, steering `00`, `04`, `05`, `07`, `10`, `11` y las partes citadas de `02`, `03`, `06` y `08`, `modo-colombia.md`, `comportamiento-colombia-matcher.md`, `decisiones-pendientes.md`, la semilla del Orquestador y su prompt 08.
- Salidas de las verificaciones: `SCR/gen-validation/`, `SCR/gen-validation-reglas/`, `SCR/gen-validation-completa/`, `SCR/prueba-reglas-nombre.yaml`, `SCR/prueba-completa.yaml`, `SCR/casos*/` (datos sintéticos derivados de la muestra sintética).
- Última verificación de referencias: 2026-11-29.
