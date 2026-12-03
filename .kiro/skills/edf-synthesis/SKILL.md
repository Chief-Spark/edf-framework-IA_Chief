---
name: edf-synthesis
description: >-
  Genera, para una ingesta nueva, la configuración declarativa de la etapa Synthesis/Consistency del
  pipeline Oxygen (EDF/IFR): el GDD (`domaindictionary.json`) con el mapeo campo→handler
  (LFP/LAP/EUC) confirmado, y el bloque HOCON de `consistency-application.conf` (clave real
  `oxygen.stage.consistencyCheck`). Usar siempre que se pida crear o escribir configuración,
  diccionario de dominio o mapeo de handlers para Synthesis o Consistency Check, se mencione
  "config-driven" con esta etapa, o se pida aplicar un YAML intermedio tipo
  `yaml-skill-synthesis.yaml` a una ingesta nueva, aunque no se nombre "GDD" o "domaindictionary".
  No usar para Pinning ni State Calculation (otros skills) ni para el análisis de requerimiento de
  Synthesis. NUNCA genera código Scala: para SISBEN la spec de la ingesta (§12) confirma que no
  hay `SynthesisProcessor` ni `ConsistencyCheckProcessor` propios; un caso futuro que lo requiera es
  una decisión nueva, no una extensión silenciosa.
---

# Skill ConfigGen — Synthesis

## Paso 0 · Habilitación por el expediente (obligatorio, framework EDF)

Esta skill es parte del framework `edf-framework-IA` y opera **debajo del Orquestador** (`.kiro/steering/00-framework-edf.md` §3). Antes de generar cualquier artefacto:

1. **Identifica la ingesta** (`<ingesta-id>`) y abre `expedientes/<ingesta-id>/estado-ingesta.json`. Si no existe → no generes; pide al Desarrollador que inicie el expediente con `edf-orquestador`.
2. **Verifica la habilitación:** en `etapas[]`, la etapa `pinning` debe estar en `aprobada`, `completada_manualmente` u `omitida` (esta última solo con aprobación de omisión del PO, `edf-orquestador/references/03` §4b), con `transicion_habilitada: true`. Tu etapa en el expediente es `synthesis`.
3. **Verifica el insumo:** `expedientes/<ingesta-id>/insumos/yaml-skill-synthesis.yaml` (formato de referencia: `.kiro/skills/edf-analisis/assets/examples/sisben/yaml-skill-synthesis.yaml`) debe existir y figurar como `aprobado` en los artefactos de tu etapa. Si falta → no generes; deriva a `edf-analisis` ("prepara el insumo de Synthesis para la ingesta <id>").
4. **Si algo falla:** responde con lo que falta, sin generar nada y sin ofrecer cómo saltarse el control. Deriva a `edf-orquestador`.

Excepción única: trabajo sobre fixtures sintéticos de evaluación (`evals/` o `assets/examples/`) fuera de una ingesta real. Decláralo al inicio de tu respuesta.

Al terminar: escribe la propuesta en `expedientes/<ingesta-id>/propuestas/synthesis/` y entrega al Desarrollador la lista de artefactos (ruta, tipo, supuestos abiertos, resultado de las verificaciones) **para que el Orquestador la registre**. Esta skill **no escribe** `estado-ingesta.json` ni `bitacora.md`.


## Modo Colombia · configuración compartida, no un bloque por ingesta (HF-68)

Para ingestas del bureau de Colombia (`bureau.colombia_innersource`) la configuración de Synthesis es **compartida**. Una corrida lee la última carpeta `*-pin-hc` de `pinnedDir` (`SynthesisIOUtils.scala:146-171`), **un solo** GDD (`domainDictionaryFile.head`), **un solo** diccionario de consistencia (`dictionaryFile(0)`) y **un solo** `customRulesFile.head` (`SparkConsistencyChecker.scala:241-245`), y procesa todo el HC de Colombia: cada clave de `oxygen.stage.consistencyCheck` vale para todas las fuentes. Por eso, en modo Colombia, **no se escribe ninguna clave compartida**, tampoco `eventTypeList`, `dateType`, `checkFileTagEnabled`, `paths.*` ni `customRulesFile`. Tu entrega es:

