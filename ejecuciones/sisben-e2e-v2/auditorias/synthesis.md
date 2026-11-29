# Auditoría de la etapa Synthesis — SISBEN, corrida v2 (fase 1: el insumo)

| Campo | Valor |
|---|---|
| Versión | 1.0.0 |
| Fecha | 2026-11-29 |
| Estado | Dictamen del auditor independiente. No aprueba: la aprobación la registra el Orquestador |
| Auditor | Auditor independiente de la etapa Synthesis (agente). No participó en INT-045 ni vio el trabajo del analista; revisó desde cero |
| Framework | EDF/Oxygen 1.9.22 |
| Objeto | ART-060 `EXP/insumos/yaml-skill-synthesis.yaml` v1.0.0 (183 líneas), sha256 `12b7f1ca2e73df6252c826227b2521dfac9763e7c42ebf10c2b88c46c91902e2` (recalculado: coincide). Modo Colombia |
| Fuentes | `EXP/fuentes/spec-sisben.md` 1.0.3 (§3 pos. 22, §10.1, §10.3, §11, §12, §13); `EXP/fuentes/hu-sisben.md` 1.0.3 (§2, R-02, R-25, R-26, §5.5, §5.6); `decisiones-externas/Pregunta-R26.md` §7 (PA-003, decisión humana); `EXP/estado-ingesta.json` (PA-003, PA-018/SUP-APR-07, RG-010, RG-019, ART-030, ART-032); ART-030 `source-spec-curation.yaml` v1.1.0 (sha256 `95944b72…`, recalculado: coincide); ART-032 `EXP/propuestas/curation/fragmentos/colombia-domain-dictionary-inner.sisben.json`; `.kiro/skills/edf-synthesis/` (SKILL, references, assets); `.kiro/skills/edf-curation/references/runbook-ejecucion.md` (HF-119); `hallazgos-framework.md` (HF-89, HF-91, HF-119); `Motor-Oxigen/oxygen-synthesis` y `oxygen-statecalculation` (solo lectura) |

Rutas relativas a `ejecuciones/sisben-e2e-v2/` salvo que empiecen por `.kiro/`, `tools/` o `Motor-Oxigen/`. Abreviaturas: `EXP` = `expedientes/sisben`; `INS` = `EXP/insumos/yaml-skill-synthesis.yaml`; `SPEC` = `EXP/fuentes/spec-sisben.md`; `HU` = `EXP/fuentes/hu-sisben.md`; `SKS` = `.kiro/skills/edf-synthesis`; `SYN` = `Motor-Oxigen/oxygen-synthesis/src/main/scala/com/experian/edf/oxygen/consistencycheck`; `CONF` = `Motor-Oxigen/oxygen-synthesis/src/main/resources/local/consistency-application.conf`. Scratchpad del auditor (`SCR`): `/tmp/claude-0/-home-user-edf-framework-IA-Chief/17fd989e-8dfc-5ea8-ad37-44be188bb6cf/scratchpad/v2-aud-syn/`.

Escala de severidad (la de los demás informes de `auditorias/`): **P0** = resultado incorrecto que nadie detectaría o guardrail roto; **P1** = una regla de la HU, la spec o una decisión registrada no queda implementada, o se incumple una regla del framework: hay que corregirlo antes de aprobar; **P2** = mejora o corrección menor que no cambia ningún valor desplegable. Los IDs `AUD-S-nn` y `AUD-S-Fn` son **locales** a este informe (no son los AUD-S-02/03 de la corrida anterior que cita `SKS/SKILL.md`).

## 1. Alcance

| Incluido | Excluido |
|---|---|
| ART-060 completo: cabecera, `modo_colombia`, `carga`, el mapeo de los 34 campos, `instruccion_generacion_gdd`, claves y pendientes | ART-061 y ART-062: `ausente` en `EXP/estado-ingesta.json` (etapa `synthesis` `no_iniciada`, `transicion_habilitada: false`). El Paso 0 de la skill (`SKS/SKILL.md:19-28`) no deja generarlos: los que armé en `SCR/gen/` son solo de prueba |
| La generación local de ART-061 y ART-062 con la skill y los verificadores, con controles negativos | Compilar o ejecutar Scala, Spark, Maven o Java; el fork, el GDD, el diccionario de consistencia y el `customRulesFile` reales de Colombia |
| El motor de Synthesis en lo que toca al insumo: handler por defecto, nulos, periodos, borrado, rutas HOCON, reglas compartidas | El diseño de QP (PA-003, Num3: fuera de alcance) |
| El efecto de PA-018/SUP-APR-07 (`ordenSisben`) sobre el GDD, pedido por el Orquestador durante la auditoría | Decidir entre las opciones de PA-018: lo revisa el auditor de State Calculation (`auditorias/statecalc.md`, AUD-SC-02) |

## 2. Dictamen

**ART-060 v1.0.0: AJUSTES.**

El insumo es correcto en lo que la spec fija: carga `delta`, `shouldFilterDeletedEvents` sin escribir, ninguna clave compartida escrita, 34 entradas sin `handler` (LFP) con los mismos nombres que publica Curation, sin reglas CONS-* propias, RG-010 como `[PM]` que no bloquea y sin PII. Los artefactos que genera pasan el verificador.

No se puede aprobar tal como está por un P1: **AUD-S-01**. PA-018 se resolvió con SUP-APR-07 (`estado-ingesta.json:1520`): Curation publicará `ordenSisben` y State Calculation lo usará en `plugin.recentBy`. El motor de Synthesis solo copia al evento sintético los campos que están en el GDD (`SYN/domain/EventSynthesizer.scala:105-141`). Si `ordenSisben` no entra en ART-061, desaparece en Synthesis y el orden de State Calculation queda roto sin que ningún error lo avise. Hoy ningún verificador lo detecta (AUD-S-F1).

No hay P0. Hay un P1 (AUD-S-01) y seis P2 (AUD-S-02 a AUD-S-07). De framework hay cuatro hallazgos: un P1 (AUD-S-F1) y tres P2 (AUD-S-F2 a F4).

## 3. Verificaciones

### 3.1 Ejecuciones

| # | Verificación | Resultado |
|---|---|---|
| V1 | `sha256sum` de ART-060 y ART-030 | `12b7f1ca…` y `95944b72…`: coinciden con el encargo y con `estado-ingesta.json` |
| V2 | `python3 tools/verificar-claves.py --dir EXP/insumos` | `Claves publicadas por Curation: 34 · citas revisadas: 123 · RESULTADO: claves coherentes`, rc 0 |
| V3 | Generé ART-061 (`SCR/gen/domaindictionary.json`, `version: 2`, 34 `fields[]` con `name` y `description`, sin `handler`) desde `INS:129-162` con la regla de `SKS/SKILL.md:72-73`, y ART-062 (`SCR/gen/consistency-sisben.conf`, solo comentarios) desde la sección «Modo Colombia» de `SKS/assets/consistency-application-block.conf.template:16-59` | — |
| V4 | `verificar-artefactos-etapa.py synthesis --modo colombia --gdd SCR/gen/domaindictionary.json --hocon SCR/gen/consistency-sisben.conf --insumo INS` | `ARTEFACTOS OK`, rc 0 |
| V5 | Control: `"handler": null` en el GDD (`SCR/neg/gdd-handler-null.json`) | 2 hallazgos, rc 1. Es correcto: en el motor, `getHandler().identifier()` sobre `null` daría NPE (`Motor-Oxigen/.../dd/DomainDictionaryV2.java:32, :48`) |
| V6 | Control: `shouldFilterDeletedEvents = true` activo con `--insumo INS` (`SCR/neg/consistency-sfde-true.conf`) | 2 hallazgos (línea activa en modo Colombia y HF-91 con `delta`), rc 1 |
| V7 | Control: el bloque de V3 verificado en modo propio | 2 hallazgos (falta la raíz y falta `customRulesFile`), rc 1. Confirma que el modo Colombia es el que corresponde |
| V8 | Los 34 nombres de `INS:81-114` y de `INS:129-162` frente a `campos_curados[].destino` y `parametros.campo_advertencias` de ART-030 | Son iguales en nombre, número y orden: diferencia simétrica vacía. Las descripciones de tipo (`texto`, `entero`, `largo`, `lista de texto`) coinciden con `tipo_salida` |
| V9 | ART-061 frente al fragmento de Curation ART-032 | Tienen los mismos 34 `name` en el mismo orden y con otra `description` (AUD-S-03) |
| V10 | GDD con `ordenSisben` (35 entradas, `SCR/gen/domaindictionary-35.json`) | `ARTEFACTOS OK`. El verificador de Synthesis no cruza los nombres con Curation |
| V11 | `verificar-claves.py` con `ordenSisben` en ART-060 y ART-030 v1.1.0 sin cambiar (`SCR/ins-orden/`) | `X NO EXISTE 'ordenSisben' … (campos_a_generar)`, rc 1. ART-060 no puede adelantarse a ART-030 v1.2.0 |
| V12 | `verificar-claves.py` con `ordenSisben` publicado por Curation y leído por State Calculation (`recentBy` y DERIVED), pero **sin** entrada en el GDD de Synthesis (`SCR/ins-gap/`) | `Claves publicadas por Curation: 35 · RESULTADO: claves coherentes`, rc 0. Es un falso negativo: AUD-S-F1 |
| V13 | PII en INS | No hay valores de dato: ni números de documento, ni nombres, ni rutas. Solo nombres de campo y tipos |

