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

---

## 7. Re-auditoría por diferencia: ART-070 v1.1.0 (framework 1.9.23)

| Campo | Valor |
|---|---|
| Objeto | `EXP/insumos/yaml-skill-statecalc.yaml` v1.1.0, sha256 `411b2da5cfd100b12019a32f8e1a3547981ebe26b7605d782e51ef5a2e94ca73` (208 líneas) |
| Base | v1.0.0 (`7ee530a1…`, commit `55a49ad`). La comparé con mi lectura de §1 a §6, sin git |
| Decisión nueva | SUP-APR-08 `[P]`, la alternativa A de §4.2, que reemplaza a SUP-APR-07 (queda `[S]`) (`estado-ingesta.json:1519`); riesgo RG-019 (`:1670`) |
| Framework | 1.9.23: HF-128 a HF-131 (`CHANGELOG.md:7-18`) |
| Artefactos y salidas | `/tmp/claude-0/-home-user-edf-framework-IA-Chief/17fd989e-8dfc-5ea8-ad37-44be188bb6cf/scratchpad/v2-aud-sc/v110/` (`salida-verificador-v110.txt`, `salida-verificar-claves.txt`) |

### 7.1 Dictamen

**APROBADO.** Todos los hallazgos de la ingesta (AUD-SC-01 a 06) y los de framework (F1 a F4) están cerrados. No hay P0 ni P1 abiertos. Quedan dos observaciones P3 de framework (AUD-SC-F5 y F6) que no afectan a ART-070.

La aprobación N4 sigue siendo del PO o del Aprobador designado. Dos condiciones, ya declaradas en el insumo, quedan para el fork:
- `aliasEnabled = true` (`:61-63`, `:192`);
- RG-019 y la prueba de ART-073 (`:64-66`, `:201`).

### 7.2 Cierre de hallazgos

| ID | Estado | Evidencia en v1.1.0 |
|---|---|---|
| AUD-SC-01 | **Cerrado** | Ahora hay dos DERIVED `fechaActualizacionCns` LONG: la entrada de orden con `"0"` y sin alias (`:166`) y la publicada, sin `defaultValue`, con `aliases [fechaModificacion]` (`:167`). `select` usa `fechaModificacion` y no `fechaActualizacionCns` (`:183`). PA-018 salió de las precondiciones (`:57-69`). D-S01 vuelve a «seis nulos» (`:17`). RG-019 aparece como precondición y como pendiente (`:64-66`, `:153`). El encabezado registra los cambios (`:18-23`) |
| AUD-SC-02 | **Cerrado** | El PO simulado decidió con las alternativas a la vista: SUP-APR-08 eligió la A y SUP-APR-07 pasó a `[S]` (`:10`; `estado-ingesta.json:1519`). Curation no cambia: `verificar-claves` da 34 claves publicadas, igual que antes |
| AUD-SC-03 | **Cerrado** | La lista del fork pide probar la deserialización de `plugin.recentBy` a `MostRecentValueConfig` (`:193`, HF-131) |
| AUD-SC-04 | **Cerrado** | El empate queda descrito con el orden real: ascendente por `asOfPeriod` (`FoundationStateCalculator.scala:42`), orden estable en reversa, gana el primero de la lista, y en SISBEN decide el orden de `synthesizedEvents` (`:82`) |
| AUD-SC-05 | **Cerrado** | La forma `sisben`, frente a `#sisben`, va como `[P]`, y solo `select` queda `[C]` (`:189`) |
| AUD-SC-06 | **Cerrado** (lo corrigió el Orquestador) | ART-073: «PIN sin eventos SISBEN (seis nulos, SUP-APR-06/08), PIN mixto (evento SISBEN más reciente…)» (`estado-ingesta.json:741`) |
| AUD-SC-F1 | **Cerrado** (HF-128) | `modo-colombia.md:36`; el verificador da hallazgo en los casos `n4` y `n5` (§7.3) |
| AUD-SC-F2 | **Cerrado** (HF-129) | `esquema-foundation-calculation.md:58`; `calculation-section.json.template:63-65` |
| AUD-SC-F3 | **Cerrado** (HF-130) | `modo-colombia.md:37`; `verificar-artefactos-etapa.py:283-313`. La excepción es estrecha: rechaza `dataType` distinto (`n6`), cualquier otra diferencia (`n8`), el `name` en `select` (`n5`) y el `name` que ya existe en el foundation compartido (`n9`) |
| AUD-SC-F4 | **Cerrado** (HF-131) | `modo-colombia.md:57` |

