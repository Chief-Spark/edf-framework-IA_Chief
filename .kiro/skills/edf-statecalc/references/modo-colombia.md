# Modo Colombia — configuración de State Calculation compartida (HF-77, HF-88, HF-155, HF-156)

Para ingestas del bureau de Colombia (`bureau.colombia_innersource`) la configuración de State Calculation es **compartida**. Esta referencia explica qué entrega la skill en ese modo y por qué. Rutas Scala abreviadas: `…/statecalculation/` = `Motor-Oxigen/oxygen-statecalculation/src/main/scala/com/experian/edf/oxygen/statecalculation/`.

**JDK 17 (HF-88, 1.9.16).** State Calculation corre en JDK 17: nunca se generan campos `CALCULATED` ni secciones con `where`. Los dos son JavaScript (Nashorn), que no existe en JDK 17. El motor pide el motor de scripts con `getEngineByName("nashorn")` (`calculators/StateCalculator.scala:11-12`) y solo lo usa si hay un CALCULATED (`calculators/foundation/FoundationStateCalculator.scala:30`) o un `where` (`calculators/calculated/CalculationStateCalculator.scala:50-52`). Los renombres se hacen con DERIVED + `aliases`. Restricción decidida: decisiones-externas, `Pregunta-R26.md` §2 («Restricción ya decidida»); spec SISBEN 1.0.3 §13.

**Excepción por ambiente (HF-155, 1.9.27, decisión humana AJ-004).** El usuario confirmó que su ambiente de State Calculation **sí ejecuta `where`**: un aggregate del equipo corre con un `where` sobre una bandera de la fuente. La regla de JDK 17 queda como regla **por defecto**: vale mientras el insumo no declare lo contrario. Si el insumo declara `ambiente.soporta_where: true` con `ambiente.evidencia` (la cita de la decisión humana), se admite el `where` de §3-bis y nada más. `CALCULATED` sigue sin generarse (decisión del framework: un renombre es un DERIVED con `aliases`; una transformación es una decisión pendiente).

## 1. Por qué no hay un archivo propio por ingesta

| Hecho del motor | Evidencia | Consecuencia |
|---|---|---|
| La entrada es todo el sintetizado: `synthesizedDir/*/*` | `utils/StateCalcIOUtils.scala:174-177` | El registro Foundation de un PIN mezcla los eventos de **todas** las fuentes (`calculators/foundation/FoundationStateCalculator.scala:37-51`) |
| Los foundation de la corrida se fusionan: `domain` del primero, `fields` de todos con `addAll` | `utils/ContextUtils.scala:15-19` | El `domain` del archivo de la ingesta se ignora (`:17`). Un `name` repetido se procesa dos veces y el último `put` gana **para todos los registros de todas las fuentes** (`FoundationStateCalculator.scala:52-59`), incluidos los campos de nivel A |
| Las secciones de Calculation se fusionan igual | `utils/ContextUtils.scala:25-30` | Dos secciones con el mismo `name` comparten la clave de salida en el XPM |

## 2. Qué hace una sección sin `where` (verificado en la copia del motor)

| Hecho | Evidencia |
|---|---|
| A la sección entran **todos** los registros Foundation del PIN, de todas las fuentes. Solo se descartan antes los eventos con `isVisible = false` | `FoundationStateCalculator.scala:37-42`; `calculators/calculated/QueryFunctions.scala:49-50`, `:63`; `CalculationStateCalculator.scala:146-149` |
| Un DERIVED que el evento no trae, sin `defaultValue`, **no entra** al registro de ese evento | `FoundationStateCalculator.scala:52-58`; `calculators/foundation/FoundationFunctions.scala:24-35` |
| MOST_RECENT_VALUE hace `select` de todos los registros (no filtra), los ordena por `recentBy` (por defecto `asOfPeriod`) y toma el primero; un campo ausente sale `null` | `calculators/calculated/types/impl/MostRecentValue.scala:16-24`, `:29`; `QueryFunctions.scala:22-29`; `calculators/utils/CalculationUtils.scala:44-46` |
| Por eso, si el evento más reciente del PIN es de **otra** fuente, la sección de la ingesta sale con `null` en sus campos, **sin error** | MRV `:20-24` |
| Un PIN **sin** eventos de la ingesta también recibe la sección (con nulos). Con `where` recibía `null` | `CalculationStateCalculator.scala:146-163` (sin `where`, `whereFilter` = todos los registros); `QueryFunctions.scala:61` |
| `groupBy` (sin Nashorn) parte por grupo, pero agrega un elemento por cada otro valor (otra fuente o el grupo `"null"`) y la sección pasa a ser una lista | `QueryFunctions.scala:36-40`; `CalculationStateCalculator.scala:123-143` |
| `plugin.recentBy` cambia el campo de orden. Se convierte al modelo `MostRecentValueConfig` | `MostRecentValue.scala:17`, `:27-29`; `CalculationStateCalculator.scala:66-72` |
| El orden hace `event(recentBy).toString.toLong`: un campo ausente (`null`) lanza **NullPointerException** y la etapa falla; un texto no numérico lanza `NumberFormatException` | `MostRecentValue.scala:22`; `FoundationStateCalculator.scala:54` (`defaultValue` cuando falta) |

