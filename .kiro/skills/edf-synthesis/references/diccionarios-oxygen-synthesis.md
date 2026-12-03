# Los tres diccionarios de Synthesis — esquema exacto

Fuente de verdad verificada por lectura directa de código: `Diseño/logica-synthesis.md` §5. Synthesis se gobierna por **tres diccionarios independientes**, no uno. Confundirlos es el error de generación más grave posible en esta etapa — tienen esquemas y propósitos distintos, y generar contenido del diccionario equivocado produce un artefacto que el motor ni siquiera intentará leer donde se espera.

Este skill solo genera contenido para el **primero** (GDD). Los otros dos se describen aquí para que sepas identificarlos y para que nunca los confundas ni generes contenido en ellos sin evidencia explícita de que la ingesta los necesita.

## 1. GDD — Global Domain Dictionary (`domaindictionary.json`) — EL QUE ESTE SKILL GENERA

Raíz que genera esta skill desde 1.9.26: `{"domain": "<nombre>", "version": 1, "fields": [...]}` (HF-154; antes, versión 2, HF-71). El motor elige el lector por `"version"` (`DomainDictionaryInternal.scala:90-96`): `1` → `DomainDictionaryV1` (deja un aviso de deprecación, `:94`), `2` → `DomainDictionaryV2`; otra versión o sin `version` → `OxygenException`.

**Forma que genera esta skill (HF-154, decisión del usuario AJ-003).** Cada entrada de `fields[]` es exactamente, en este orden:

```
{ "name": "...", "fieldType": "Int", "handler": "LFP" }
```

Es la forma de `DictionaryFieldV1` (`DomainDictionaryV1.java:44-51`) y la del diccionario del motor del equipo, que también es versión 1 (`domaindictionary-local.json:3`). Por eso el GDD va con `"version": 1`: `DictionaryFieldV2` no tiene `fieldType` (`DomainDictionaryV2.java:46-56`; en la v2 el `fieldType` interno sale de `dataType`, `:35`), así que con `"version": 2` los tipos quedarían `String` (el `dataType` por defecto, `:51`) o Jackson fallaría por la propiedad desconocida `fieldType` `[PM]` (HF-159). `tools/verificar-artefactos-etapa.py` y `tools/verificar-claves.py` dan hallazgo si un GDD con `fieldType` declara versión 2.

Claves de cada elemento según `DictionaryFieldV1` (`DomainDictionaryV1.java:44-51`):

| Campo de cada elemento de `fields` | Tipo | Obligatorio | Efecto |
|---|---|---|---|
| `name` | string | sí | nombre del campo del dominio en el GDD: literal una clave publicada por Curation |
| `fieldType` | string | para el motor no (default `"String"`, `:49`); **esta skill lo escribe siempre** (HF-154) | ∈ {`String`, `Int`, `Integer`, `Long`, `Double`, `Boolean`, `Complex`, `Period`} (`DomainDictionaryInternal.scala:56-63`). Solo lo usa el DSL de consistencia (`ASTUtil.scala:547-561`) |
| `handler` | `"EUC"` \| `"LAP"` \| `"LFP"` | para el motor no (default `"LFP"`, `:46`); **esta skill lo escribe siempre** (HF-154) | el `assert` de `DictionaryFieldInternal` acepta los tres (`DomainDictionaryInternal.scala:36-38`); otro valor rompe la lectura. Nunca `null` (HF-78) |
| `periodicity` | boolean | no, default `true` | si el campo participa en la lógica periódica |
| `complexTypeDefinition` | objeto (`SchemaElement`) | no | definición de un campo compuesto |
| `synthesizer` | string (FQCN) | no | clase `SynthesisProcessor` custom — este skill NUNCA la asigna, ver `decisiones-pendientes.md` |
| `description` | string | no | texto descriptivo; inerte para el motor. **Esta skill no la escribe** (HF-154) |

`fieldType` sale del `tipo_salida` de Curation: `texto` → `String`, `entero` → `Int`, `largo` → `Long`, `booleano` → `Boolean` (la bandera de fuente, HF-157); la lista de advertencias → `String` `[P]` (el motor no tiene tipo lista; `String` es su valor por defecto). Otro `tipo_salida` es una decisión humana: el generador y `tools/verificar-claves.py` fallan.

**Versión 2, referencia (esta skill ya no la genera).** Claves según `DictionaryFieldV2` (`DomainDictionaryV2.java:46-56`):