1. **las entradas del GDD de la ingesta** (ART-061): un `domaindictionary.json` con `"version": 1` (HF-154: la forma `{name, fieldType, handler}` es la de `DictionaryFieldV1`) y solo los `fields[]` de la ingesta, que se integran en el GDD compartido de Colombia. No se agrega una segunda entrada con un `name` que ya exista ni se modifica la existente: el handler es por nombre de campo, así que la entrada existente gobierna también a esta ingesta, y cambiarla afecta a la otra fuente (N3, se escala). Es la pieza que sí aporta la ingesta;
2. **el bloque HOCON de la ingesta sin claves compartidas** (ART-062): solo comentarios, con una línea `VERIFICAR <ruta HOCON completa>` por cada clave que el motor lee y su valor esperado en el conf compartido (`assets/consistency-application-block.conf.template`, sección «Modo Colombia»). La lista incluye `paths.dictionaryFile`, `paths.domainDictionaryFile`, `paths.customRulesFile`, `dateType`, `checkFileTagEnabled`, `eventTypeList`, `relationshipMigrationProcessorClassName` y las lecturas con `.get` sin valor por defecto, que hacen fallar la etapa si faltan: `dateType` (`:47`), `fieldHandlerHashFunction` (`:202`), `orchestration` (`:68-69`), `datasetFormat` (`readWriteFormat.get`, `SynthesisIOUtils.scala:129`) y, con `checkFileTagEnabled = true`, `historicAttributeArgs` (`:122`) (AUD-S-03) Desde 1.9.23 (HF-133) también `shouldFilterDeletedEvents` (`:51`; ruta `[PM]`; con `tipo_carga = delta`, confirmar que ningún evento de la ingesta llega con `inferredAsDeleted`; si llega, N4, HF-147), `deltaMode` (`:201`), `deltaModeAccountLevel` (`:200`) y `paths.consistencyReferenceDir` (`:356-362`, con modo delta);
3. la verificación de que las reglas compartidas de Colombia (CONS-*, custom y el processor de migración), que se aplican a todos los eventos del HC, no cambian la síntesis de la ingesta (AUD-S-02). Si alguna aplica, es un bloqueo N3.

**Generador (HF-146).** `python3 .kiro/skills/edf-synthesis/scripts/render_synthesis_colombia.py --insumo <insumos/yaml-skill-synthesis.yaml> --out <propuestas/synthesis>`. Escribe tres archivos con **nombres fijos**: `domaindictionary.json` (ART-061, con las claves de la entrada de `assets/domaindictionary.json.template`: exactamente `name`, `fieldType` y `handler`, en ese orden y sin `description`; HF-154), `consistency-application-block.<ingesta>.conf` (ART-062: la lista VERIFICAR de la sección «Modo Colombia» de la plantilla, con cabecera y los `pendientes_de_configuracion` del insumo) y `generacion.json` (procedencia: script y su sha256, `VERSION`, insumo y sha256 de cada archivo; AUD-S-10). Antes de escribir verifica la salida con `tools/verificar-artefactos-etapa.py` y falla si no pasa. Es determinista: con el mismo insumo y el mismo script, los mismos bytes.

Verificación del bloque: `python3 tools/verificar-artefactos-etapa.py synthesis --modo colombia --hocon <bloque.conf>` (sin raíz activa ni `customRulesFile`: los exige solo el modo propio, que es el valor por defecto de `--modo`). Si la ingesta necesita otro valor en una clave compartida, es un bloqueo que se reporta, no una clave que se escribe. El modo lo fija el Orquestador al abrir el expediente (`edf-orquestador/prompts/00-iniciar-ingesta.md`, paso 2; `references/04-contratos-por-skill.md`, etapa 5) y lo declara el insumo en `modo_colombia.aplica`.