### 3.2 Contra la spec, la HU y PA-003

| Punto | Fuente | INS | Resultado |
|---|---|---|---|
| Sin handlers: todos LFP | SPEC §12; HU R-25 | `:79-114`, `:129-162`: `handler: null` = omitir la clave (`SKS/SKILL.md:73`) | Cumple. En el motor, sin la clave el handler es LFP (`DomainDictionaryV2.java:48`) y LFP es la rama «valor del evento» (`SYN/domain/EventSynthesizer.scala:134-137`) |
| Sin `SynthesisProcessor` ni `ConsistencyCheckProcessor` propios | SPEC §12 | `:38` `[C]` | Cumple |
| Carga delta, sin borrado | SPEC §10.3; HU §2, R-02, R-26; PA-003 Num1-Num2 | `:59-67`: `tipo_carga: "delta"` `[C]`; `shouldFilterDeletedEvents` no se escribe; `decision_ref: null` | Cumple. Con `delta` la skill prohíbe `true` (`SKS/SKILL.md:92`) y el verificador lo confirma (V6) |
| QP fuera de alcance | HU §2; PA-003 Num3-Num4 | `:41` `[C]`; `:120` RG-010 `[PM]`, «no bloquea la etapa» | Cumple. Matiz en AUD-S-05 |
| HU §5.5 «Valor vigente» | HU §5.5 | `:79` | Cumple `[P]` (sin ejecución): cada periodo produce su propio evento sintético y, dentro del periodo, gana el evento más reciente (`SYN/standalone/consistencycheck/ConsistencyCheckOps.scala:111-128, 177-181`). El sintético de 202601 lleva los valores de 202601 |
| R-26: quien no viene en el corte conserva lo anterior | HU R-26; §5.6 | (no lo afirma) | Synthesis no genera un sintético en 202601 para un PIN sin eventos en ese periodo; el de 202512 sigue siendo el más reciente. Lo resuelve State Calculation `[P]` |
| Modo Colombia: ninguna clave compartida | `SKS/SKILL.md:33-41` | `:40`, `:54-57`, `:166-179` | Cumple. ART-062 queda en solo comentarios (V4) |
| CONS-* | `SKS/references/diccionarios-oxygen-synthesis.md` §2 | `:39` (ninguna propia, `[C]`); `:121` (reglas compartidas, `[PM]`) | Cumple. Evidencia adicional `[P]` en §3.3 |

### 3.3 Puntos pedidos en particular

**`tipo_carga` y `shouldFilterDeletedEvents` (HF-89, HF-91).** `INS:60` declara `delta` y `INS:63` dice que no se escribe (default `false`, `SYN/standalone/consistencycheck/SynthesisOptions.scala:21`). El motor lo lee en `SYN/engines/SparkConsistencyChecker.scala:51` y solo actúa en `ConsistencyCheckOps.scala:113-115`. Cuando es `true`, `filterDeletedEvents` descarta, por relación, el evento marcado `inferredAsDeleted` y todos los anteriores a él (`ConsistencyCheckOps.scala:1096-1126`). Sin `inferDelete` en Acceptance (SPEC §10.3), ningún evento de SISBEN lleva esa marca `[P]`: `isInferredDeleted` está en oxygen-global, fuera de la copia. Ver AUD-S-06.

**Ruta HOCON de `shouldFilterDeletedEvents`: el `[PM]` es correcto, pero le falta la evidencia.**
- El prefijo `oxygen.stage.consistencyCheck` está probado por las lecturas con ruta literal de `SparkConsistencyChecker.scala:198-201` (`configMap.get("oxygen.stage.consistencyCheck.deltaMode")` y otras) y por el bloque de `CONF:15`.
- La hoja no está probada. El código la lee a través del objeto de configuración de oxygen-global (`stage.consistency.get.shouldFilterDeletedEvents`, `:51`). Allí el nombre Scala no siempre coincide con el HOCON: `checkFileTag` (`:48`) se escribe `checkFileTagEnabled` (`CONF:34`), y `checkCategory` (`:50`) se escribe `disabledCategories` (`CONF:49-56`).
- La única pista de la hoja es la línea comentada `// shouldFilterDeletedEvents = true` de `CONF:61` (igual en `Motor-Oxigen/oxygen-synthesis/aws/conf/local/consistency-application-local.conf:61`).
- Conclusión: `[P]` `oxygen.stage.consistencyCheck.shouldFilterDeletedEvents` y `[PM]` la confirmación en el fork. Como en modo Colombia la clave no se escribe, la ruta solo se usa para verificarla.

**Las 34 entradas LFP frente a Curation.** V2 y V8: son las 34 claves de ART-030 v1.1.0 (33 `destino` más `advertenciasCuracion`), sin nombres de sistema (`inferredAsDeleted`, `shouldDelete`, `fileTag`, `subscriberRelation*`, `firstEventDate`). No hay `"handler": "LFP"` literal. Un detalle del motor que sí importa: el sintético de un periodo **solo contiene los campos del GDD**. Arranca vacío (`EventSynthesizer.scala:105-106`) y solo copia los `domainDict.fields` (`:110-141`). Una clave publicada que no esté en el GDD no llega a State Calculation, que lee el sintético (`Motor-Oxigen/oxygen-statecalculation/.../FoundationStateCalculator.scala:37`). Esa es la base de AUD-S-01 y AUD-S-F1.

**Nombres comunes del GDD compartido (HF-119).** `INS:119` deja `[PM]` la búsqueda en el fork y lista siete nombres «probables» (`standardizedId*`, `currentParty*`, `subscriberBlock*`). Es la lista de `.kiro/skills/edf-curation/references/runbook-ejecucion.md:46-47`. Faltan los nombres genéricos que otra fuente de Colombia puede publicar (AUD-S-04). En el repositorio no hay ningún GDD de Colombia para comprobarlo: lo busqué en `Motor-Oxigen/` y `.kiro/` y fuera de SISBEN no aparece ninguno de los 34 nombres, salvo `primerNombre` en un fixture de evals de State Calculation.

**Reglas CONS-* y compartidas de Colombia.** No hay reglas propias (SPEC §12; `INS:39`). Para las compartidas (`INS:121`, `[PM]`) aporto esta evidencia `[P]`:
- el diccionario local trae un check con `triggerCondition` `any` (`Motor-Oxigen/oxygen-synthesis/src/main/resources/local/consistency-checks-local.json`). Una regla compartida puede, por tanto, disparar sobre cualquier evento y excluir campos o eventos (`ConsistencyCheckOps.scala:150-191`);
- el processor de migración de ejemplo solo actúa si el evento trae `isMigration` (`SYN/extension/migration/RelationshipMigrationProcessorImpl.scala:24-29`), y SISBEN no la publica (SPEC §10.1, «lista completa»).

El `[PM]` sigue siendo necesario.

**RG-010.** Está bien tratado como `[PM]` y sin bloqueo (`INS:120`; `estado-ingesta.json`, RG-010). Matiz del motor en AUD-S-05: en Synthesis el «gana el más reciente» opera por suscriptor y relación.

**Marcadores.** Hay 58 líneas con marcador. Sin marcador quedan:
- reglas del framework (`:44-45`, `:127`);
- resúmenes (`:182-183`);
- `alcance.genera` (`:35-36`), que se apoya en `:54-57`;
- `INS:79` (`nota_general`), que afirma un comportamiento del motor sin marcador y con una cita que no lo respalda: AUD-S-02.

**`ordenSisben` (PA-018 resuelta con SUP-APR-07).** Lo que implica para el GDD:
1. **Una entrada más, sin `handler` (LFP)**: `{"name": "ordenSisben", "description": "SISBEN · largo (SUP-APR-07)"}`. Queda en 35 entradas.
   - LFP es lo correcto: el valor es `fechaActualizacionCns`, que es obligatoria con severidad 1 (SPEC §3 pos. 22, `SISBEN_ERR_022`) y por tanto nunca llega nula. El sintético de cada periodo toma el `ordenSisben` del evento más reciente de ese periodo.
   - La entrada es **obligatoria**. Sin ella, la clave se pierde en Synthesis (`EventSynthesizer.scala:105-141`) y todos los registros SISBEN llegan a `recentBy` con el `defaultValue "0"`. MOST_RECENT_VALUE queda con empates y el orden entre ellos no está definido (`MostRecentValue.scala:22-24`, citado en `EXP/insumos/yaml-skill-statecalc.yaml:73`). No sale ningún error.