| Campo de cada elemento de `fields` | Tipo | Obligatorio | Efecto |
|---|---|---|---|
| `name` | string | sí | nombre del campo |
| `handler` | enum `DomainDictionaryFieldHandler` (`LFP`, `LAP`, `EUC`) | no, default LFP (`:48`) | igual que en v1 |
| `periodicity` | boolean | no, default `true` | si el campo participa en la lógica periódica |
| `complexTypeDefinition` | objeto (`SchemaElement`) | no | definición de un campo compuesto |
| `dataType` | enum `Datatype` (oxygen-global) | no, default `STRING` | pasa a `fieldType` interno (`:35`); sus valores no están en el repo |
| `synthesizer` | string (FQCN) | no | clase `SynthesisProcessor` custom |
| `description` | string | no | texto descriptivo; inerte para el motor |
| `section` | string | no, default `"default"` | sección del campo |
| `enabled` | boolean | no, default `true` | si el campo está habilitado |

**Claves que no lee ningún lector:** `struct` y `singleValued` aparecen en el fixture local `domaindictionary-local.json` (versión 1, solo histórica en ese uso): no las lee ni el lector v1 ni el v2, así que no se generan.

Reglas verificadas que debes respetar al generar:

- **`handler` y `synthesizer` son ortogonales.** Un campo puede tener `handler` y `synthesizer` a la vez (el fixture real confirma esto con `accountInformationLAP` y `accountInformationEUC`, ambos con el mismo `synthesizer`). Esto no te habilita a asignar `synthesizer` por tu cuenta — solo significa que si el usuario ya confirmó uno, no entra en conflicto con el `handler`.
- **Tres campos de sistema se inyectan automáticamente** por el motor (`inferredAsDeleted`, `shouldDelete`, `fileTag`, todos `LAP`) — **nunca los declares tú** en el array `fields[]` que generas; ya existen sin que el usuario los pida.
- **Tres campos EUC más los agrega el motor** al calcular los EUC: `subscriberRelationStartDate`, `subscriberRelationEndDate` y `firstEventDate` (`DomainDictionaryInternal.scala`, `getAllEUCFields`). Tampoco se declaran (AUD-S3).
- **Versión del GDD (HF-154).** El motor soporta las versiones 1 (con aviso de deprecación) y 2. Esta skill genera siempre `"version": 1`, porque la forma `{name, fieldType, handler}` es la de `DictionaryFieldV1` y el diccionario del motor del equipo es versión 1. `"version": 2` con `fieldType` es un error: el tipo se pierde.
- Si el GDD no declara ningún `"version"`, el motor real lanza `OxygenException` — nunca generes un GDD sin ese campo.

## 2. Diccionario de reglas de consistencia (`consistency-checks.json`) — ESTE SKILL NUNCA LO GENERA

Raíz: `{"referenceCache": [...], "checks": [...]}`. Define reglas `CONS-*` con `checkName`, `triggerCondition`, `check` (DSL propio con parser combinators), `shouldFilterEventOnError`, etc.

**Por qué este skill no lo toca:** para que exista contenido real en este archivo, la ingesta necesita reglas de consistencia específicas más allá de las que el framework ya aplica de forma estándar. Si no tienes evidencia explícita de que la ingesta las requiere (una HU, una decisión de negocio citada, o el usuario diciéndolo literalmente), no generes nada aquí — ver `decisiones-pendientes.md`.

## 3. Diccionario de reglas custom de filtrado/visibilidad (`custom-rules.json`) — ESTE SKILL NUNCA LO GENERA

Array plano de reglas de ocultar/marcar campos o eventos completos, con un DSL **distinto** al de consistencia (`this.campo`, `mostRecent(...)`, `xor(...)`). El valor por defecto de la plataforma es un archivo vacío (`custom-rules-empty.json`) — es decir, "sin reglas custom" es el estado normal, no una ausencia que haya que llenar.

**Por qué este skill no lo toca:** mismo criterio que el diccionario de consistencia — sin evidencia explícita de caso de negocio, el archivo vacío es el estado correcto, no un hueco a rellenar.

## Resumen operable

| Diccionario | ¿Este skill genera contenido? | Condición para hacerlo en el futuro |
|---|---|---|
| GDD (`domaindictionary.json`) | **Sí** — es su propósito | — |
| `consistency-checks.json` | No | Evidencia explícita de reglas CONS-* específicas requeridas |
| `custom-rules.json` | No | Evidencia explícita de necesidad de ocultar/marcar campos o eventos |