## 3. Separación por fuente: regla

En modo Colombia toda sección habilitada lleva un mecanismo de separación por fuente. **Sin él es hallazgo** (`tools/verificar-artefactos-etapa.py statecalc --modo colombia`): daría datos nulos sin error, y el producto es N4.

1. **Mecanismo admitido `[P]`: `plugin.recentBy` en MOST_RECENT_VALUE** sobre un campo DERIVED que **solo emite la fuente**, declarado `LONG` (o `INTEGER`) y con `defaultValue` entero (`"0"`). En los registros de otras fuentes el campo vale el defecto y quedan al final del orden; gana el evento más reciente de la fuente. Es `[P]`: verificado por lectura de la copia del motor (citas de §2), no ejecutado.
   - `recentBy` sin `defaultValue`: hallazgo (NPE, `MostRecentValue.scala:22`).
   - `recentBy` sobre un campo inyectado (`asOfPeriod`, `dataSource`…): hallazgo, no separa.
   - Cambia el significado de «más reciente»: el orden es el del campo de la fuente, no `asOfPeriod`. La elección del campo sale de la spec o del PO.
   - **El campo de orden con `defaultValue` no va en `select` (HF-128):** en los registros que no traen el campo, su `name` y los alias de esa entrada valen el defecto (`FoundationStateCalculator.scala:54-57`, `:103-105`), y la sección publicaría `0` en lugar de `null`. El verificador da hallazgo si el `name` del campo de orden, o un alias de una entrada con `defaultValue`, está en `select`.
   - **Separar el campo de orden del campo publicado (HF-130, PA-018 / SUP-APR-08):** si el mismo dato se publica y se usa para ordenar, se declaran dos entradas DERIVED con el **mismo** `name` (la misma clave curada y el mismo `dataType`): una con `defaultValue` (el campo de orden; su `name` va en `plugin.recentBy`) y otra sin `defaultValue`, con el alias que va en `select`. `[P]` comportamiento leído en la copia del motor, sin ejecutar: los dos foundation se fusionan con `addAll` (`ContextUtils.scala:15-19`) y las dos entradas se procesan en orden (`FoundationStateCalculator.scala:52-58`). Una entrada solo escribe si su valor no es nulo (`:55`), así que con la clave ausente queda el defecto de la primera en el `name` y en sus alias. Los alias se escriben solo con valor (`:103-105`), así que el alias de la entrada sin defecto queda ausente (`null` en la sección). Es la **única** excepción a «un `name` repetido es hallazgo», y el verificador la admite solo si se cumplen todas las condiciones:
     1. las entradas son DERIVED de la ingesta;
     2. leen la misma clave curada con el mismo `dataType`;
     3. difieren solo en `defaultValue` o `aliases`;
     4. el `name` no está en ningún `select` (sí en `plugin.recentBy`);
     5. el `name` no existe en el foundation compartido; si no se pudo comprobar, queda `[PM]`.
2. **Otro mecanismo** (p. ej. `groupBy [dataSource]`, que deja una lista con un elemento por fuente, o aceptar las secciones con nulos) **solo si el insumo lo declara como decisión del PO** con su cita, en `modo_colombia.separacion_por_fuente.decisiones_po` (`{seccion, mecanismo, estado: "[C] …", fuente}`). El verificador lo acepta solo con esa marca (`--insumo`).
3. Lo que no se puede verificar aquí va a la **lista del fork como `[PM]`**: que el campo de `recentBy` solo lo emite la fuente; **si el XPM o Hydration descarta secciones con todos sus valores nulos** (un PIN sin eventos de la fuente recibe la sección con nulos); `aliasEnabled = true` si hay alias.

## 3-bis. Separación por fuente con `where` (HF-155)

Solo si el insumo declara `ambiente.soporta_where: true` con su `evidencia` (`[C]` y la cita). Sin esa declaración, un `where` es hallazgo (§3 y HF-88).

