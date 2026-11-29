# Auditoría independiente de State Calculation — ART-070 (sisben, corrida v2)

| Campo | Valor |
|---|---|
| Auditor | Auditor independiente de State Calculation (no vio el trabajo del analista) |
| Fecha | 2026-11-29 |
| Framework | EDF/Oxygen 1.9.22 · `edf-statecalc` con HF-88 (1.9.16) |
| Objeto | ART-070, `EXP/insumos/yaml-skill-statecalc.yaml`, sha256 `7ee530a1f6fdff80dce697da4b2c1e533b28380b2bd293e7a2205cee60adee7f` (197 líneas), N4, crítico, modo Colombia |
| EXP | `ejecuciones/sisben-e2e-v2/expedientes/sisben` |
| Scratchpad | `/tmp/claude-0/-home-user-edf-framework-IA-Chief/17fd989e-8dfc-5ea8-ad37-44be188bb6cf/scratchpad/v2-aud-sc/` |

## 1. Alcance

Revisé ART-070 contra:

- `EXP/fuentes/spec-sisben.md` 1.0.3: §3 pos. 22, §10.1, §12 y §13 (`:335-350`).
- `EXP/fuentes/hu-sisben.md` 1.0.3: R-11, R-25 y R-26 (`:96-97`), y §5.6 (`:326-349`).
- `EXP/estado-ingesta.json`:
  - decisiones PA-003 a PA-007 (`:1332-1390`);
  - PA-018 y la decisión SUP-APR-07 que llegó durante la auditoría (`:1512-1523`);
  - riesgos RG-008, RG-018 y RG-019 (`:1671-1674`);
  - artefacto ART-073 (`:742`).
- La skill: `.kiro/skills/edf-statecalc/SKILL.md`, `references/modo-colombia.md`, `references/esquema-foundation-calculation.md` y las plantillas `assets/*.template`.
- El motor, `Motor-Oxigen/oxygen-statecalculation`, solo por lectura: `FoundationStateCalculator`, `FoundationFunctions`, `CalculationUtils`, `MostRecentValue`, `CalculationStateCalculator`, `QueryFunctions`, `ContextUtils`, `CalculationSchemaGenerator`, los DTO `FoundationField`, `FoundationStateConfiguration`, `CalculationSection` y `PluggableConfiguration`, y `SparkStateCalculator`.

En las citas, `…/sc/` equivale a `Motor-Oxigen/oxygen-statecalculation/src/main/scala/com/experian/edf/oxygen/statecalculation/`.

No corregí nada. No usé git, `mvn`, `java` ni PowerShell. Todo lo que digo del motor es `[P]`: lo verifiqué leyendo el código, no ejecutándolo.

## 2. Dictamen

**AJUSTES.**

ART-070 está bien en lo esencial:

- tiene los seis atributos de §13 con su tipo y sus alias;
- no tiene `where` ni `CALCULATED`;
- la separación por fuente con `recentBy` está bien construida;
- la lista del fork está casi completa;
- no hay PII.

Aun así, no se puede aprobar tal como está, por dos razones:

1. Está desfasado respecto de SUP-APR-07 (AUD-SC-01).
2. PA-018 dejó fuera alternativas que no cambian Curation (AUD-SC-02).

**Condición de SUP-APR-07: ¿hay una alternativa sin cambiar Curation que deje seis nulos sin código? Sí.** El detalle está en §4.

- **Alternativa A.** Dos entradas DERIVED que leen la misma clave `fechaActualizacionCns`: una con `defaultValue "0"`, sin alias, sirve para el orden; la otra no tiene `defaultValue` y lleva el alias `fechaModificacion`.
- **Alternativa B.** `recentBy = fechaCorte`, que Curation ya publica. Queda condicionada a un `[PM]`.

Como SUP-APR-07 dice «si hay una alternativa sin cambio en Curation, se prefiere», el §3c de Curation no debería abrirse hasta que el PO simulado vuelva a decidir con estas opciones a la vista.

Resumen de hallazgos: ningún P0; dos P1 (AUD-SC-01 y AUD-SC-02); de framework, AUD-SC-F1 a F4.