### 7.3 Verificaciones mecánicas

Todas con `python3 tools/verificar-artefactos-etapa.py statecalc --modo colombia --calculation … --foundation … --source-spec EXP/insumos/source-spec-curation.yaml --insumo EXP/insumos/yaml-skill-statecalc.yaml`.

| Caso | Contenido | Resultado |
|---|---|---|
| `p1-v110` | Como en v1.1.0 (`:162-169`, `:180-187`) | **ARTEFACTOS OK** (salida 0). Avisa del repetido admitido por HF-130 como `[P]`, de los alias que dependen de `aliasEnabled`, del `recentBy` `[P]` y de los nombres existentes `[PM]` |
| `p2-orden-invertido` | Las dos entradas en orden inverso | **OK**. En el motor el resultado tampoco depende del orden (§7.4) |
| `n1-where` (control) | Sección con `where` | 1 hallazgo (HF-88) |
| `n2-calculated` (control) | Un campo CALCULATED | 1 hallazgo (HF-88) |
| `n3-sin-default` (control) | Ninguna entrada con `defaultValue` | 1 hallazgo: NPE en `MostRecentValue.scala:22` |
| `n4` (control HF-128) | Una sola entrada, con `defaultValue "0"` y alias `fechaModificacion` en `select`, como en v1.0.0 | 1 hallazgo: «fechaModificacion en select lleva el defaultValue '0'…» |
| `n5` (control HF-128 y HF-130) | `fechaActualizacionCns` directamente en `select` | 2 hallazgos: HF-130 no aplica y HF-128 |
| `n6` | Repetido con distinto `dataType` | 1 hallazgo: HF-130 no aplica |
| `n7` | Repetido con dos `defaultValue` (`"0"` y `"5"`, este con el alias) | 1 hallazgo, por HF-128 |
| `n8` | Repetido que difiere en `nullable` | 1 hallazgo: HF-130 no aplica |
| `n9` | Repetido con `--campos-existentes` que contiene `fechaActualizacionCns` | 3 hallazgos: HF-130 no aplica, y el «ya existe», que sale dos veces (AUD-SC-F6) |
| `n10` | Tres entradas: `"0"` y `"5"` sin alias, más la publicada | **OK**: HF-130 lo admite (AUD-SC-F5) |

`python3 tools/verificar-claves.py --dir EXP/insumos` da «34 claves publicadas · 124 citas · **RESULTADO: claves coherentes**» (salida 0).

### 7.4 Motor (`[P]`, por lectura)

- **Registro de otra fuente.** La entrada de orden no encuentra la clave: escribe 0 (`FoundationStateCalculator.scala:54-56`) y no escribe alias, porque `aliases` es nulo (`:104`). La entrada publicada da `null` (`FoundationFunctions.scala:32-34`; `CalculationUtils.scala:15-20`) y no escribe nada, ni el campo ni el alias (`:55`).
- **Registro de SISBEN.** Las dos entradas escriben el mismo valor y la publicada escribe además el alias.
- **Orden.** En cualquier orden de las entradas, la sección sale con seis nulos para un PIN sin eventos SISBEN y el orden sigue por la As-Of-Date (`MostRecentValue.scala:20-24`).
- **Repetido.** Ningún otro punto del motor arma esquema con `fields` sin admitir el repetido: `CalculationSchemaGenerator.scala:23-30` hace `toMap`, y no hay `StructType` ni DataFrame construido desde `fields` en `src/main`.

El resto de v1.1.0 no cambia respecto de §3.2: los seis atributos y sus tipos, sin `where` ni CALCULATED, los marcadores `[P]` en las decisiones simuladas, D-S01, la lista del fork y sin PII (el `grep` de PII no encontró nada).

### 7.5 Hallazgos nuevos (framework, no bloquean)