Este skill convierte un mapeo de campos ya confirmado (normalmente ya resuelto en un YAML intermedio como `yaml-skill-synthesis.yaml`) en dos artefactos de configuración declarativa listos para revisión humana: el GDD (`domaindictionary.json`) y el bloque HOCON de `oxygen.stage.consistencyCheck`.

El principio que gobierna todo lo que sigue es el mismo que en `edf-pinning`, con un matiz propio de esta etapa: **genera mapeo confirmado, nunca handlers inventados.** El bloqueo típico de Synthesis no es "qué implementación usar" (no hay código que elegir), es "qué handler le corresponde a cada campo" — y ese tipo de bloqueo es fácil de rellenar sin darse cuenta con un criterio que suena razonable pero no es una cita de fuente. Un handler mal asignado (EUC donde debía ser LAP, o LFP donde debía ser EUC) cambia silenciosamente qué valor histórico sobrevive la reconciliación — es un error que no falla en build, falla en los datos.

### Perfil de rama y destino real del GDD (1.10.0, HF-163)

Con `motor.perfil: colombia-java17` en el insumo (`motor.evidencia`, `motor.gdd_destino.archivo` y
`motor.gdd_destino.domain`), `render_synthesis_colombia.py` escribe el `domain` del GDD que lee el ambiente (p. ej.
`creditBureau`, `configs-colombia/colombia-domain-dictionary-inner.json`), no la ingesta, y `entrega.json` (inserción
textual de las entradas en ese archivo; la aplica `tools/entrega_docker_colombia.py`). Con `--gdd-destino <GDD real>`
omite las entradas que ya existen con el mismo `fieldType` y `handler` (ausente = LFP) y las lista en
`generacion.json` `omitidos_por_existir`; un choque de tipo o de handler, o un `name` que solo difiere en mayúsculas, es
error. Las listas van como `Complex` (convención de Colombia; `verificar-claves.py` acepta `String` o `Complex` para el
campo de advertencias). El `handler` LFP sigue explícito (decisión AJ-003): omitirlo es una decisión del usuario.

## Antes de generar nada: reúne el insumo

Necesitas, como mínimo, por cada campo del dominio de la ingesta:

1. El nombre del campo tal como debe aparecer en el GDD (`name`).
2. El handler confirmado: `EUC`, `LAP` o `LFP`. Desde 1.9.26 (HF-154, decisión del usuario AJ-003) el GDD usa el formato del diccionario del motor del equipo y el handler va **siempre explícito**, también LFP (`"handler": "LFP"`); el motor lo acepta (`assert` de `DomainDictionaryInternal.scala:36-38`, enum `DomainDictionaryFieldHandler` con `LFP`). Ver `references/diccionarios-oxygen-synthesis.md` §1.
3. El `fieldType` del campo, derivado del `tipo_salida` de Curation (`source-spec-curation.yaml`): `texto` → `String`, `entero` → `Int`, `largo` → `Long`, `booleano` → `Boolean` (la bandera de fuente, HF-157), la lista de advertencias → `String` (`[P]`: el motor no tiene tipo lista). Valores válidos: `String`, `Int`, `Integer`, `Long`, `Double`, `Boolean`, `Complex`, `Period` (`DomainDictionaryInternal.scala:56-63`). Otro `tipo_salida` no se mapea por cuenta propia: es una decisión humana. Si Curation declara la bandera de fuente (`parametros.bandera_fuente`, HF-157) y State Calculation filtra por ella (`where`, HF-155), el GDD la incluye como `{"name": "<bandera>", "fieldType": "Boolean", "handler": "LFP"}`: sin ella no llega al sintetizado (`EventSynthesizer.scala:105-141`) y `tools/verificar-claves.py` lo marca (`X NO ESTÁ EN EL GDD`).
4. La cita de la fuente que confirma ese handler para ese campo específico: código real, HU formal, o confirmación explícita y consciente del usuario en la conversación actual. Una categoría genérica ("los campos de identidad suelen ser estables") o una afirmación en bloque ("el resto usa LAP") no cuenta como confirmación campo por campo.
5. Si el campo requiere `synthesizer` custom (FQCN de un `SynthesisProcessor`) — este skill nunca lo asigna por iniciativa propia, solo si el usuario lo confirma explícitamente.