## 3. Verificaciones

### 3.1 Mecánicas (las corrí yo)

Armé los artefactos que generaría la skill en el scratchpad. La salida completa del verificador está en `…/v2-aud-sc/salida-verificador.txt`.

| Caso | Contenido | `verificar-artefactos-etapa.py statecalc --modo colombia --source-spec … --insumo …` |
|---|---|---|
| `a-art070` | Tal como ART-070: `recentBy` = `fechaActualizacionCns`, que tiene `defaultValue "0"` y alias `fechaModificacion` | **ARTEFACTOS OK** (salida 0). Cinco avisos: los dos alias que dependen de `aliasEnabled`, el `recentBy` `[P]`, y el choque de nombres y de secciones sin comprobar. **No avisa** de que el `defaultValue` llega a la sección por el alias (ver AUD-SC-F1) |
| `b-supapr07` | SUP-APR-07: `ordenSisben` LONG con `defaultValue "0"`, sin alias; `fechaActualizacionCns` sin `defaultValue` | Con un source-spec que publica `ordenSisben`: **OK**. Con el source-spec vigente: **1 hallazgo**, porque `ordenSisben` no es una clave publicada. Confirma que la opción (b) exige el §3c |
| `c-duplicado` | Alternativa A: dos DERIVED `fechaActualizacionCns` | **1 hallazgo**: «`fechaActualizacionCns` repetido en fields[]». Es la regla del framework, no un fallo del motor (ver AUD-SC-F3) |
| `d-fechacorte` | Alternativa B: `recentBy = fechaCorte` con `defaultValue "0"`; `fechaActualizacionCns` sin `defaultValue` | **OK**, con el aviso `[PM]` de que solo SISBEN emita `fechaCorte` |
| `n1-where` (control negativo) | La sección con `where` | **1 hallazgo** (HF-88). El control funciona |
| `n2-calculated` (control negativo) | Un campo CALCULATED | **1 hallazgo** (HF-88). El control funciona |
| `n3-sin-default` (control negativo) | `recentBy` sin `defaultValue` | **1 hallazgo**: NPE en `MostRecentValue.scala:22`. El control funciona |

`python3 tools/verificar-claves.py --dir EXP/insumos` da «34 claves publicadas · 123 citas · **RESULTADO: claves coherentes**» (salida 0; queda en `…/v2-aud-sc/salida-verificar-claves.txt`).

### 3.2 De contenido

| Verificación | Resultado | Evidencia |
|---|---|---|
| Sin `where` ni `CALCULATED` | Cumple | yaml `:46`, `:152`, `:168`, `:175` (sin `where`); todos los campos son DERIVED (`:91`-`:139`) |
| Seis atributos de §13 con su tipo | Cumple | yaml `:88-142` y `:154-159` contra spec `:337-344` y §10.1. Los tipos coinciden: `grupoSisben`, `codDepartamentoSisben` y `codMunicipioSisben` STRING; `nivelSisben` INTEGER; `fechaDigitacion` y `fechaActualizacionCns` LONG |
| Alias | Cumple | `fechaEncuesta` es alias de `fechaDigitacion` (`:110`) y `fechaModificacion` de `fechaActualizacionCns` (`:119`). El `name` de cada DERIVED es una clave publicada (`FoundationFunctions.scala:24-35`; `verificar-claves` coherente) |
| Sin `idEstado` ni `idMarca` (PA-004, PA-005, RG-018) | Cumple, con `[P]` | yaml `:47`, `:86`, `:145-146` |
| Modo delta y R-26 (PA-003) | Cumple | yaml `:48`, `:77`, `:184`; `SparkStateCalculator.scala:187-188` (lectura de `deltaMode`) y `:246-271` |
| Lista del fork | Casi completa: `aliasEnabled` (`:182`), RG-008 (`:183`), modo delta (`:184`), unicidad del campo de orden (`:185`), secciones nulas (`:186`), enricher (`:187`), JDK 17 (`:188`), rutas (`:189`) y certificación (`:191`) | Falta la deserialización de `plugin.recentBy` (AUD-SC-03 y AUD-SC-F4) |
| Marcadores | Coherentes: las decisiones simuladas (PA-004 a PA-007 y SUP-APR-06) van `[P]`, no `[C]`. Los `[C]` (`:46`, `:49`, `:50`, `:188`) se apoyan en la spec, en la HU o en PA-003, que es humana | Una excepción menor: el nombre de la sección (AUD-SC-05) |
| D-S01 | Bien documentada | `:12-17`: cita spec §13 y HU §5.6, SUP-APR-06 `[P]` y la consecuencia de PA-018 |
| PII | No hay | `grep` sin claves PII de §10.1 ni valores: ninguna cifra de 6 dígitos o más, ningún nombre, ningún `@` |
| Base de SUP-APR-07 en el motor | **Correcta** `[P]` | §4.1 |