| ID | Clasificación | Severidad | Evidencia | Corrección |
|---|---|---|---|---|
| AUD-SC-F5 | Framework (excepción HF-130 algo amplia) | P3 | `verificar-artefactos-etapa.py:300-303` admite entradas repetidas con **dos `defaultValue` distintos**. Caso `n10`: da OK. En el motor gana el último `put` (`FoundationStateCalculator.scala:56`), así que el defecto del orden depende del orden de las entradas. En `n7` el problema solo se detecta de rebote, por HF-128 | Exigir, como condición 6 de `repetido_admitido`, que a lo sumo una entrada tenga `defaultValue` |
| AUD-SC-F6 | Framework (redacción y salida del verificador) | P3 | El aviso de HF-130 dice «el valor no nulo de la primera queda» (`:307-309`), pero lo que queda es el último `put` no nulo (`:56`). Es inocuo solo porque las lecturas son idénticas. Además, el «ya existe en el foundation compartido» se emite una vez por entrada (caso `n9`) | Corregir el texto a «el último valor no nulo; con lecturas idénticas es el mismo» y emitir el «ya existe» una vez por `name` |

---

## 8. Fase 2: auditoría de la generación (ART-071 y ART-072)

| Campo | Valor |
|---|---|
| Objeto | `EXP/propuestas/statecalc/statecalc-foundation-local.json` (ART-071, sha256 `98c7292d2f4a016019069112e678fd5b2456d864d2bfb1e8960c86cf23fe6c6d`) y `statecalc-calculation-local.json` (ART-072, sha256 `3faa17472a96a7293dfb4fbffc4b4243b82f8180a6f47eab9f209410361f7070`) |
| Insumo | ART-070 v1.1.0 (`411b2da5…`), APR-025 del PO simulado |
| Generador revisado | `/tmp/claude-0/-home-user-edf-framework-IA-Chief/17fd989e-8dfc-5ea8-ad37-44be188bb6cf/scratchpad/gen_statecalc.py` (63 líneas) |
| GDD de referencia | `EXP/propuestas/synthesis/domaindictionary.json` (ART-061, sha256 `65d9e32a…`, el mismo hash de `estado-ingesta.json:1740`) |
| Evidencia | `/tmp/claude-0/-home-user-edf-framework-IA-Chief/17fd989e-8dfc-5ea8-ad37-44be188bb6cf/scratchpad/v2-aud-sc/fase2/` (`regen/`, `indep-*.json`, controles `n*`, `salida-verificador-fase2.txt`, `salida-verificar-claves.txt`) |

### 8.1 Dictamen

**APROBADO**, con dos ajustes P2 que no tocan los artefactos: AUD-SC-07, que hace discriminante el caso mixto de ART-073, y AUD-SC-08, que pone por escrito la lista del fork. ART-071 y ART-072 reproducen fielmente ART-070 v1.1.0 y SUP-APR-08.

El riesgo de HF-131 **no bloquea ART-072 ni pide una decisión previa del PO**. Basta con dejarlo `[PM]` en la lista del fork, pero como **prueba de entrada**: debe correr antes de ART-073, con un criterio de salida y un plan B registrado (§8.4).

### 8.2 Verificaciones