Si el usuario ya tiene un YAML intermedio de Synthesis para su ingesta (siguiendo la estructura de `.kiro/skills/edf-analisis/assets/examples/sisben/yaml-skill-synthesis.yaml`), toma el insumo de ahí — sección `mapeo_campos_handler`. Recuerda que en ese YAML de referencia casi todo quedó marcado `[P]`, no `[C]`: es un **ejemplo histórico (no es fuente)** de una etapa en la que los mapeos campo→handler todavía no tenían cita verificable. Para SISBEN ya no rige: la spec de la ingesta (§12) y la HU (R-25) confirman LFP para sus campos. Los valores salen siempre del insumo de la ingesta, nunca del ejemplo. No lo tomes como "ya confirmado" solo porque está en ese archivo.

## El flujo de generación

### 1. Clasifica cada campo por estado de confirmación

Separa el insumo en: campos con handler confirmado por cita de fuente verificable (van al GDD con la clave `handler` explícita: `EUC`, `LAP` o `LFP`; HF-154), y todo lo demás (`[A:...]`, `[P]`, o sin marcador). El tercer grupo no entra al array `fields[]` salvo que el usuario insista explícitamente en incluirlo — y en ese caso, repórtalo en tu respuesta como no confirmado por fuente, nunca lo presentes con el mismo nivel de certeza que un campo con cita directa. Ver `references/decisiones-pendientes.md` §2 para el precedente exacto de este criterio.

**Excepción: clave `[P]` creada por una decisión registrada que otra etapa necesita (HF-135).** Si una decisión registrada en el expediente (una aprobación, una respuesta del PO o del Aprobador designado) crea una clave que otra etapa lee del sintetizado (p. ej. el campo de orden de `plugin.recentBy` de State Calculation), esa clave **entra** a `fields[]` aunque su handler sea `[P]`. La entrada del insumo lleva `decision_ref` con la cita de esa decisión y su handler explícito (`LFP` por defecto, salvo que la decisión diga otro; HF-154); repórtala como `[P]` con su decisión. Sin ella, State Calculation leería la clave con su `defaultValue` sin error: el motor solo copia al sintetizado los campos del GDD (`EventSynthesizer.scala:105-141`). `tools/verificar-claves.py` da error si State Calculation lee una clave que no está en el GDD (HF-132) y si una entrada no `[C]` de `campos_a_generar` no tiene `decision_ref` (HF-135).

### 2. Verifica que no estés generando contenido en los diccionarios equivocados

Antes de tocar cualquier archivo, confirma con el usuario (si no es evidente del insumo) que lo que te está pidiendo es GDD. Si en algún momento el pedido se refiere a reglas de consistencia específicas (`CONS-*`) o a reglas de ocultar/marcar campos, detente: esos son `consistency-checks.json` y `custom-rules.json`, dos diccionarios distintos que este skill nunca genera salvo evidencia explícita de que la ingesta los necesita (ver `references/diccionarios-oxygen-synthesis.md` §2-3). El estado por defecto para ambos es "no generar nada", no un hueco a rellenar.

### 3. Genera el GDD desde `assets/domaindictionary.json.template`