## 4. PA-018 y la condición de SUP-APR-07

### 4.1 Base en el motor

| Afirmación | Veredicto | Evidencia |
|---|---|---|
| El `defaultValue` llega al alias | **Cierto** | `FoundationStateCalculator.scala:54` calcula `value` incluyendo el `defaultValue`; `:57` llama `addAliases(…, value)`; `:103-105` escribe ese mismo valor en cada alias. En ART-070, en los registros de otras fuentes `fechaModificacion` vale 0 |
| MOST_RECENT_VALUE devuelve solo los campos de la sección | **Cierto** | `MostRecentValue.scala:20` agrega `recentBy` solo para ordenar; `:24` proyecta solo `select`. Un campo ausente sale `null` (`QueryFunctions.scala:28-29`; `CalculationUtils.scala:44-46`) |
| Un DERIVED lee la clave de su `name` | **Cierto** | `FoundationFunctions.scala:26-27`; sin clave y sin `defaultValue`, `toDataType` da `null` (`CalculationUtils.scala:15-20`) y `:55` no escribe ni el campo ni el alias |
| Con SUP-APR-07, un PIN sin eventos SISBEN recibe seis nulos | **Cierto** | En ese caso `ordenSisben` vale 0 en todos los registros y el orden no lanza NPE; `fechaActualizacionCns` y su alias no existen en esos registros, así que la proyección da seis `null` |

PA-018 está bien planteada en su diagnóstico: el 0 sale de verdad, y la sección queda con cinco nulos y `fechaModificacion = 0`. Pero sus opciones están incompletas (AUD-SC-02).

### 4.2 Alternativas sin cambiar Curation

**Alternativa A: dos DERIVED con el mismo `name`.** Cumple la condición, sin cambiar Curation y sin código. La configuración sería:

```json
{ "name": "fechaActualizacionCns", "dataType": "LONG", "defaultValue": "0" },
{ "name": "fechaActualizacionCns", "dataType": "LONG", "aliases": ["fechaModificacion"] }
```

con `plugin.recentBy: "fechaActualizacionCns"`.

- **Registro de otra fuente.** La primera entrada escribe 0 y no tiene alias (`:104` no hace nada con `aliases` nulo). La segunda no tiene valor y no escribe nada (`:55`). Resultado: el orden existe, `fechaModificacion` no, y la sección sale con seis nulos.
- **Registro de SISBEN.** Las dos entradas escriben el mismo valor y la segunda escribe además el alias.
- **Motor.** Admite el `name` repetido:
  - `fields` es una `List` (`FoundationStateConfiguration.java:15`);
  - la fusión hace `addAll` (`ContextUtils.scala:18`);
  - el bucle de DERIVED recorre la lista (`FoundationStateCalculator.scala:52-59`);
  - el generador de esquema hace `toMap` sin fallar (`CalculationSchemaGenerator.scala:23-30`; `generateSchema` está comentado, `:39-51`);
  - el único validador del motor revisa el calculation, no el foundation.
- **Orden.** Queda igual que en PA-006, y no cambian ni la spec §10.1 ni el §13.
- **Costo.** Va contra la regla del framework «sin repetir un `name`» (`SKILL.md:38`; `modo-colombia.md:12`, `:42`), y el verificador la marca como hallazgo (caso `c-duplicado`). Esa regla protege de lecturas distintas, y aquí la lectura es idéntica. Adoptar esta alternativa requiere una excepción del framework (AUD-SC-F3); no requiere cambiar Curation.