| Verificación | Resultado | Evidencia |
|---|---|---|
| Regeneración con el script del generador | **Idéntica**: `diff` vacío en los dos archivos y los mismos sha256 | `fase2/regen/` |
| Regeneración independiente, sin el script, directamente desde el insumo | **Igual en contenido**: los `fields` coinciden con `campos_a_generar` (`:162-169`) y la sección coincide con `valor_resultante` (`:180-187`), salvo `groupBy: []`, que se omite (ver la fila de `groupBy` más abajo) | `fase2/indep-foundation.json`, `fase2/indep-calculation-con-groupBy-vacio.json` |
| ART-071 | Siete DERIVED, sin `type` ni `value`, ningún campo inyectado. Las dos `fechaActualizacionCns` LONG: la primera con `"0"` y sin alias, la segunda con `aliases [fechaModificacion]` y sin `defaultValue` (`statecalc-foundation-local.json:7-8`). Tipos según §13 | Ver la fila del verificador |
| ART-072 | `sisben` MOST_RECENT_VALUE con los seis atributos en `select`, `plugin.recentBy: fechaActualizacionCns`, sin `where`, sin `groupBy`, `enabled: true` y `transient: false` (`statecalc-calculation-local.json:16-33`). El JSON es válido y no tiene comentarios | — |
| `verificar-artefactos-etapa.py statecalc --modo colombia --source-spec … --insumo …` | **ARTEFACTOS OK** (salida 0). Avisa del repetido admitido por HF-130 `[P]`, de los alias que dependen de `aliasEnabled`, del `recentBy` `[P]` y de los nombres existentes `[PM]` | `salida-verificador-fase2.txt` |
| Controles negativos sobre los archivos reales | Dan hallazgo: el `where` (`n1`), el CALCULATED (`n2`), el `recentBy` sin `defaultValue` (`n3`, NPE), el alias con `defaultValue` en `select` (`n4`, HF-128), la sección sin `recentBy` (`n5`) y el `grouping` anidado (`n7`). **`groupBy [dataSource]` sin decisión del PO (`n6`) da OK** (AUD-SC-F7) | Igual |
| `groupBy` omitido y `groupBy []` (caso `p2`) | **Equivalentes**: el DTO deja `groupBy` en `null` (`CalculationSection.java:26`) y el motor revisa `null` o vacío en `CalculationStateCalculator.scala:55` y `:117` (`withoutGrouping`). El validador solo mira `groupBy` en AGGREGATES (`CalculationConfiguationValidator.scala:31`, `:42`). Omitirlo es correcto; HF-148 tiene razón | `p2-groupBy-vacio`: OK |
| `verificar-claves.py --dir EXP/insumos` | **Claves coherentes** (34 publicadas, 124 citas; salida 0) | `salida-verificar-claves.txt` |
| Cruce P6 contra el GDD generado | **OK**. Las seis claves que lee ART-071 están en el GDD v2, con 34 `fields`: `grupoSisben`, `nivelSisben`, `fechaDigitacion`, `fechaActualizacionCns`, `codDepartamentoSisben` y `codMunicipioSisben`. También el campo de `recentBy`. Ningún alias está en el GDD, ni le hace falta: los alias son del registro Foundation. Todo `select` resuelve a un `name` o a un alias de ART-071 | `fase2/cruce-p6.txt` |
| PII | No hay | Los dos JSON contienen solo nombres de campo |

### 8.3 Revisión del generador

- **Correcto.** Es determinista. Exige modo Colombia (`:10`), excluye los campos inyectados (`:20-23`) y deja todo DERIVED implícito (`:24`). Solo escribe `dataType` si no es STRING (`:25-27`), conserva `defaultValue` y `aliases` (`:28-31`) y exige que todo `name` sea de nivel A (`:33-35`). Exige MOST_RECENT_VALUE sin `where` (`:40`), omite el `groupBy` vacío (`:46-47`) y valida el JSON de salida (`:60-62`).
- **Limitaciones** (P3, ya cubiertas por HF-149):
  - las plantillas solo se cargan para comprobar el placeholder (`:13-16`, `:19`, `:38`); el contenido no sale de ellas sino del insumo, así que «llenó las plantillas» describe mal lo que hace;
  - el `assert "//" not in …` (`:62`) fallaría con una `description` legítima que contenga una URL;
  - no rechaza un `groupBy` no vacío en MOST_RECENT_VALUE en modo Colombia, y el verificador tampoco (AUD-SC-F7);
  - vive en el scratchpad, que no es un lugar durable.

### 8.4 HF-131: deserialización de `plugin.recentBy`

**Qué hay en el motor (`[P]`, por lectura):**
- `MostRecentValueConfig` es una case class **interna** de la clase `MostRecentValue` (`MostRecentValue.scala:14`, `:29`). Es la **única** subclase de `PluggableConfiguration` en todo `Motor-Oxigen/`.
- `fromJsonNode` y `toJsonNode` aparecen solo en `CalculationStateCalculator(.Vle).scala:69-70` (y `:67-68` en la versión Vle), en Curation (`DefaultOxygenCurationProcessor.scala:24`, solo `toJsonNode`) y en Synthesis (`DomainDictionaryInternal.scala:89`, solo `toJsonNode`). No hay ningún otro uso con una clase interna.
- No hay pruebas de State Calculation: cero archivos Scala de test en el módulo, y ningún fixture usa `plugin`.
- `ScalaJacksonUtil` y jackson-module-scala no están en el workspace: no se puede verificar aquí.