| Regla | Evidencia o motivo |
|---|---|
| Un solo `where` por sección, con esta forma exacta: `return (field.containsKey('<bandera>') && field.<bandera>)` | El motor lo envuelve en `function aggregated_where_<name>(field){…}` y lo evalúa por registro Foundation (`QueryFunctions.scala:49-63`, `:75-82`); `field` es un `java.util.Map` (`:55`). `containsKey` evita leer una clave ausente. Es la forma de los aggregates del equipo (AJ-004) |
| `<bandera>` es la bandera BOOLEAN de la fuente que emite Curation con `true` en cada evento (`parametros.bandera_fuente`, HF-157), igual a `modo_colombia.separacion_por_fuente.bandera_fuente` | Un campo de texto «false» también es verdadero en JavaScript. Sin la bandera en el registro, `containsKey` da false y la sección sale `null` siempre (`QueryFunctions.scala:61`), o lista vacía `[]` con `groupBy` (`CalculationStateCalculator.scala:130-142`; HF-159) |
| La bandera existe en el foundation compartido (no se re-declara) o, si no existe, se declara en el de la ingesta con `dataType` BOOLEAN | Un `name` repetido se procesa dos veces y gana el último (`ContextUtils.scala:15-19`) |
| El `name` de la sección sirve de sufijo de la función JavaScript (letras, dígitos, `_`, `$`) | `QueryFunctions.scala:54`, `:76` |
| `groupBy` plano por los campos que pide el insumo, y esos campos también en `select` | Decisión AJ-004. La sección pasa a ser una lista con un elemento por grupo (`CalculationStateCalculator.scala:123-143`) |
| Orden por defecto: `asOfPeriod`, **sin** `plugin` (HF-159; la forma del aggregate del equipo) | `MostRecentValue.scala:17` (sin `plugin`, `MostRecentValueConfig()`), `:29` (`recentBy = "asOfPeriod"`); el motor pone `asOfPeriod` en todo registro (`FoundationStateCalculator.scala:50`): sin NPE ni deserialización de `plugin`. En un empate gana el primero de la lista (`:42`; `MostRecentValue.scala:22-23`) `[P]` |
| Orden opcional: `plugin.recentBy` sobre un campo LONG o INTEGER de la fuente, **sin** `defaultValue` (`separacion_por_fuente.campo_recent_by`; si se declara, la sección lo lleva) | El `where` ya deja solo eventos de la fuente; `[PM]` que todo registro que pasa el `where` traiga el campo (también un registro vacío de último recurso de Curation o uno de otra fuente con la bandera): sin él, NPE (`MostRecentValue.scala:22`) y la etapa compartida falla; deserialización de `plugin` `[PM]` (HF-131) |
| No se exige `recentBy` con `defaultValue` (§3.1) ni la excepción HF-130 | Siguen valiendo para el caso sin `where` |

El verificador (`--insumo` con la declaración) da hallazgo por: otra forma de `where`; una bandera que no existe en el foundation de la ingesta ni en el compartido; una bandera que no es BOOLEAN (incluida una entrada del compartido con la clave `datatype` en minúscula, que el motor lee STRING); una bandera distinta de la del insumo; un `name` de sección que no sirve de sufijo; un campo de `groupBy` fuera de `select`; un `recentBy` no numérico; un `plugin.recentBy` distinto del `campo_recent_by` que declara el insumo (HF-159). Avisos: la sección sin `plugin` (orden por `asOfPeriod`) y un `name` o alias que coincide con uno del compartido solo en mayúsculas (aviso N4, HF-159: el motor distingue mayúsculas, `CalculationUtils.scala:44`, pero un consumidor que no las distinga puede confundirlos). `tools/verificar-claves.py` cruza la bandera con Curation (`X BANDERA`) y con el GDD de Synthesis (`fieldType` `Boolean`, HF-157).

## 4. Qué entrega la skill

Nombres y forma (HF-156, convención del equipo, AJ-004): `statecalc-foundation-<fuente>.json` y `statecalc-aggregate-<fuente>.json`, con `<fuente>` en minúsculas (`modo_colombia.fuente`, o `documento.ingesta`). El foundation lleva el `domain` del foundation compartido (`modo_colombia.foundation_compartido.domain`; el merge igual toma el del primer archivo, `ContextUtils.scala:17`) y entradas `{name, description, dataType, aliases?}` en ese orden, con `dataType` siempre escrito. El aggregate lleva la raíz **solo** `calculations` (sin `domain`) y cada sección `name, description, type, select, groupBy?, where?, plugin?`, sin `enabled` ni `transient` cuando valen el defecto (`true`, `false`: `CalculationSection.java:33`, `:35`). `[PM]` el `domain` de `CalculationConfiguration` es `required` (`CalculationConfiguration.java:15`) y el merge usa el del primer archivo (`ContextUtils.scala:26`): el ambiente del equipo ya corre aggregates sin `domain`; comprobar en el fork que el aggregate compartido va primero en la lista de archivos o que el ambiente lo tolera.