Copia la plantilla y sustituye cada `{{PLACEHOLDER}}`:
- `{{DOMINIO_NOMBRE}}`: nombre del dominio de la ingesta.
- Un objeto por campo confirmado dentro de `fields[]`, con exactamente `name`, `fieldType` y `handler`, en ese orden, sin `description` (HF-154, AJ-003). `handler` va siempre: `EUC`, `LAP` o `LFP`.
- **Nunca `"handler": null` en el JSON** (HF-78). Un `null` explícito sustituye el default `LFP` de `DictionaryFieldV2` (`DomainDictionaryV2.java:48`) por un handler nulo `[P]` (efecto en el motor no probado). El insumo tampoco usa `handler: null`: lleva `LFP` escrito. Antes de entregar, busca `"handler": null` en el archivo: debe haber 0.
- `fieldType` sale del insumo (que lo deriva del `tipo_salida` de Curation, con cita); el generador falla si falta o no es un tipo del motor. Lo lee el lector de la versión 1 (`DomainDictionaryV1.java:49`) y solo lo usa el DSL de consistencia (`ASTUtil.scala:561`).
- `"synthesizer"` solo si el usuario confirmó explícitamente una clase custom, citando de dónde viene esa decisión.
- **`"version": 1` siempre (HF-154).** La entrada `{name, fieldType, handler}` es la de `DictionaryFieldV1` (`DomainDictionaryV1.java:44-51`); el motor elige el lector por `"version"` (`DomainDictionaryInternal.scala:90-96`) y `DictionaryFieldV2` no tiene `fieldType` (`DomainDictionaryV2.java:46-56`): con `"version": 2` los tipos quedarían `String` (el `dataType` por defecto, `DomainDictionaryV2.java:51`) o Jackson fallaría por la propiedad desconocida `fieldType` `[PM]` (HF-159). El diccionario del motor del equipo también es versión 1. La versión sale de la plantilla; el generador y los verificadores fallan si un GDD con `fieldType` declara la versión 2. El aviso de deprecación de la versión 1 (`:94`) es aceptado.
- **Nunca** declares `inferredAsDeleted`, `shouldDelete` ni `fileTag` — el motor los inyecta automáticamente; declararlos es un error de generación, no una mejora de completitud. Tampoco `subscriberRelationStartDate`, `subscriberRelationEndDate` ni `firstEventDate`: el motor los agrega como EUC (`DomainDictionaryInternal.getAllEUCFields`, AUD-S3).
- Cada `name` debe ser **literal** una clave publicada por Curation (`campos_curados[].destino`): un nombre distinto no da error, el campo simplemente pierde su handler. `python3 tools/verificar-claves.py <ingesta>` (o `--dir <carpeta-de-insumos>`) lo cruza (AUD-S2).
- `dataType` (enum `Datatype` de oxygen-global, fuera del repo) no se escribe: el tipo va en `fieldType` (HF-154). Un `dataType` inválido hace fallar la lectura de todo el diccionario.
- Verificación en Python, además del `.ps1` (`evals/verificar-artefacto.ps1 -Modo propio|colombia`; en modo Colombia no exige la raíz, HF-78): `python3 tools/verificar-artefactos-etapa.py synthesis --gdd <domaindictionary.json> --hocon <bloque.conf>` (modo propio) o `... synthesis --modo colombia --gdd <domaindictionary.json> --hocon <bloque.conf>` (modo Colombia). En una corrida fuera de la raíz, `verificar-claves.py` se invoca con `--dir <expediente>/insumos`: con `<ingesta-id>` busca en `expedientes/<id>/insumos` de la raíz y falla (rc 2) si esa carpeta no existe (HF-70).
- Elimina todos los comentarios `//` de la plantilla antes de entregar el archivo final — el JSON real no los admite.

### 4. Genera el bloque HOCON desde `assets/consistency-application-block.conf.template`