**Cómo puede fallar:**
1. **Ruidoso (lo más probable).** Si Jackson no puede instanciar la clase interna, `fromJsonNode(...).get` lanza la excepción en el constructor de `CalculationStateCalculator` (`:47`, `:70`). La etapa falla al arrancar: es *fail fast* y no hay datos erróneos.
2. **Silencioso (posible, pero especulativo).** Si Jackson crea la instancia sin enlazar `recentBy`, queda el valor por defecto `"asOfPeriod"` (`:29`). En ese caso MOST_RECENT_VALUE toma el evento más reciente de **cualquier** fuente, y un PIN mixto con un evento de otra fuente más nuevo sale con la sección SISBEN en nulos, sin error. Eso es N4.
3. **`ClassCastException` en ejecución.** Si la búsqueda del tipo (`:68`, `type` exacto) cae a `PluggableConfiguration`, el cast de `getPluginConfiguration` (`CalculationType.scala:26`) a `MostRecentValueConfig` (`MostRecentValue.scala:17`) falla al calcular. No aplica aquí, porque `type` es `"MOST_RECENT_VALUE"`, que coincide con la clave del mapa (`:38-39`).

**Por qué no bloquea ni pide una decisión previa del PO:**
- el caso 1 se ve al arrancar;
- el caso 2 lo detecta ART-073 si el caso mixto es discriminante (AUD-SC-07);
- en este workspace no hay información nueva con la que el PO pueda decidir.

Es `[PM]`, pero como **prueba de entrada en el fork**, antes de ART-073: una corrida mínima con esta sección y un PIN mixto. Si falla, no queda una alternativa solo de configuración con la misma forma. Las salidas posibles son `groupBy [dataSource]`, que convierte la sección en una lista y requiere decisión del PO (`modo-colombia.md:43`), o código (`[A:CQ-006]`). Conviene registrar ese plan B en RG-019 desde ya.

### 8.5 Hallazgos

| ID | Clasificación | Severidad | Evidencia | Corrección |
|---|---|---|---|---|
| AUD-SC-07 | Prueba no discriminante (ingesta) | P2 | El caso mixto de ART-073 («PIN mixto (evento SISBEN más reciente por fechaActualizacionCns)», `estado-ingesta.json:810`) no exige que el evento de otra fuente sea **más nuevo** (mayor `asOfPeriod`) que el de SISBEN. Sin eso, una caída silenciosa de `recentBy` a `asOfPeriod` (§8.4, caso 2) daría el mismo resultado y pasaría la prueba | Precisar el caso: «PIN con un evento SISBEN y un evento de otra fuente con `asOfPeriod` posterior: la sección muestra los valores de SISBEN». Ponerlo como prueba de entrada HF-131 antes del resto de ART-073, con el plan B en RG-019 (`:2172`) |
| AUD-SC-08 | Trazabilidad (ingesta) | P2 | La «lista del fork de 9 puntos» del generador (`registro-interacciones.md:537`) no quedó en ningún archivo del expediente, y el insumo trae 11 (`yaml-skill-statecalc.yaml:191-202`). No se puede saber cuáles dos faltan. La skill la entrega «en la respuesta de texto» (`SKILL.md:40`) | Persistir la lista junto a la propuesta, o en la prevalidación de ART-072, con los 11 puntos del insumo: incluidos la deserialización (`:193`), los nombres existentes con la excepción HF-130 (`:194`) y la prueba de ART-073 (`:201`). Si la skill la entrega solo como texto, el Orquestador la copia al expediente |
| AUD-SC-F7 | Framework (verificador) | P2 | En modo Colombia, `groupBy [dataSource]` en MOST_RECENT_VALUE sin decisión del PO da OK (caso `n6`), aunque convierte la sección en una lista (`CalculationStateCalculator.scala:123-143`; `modo-colombia.md:24`, `:43`). Es lo que la plantilla induce (HF-148) | Además de HF-148: en modo Colombia, un `groupBy` no vacío en MOST_RECENT_VALUE es hallazgo, salvo que `decisiones_po` lo declare |
| AUD-SC-F8 | Framework (generador) | P3 | §8.3: las plantillas no se usan de verdad, el `assert` del `//` es frágil y el script vive en el scratchpad | Sumarlo a HF-149: un generador versionado en la skill que aplique las reglas de las plantillas y falle con mensajes claros |