2. **Marcador `[P]`, no `[C]`.** La clave es una desviación de SPEC §10.1 y §13 (RG-019), decidida por el aprobador simulado, y su nombre lo fija el dueño de la spec. La regla de la skill deja fuera de `fields[]` todo lo que no sea `[C]` (`SKS/SKILL.md:62`; `INS:127`). Por eso el insumo tiene que declarar la entrada como incluida por decisión registrada (SUP-APR-07) y reportarla como «no confirmada por fuente» (`SKS/references/decisiones-pendientes.md:43`). Sin esa declaración, aplicar la skill al pie de la letra la omitiría (AUD-S-F4).
3. **Choque con el GDD compartido.** El riesgo es bajo, porque el nombre lleva el sufijo de la fuente, pero no es nulo. Se verifica como los demás (`[PM]`; RG-019 ya lo pide en `estado-ingesta.json:1674`).
   - Si el nombre ya existe con LFP, se conserva la entrada existente; pero entonces otra fuente emite la misma clave y deja de ser «propia de SISBEN», así que se rompe la separación por fuente de `recentBy`. Eso es N3 y se escala.
   - Si existe con EUC o LAP, gobierna también a SISBEN (`DomainDictionaryInternal.scala:47`; HF-119). También es N3.
4. **Orden de los cambios.** Primero ART-030 v1.2.0 (§3c de Curation). Si ART-060 se adelanta, `verificar-claves` falla (V11). Después, ART-060 v1.1.0 y ART-070, con el mismo nombre en los tres insumos; si el dueño de la spec cambia el nombre, cambian los tres. El fragmento ART-032 regenerado traerá también `ordenSisben` (AUD-S-03).
5. **Condición.** Todo esto vale si se mantiene la opción (b) de PA-018. El auditor de State Calculation la cuestiona (`auditorias/statecalc.md`, AUD-SC-02). Si queda otra opción sin clave nueva, AUD-S-01 se cierra sin cambios en el GDD.

## 4. Hallazgos

### 4.1 Del insumo (ART-060)