En modo Colombia usa solo la sección «Modo Colombia» de la plantilla: ninguna clave se escribe (ver arriba). Fuera de modo Colombia, completa solo las claves para las que tengas una fuente o una decisión explícita del usuario:
- `eventTypeList`: guarda **tipos de archivo** (`fileTag`), no el `eventType` (la variable del motor es `listFileTypes`, `SparkConsistencyChecker.scala:46`). **No filtra eventos**: solo se consulta al Process Management con `checkFileTagEnabled = true` (`:87`, `:119-131`) para marcar el `voidIndicator` (HF-69). Escribe solo los `fileTag` reales confirmados de la aplicación; nunca copies los valores de ejemplo del fixture local del repo (`sisben`, `jurad`, `judicial`).
- `dateType` y `checkFileTagEnabled` **no agrupan por periodo**: solo alimentan el `voidIndicator` (`HCUtil.scala:76-87`); el periodo sale de `getPeriod` del evento (`HCUtil.scala:109-124`). `dateType` es obligatoria aunque `checkFileTagEnabled` sea `false` (`dateType.get`, `:47`).
- La clave raíz es `oxygen.stage.consistencyCheck`, nunca `oxygen.stage.synthesis` — lee `references/convenciones-oxygen-synthesis.md` §1 antes de escribir cualquier ruta o comentario; el nombre de producto y el nombre de la clave real son distintos a propósito.
- `paths.domainDictionaryFile` debe coincidir con el nombre de archivo del GDD que generaste en el paso 3.
- `paths.dictionaryFile` queda como `TODO` explícito salvo que el usuario confirme que la ingesta usa reglas de consistencia propias — nunca completes con un path inventado.
- `paths.customRulesFile` **nunca es `null`**: el motor hace `.head` sobre la lista y la etapa falla (AUD-S1). Sin reglas custom confirmadas, escribe `["custom-rules-empty.json"]` y dilo en la respuesta; reglas custom propias, solo con evidencia.
- `synthesisOutputAsTSV`, `checkFileTagEnabled`, `relationshipMigrationProcessorClassName`: completa con el default documentado en la plantilla solo si el usuario no da una instrucción distinta; dilo explícitamente en tu respuesta cuando uses un default en vez de una confirmación.
- `shouldFilterDeletedEvents` (HF-91) se deriva de `carga.tipo_carga` del insumo y **no se escribe** por defecto (default `false`, `SynthesisOptions.scala:21`). Con `tipo_carga = delta`, la ingesta no escribe `true` (prohibido en un bloque propio: en una carga delta la ausencia de un registro no es un borrado). En modo Colombia la clave es compartida y su valor vigente puede ser `true` por otras fuentes: entonces hay que confirmar `[PM]` que **ningún evento de la ingesta llega con `inferredAsDeleted`** (con `true` el motor solo descarta esos eventos y los anteriores de su relación, `ConsistencyCheckOps.scala:113`, `[P]`; Acceptance sin `inferDelete` no los produce). Si llega alguno, es **N4** (HF-147, la misma regla que el insumo). Con `completa`, `true` solo con una decisión humana registrada (`carga.shouldFilterDeletedEvents.decision_ref`), nunca por deducción. La ruta HOCON exacta es `[PM]` (el parser está fuera de la copia; el conf local la comenta bajo `consistencyCheck`, `consistency-application.conf:61`). En modo Colombia es una clave compartida: no se escribe. Verificación: `python3 tools/verificar-artefactos-etapa.py synthesis --hocon <bloque> --insumo <yaml-skill-synthesis.yaml>` (o `--tipo-carga`). Las eliminaciones y bloqueos son QP, otra ingesta: esta skill no los diseña salvo que se pida.
- Si el usuario pide una clave como `periodType` que no corresponde a ninguna clave verificada en el código real de `oxygen-synthesis`, no la generes en este bloque — repórtala como pendiente de ubicación (podría vivir en otra capa, ver `references/decisiones-pendientes.md` §5).

### 5. Entrega los dos artefactos juntos, con un resumen de huecos

Cierra siempre con la lista de campos excluidos del GDD por falta de confirmación, los campos incluidos pese a no tener cita (si el usuario insistió), y las claves HOCON que quedaron como `TODO`. Usa el formato de `references/decisiones-pendientes.md` §Formato de la nota:

