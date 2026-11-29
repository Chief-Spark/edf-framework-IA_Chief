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