| ID | Clasificación | Sev. | Evidencia | Corrección |
|---|---|---|---|---|
| AUD-S-01 | Desfase con una decisión registrada | **P1** | `INS:79`, `:114-115`, `:129-162` y `:182` dicen «34 entradas» y no incluyen `ordenSisben`. La decisión ya está registrada: PA-018 resuelta con SUP-APR-07, «Implica §3c de Curation (ART-030 v1.2.0), §3d de ART-002 y la entrada en el GDD» (`EXP/estado-ingesta.json:1520`), y RG-019 (`:1671-1674`). El motor descarta del sintético toda clave que no esté en el GDD (`SYN/domain/EventSynthesizer.scala:105-141`); V12 muestra que ningún verificador lo detecta | Cuando exista ART-030 v1.2.0, emitir ART-060 v1.1.0 con la entrada 35, `ordenSisben`, sin handler (LFP), en `mapeo_campos_handler` y `campos_a_generar`, con estado `[P]` (SUP-APR-07, RG-019) y una nota de inclusión por decisión registrada, no confirmada por la spec. Añadir `ordenSisben` a `gdd-nombres-existentes` (`:119`), citar ART-030 v1.2.0 en `:7` y `:26` y actualizar `:182`. Si PA-018 cambia de opción (AUD-SC-02), cerrar sin cambios |
| AUD-S-02 | Afirmación sin marcador, con una cita que no la respalda | P2 | `INS:79`: «Con LFP, un valor nulo del evento más reciente reemplaza al anterior (HU §5.6 …; mapeo-campos.md nota #18)». La fila 18 de `EXP/analisis/mapeo-campos.md:42` no dice eso. En el motor, dentro de un periodo un nulo o una clave ausente **no** reemplaza el valor anterior: solo se escribe si `value != null`, sobre el sintético parcial del mismo periodo (`EventSynthesizer.scala:135-141`; `ConsistencyCheckOps.scala:125, 178-179`). Entre periodos, cada sintético empieza vacío, así que el de 202601 sale sin el campo | Reescribir con `[P]` y citar el motor: «dentro de un periodo gana el último valor no nulo; entre periodos, el sintético más reciente no lleva el campo y State Calculation lo ve nulo (HU §5.6)». Para SISBEN el efecto práctico es nulo: un evento por PIN y periodo (duplicados rechazados, SPEC §6) |
| AUD-S-03 | Doble fuente de las mismas entradas del GDD compartido | P2 | ART-032 (aprobado) ya trae un fragmento con los mismos 34 `name` para `colombia-domain-dictionary-inner.json`, con otras `description` (`EXP/propuestas/curation/fragmentos/colombia-domain-dictionary-inner.sisben.json`; V9), y el runbook de Curation manda integrarlo (`runbook-ejecucion.md:45`). INS no lo cita: ni en `:24-27` ni en `:35` | Declarar en `:35` y `procedencia` que ART-061 sustituye las entradas de ART-032, o que las confirma: se integra **una sola** entrada por `name` y queda una sola `description`. Dejar `[PM]` quién la integra |
| AUD-S-04 | Lista de nombres comunes incompleta (HF-119) | P2 | `INS:119` lista como «probables» solo los siete de `standardizedId*`, `currentParty*` y `subscriberBlock*`. Hay nombres genéricos que otra fuente de Colombia puede publicar: `tipoDocumento`, `numeroDocumento`, `primerNombre`, `segundoNombre`, `primerApellido`, `segundoApellido`, `idEstado`, `fechaCorte`, `tipoArchivo` y `advertenciasCuracion` (este último lo usa la convención de `edf-curation`) | Decir que el `[PM]` cubre los 34 nombres (35 con `ordenSisben`) uno por uno, y nombrar también los genéricos. Si un nombre ya existe con LFP, se conserva la entrada existente; si existe con EUC o LAP, es N3 |
| AUD-S-05 | Mecanismo de RG-010 impreciso | P2 | `INS:120`: «con LFP gana el evento más reciente: … un delta posterior de SISBEN podría revertirlo». En Synthesis el sintético es por suscriptor y relación (`ConsistencyCheckOps.scala:177-181`, `getSRKey`). Un evento de QP con otro `subscriber` o con otra `subscriberRelation` es otro sintético, y el `NO_BLOQUEADO` de SISBEN no lo pisa en esta etapa `[P]`. La reversión se produce en State Calculation (MOST_RECENT_VALUE entre fuentes, HF-88) o en Data Provisioning. `subscriberBlockStatus` no está en la sección `#sisben` (SPEC §13) | Precisar: en Synthesis solo hay riesgo si QP usa `subscriber 999722` y la misma relación. El riesgo principal está en State Calculation y en Data Provisioning. Mantener `[PM]` y que no bloquee. Sugerir al Orquestador añadir `state_calculation` a `etapa_afectada` de RG-010 |
| AUD-S-06 | Evidencia de `shouldFilterDeletedEvents` | P2 | `INS:65`, `:66` y `:177` dejan la ruta en `[PM]` sin citas. `INS:177` dice que un `true` en el conf de Colombia «es bloqueo N4». Según el motor, `true` solo descarta eventos con `inferredAsDeleted` y los anteriores de su relación (`ConsistencyCheckOps.scala:1105-1126`), y SISBEN no los produce `[P]` | En `:65` citar `CONF:15, :61`, `SparkConsistencyChecker.scala:51, :198-201` y la divergencia entre los nombres Scala y HOCON (`:48`/`CONF:34`; `:50`/`CONF:49-56`): `[P]` la ruta y `[PM]` la confirmación. En `:177`, sustituir «bloqueo N4» por «verificar el valor; con `true`, confirmar `[PM]` que ningún evento de SISBEN llega con `inferredAsDeleted`. Si llega, N4» |
| AUD-S-07 | Lista de claves por verificar incompleta | P2 | `INS:178` omite `historicAttributeArgs`, que la skill exige con `checkFileTagEnabled = true` (`SKS/SKILL.md:38`). Ninguna parte de INS menciona `oxygen.stage.consistencyCheck.deltaMode`, `deltaModeAccountLevel` ni `paths.consistencyReferenceDir`, que el motor lee (`SparkConsistencyChecker.scala:200-201, 224-233, 341-376`): en modo delta solo se resintetizan los PIN con cambios y los demás se copian de la generación de referencia | Añadir los tres a `:178` como `[PM]` VERIFICAR, con valor vigente esperado y sin escribirlos. Explicar qué implica cada modo para R-26 |

### 4.2 Del framework

| ID | Componente | Sev. | Evidencia | Corrección propuesta |
|---|---|---|---|---|
| AUD-S-F1 | `tools/verificar-claves.py` | **P1** | Cruza Synthesis y State Calculation contra Curation, pero no cruza State Calculation contra el GDD de Synthesis. V12: con `ordenSisben` publicado por Curation y leído por `recentBy` y por un DERIVED, pero sin entrada en el GDD, da «claves coherentes» y rc 0. En el motor esa clave no llega al sintético (`EventSynthesizer.scala:105-141`) y State Calculation lee el `defaultValue` o un nulo sin error. El verificador de State Calculation tampoco lo detecta (`auditorias/statecalc.md:65`, caso `b-supapr07`, OK) | Nueva regla: todo `name` DERIVED y todo `plugin.recentBy` de `yaml-skill-statecalc.yaml` debe estar en `campos_a_generar[].name` de `yaml-skill-synthesis.yaml` o existir en el GDD compartido (`[PM]`). Añadir una prueba con este caso |
| AUD-S-F2 | `edf-synthesis`: plantilla del bloque y `CLAVES_VERIFICAR_COLOMBIA` (`tools/verificar-artefactos-etapa.py:87-99`) | P2 | La lista VERIFICAR del modo Colombia (`SKS/assets/consistency-application-block.conf.template:32-59`) no incluye `shouldFilterDeletedEvents`, aunque HF-91 pide verificarla en el conf compartido. Tampoco incluye `deltaMode`, `deltaModeAccountLevel` ni `paths.consistencyReferenceDir` (`SparkConsistencyChecker.scala:200-201, 224-233, 356-372`). `edf-statecalc` sí lista su modo delta (`.kiro/skills/edf-statecalc/SKILL.md:40`) | Añadir esas claves a la plantilla, a `CLAVES_VERIFICAR_COLOMBIA` y a `SKS/SKILL.md:38` |
| AUD-S-F3 | `edf-curation` (CUR-TPL-08) y `edf-synthesis` (ART-061) | P2 | Las dos skills generan entradas `fields[]` para el mismo GDD compartido (`.kiro/skills/edf-curation/references/dsl-config-reference.md:93-97`; `SKS/SKILL.md:37`) y ninguna regla dice cuál se integra. `SKS/SKILL.md` no cita HF-119. El verificador de Synthesis no tiene la opción de nombres existentes que sí tienen `render_templates.py` (`--dictionary-compartido`) y `statecalc` (`--campos-existentes`) | Fijar un único dueño de la integración. Lo natural es Synthesis, que fija el handler: Curation entrega la lista y Synthesis la integra. Llevar HF-119 a `SKS/SKILL.md` y añadir `--campos-existentes` a `verificar-artefactos-etapa.py synthesis` |
| AUD-S-F4 | `SKS/SKILL.md:62`, plantilla del insumo (`regla: "solo campos con handler [C]"`) | P2 | La regla deja fuera de `fields[]` todo lo que no sea `[C]`, sin prever una clave técnica `[P]` que una decisión registrada introduce y que otra etapa necesita (SUP-APR-07). Si se aplica al pie de la letra, la entrada se omite y aparece AUD-S-01 sin aviso | Excepción explícita: una clave publicada por Curation que lee State Calculation entra en el GDD aunque esté en `[P]`, con su ID de decisión y reportada como no confirmada. Así la omisión silenciosa pasa a ser un hallazgo del verificador (AUD-S-F1) |

## 5. Conclusión

ART-060 v1.0.0 implementa bien SPEC §12, SPEC §10.3, R-25 y PA-003 en modo Colombia:
- carga delta, sin borrado y sin claves compartidas escritas;
- 34 entradas LFP iguales a las claves de Curation;
- RG-010 `[PM]` sin bloqueo;
- sin PII.

Para aprobarlo falta incorporar la decisión PA-018/SUP-APR-07 (AUD-S-01) en una v1.1.0. Esa versión tiene que esperar a que ART-030 v1.2.0 publique `ordenSisben`, y se descarta si PA-018 cambia de opción. Los P2 (AUD-S-02 a -07) caben en esa misma versión y no cambian ningún valor desplegable.

AUD-S-F1 conviene corregirlo en el framework antes de generar ART-061: es la única barrera que detectaría una clave de State Calculation que falta en el GDD.

## 6. Re-auditoría por diferencia (ART-060 v1.1.0, framework 1.9.23)

| Campo | Valor |
|---|---|
| Objeto | ART-060 v1.1.0, sha256 `5b68e09d76489ce06d3ee25e5f90ff9a1fd7b4d25ee35a6dfa5549c64ade6b76` (recalculado: coincide). Lo comparé con la v1.0.0 del commit `55a49ad`, leída con `git show` solo para leerla y guardada en `SCR/ins-v1.0.0.yaml`, con sha256 `12b7f1ca…`: es la auditada en §1-§5 |
| Framework | 1.9.23 (`VERSION`), con HF-132 a HF-135 corregidos en `f69577e` (`hallazgos-framework.md:57-60`) |
| Decisión nueva | PA-018 resuelta con SUP-APR-08 `[P]`, alternativa (A). SUP-APR-07 pasa a `[S]`. No se agrega `ordenSisben` y Synthesis no cambia (`EXP/estado-ingesta.json`, PA-018) |
| Alcance | Solo la diferencia entre las dos versiones, el estado de AUD-S-01 a AUD-S-07 y la nota del analista sobre la cita de AUD-S-06 |

### 6.1 Diferencia frente a la v1.0.0

`diff` muestra cambios solo en estas líneas:
- la cabecera (`INS:8-9`, `:12-17`) y la versión (`:23`);
- `procedencia` (`:35`, nueva) y `alcance.genera` (`:43`);
- `carga.shouldFilterDeletedEvents.ruta_hocon` y `carga.estado` (`:73-74`);
- `nota_general` (`:87`);
- `gdd-nombres-existentes` y RG-010 (`:127-128`);
- `pendientes_de_configuracion` (`:185-187`).

**Ninguna entrada del GDD cambia.** `mapeo_campos_handler.campos_con_mapeo_confirmado` y `instruccion_generacion_gdd.campos_a_generar` son idénticos a la v1.0.0: 34 entradas, sin handler, con los mismos nombres y en el mismo orden. Tampoco cambian `tipo_carga`, `valor_a_escribir` ni `decision_ref`.

### 6.2 Verificaciones repetidas

| # | Verificación | Resultado |
|---|---|---|
| R1 | Regeneré ART-061 y ART-062 desde la v1.1.0 en `SCR/r110/gen/`. Para el bloque usé la sección «Modo Colombia» de la plantilla 1.9.23, que ahora trae 15 VERIFICAR (`SKS/assets/consistency-application-block.conf.template:32-67`) | GDD: 34 entradas, igual que en V3 |
| R2 | `verificar-artefactos-etapa.py synthesis --modo colombia --gdd SCR/r110/gen/domaindictionary.json --hocon SCR/r110/gen/consistency-sisben.conf --insumo INS` | `ARTEFACTOS OK`, rc 0 |
| R3 | Control HF-133: el bloque con solo las 11 claves de 1.9.22 (`SCR/r110/neg/consistency-11claves.conf`) | 4 hallazgos, rc 1: faltan `shouldFilterDeletedEvents`, `deltaMode`, `deltaModeAccountLevel` y `paths.consistencyReferenceDir` |
| R4 | Control HF-134: `--dictionary-compartido SCR/r110/neg/compartido.txt`, con `standardizedIdType` y `subscriberBlockStatus` | 2 hallazgos, rc 1: «ya existe … se conserva la entrada existente» |
| R5 | `python3 tools/verificar-claves.py --dir EXP/insumos`, que ahora cruza State Calculation con el GDD (HF-132) | `Claves publicadas por Curation: 34 · citas revisadas: 124 · RESULTADO: claves coherentes`, rc 0. Las seis claves DERIVED de ART-070 v1.1.0 están en el GDD de ART-060, también `fechaActualizacionCns`, que SUP-APR-08 lee dos veces |
| R6 | Control HF-132: el caso V12 (`SCR/ins-gap/`, con `ordenSisben` publicado y leído por State Calculation pero ausente del GDD) | Antes daba rc 0. Ahora da `X NO ESTÁ EN EL GDD 'ordenSisben' … (HF-132)`, rc 1 |
| R7 | Control HF-132 con los insumos vigentes, quitando `grupoSisben` del GDD de Synthesis (`SCR/r110/ins-sin-grupo/`) | `X NO ESTÁ EN EL GDD 'grupoSisben'`, rc 1 |
| R8 | HF-135: entradas no `[C]` sin `decision_ref` | No hay ninguna: las 34 son `[C]`, y `verificar-claves` no da error HF-135 |

### 6.3 Estado de los hallazgos

| ID | Estado | Evidencia |
|---|---|---|
| AUD-S-01 (P1) | **Cerrado sin cambios.** La condición de §3.3, punto 5, se cumplió: con SUP-APR-08 no hay clave nueva. El GDD sigue con 34 entradas y el orden de State Calculation usa `fechaActualizacionCns`, que ya está en el GDD (R5) | PA-018 en `EXP/estado-ingesta.json`; `INS:12-13` |
| AUD-S-02 (P2) | **Cerrado.** El comportamiento de los nulos queda como `[P]` con las citas del motor que di (`EventSynthesizer.scala:135-141`; `ConsistencyCheckOps.scala:125, :178-179`), y desaparece la cita a la nota 18 de `mapeo-campos.md` | `INS:87` |
| AUD-S-03 (P2) | **Cerrado.** Se cita ART-032 y se fija una sola entrada por `name`, con prioridad para la de Synthesis y conservando la del fork. La regla coincide con `SKS/SKILL.md:105` (HF-134) | `INS:35`, `:43` |
| AUD-S-04 (P2) | **Cerrado.** Los 34 nombres se verifican uno por uno, incluidos los genéricos; si el nombre existe con LFP se conserva, y si existe con EUC o LAP es N3. Remite a `--dictionary-compartido` (R4) | `INS:127` |
| AUD-S-05 (P2) | **Cerrado.** Explica el sintético por suscriptor y relación (`getSRKey`), dice que el riesgo principal está en State Calculation y en Data Provisioning, sigue en `[PM]` y no bloquea | `INS:128` |
| AUD-S-06 (P2) | **Cerrado, con una cita que corregir (AUD-S-08).** La ruta queda `[P]` y el nombre exacto `[PM]`, con la divergencia entre los nombres Scala y HOCON. «Bloqueo N4» pasa a ser «confirmar que ningún evento llega con `inferredAsDeleted`; si llega, N4» | `INS:73-74`, `:185` |
| AUD-S-07 (P2) | **Cerrado.** Agrega `historicAttributeArgs` y la fila de `deltaMode`, `deltaModeAccountLevel` y `paths.consistencyReferenceDir`, con lo que cada modo implica para R-26 `[P]` | `INS:186-187` |
| AUD-S-F1 a F4 | **Cerrados en el framework** como HF-132 a HF-135. R3 a R8 prueban HF-132, HF-133 y HF-134. HF-135 está en `SKS/SKILL.md:64`, y R8 no tiene casos que lo ejerciten | `hallazgos-framework.md:57-60`; `CHANGELOG.md` 1.9.23 |

### 6.4 La nota del analista sobre la cita de AUD-S-06

La nota del analista dice que la cita `ConsistencyCheckOps.scala:1105-1126` no corresponde y que lo correcto es `:112-113` / `:1096`. Lo revisé en `SYN/standalone/consistencycheck/ConsistencyCheckOps.scala`:

| Línea | Qué hay |
|---|---|
| `:112` | `val currentPeriod = x._1`: no tiene que ver con el borrado |
| `:113` | `if (synthesisOptions.contextualOverrideAttributes.shouldFilterDeletedEvents)`: dónde se activa |
| `:114` | La llamada a `filterDeletedEvents` |
| `:1096` | La firma de `filterDeletedEvents` |
| `:1105-1126` | El cuerpo: por relación ordena de más reciente a más antiguo (`:1107`), agrega los eventos no borrados (`:1112`) y corta en el primer `inferredAsDeleted` (`:1126`). Por eso descarta el evento borrado **y los anteriores** |

La cita de AUD-S-06 sí corresponde: `:1105-1126` es justamente el mecanismo que AUD-S-06 describe («descarta … el evento marcado `inferredAsDeleted` y los anteriores de su relación»). `:1096` solo señala la firma y `:112` no aporta nada. Las dos referencias son complementarias: la de la activación es `:113-114` y la del mecanismo es `:1096-1126`. La v1.1.0 tomó la versión del analista (`INS:185`: «`:112-113` y `filterDeletedEvents`, `:1096`»). No cambia ningún valor, pero la cita queda corrida una línea en la activación y no apunta al cuerpo (AUD-S-08).

### 6.5 Hallazgos nuevos

| ID | Clasificación | Sev. | Evidencia | Corrección |
|---|---|---|---|---|
| AUD-S-08 | Citas imprecisas | P2 | (1) `INS:185`: «`ConsistencyCheckOps.scala:112-113` y `filterDeletedEvents`, `:1096`». La activación está en `:113-114` y el descarte del evento borrado y los anteriores en `:1105-1126` (§6.4). (2) `INS:73`: dice que el motor «la usa en `:198-201`». Esas líneas son las lecturas con ruta literal de `numPartitions*` y `deltaMode*`: prueban el **prefijo** `oxygen.stage.consistencyCheck`, pero no usan `shouldFilterDeletedEvents`, que se usa en `SparkConsistencyChecker.scala:259` (`ContextualOverrideAttributes`) y en `ConsistencyCheckOps.scala:113` | (1) Citar `:113-114` y `:1096-1126`. (2) Sustituir por «el prefijo lo prueban las lecturas literales de `:198-201`; la usa en `:259` y `ConsistencyCheckOps.scala:113`». Basta con hacerlo en la próxima versión que se emita; no hace falta emitir una solo por esto |

Una observación para el Orquestador, que no es un hallazgo de ART-060: en `EXP/estado-ingesta.json`, RG-010 ya tiene `etapa_afectada: state_calculation`, pero sigue en `etapas[synthesis].riesgos` y no está en `etapas[state_calculation].riesgos`. Además, `INS:128` habla de «también `state_calculation`». Hay que dejarlo coherente: el riesgo en las dos etapas, o el texto adaptado a la etapa que quede.

### 6.6 Dictamen

**ART-060 v1.1.0 (`5b68e09d…`): APROBADO.**

No hay P0 ni P1. AUD-S-01 está cerrado por la decisión SUP-APR-08 y AUD-S-02 a AUD-S-07 están cerrados en el texto. El GDD sigue siendo de 34 entradas LFP, iguales a las claves de Curation y suficientes para las claves que lee State Calculation (R5). La verificación de Synthesis en modo Colombia y la de claves pasan, y los controles negativos de HF-132 a HF-134 fallan como deben.

Queda un P2 (AUD-S-08, solo citas), que no cambia ningún valor desplegable y cabe en la próxima versión que se emita. Esta re-auditoría no encontró hallazgos nuevos de framework.

## 7. Fase 2: la propuesta `EXP/propuestas/synthesis/` (ART-061 y ART-062)

| Campo | Valor |
|---|---|
| Objeto | ART-061 `EXP/propuestas/synthesis/domaindictionary.json`, sha256 `65d9e32a639a80ea4d8a9af2624dca79405713edfddfc9c66e32dfc262063cf4`. ART-062 `EXP/propuestas/synthesis/consistency-application-block.sisben.conf`, sha256 `2606f7896fc2d6942dd26d420b1099a42d1e5c0366a77646970e0ca152c5474e`. Los dos hashes, recalculados, coinciden con el encargo. En `EXP/estado-ingesta.json` los dos artefactos están `prevalidado` |
| Origen | ART-060 v1.1.0 (`5b68e09d…`, `aprobado`, APR-024), con la plantilla `SKS/assets/consistency-application-block.conf.template` (sha256 `65e9494e…`) y el script del generador `…/scratchpad/gen_synthesis.py` (sha256 `ec2c0fc0…`, 92 líneas; lo leí entero antes de ejecutarlo). La skill no trae generador propio (HF-146) |
| Supuesto del generador | `"domain": "sisben"`. ART-060 no fija ese valor; el script lo toma de `documento.ingesta` (`gen_synthesis.py:16, :29`) |
| Rutas | `PROP` = `EXP/propuestas/synthesis`; `GEN` = `/tmp/claude-0/-home-user-edf-framework-IA-Chief/17fd989e-8dfc-5ea8-ad37-44be188bb6cf/scratchpad/gen_synthesis.py`; `SCR2` = `SCR/fase2/` |

### 7.1 Reproducibilidad y el script del generador

| # | Verificación | Resultado |
|---|---|---|
| P1 | `python3 -I GEN INS SKS/assets/consistency-application-block.conf.template SCR2/regen` | `insumo sha256 5b68e09d…; 34 fields` |
| P2 | `diff -r SCR2/regen PROP` | Vacío. Los sha256 regenerados son `65d9e32a…` y `2606f789…`: la propuesta es reproducible |
| P3 | Comparé con mi propia generación (§6.2 R1, hecha con otro código desde la misma v1.1.0) | GDD: el mismo contenido JSON (mismos `fields`, en el mismo orden). Solo cambia `domain` (`colombia` en la mía, `sisben` en la del generador), que es el supuesto. ART-062: las mismas 15 líneas VERIFICAR de la plantilla; cambian solo la cabecera y el pie, que son comentarios |

Qué hace bien el script:
- Falla si el insumo no está en modo Colombia o no es `delta` (`:14-15`).
- Para LFP omite la clave `handler` (`:23-27`), y cualquier valor de handler distinto de `EUC` o `LAP` hace fallar el `assert`: nunca puede escribir `"handler": "LFP"` ni `"handler": null`.
- Comprueba que el texto JSON que escribe es igual al objeto que construyó (`:33`).
- Copia la sección «Modo Colombia» de la plantilla sin tocarla (`:36-41`).
- Es determinista: no usa fechas, no usa azar y el orden lo fija el insumo.

Defectos menores del script (AUD-S-10, P2):
- `:39` tiene un filtro sin efecto (`… or True`).
- `:80` deja fijo el texto «los 34 name», en vez de usar `len(fields)` como hace `:62`.
- `:47` firma «Generado por edf-synthesis», pero quien generó es un script propio, sin el nombre ni el hash del script.
- El script no lee el `estado` ni el `decision_ref` de las entradas. Si una entrada `[P]` no tuviera decisión, la copiaría igual; hoy lo cubre `verificar-claves` sobre el insumo (HF-135).

### 7.2 Verificaciones sobre la propuesta

| # | Verificación | Resultado |
|---|---|---|
| P4 | `verificar-artefactos-etapa.py synthesis --modo colombia --gdd PROP/domaindictionary.json --hocon PROP/consistency-application-block.sisben.conf --insumo INS` | `ARTEFACTOS OK`, rc 0 |
| P5 | `python3 tools/verificar-claves.py --dir EXP/insumos` | `Claves publicadas por Curation: 34 · citas revisadas: 124 · RESULTADO: claves coherentes`, rc 0 |
| P6 | Crucé las claves que lee State Calculation contra el GDD **generado**, con mi propio script: los `name` de `campos_a_generar` y `plugin.recentBy` de `EXP/insumos/yaml-skill-statecalc.yaml` contra `PROP/domaindictionary.json` | Las seis claves que lee (`codDepartamentoSisben`, `codMunicipioSisben`, `fechaActualizacionCns`, `fechaDigitacion`, `grupoSisben`, `nivelSisben`) y el `recentBy` (`fechaActualizacionCns`) están en el GDD generado. No falta ninguna |
| P7 | Control HF-144: quité `grupoSisben` del GDD generado (`SCR2/gdd-sin-grupo.json`) y dejé el insumo intacto | `verificar-artefactos-etapa.py synthesis --modo colombia --gdd …` da `ARTEFACTOS OK`, rc 0, y `verificar-claves.py --dir EXP/insumos` da rc 0. Ninguna herramienta detecta una clave de State Calculation que falta en el `domaindictionary.json` generado. Confirma HF-144 (`hallazgos-framework.md:69`): el cruce HF-132 se hace contra el insumo (`tools/verificar-claves.py:429-434`) |
| P8 | GDD frente a Curation y frente al insumo | 34 `name`, iguales en el mismo orden a `campos_curados[].destino` más `advertenciasCuracion` y a `campos_a_generar[].name`. No hay nombres repetidos ni nombres de sistema. Cada entrada tiene solo `name` y `description`. `"version": 2`. No aparece ningún `"handler"` |
| P9 | Líneas activas en ART-062 | 82 líneas, todas comentarios (`#`) o en blanco: 0 líneas activas. Ninguna clave compartida se escribe y `shouldFilterDeletedEvents` no está activa (la menciona solo en comentarios: `PROP/consistency-application-block.sisben.conf:20, :27, :64-66`). V6 ya mostró que una línea activa se detecta |
| P10 | PII | No hay valores de dato: ni números de 7 o más dígitos, ni correos, ni nombres. Las `description` solo dicen «SISBEN · \<tipo\> (spec §10.1)» |

### 7.3 Las 15 VERIFICAR contra el motor

Revisé cada cita contra `SYN/engines/SparkConsistencyChecker.scala` (`SCC`), `SYN/engines/SynthesisIOUtils.scala` y `Motor-Oxigen/oxygen-synthesis/src/main/resources/local/oxygen-config-default-local.conf` (`DEF`).

| Línea en ART-062 | Clave | Cita | Resultado |
|---|---|---|---|
| `:36-38` | `paths.dictionaryFile` | `dictionaryFile(0)`, `SCC:242` | Correcta |
| `:39-41` | `paths.domainDictionaryFile` | `head`, `SCC:241`; `SparkCurator.scala:63-64` | Correcta. En Curation solo se registra en el log |
| `:42-43` | `paths.customRulesFile` | `.head`, `SCC:245` | Correcta |
| `:44-45` | `dateType` | `.get`, `SCC:47` | Correcta |
| `:46-48` | `checkFileTagEnabled` | `HCUtil.scala:76-87` | Correcta. En Scala se llama `checkFileTag` (`SCC:48`) y en HOCON `checkFileTagEnabled` (`CONF:34`) |
| `:49-51` | `eventTypeList` | `listFileTypes`, `SCC:46` | Correcta |
| `:52-53` | `historicAttributeArgs` | `.get`, `SCC:122` | Correcta |
| `:54-55` | `fieldHandlerHashFunction` | `.get`, `SCC:202` | Correcta. El nombre HOCON queda para confirmar en el fork, como dice la línea |
| `:56-59` | `orchestration` | `SCC:68-69`; `DEF:459-468`, `:460-464` | Correcta: `orchestration` empieza en `DEF:460` y cierra en `:464` |
| `:60-61` | `datasetFormat` | `readWriteFormat.get`, `SynthesisIOUtils.scala:129`; `DEF:465-468` | Correcta |
| `:62-63` | `relationshipMigrationProcessorClassName` | `SCC:250-253` | Correcta: es el `Class.forName` |
| `:64-66` | `shouldFilterDeletedEvents` | `SCC:51`; `ConsistencyCheckOps.scala:113`; ruta `[PM]` | Las citas son correctas. Sobre el texto, ver AUD-S-09 |
| `:67-68` | `deltaMode` | `SCC:201, :227, :343`; `configMap`, por defecto `false` | Correcta. La ruta es literal: `configMap.get("oxygen.stage.consistencyCheck.deltaMode")` |
| `:69-70` | `deltaModeAccountLevel` | `SCC:200, :224, :341`; anula `deltaMode`, `:201` | Correcta |
| `:71-73` | `paths.consistencyReferenceDir` | `SCC:356-362`; `DEF:472` | Correcta: `SCC:356` es el `if` del modo delta, `:362` la lectura y `DEF:472` la clave dentro de `consistencyCheck.paths` |

Las 15 corresponden a la lista `CLAVES_VERIFICAR_COLOMBIA` del verificador (P4) y a `SKS/SKILL.md:38`.

### 7.4 Hallazgos de la fase 2

| ID | Clasificación | Sev. | Evidencia | Corrección |
|---|---|---|---|---|
| AUD-S-09 | ART-062 dice menos que el insumo aprobado | P2 | `PROP/consistency-application-block.sisben.conf:26-27` («shouldFilterDeletedEvents debe valer false en el conf compartido») y `:64-66` («Con tipo_carga = delta debe ser false (HF-91): si es true, escalar»). ART-060 v1.1.0, tras AUD-S-06, dice otra cosa (`INS:185`): con `true` el motor solo descarta eventos con `inferredAsDeleted` `[P]`, y lo que hay que hacer es confirmar `[PM]` que ningún evento de SISBEN llega con esa marca; si llega, N4. El texto de `:64-66` viene de la plantilla (`SKS/assets/consistency-application-block.conf.template:60-62`) y de `SKS/SKILL.md:38`. El de `:26-27` lo escribe el script (`GEN:67-68`) | En ART-062, reemplazar «debe ser false … escalar» por la regla del insumo. Corregir la plantilla y `SKS/SKILL.md:38` (AUD-S-F5). No cambia ningún valor: el bloque sigue sin líneas activas |
| AUD-S-10 | Trazabilidad de la generación | P2 | Los defectos del script de §7.1 (`GEN:39`, `:47`, `:80`; no lee `estado` ni `decision_ref`). Además, el supuesto `"domain": "sisben"` no queda escrito en ningún artefacto: el JSON no admite comentarios y la cabecera de ART-062 no lo menciona. El supuesto es inocuo `[P]`: en modo Colombia solo se integran los `fields[]` (`SKS/SKILL.md:37`; `.kiro/skills/edf-curation/references/dsl-config-reference.md:96`). Y el pie de ART-062 (`:78-79`) cita «AUD-S-02», que en este informe es otro hallazgo (el de los nulos); el que quiso citar es el AUD-S-02 de la corrida anterior que cita `SKS/SKILL.md:39` | Declarar el supuesto de `domain` en la cabecera de ART-062 y en la entrega, y como `[P]` en la próxima versión de ART-060 (`documento` o `alcance`). Escribir en la cabecera el nombre y el sha256 del script. En el pie, citar «`SKS/SKILL.md` «Modo Colombia», punto 3» en vez de «AUD-S-02» |

Las dos son P2 y no cambian ningún valor desplegable: no hay líneas activas y las entradas del GDD no cambian.

### 7.5 Framework

| ID | Componente | Sev. | Evidencia | Corrección propuesta |
|---|---|---|---|---|
| HF-144 (ya registrado) | `tools/verificar-claves.py` | P2 | Confirmado con un control (P7): un GDD generado al que le falta una clave que lee State Calculation pasa los dos verificadores | Sigo de acuerdo con que es P2, porque hoy el GDD generado es igual al insumo (P2, P8). Propongo que `verificar-artefactos-etapa.py synthesis --gdd` acepte también `--statecalc <yaml-skill-statecalc.yaml>` y repita el cruce HF-132 contra el `domaindictionary.json` |
| HF-146 (ya registrado) | `edf-synthesis` | P2 | Sin generador propio, cada generación usa un script distinto, y aparecen defectos como los de AUD-S-10 | Llevar a la skill un generador como `GEN`, con las correcciones de AUD-S-10 |
| AUD-S-F5 | `SKS/assets/consistency-application-block.conf.template:60-62`; `SKS/SKILL.md:38` | P2 | La VERIFICAR de `shouldFilterDeletedEvents` dice «con `tipo_carga = delta` debe ser `false`; si es `true`, escalar». No recoge lo que muestra el motor (`ConsistencyCheckOps.scala:113-114, :1096-1126`): `true` en el conf compartido solo afecta a eventos con `inferredAsDeleted`. Por eso cada insumo tiene que corregir el texto a mano (AUD-S-06) y la propuesta lo vuelve a perder (AUD-S-09) | Cambiar el texto de la plantilla y de `SKILL.md` por «valor vigente; con `true`, confirmar `[PM]` que ningún evento de la ingesta llega con `inferredAsDeleted` (Acceptance sin `inferDelete` en carga delta); si llega, N4» |

### 7.6 Dictamen por artefacto

| Artefacto | Dictamen | Motivo |
|---|---|---|
| **ART-061** `domaindictionary.json` (`65d9e32a…`) | **APROBADO** | Es reproducible (P2) y pasa el verificador (P4). Tiene 34 entradas LFP sin `handler`, iguales a las claves de Curation y al insumo (P8). Contiene las seis claves y el `recentBy` que lee State Calculation, comprobados contra el GDD generado (P6). No tiene PII (P10). El supuesto `"domain": "sisben"` es inocuo en modo Colombia; falta declararlo (AUD-S-10, P2). Siguen como precondiciones de integración, en `[PM]`, los nombres existentes del GDD compartido (`INS:127`; `--dictionary-compartido`) y la regla de una sola entrada frente a ART-032 (`INS:43`; `SKS/SKILL.md:105`) |
| **ART-062** `consistency-application-block.sisben.conf` (`2606f789…`) | **APROBADO** | Es reproducible (P2). No tiene líneas activas (P9) y trae las 15 VERIFICAR, con sus citas correctas en el motor (§7.3). `shouldFilterDeletedEvents` no está activa. No tiene PII. Quedan dos P2 de texto (AUD-S-09 y AUD-S-10), que pueden corregirse en la próxima regeneración sin cambiar ningún valor |

No hay P0 ni P1. De framework, confirmo HF-144 y HF-146 y agrego AUD-S-F5 (P2).

## 8. Re-auditoría por diferencia: alineación con 1.9.24 (HF-146 y HF-147)

| Campo | Valor |
|---|---|
| Objeto | ART-060 v1.2.0, sha256 `48fd844458cb861d779ebec1fbed8e9f847cbc29b06f0f18f58e9f3d818a00a9`. ART-061, sha256 `65d9e32a…` (sin cambios). ART-062, sha256 `5f2a95386788f0e3bc59eec3589130465b6a7f407ed8f63128c1954ebe9c6d63`. `generacion.json`, sha256 `6175178a…`. Recalculé los cuatro y coinciden con el encargo y con `generacion.json` |
| Base aprobada | El commit `3d05441`, leído con `git show` en modo solo lectura y copiado en `SCR/f124/old/`: ART-060 v1.1.0 `5b68e09d…` (APR-024), ART-061 `65d9e32a…` y ART-062 `2606f789…` (APR-033), con la etapa aprobada (APR-034) |
| Generador | `.kiro/skills/edf-synthesis/scripts/render_synthesis_colombia.py`, sha256 `5386c466…` (216 líneas). Es el script de la skill que corrige HF-146, y su hash coincide con el de `generacion.json`. Framework 1.9.24 (`VERSION`) |
| Alcance | El diff del insumo y de los artefactos generados; el estado de AUD-S-08 a AUD-S-10; los criterios §3d-bis (a)-(d) de `.kiro/skills/edf-orquestador/references/03-gobierno-riesgo-aprobacion.md:96-125`; HF-151 |

### 8.1 Diferencias

**ART-060, v1.1.0 → v1.2.0.** Cambian siete puntos:
- la cabecera de cambios (`INS:17-20`) y la versión (`:26`);
- `alcance.genera`, que agrega el supuesto `domain` con `[P]` (`:46`);
- `carga.shouldFilterDeletedEvents.ruta_hocon`, solo en citas (`:76`);
- el `estado` de `shouldFilterDeletedEvents`, solo en citas (`:188`);
- dos filas nuevas en `pendientes_de_configuracion`: `gdd-nombres-existentes` (`:191`) y RG-010 (`:192`). Las dos repiten, con el mismo marcador `[PM]`, lo que ya estaba en `pendientes_del_mapeo` (`:130-131`).

No cambian `mapeo_campos_handler` ni `campos_a_generar` (34 entradas, sin handler), ni `carga.tipo_carga`, `valor_a_escribir` o `decision_ref`.

**ART-061.** Es idéntico, byte a byte (`65d9e32a…`).

**ART-062.** El `diff` contra la versión aprobada solo toca comentarios:
- la cabecera nombra el script y su sha256, y también el sha256 del insumo (`:6-12`);
- el párrafo del modo compartido se resume (`:17-21`);
- la línea de carga se acorta (`:23-24`);
- la VERIFICAR de `shouldFilterDeletedEvents` trae la regla corregida en HF-147 (`:63-67`);
- el pie se arma ahora con `pendientes_de_configuracion` del insumo (`:76-114`).

Las dos versiones tienen 0 líneas activas y las mismas 15 VERIFICAR.

### 8.2 Verificaciones

| # | Verificación | Resultado |
|---|---|---|
| Q1 | `python3 -I render_synthesis_colombia.py --insumo INS --out SCR/f124/regen` | `OK`, rc 0 |
| Q2 | `diff -r SCR/f124/regen PROP` | Vacío: ART-061, ART-062 y `generacion.json` son reproducibles. Una segunda corrida en `SCR/f124/regen2` sale idéntica, así que el script es determinista |
| Q3 | Desplegables sin comentarios, aprobados frente a nuevos | ART-061 es idéntico. ART-062 queda vacío en las dos versiones (0 líneas activas): sin comentarios son idénticos |
| Q4 | `verificar-artefactos-etapa.py synthesis --modo colombia --gdd PROP/domaindictionary.json --hocon PROP/consistency-application-block.sisben.conf --insumo INS` | `ARTEFACTOS OK`, rc 0 |
| Q5 | `python3 tools/verificar-claves.py --dir EXP/insumos` | `GDD de Synthesis para el cruce HF-132: …/propuestas/synthesis/domaindictionary.json (generado, ART-061)` y `claves coherentes`, rc 0. HF-144 está corregido: el cruce se hace ahora contra el GDD **generado** |
| Q6 | Control de HF-144: un expediente de prueba (`SCR/f124/exp-ctl/`) con los insumos vigentes y un GDD generado sin `grupoSisben` | `X NO ESTÁ EN EL GDD 'grupoSisben' … (HF-132)`, rc 1. En §7.2 P7 este mismo caso daba rc 0 |
| Q7 | Mi propio cruce: las claves que lee State Calculation contra el GDD generado | Las seis DERIVED y el `recentBy` (`fechaActualizacionCns`) están en el GDD. No falta ninguna |
| Q8 | PII | No hay. Los únicos números largos son los sha256. `999722` es el subscriber de SISBEN, un dato de configuración pública de la spec (HU §3), no un dato personal |

**Revisión del script.** El script hace lo que dice su docstring:
- construye las entradas con la forma de la plantilla del GDD y falla si esa forma cambia (`:58-70`);
- omite `handler` cuando el valor es LFP y falla con cualquier valor que no sea `EUC` o `LAP` (`:77-81`);
- copia la lista VERIFICAR de la plantilla sin tocarla (`:91-99`);
- toma el número de entradas de la salida (`:172`), no de un literal;
- antes de escribir, pasa los tres controles del verificador (`:176-184`).

Los defectos del script anterior (AUD-S-10) ya no están: no hay filtro sin efecto, ningún «34» escrito a mano, la firma lleva script y hash, y ya no cita «AUD-S-02». Siguen dos cosas:
- no lee `estado` ni `decision_ref`; lo cubre `verificar-claves` (HF-135, Q5);
- no escribe los supuestos del insumo en la cabecera (HF-151, §8.5).

### 8.3 Estado de los hallazgos

| ID | Estado | Evidencia |
|---|---|---|
| AUD-S-08 (P2) | **Cerrado.** Las dos citas quedan como pedí: la activación en `ConsistencyCheckOps.scala:113-114` y el descarte en `:1096-1126` (`INS:188`); el uso en `SparkConsistencyChecker.scala:259` y `ConsistencyCheckOps.scala:113`, con `:198-201` como prueba del prefijo (`INS:76`) | Diff de §8.1 |
| AUD-S-09 (P2) | **Cerrado.** ART-062 trae la regla del insumo: con `true` el motor solo descarta los eventos con `inferredAsDeleted` `[P]`; se confirma `[PM]`; si llega alguno, N4. Viene de la plantilla corregida (HF-147) y del pie (`:79-84`) | `PROP/consistency-application-block.sisben.conf:63-67` |
| AUD-S-10 (P2) | **Cerrado en parte.** Está corregido en el script (§8.2) y en ART-060, que declara `domain` con `[P]` (`INS:46`). Falta en la cabecera de ART-062 (HF-151): ver AUD-S-11 | `INS:46`; `PROP/consistency-application-block.sisben.conf:1-30` |
| AUD-S-F5 | **Cerrado** como HF-147 | `hallazgos-framework.md:72` |
| HF-144 y HF-146 | **Cerrados** en 1.9.24 (`8a8a12b`). Q5 y Q6 prueban HF-144; el script de la skill corrige HF-146 | `hallazgos-framework.md:69, :71` |

### 8.4 §3d-bis (a)-(d) para ART-060 v1.2.0

| Criterio | ¿Cumple? | Evidencia |
|---|---|---|
| **(a)** Ningún valor desplegable cambia | **Sí** | Q3: ART-061 es idéntico y ART-062 no tiene líneas activas en ninguna de las dos versiones |
| **(b)** Solo cambian comentarios, citas o metadatos | **Sí** | §8.1. Las dos filas nuevas de `pendientes_de_configuracion` (`INS:191-192`) repiten, con el mismo marcador, pendientes que ya estaban en `pendientes_del_mapeo` (`INS:130-131`), y solo alimentan comentarios de ART-062 |
| **(c)** No cambia ninguna decisión, alcance, riesgo ni marcador de estado | **Sí, por la excepción de HF-83**. Ver el análisis debajo | `INS:46`; APR-033, condición 2 |
| **(d)** No se ganan ni se pierden dependencias de preguntas o riesgos | **Sí** | RG-010 ya estaba en la v1.1.0 (`:128`, ahora `:131`), y `gdd-nombres-existentes` es un `[PM]` que ya existía. No aparece ningún PA ni RG nuevo y no desaparece ninguno. ART-060 tiene riesgo `alto`, no `critico`, así que §3d-bis se puede aplicar |

**El análisis de (c), que es la duda del analista.**

*Por qué parece fallar.* La regla general de (c) dice que **poner** un marcador a un hecho del que depende un valor cuenta como cambio, «aunque antes no tuviera marcador». El valor `"domain": "sisben"` de ART-061 depende de ese hecho. Leída sola, (c) fallaría.

*Por qué no falla.* El estado `[P]` de ese hecho **ya está aprobado** en una aprobación vigente. APR-033, condición 2, dice: «El supuesto del generador "domain": "sisben" es [P] e inocuo en modo Colombia (solo se integran los fields[]); se declara … como [P] en la próxima de ART-060 (AUD-S-10)».
- La v1.2.0 copia ese estado: no lo crea ni lo cambia.
- El valor no cambia: ART-061 es idéntico.
- El hecho no decide nada en el motor: en modo Colombia solo se integran los `fields[]` (`SKS/SKILL.md:37`; `.kiro/skills/edf-curation/references/dsl-config-reference.md:96`).

Eso es «alineación con lo aprobado, no una decisión nueva». Es el motivo de la excepción de HF-83 (`03-gobierno-riesgo-aprobacion.md:105-106`).

*Lo que exige la excepción.* La justificación de la nueva aprobación tiene que nombrar APR-033 y decir que la decisión conserva su marcador: el valor `sisben` ya era `[P]` en APR-033 y sigue siendo `[P]`.

*Un matiz de redacción.* La excepción habla del marcador «que solo califica la evidencia citada (no la decisión)». Aquí el `[P]` califica el supuesto mismo. La aplico por su razón de ser, porque el expediente aprobó ese estado de forma explícita. Si el aprobador prefiere la lectura literal, el camino sería §3c. No lo recomiendo: suspendería la transición hacia State Calculation por un comentario. Propongo aclarar el texto (AUD-S-F6).

**Conclusión sobre §3d-bis.** Se cumplen (a), (b), (c) y (d). La nueva aprobación de ART-060 v1.2.0 y la de ART-062 pueden ir por §3d-bis, sin pasar por §3c, con estas condiciones:
- el marcador literal «revisión no sustantiva (§3d-bis)»;
- en (c), la cita de APR-033 condición 2 y de HF-83;
- el mismo riesgo que la primera vez (`alto`).

ART-061 no cambia: conserva APR-033.

### 8.5 HF-151: ¿bloquea?

**No bloquea.**
- No cambia ningún valor: ART-062 sigue sin líneas activas (Q3).
- El supuesto sí está declarado, con su marcador, en la fuente que gobierna la generación: `INS:46`.
- HF-151 está registrado (`hallazgos-framework.md:76`, P3).

Lo que sí queda abierto es una **condición de aprobación**. APR-033, condición 2, pidió declarar el supuesto «en la entrega y en la cabecera de la próxima versión de ART-062», y la cabecera de ART-062 no lo trae (`PROP/consistency-application-block.sisben.conf:1-30`). El aprobador tiene que tratarlo de forma explícita: dar la condición por cumplida en ART-060 y en la entrega, y dejar la cabecera pendiente hasta que se corrija HF-151. No debe darla por cumplida en silencio (AUD-S-11).

### 8.6 Hallazgos nuevos

| ID | Clasificación | Sev. | Evidencia | Corrección |
|---|---|---|---|---|
| AUD-S-11 | Condición de aprobación sin cumplir | P2 | APR-033, condición 2 (`EXP/estado-ingesta.json`, APR-033). La cabecera de ART-062 no declara `"domain": "sisben"` `[P]` (`PROP/consistency-application-block.sisben.conf:1-30`; el script no lo prevé, `render_synthesis_colombia.py:111-148`; HF-151) | En la nueva aprobación de ART-062, registrar que la condición se cumple en `INS:46` y en la entrega, y que la cabecera espera a HF-151. Con HF-151 corregido, regenerar ART-062. Solo cambia un comentario, así que vale §3d-bis |
| AUD-S-12 | Se pierde un pendiente en ART-062 | P2 | El pie anterior de ART-062 traía el pendiente `[PM]` `reglas-compartidas` (CONS-*, reglas custom y processor de migración; versión aprobada `:78-79`). El pie nuevo se arma solo con `pendientes_de_configuracion` (`render_synthesis_colombia.py:150-151`), y `reglas-compartidas` sigue solo en `pendientes_del_mapeo` (`INS:132`): ya no aparece en ART-062 (`PROP/…:76-114`). Es solo un comentario; el pendiente sigue vivo en el insumo y en `SKS/SKILL.md:39` | En la próxima versión de ART-060, añadir `reglas-compartidas` a `pendientes_de_configuracion`, como se hizo con RG-010 y `gdd-nombres-existentes`. Otra opción es que el script copie también `pendientes_del_mapeo` (AUD-S-F6) |

### 8.7 Framework

| ID | Componente | Sev. | Evidencia | Corrección propuesta |
|---|---|---|---|---|
| HF-151 (ya registrado) | `render_synthesis_colombia.py` | P3 | Confirmado (§8.5) | Que la cabecera de ART-062 incluya los supuestos `[P]` que el insumo declara en `alcance.genera` o en un campo `supuestos`. Mejor aún: un campo `supuestos` explícito en la plantilla del insumo, para no tener que buscarlos en un texto libre |
| AUD-S-F6 | `03-gobierno-riesgo-aprobacion.md:105-106` (§3d-bis (c), HF-83); `render_synthesis_colombia.py:149-153` | P3 | (1) La excepción de HF-83 se limita al marcador «que solo califica la evidencia citada». No cubre de forma explícita el caso de §8.4: declarar en el insumo, con el mismo marcador, un supuesto que una aprobación vigente ya aprobó para un valor que no cambia. (2) El pie de ART-062 ignora `pendientes_del_mapeo` (AUD-S-12) | (1) Ampliar la excepción: «o declara en el insumo, con el mismo marcador, un supuesto que una aprobación vigente ya aprobó, sin que cambie ningún valor». (2) Que el pie lea también `mapeo_campos_handler.pendientes_del_mapeo` |

### 8.8 Dictamen por artefacto

| Artefacto | Dictamen | Motivo |
|---|---|---|
| **ART-060 v1.2.0** (`48fd8444…`) | **APROBADO, por §3d-bis** | Cumple (a)-(d) (§8.4). En (c) aplica la excepción de HF-83, apoyada en APR-033 condición 2, y hay que citarla. Cierra AUD-S-08 y AUD-S-10 en su parte; queda un P2 (AUD-S-12) para la próxima versión |
| **ART-061** (`65d9e32a…`) | **Sigue APROBADO** (APR-033) | Es idéntico y no hay que re-aprobarlo. El cruce con State Calculation contra el GDD generado pasa (Q5, Q7) |
| **ART-062** (`5f2a9538…`) | **APROBADO, por §3d-bis** | Es reproducible y determinista con el script de la skill (Q1-Q2). No tiene líneas activas y trae las 15 VERIFICAR (Q3-Q4). Cierra AUD-S-09 y no tiene PII. HF-151 no bloquea; el aprobador debe tratar la condición 2 de APR-033 (AUD-S-11). AUD-S-12 es un P2 de comentario |

No hay P0 ni P1. Hay dos P2 nuevos (AUD-S-11 y AUD-S-12). De framework: confirmo que HF-144, HF-146 y HF-147 están cerrados y que HF-151 sigue abierto, y agrego AUD-S-F6 (P3).