**Alternativa B: `recentBy = fechaCorte`.** Es una clave LONG que Curation ya publica (`source-spec-curation.yaml:214`) y que siempre está, porque sale del nombre del archivo. Sin `defaultValue` en `fechaActualizacionCns`, la sección sale con seis nulos y el verificador da OK (`d-fechacorte`). Tiene dos costos:

- un `[PM]`: que ninguna otra fuente de Colombia emita `fechaCorte`. PA-006 la descartó por ser un nombre «genérico», que es una sospecha, no un hecho comprobado;
- el orden pasa a ser el corte más reciente, no la fecha CNS. En una carga delta eso es defendible, pero es una decisión del PO.

**Otra opción que se le escapó.** `groupBy [dataSource]` como decisión del PO (`modo-colombia.md:36`). No necesita `recentBy` ni `defaultValue`, pero convierte la sección en una lista con un elemento por fuente (`CalculationStateCalculator.scala:123-143`). No equivale a «seis nulos», así que no cumple la condición.

**Recomendación (`[P]`, la decide el PO).** Preferir la alternativa A, con una HF que admita en el framework un `name` repetido cuando la lectura es la misma. Si no, la B con su `[PM]`. La opción (b), con el §3c, queda como respaldo. Esto vale para las tres variantes, A, B y (b): el `recentBy` depende de AUD-SC-F4.

## 5. Hallazgos