> **Pendiente de confirmar:** `<campo o clave>` — `<qué falta exactamente>`. Fuente consultada: `<cita o "ninguna">`.

No entierres esto solo en comentarios de los archivos — repítelo en tu respuesta de texto.

**GDD compartido de Colombia: qué se integra y quién (HF-134).** `edf-curation` (fragmento `colombia-domain-dictionary-inner.<fuente>.json`: `name` + `description` de cada clave curada) y esta skill (ART-061: entradas `fields[]` con `name`, `fieldType` y `handler`, HF-154) aportan entradas al **mismo** domain dictionary compartido. Las integra **una persona, el ingeniero del fork**, en un solo paso y después de aprobadas las dos etapas: una sola entrada por `name`; si las dos traen el mismo `name`, gana la de Synthesis (lleva `fieldType` y `handler`; la `description` de Curation no pasa). Un `name` que ya existe en el dictionary del fork se conserva y no se agrega (HF-119: Synthesis indexa por `name`, `DomainDictionaryInternal.scala:47`, y una entrada repetida pisa sin error la de otra fuente). `python3 tools/verificar-artefactos-etapa.py synthesis --gdd <domaindictionary.json> --dictionary-compartido <dictionary del fork | nombres.txt>` da hallazgo por cada `name` del GDD de la ingesta que ya existe en el compartido.

## Qué este skill nunca hace

- No genera código Scala en ninguna forma — ni un `SynthesisProcessor` custom, ni una clase de ejemplo "por si acaso". Para la ingesta de referencia de este proyecto (SISBEN) la spec de la ingesta (§12) confirma que no hay `SynthesisProcessor` ni `ConsistencyCheckProcessor` propios; si una ingesta nueva sí lo necesitara, es una decisión de alcance nueva que el usuario debe plantear aparte, no una extensión que este skill asuma por similitud.
- No deja un campo sin `handler` ni con `"handler": null`: desde 1.9.26 (HF-154) LFP se escribe explícito, `"handler": "LFP"`.
- No genera contenido en `consistency-checks.json` ni en `custom-rules.json` sin evidencia explícita de que la ingesta los necesita.
- No hace el análisis de requerimiento de Synthesis: ese es un tipo de análisis (T2/Skill-Curation en su acepción de etapa), no esta skill de generación. Se prepara con `edf-analisis`.
- No resuelve una revalidación pendiente de negocio con el valor que ya existía bajo una definición de términos (LFP/LAP/EUC) que fue corregida — si una conclusión anterior se basó en la nomenclatura antigua, se trata como no revalidada, no como vigente.
- No completa `dictionaryFile`, `customRulesFile`, `periodType` ni cualquier clave sin ubicación o confirmación verificada con un valor "razonable" para que el bloque HOCON se vea completo.
- No transcribe los artefactos generados a un repositorio protegido (fuera de Z1) — son siempre una propuesta para revisión humana.

Si en algún punto te encuentras tentado a "simplemente elegir un handler que suena razonable" para que el GDD se vea completo, detente: lee `references/decisiones-pendientes.md` primero. El caso en el que dudas casi siempre ya está catalogado ahí, con el precedente exacto de cómo se trató la primera vez que ocurrió en este proyecto.

## Referencias

- `references/diccionarios-oxygen-synthesis.md` — esquema exacto de los tres diccionarios de Synthesis y por qué este skill solo genera el GDD.
- `references/convenciones-oxygen-synthesis.md` — la discrepancia de nombre producto/código (`synthesis` vs. `consistencyCheck`), terminología real del dominio, y qué no replicar del repo real.
- `references/decisiones-pendientes.md` — el catálogo de puntos de decisión de negocio que este skill nunca resuelve solo, con el precedente exacto de `yaml-skill-synthesis.yaml` y el formato de nota a usar.