1. **ART-071 — entradas `fields[]` de la ingesta** para integrar en el foundation compartido de Colombia (no un archivo que lo reemplace):
   - ningún `name` (ni alias) que ya exista en el foundation compartido. Si el campo ya existe y lee la misma clave curada con el mismo `dataType`, se **reutiliza**. Si existe con otro `dataType` u otro significado, es un bloqueo N4 que se escala;
   - solo DERIVED: el `name` es la clave curada publicada por Curation (`FoundationFunctions.scala:24-35`), sin `value`; un renombre va en `aliases`. Nunca CALCULATED;
   - el campo de orden de `recentBy`, con `dataType` `LONG` y `defaultValue` (sin `where`); con `where` (§3-bis), sin `defaultValue`.
2. **ART-072 — secciones `calculations[]` de la ingesta**, sin `where` (o con el de §3-bis si el ambiente lo ejecuta), cada una con su separación por fuente (§3) y sin repetir un `name` de sección existente. Sin `where` el `name` ya no forma una función JavaScript, pero el nombre visible en el XPM sigue siendo una decisión de forma.
3. **Lista de verificación del fork** (en la respuesta de texto; es precondición de ART-073, la prueba CA1 en el XPM compartido):
   - nombres existentes del foundation y del calculation compartidos (contra ART-071 y ART-072);
   - **modo delta**: `oxygen.stage.stateCalculation.deltaMode`, `deltaModeAccountLevel` y `doesComputeXpm` (`engines/SparkStateCalculator.scala:187-188`). En modo delta el motor lee solo el sintetizado delta (`:207-213`) y copia desde la generación de referencia el foundation y el XPM de los PIN sin cambios (`getAndSaveUnchangedV2`, `:246-271`): **un PIN sin eventos nuevos conserva su XPM anterior**;
   - `[PM]` separación por fuente (§3, punto 3) y descarte de secciones nulas en el XPM o Hydration;
   - `[PM]` **deserialización de `plugin.recentBy` a `MostRecentValueConfig` (HF-131):** es una clase interna de `MostRecentValue` (`MostRecentValue.scala:29`) que se obtiene por `configurationModel` y `ScalaJacksonUtil.fromJsonNode` (`CalculationStateCalculator.scala:66-72`), con `type` exacto en mayúsculas (`:68` busca `section.type()` sin pasar a mayúsculas). Ningún fixture ni prueba del motor usa `plugin`: hay que verificar en el fork, con una corrida de prueba, que el orden sale por el campo declarado y no por `asOfPeriod`;
   - `aliasEnabled` (`computeAliasInFoundation`, ruta viva `getSCContext`, `SparkStateCalculator.scala:166-171`) si la ingesta usa `aliases[]`;
   - el enricher del fork (la App lo fija en código: `app/StateCalcApp.scala:15`);
   - JDK 17 del runtime del fork (sin Nashorn);
   - si la corrida de la ingesta lee el sintetizado de Colombia y escribe el XPM compartido.

## 5. Verificación mecánica

```
python3 tools/verificar-artefactos-etapa.py statecalc --modo colombia \
    --calculation <secciones-de-la-ingesta.json> --foundation <campos-de-la-ingesta.json> \
    --source-spec <insumos/source-spec-curation.yaml> \
    --foundation-compartido <foundation-compartido.json> \
    --secciones-existentes <calculation-compartido.json | nombres.txt> \
    [--insumo <insumos/yaml-skill-statecalc.yaml>]
```

Hallazgos (salida 1): una sección con `where` sin `ambiente.soporta_where` en el insumo, o con otra forma que la de §3-bis, o un campo CALCULATED (en todos los modos); una sección sin separación por fuente ni decisión del PO declarada; `recentBy` sin `defaultValue`, con `defaultValue` no entero, con `dataType` no numérico, sobre un campo inyectado o sobre un campo que no es DERIVED de la ingesta; campo o sección con un nombre de las listas existentes; DERIVED cuyo `name` no es clave curada publicada. Avisos: el `[P]`/`[PM]` de `recentBy`, `aliasEnabled` y, sin `--campos-existentes` o `--secciones-existentes`, el choque de nombres que queda en la lista del fork. `--campo-fuente` se acepta por compatibilidad y ya no se usa (sin `where` no hay predicado de fuente).

## 6. Lo que no cambia

- La skill no genera Scala: ni un enricher ni un `CustomOnSectionProcessor`. Si la ingesta los necesita, es una decisión de alcance del PO (`[A:CQ-006]`) o una regla de corte (`edf-orquestador/references/03` §4).
- La antigua regla del corte vigente de SISBEN (HU R-26) quedó `[S]` superada: la ingesta es delta y un PIN que no viene en el corte conserva su sección (decisiones-externas, `Pregunta-R26.md` §7; spec SISBEN 1.0.3 §13). No se genera filtro de vigencia.