| ID | Clasificación | Severidad | Evidencia | Corrección |
|---|---|---|---|---|
| AUD-SC-01 | Desfase con una decisión (ingesta) | **P1** | ART-070 (sha `7ee530a1…`) es anterior a SUP-APR-07 (`estado-ingesta.json:1520`). Mantiene: `recentBy` sobre el campo con alias y `defaultValue` (yaml `:73`, `:121`, `:157`, `:175`); PA-018 como `[A:PA-018]` y precondición bloqueante (`:55-57`, `:123`, `:144`); la lista del fork con «cinco nulos y `fechaModificacion = 0`» (`:186`, `:190`); y no cita RG-019 (`estado-ingesta.json:1671-1674`) | Regenerar ART-070 con la opción que quede tras AUD-SC-02. Con (b): `ordenSisben` en `campos_a_generar`, `recentBy: ordenSisben`, sin `defaultValue` en `fechaActualizacionCns`, PA-018 resuelta `[P]` (SUP-APR-07), D-S01 de vuelta a «seis nulos», el `[PM]` de unicidad de `ordenSisben` (RG-019) y la fuente `source-spec-curation` v1.2.0 |
| AUD-SC-02 | Análisis incompleto (PA-018) | **P1** | `estado-ingesta.json:1514`, opción (c): «no hay otra obligatoria y propia». No consideró la alternativa A ni la `fechaCorte` (`source-spec-curation.yaml:214`), que es obligatoria y solo tiene un `[PM]` de unicidad. Tampoco anotó que con el 0 ninguna sección queda totalmente nula: el `[PM]` de descarte de secciones nulas (yaml `:75`, `:186`) deja de tener objeto, y la lectura de SUP-APR-06 «todo nulo = sin información SISBEN» se rompe | Volver a presentar PA-018 al PO simulado con las alternativas A y B (§4.2) antes de abrir el §3c de Curation, como pide la condición de SUP-APR-07 |
| AUD-SC-03 | Lista del fork incompleta | P2 | yaml `:181-191` no pide confirmar que `plugin.recentBy` se deserializa: `MostRecentValueConfig` es una case class interna de `MostRecentValue` (`MostRecentValue.scala:29`); la convierte `ScalaJacksonUtil.fromJsonNode(...).get` (`CalculationStateCalculator.scala:68-70`), que está fuera del workspace; ningún fixture ni test del motor usa `plugin`. Si la conversión falla, la etapa cae al arrancar | Agregar un `[PM]`: probar en el fork una sección MOST_RECENT_VALUE con `plugin.recentBy` antes de ART-073 |
| AUD-SC-04 | Imprecisión técnica | P3 | yaml `:73` dice que, con empates, «el orden entre ellos no está definido (MostRecentValue.scala:22-24)». En realidad el orden es estable: el foundation se ordena de forma ascendente por `asOfPeriod` (`FoundationStateCalculator.scala:42`) y `sortBy(...)(reverse)` conserva ese orden entre iguales. Gana el **primero** de la lista, no el más reciente. En SISBEN, `asOfPeriod` coincide con `fechaActualizacionCns`, así que el empate se resuelve por el orden de `synthesizedEvents` | Describir el orden real, citar `:42` y mantener la medición en la demo |
| AUD-SC-05 | Marcador | P3 | yaml `:179` marca `[C]` el nombre de la sección. La spec y la HU dicen `#sisben` (spec `:335`; HU §5.6), el YAML usa `sisben`, y `modo-colombia.md:45` dice que el nombre visible es una decisión de forma | Marcar `[P]` la forma `sisben` frente a `#sisben`, o citar la convención del XPM |
| AUD-SC-06 | Texto de expediente heredado (ya conocido) | P3 | `estado-ingesta.json:742`, ART-073: «casos de PIN de otra fuente sin la seccion», que contradice D-S01. El framework ya lo corrigió (HF-93; `CHANGELOG.md:174`; `auditorias/analisis.md:137`), pero la semilla quedó copiada en el expediente | El Orquestador actualiza el nombre de ART-073: «PIN de otra fuente: seis nulos; PIN mixto: el evento SISBEN más reciente» |
| AUD-SC-F1 | Framework (skill y verificador) | P2 | `modo-colombia.md:32` y `SKILL.md:39` describen `recentBy` con `defaultValue` sin advertir que, si el campo de orden también se publica (directamente o por un alias en `select`), el defecto aparece en la sección. El verificador da OK en `a-art070`. Es la causa de PA-018 | Agregar a la regla: el campo de orden no se publica ni tiene alias en `select`. El verificador marca un hallazgo si `recentBy`, o uno de sus alias, está en `select` con `defaultValue` |
| AUD-SC-F2 | Framework (referencia) | P3 | `esquema-foundation-calculation.md:43-57` no lista `plugin` en el DTO `CalculationSection`, aunque existe (`CalculationSection.java:46`) y modo Colombia lo exige. La plantilla `calculation-section.json.template:51-65` tampoco lo trae en la opción A | Agregar `plugin` a la tabla de §2 y a la plantilla |
| AUD-SC-F3 | Framework (regla demasiado amplia) | P3 | La regla de `name` repetido (`SKILL.md:38`; `verificar-artefactos-etapa.py:270`) bloquea dos lecturas idénticas de la misma clave, que en el motor son inocuas (§4.2) y son la única vía sin Curation para separar el orden del valor publicado | Admitir el `name` repetido cuando la clave, el `dataType` y el significado son iguales y solo cambian `defaultValue` o `aliases`, con aviso `[P]`, o documentar por qué no |
| AUD-SC-F4 | Framework (lista del fork) | P2 | `modo-colombia.md:46-53` y `SKILL.md:40` no incluyen la deserialización de `plugin.recentBy` (AUD-SC-03). El mecanismo admitido `[P]` depende de ella en todas las ingestas de Colombia | Agregarla como `[PM]` en la lista del fork de la skill |

## 6. Para cerrar la auditoría

Para pasar a APROBADO hacen falta tres cosas:

1. Cerrar AUD-SC-02: el PO simulado decide entre las alternativas A, B y (b) con la información de §4.
2. Cerrar AUD-SC-01: regenerar ART-070 según esa decisión.
3. Cerrar AUD-SC-03: el `[PM]` en la lista del fork.

Después, volver a correr `verificar-artefactos-etapa.py statecalc --modo colombia` y `verificar-claves.py`. Los hallazgos AUD-SC-04 y 05 pueden ir en la misma versión. Los de framework (F1 a F4) no bloquean esta ingesta.
