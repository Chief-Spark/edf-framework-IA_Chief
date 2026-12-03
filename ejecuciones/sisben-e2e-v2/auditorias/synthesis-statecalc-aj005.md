# Auditoría independiente de Synthesis y State Calculation — AJ-005 (sisben, corrida v2)

| Campo | Valor |
|---|---|
| Auditor | Auditor independiente de Synthesis y State Calculation (solo lectura, salvo este informe) |
| Fecha | 2026-12-03 |
| Framework | EDF/Oxygen 1.10.1 (rama `claude/busy-hawking-imdf99`, commit `b1e22d0`) |
| Diferencia auditada | `git diff e76d7e2 b1e22d0` sobre los insumos y las propuestas de Synthesis y State Calculation |
| EXP | `ejecuciones/sisben-e2e-v2/expedientes/sisben` |
| DOCKER | copia privada de la rama `feature/colombia_java17` (PoryectoDocker del usuario) y su `pipeline.yaml`; consultada solo como referencia, nada se copia aquí |

## 1. Alcance y objetos

| Objeto | Versión / sha256 |
|---|---|
| ART-060 `EXP/insumos/yaml-skill-synthesis.yaml` | v1.5.0 · `9c0f7c1d…d618110` |
| ART-061 `EXP/propuestas/synthesis/domaindictionary.json` | 30 entradas · `7e46947d…325ceba` |
| ART-062 `consistency-application-block.sisben.conf` | `c5eff9e7…3f06a45` |
| `EXP/propuestas/synthesis/entrega.json` (nuevo) | `91584764…3904fa` |
| ART-070 `EXP/insumos/yaml-skill-statecalc.yaml` | v1.3.0 · `93aad54d…932920d` |
| ART-071 / ART-072 (sin cambios) | `cb9c0f5d…6f87` / `7cdc6e7f…de29` |
| `EXP/propuestas/statecalc/entrega.json` (nuevo) | `ff3ba569…43bd` |

Contrasté contra: spec y HU 1.0.3; PA-019, AJ-003 y AJ-004 (`traza-ajustes-experian.md:87-135`); el inventario `EXP/analisis/inventario-rama-integracion.yaml`; los archivos de `configs-colombia/` de DOCKER (GDD, foundation compartido, conf de State Calculation, aggregate MURIC); el código de los dos motores en DOCKER; el orquestador del control center y `pipeline.yaml`.

No edité nada fuera de este archivo. No compilé ni ejecuté Spark ni Java. Lo que digo del motor es `[P]` por lectura del código de DOCKER; lo que digo de los archivos de configuración de DOCKER es `[C]` **para esa copia** (el fork de Bitbucket puede diferir).

## 2. Dictamen

| Etapa | Dictamen |
|---|---|
| **Synthesis** (ART-060 v1.5.0, ART-061, ART-062, `entrega.json`) | **APROBADO CON CONDICIONES** |
| **State Calculation** (ART-070 v1.3.0, ART-071, ART-072, `entrega.json`) | **APROBADO CON OBSERVACIONES** |

Lo técnico está bien en las dos etapas:

- el `domain` `creditBureau` es el del GDD que lee el Docker;
- las 5 entradas omitidas existen en ese GDD con el mismo `fieldType` y el mismo `handler`;
- `Complex` es un tipo que el motor acepta, y el `fieldType` solo lo lee el DSL de consistencia;
- las dos entregas producen archivos válidos, sin duplicar nombres ni romper el orden;
- `aliasEnabled = true` está en el conf;
- el `where`, el `groupBy` y el `select` encajan con el foundation compartido y con lo que publica Curation;
- nada en `pipeline.yaml` impide leer los archivos.

Condiciones de Synthesis (P2):

- **AUD-SS5-01.** El gate `verificar-claves.py` falla sin `--gdd-compartido`.
- **AUD-SS5-02.** Las omisiones se decidieron contra una copia concreta del GDD y la entrega no las vuelve a comprobar en el destino.
- **AUD-SS5-03.** `estado-ingesta.json` sigue con los hashes de las versiones aprobadas antes. El cambio de ART-061 es desplegable (`domain`, `fieldType`, 5 entradas menos) y no tiene registro §3c.

State Calculation solo tiene observaciones P3. Comparte el riesgo de AUD-SS5-02 por la bandera que no re-declara.

## 3. Verificaciones

### 3.1 Mecánicas (las corrí yo)

| Verificación | Resultado |
|---|---|
| `render_synthesis_colombia.py --gdd-destino <GDD de DOCKER>` en el scratchpad | `domaindictionary.json` y `entrega.json` **idénticos** byte a byte. `generacion.json` y la cabecera de ART-062 solo difieren en la cadena de versión del framework: el árbol de trabajo tiene cambios ajenos sin commit |
| `render_statecalc_colombia.py --foundation-compartido <foundation de DOCKER>` | ART-071, ART-072 y `entrega.json` **idénticos**. `generacion.json` solo difiere en la versión del framework. El sha256 del compartido (`6c8bfb51…`) es el que registra `generacion.json` |
| `verificar-artefactos-etapa.py synthesis --modo colombia --dictionary-compartido <GDD de DOCKER> --insumo …` | ARTEFACTOS OK |
| `verificar-artefactos-etapa.py statecalc --modo colombia --insumo … --foundation-compartido <DOCKER> --secciones-existentes <80 secciones de los 22 aggregates del conf>` | ARTEFACTOS OK. Avisos ya conocidos: alias, lista por `groupBy`, orden `asOfPeriod` y `datatype` en minúscula del compartido |
| `verificar-claves.py --dir EXP/insumos` | **Salida 1**: «X NO ESTÁ EN EL GDD 'isSISBEN'» (AUD-SS5-01) |
| `verificar-claves.py --dir EXP/insumos --gdd-compartido <GDD de DOCKER>` | Salida 0, «claves coherentes» (más las 3 NOTA HF-164 ya escaladas) |
| `tools/entrega_docker_colombia.py --destino <DOCKER> --salida <scratchpad>` | Salida 0. Synthesis: «30 entradas insertadas; 0 omitidas». State Calculation: 8 entradas insertadas, el aggregate se crea y la cadena se inserta en `calculationConfigurations`. Los dos JSON resultantes cargan. El `diff` contra el original solo añade líneas (al final de `fields`, y la línea 44 del conf) |

### 3.2 Pregunta 1: `domain`, entradas omitidas y `Complex`

- **`domain` `creditBureau`.** Es el del GDD que lee el Docker:
  - `oxygen-synthesis/configs-colombia/colombia-domain-dictionary-inner.json:2`;
  - `consistencycheck-common-application-inner.conf:23` (`domainDictionaryFile`);
  - `SparkConsistencyChecker.scala:241` (lee solo `domainDictionaryFile.head`, un único archivo).

  Insertar las entradas ahí es correcto, porque no hay otro GDD que el motor lea. El `domain` de ART-061 no cuenta para la inserción: la entrega solo agrega `fields` (`entrega.json`, `"arreglo": "fields"`). Aun así coincide con el destino. `version` 1 (`:3`), así que el lector es V1, que lee `fieldType` (`DomainDictionaryInternal.scala:92-95`).
- **Las 5 entradas omitidas.** `generacion.json:21-28` lista las cinco. Todas existen en el GDD real con el mismo `fieldType` y sin `handler` (líneas 1295, 1303, 2148, 5556 y 6685). Sin `handler` equivale a LFP: `DomainDictionaryV1.java:46` (`handler = "LFP"`) y `DomainDictionaryInternal.scala:117`. Por lo tanto la omisión es segura **en esta copia**. El generador compara `fieldType`, el `handler` con LFP por defecto y las mayúsculas (`render_synthesis_colombia.py:148-173`). No hay ningún otro `name` de SISBEN que exista en el GDD, ni siquiera con otras mayúsculas.

  Dónde queda documentado:
  - `generacion.json` (`gdd_destino` y `omitidos_por_existir`);
  - la cabecera de ART-062 («sus 30 entradas»).

  Lo que falta documentar: AUD-SS5-02 y AUD-SS5-05.
- **`Complex` para la lista.** El GDD real tiene 11 entradas `Complex`. Todas son listas o estructuras, sin `complexTypeDefinition` y con `periodicity: true` explícito, que es el valor por defecto (`DomainDictionaryV1.java:47`). La de SISBEN (`{name, fieldType: Complex, handler: LFP}`) sigue la misma forma.

  El motor acepta cualquier cadena como `fieldType`. `Complex` existe como constante (`DomainDictionaryInternal.scala:62`) y solo se lee en el DSL de consistencia (`ASTUtil.scala:562`). La síntesis LFP copia el valor tal cual (`EventSynthesizer.scala:135-141`), y Curation lo emite como `java.util.List` (`SisbenIvCuratedEvent.scala:89`). En el GDD real no hay un ejemplo de lista **de texto**, así que el insumo hace bien en marcarlo `[P]`. Ninguna regla de consistencia ni de visibilidad de DOCKER usa `advertenciasCuracion`.

### 3.3 Pregunta 2: las dos `entrega.json`

- **Synthesis.** `json_insertar_campos` sobre `fields` del GDD real, con `comparar [fieldType, handler]` y `por_defecto {handler: LFP}`. La comparación coincide con la semántica del motor. Inserta 30 entradas al final sin tocar el resto del archivo. Ningún `name` queda duplicado: el GDD real ya trae 10 nombres repetidos ajenos, pero ninguno es de SISBEN.

  Lo que el campo `verificar` pide comprobar ya está en el conf:
  - `eventTypeList` incluye `"sisben"` (`consistencycheck-common-application-inner.conf:36`);
  - `shouldFilterDeletedEvents = true` (`:15`).
- **State Calculation.**
  - Las 8 entradas se insertan en `fields` del foundation compartido con `comparar [dataType]`. Ninguno de los 8 `name` ni de los 2 alias existe en el compartido, tampoco con otras mayúsculas.
  - El aggregate se copia a `configs-colombia/statecalc-aggregate-sisben.json`, un archivo nuevo que no choca con ninguno existente.
  - La cadena se inserta justo después de `statecalc-aggregate-muric.json` (`statecalculation-common-application-inner.conf:43`, nueva `:44`).
  - El primer archivo de la lista sigue siendo un aggregate con `domain` (`:32`; ese archivo trae `domain` en su línea 2). Así, el `domain` del merge (`ContextUtils.scala:27`) no cambia y `statecalcAlpha-xpm-version.json` sigue siendo el último.
  - La sección `sisben` no existe en ninguno de los 22 aggregates del conf.
  - El nuevo aggregate no tiene `domain` y se fusiona con `addAll` (`ContextUtils.scala:28`). Es la forma de MURIC (AJ-004).
- **`aliasEnabled`.** `aliasEnabled = true` está en `statecalculation-common-application-inner.conf:20` y `foundationWithAlias = true` en `:19`. El motor lo lee como `computeAliasInFoundation` (`SparkStateCalculator.scala:67`; `FoundationStateCalculator.scala:104`). La precondición está **cumplida en DOCKER** `[C]`.

### 3.4 Pregunta 3: la sección `sisben` frente al foundation real y Curation

- **La bandera.** `isSISBEN` existe en el foundation compartido como `BOOLEAN` (`statecalcAlpha-js-foundation-stage.json:1053`) y en el GDD real como `Boolean` (`:5556`). Curation la emite como `java.lang.Boolean.TRUE` en cada evento (`EXP/propuestas/curation/.../SisbenIvCuratedEvent.scala:88`) y la declara en `ClavesPublicadas` (`SisbenIvCurationSpec.scala:64`).

  Un evento sin la clave no la tiene en el registro: `FoundationStateCalculator.scala:97-99` solo hace `put` si el valor no es nulo. Así, `field.containsKey('isSISBEN')` da `false`. La forma del `where` es idéntica a la de MURIC (`statecalc-aggregate-muric.json:53`).
- **`tipoDocumento` y `numeroDocumento`.** No existen en el foundation compartido ni en el GDD real. Los agregan las dos entregas: Synthesis con `Int` y `String`, State Calculation con `INTEGER` y `STRING`, coherentes con el `tipo_salida` de Curation (`SisbenIvCurationSpec.scala:38`, `:40`). Ninguna otra fuente los publica, así que no hay mezcla.

  **Dependencia de orden:** sin la entrega de Synthesis, el sintetizado no lleva los 8 campos (`EventSynthesizer.scala:111-141` solo copia lo que está en el GDD). Las dos entregas van juntas. `entrega_docker_colombia.py` ya las prepara en una sola corrida.
- **Nombres.**
  - Ningún `name` (ni alias) de ART-071 coincide con los guard-rails del motor (`StateCalculator.scala:13`).
  - Ninguna sección del conf referencia la bandera ni datos de SISBEN. Busqué en los 22 aggregates.
  - Los procesadores personalizados que usan los aggregates del conf (la variante «Alpha») no leen la bandera. La variante que sí la lee no está en ningún aggregate del conf.
  - El foundation compartido trae dos entradas anteriores relacionadas con SISBEN, con otros nombres. No chocan con las de la ingesta y ninguna sección vigente las publica (punto 4 de la lista del fork, verificado en DOCKER).
- **Motor de JavaScript.** En DOCKER el `where` se registra con `Graal.js`, no con Nashorn (`CalculationStateCalculator.scala:30`; dependencias GraalVM en `pom.xml:118-143`; `polyglot.js.allowHostAccess` en `statecalculation/StateCalculator.scala:21-24`). El resultado se convierte con `.toString.toBoolean` (`QueryFunctions.scala:55`): si `field.isSISBEN` no se resolviera sobre el `java.util.Map`, la etapa fallaría con excepción, no en silencio. El riesgo es el mismo que el de MURIC, que corre así en el ambiente (PA-019). Sigue `[PM]` en ART-073 (AUD-SS5-06).

### 3.5 Pregunta 4: `pipeline.yaml` y montajes

- `pipeline.yaml:108-122` (Synthesis) y `:124-138` (State Calculation) declaran `configFiles` bajo `configs-colombia/`.
- El orquestador toma la carpeta del primer `configFiles` (`porygon-z-control-center/server/services/orchestrator.mjs:294-299`), la monta en `/data/configs:ro` (`:316`) y la pone en `--driver-class-path` (`:326`).
- Los dos motores leen el GDD, el foundation y los aggregates por el classloader:
  - Synthesis: `ConsistencyCheckOps.scala:885-887`;
  - State Calculation: `engines/StateCalculator.scala:68-79`.

  Por eso un archivo nuevo en `configs-colombia/` se encuentra sin más cambios.
- Ningún archivo de `configs-colombia/` tiene el mismo nombre que un recurso de la raíz del jar, así que no hay sombra posible.
- `run_synthesis_local.ps1:164,175` hace el mismo montaje.
- Pinning también lee la clave de un diccionario propio, pero no lo usa (`SparkPinner.scala:191-195`; el único uso está comentado en `:1198`).

**Nada impide la lectura.**

### 3.6 Pregunta 5: confidencialidad (HF-158)

- Busqué en las propuestas de Synthesis y State Calculation, los dos insumos, el inventario y las auditorías de la corrida todos los `name` y alias del foundation compartido y del GDD real que **no** son claves propias de SISBEN (spec, HU o source-spec de Curation). Solo aparecen nombres genéricos del motor que salen del código (`asOfPeriod`, `inferredAsDeleted`, `firstEventDate` y similares), no de la configuración. Ningún nombre de entrada del foundation compartido aparece listado.
- Las cinco claves de `omitidos_por_existir` son claves que SISBEN publica (spec §10.1 y source-spec de Curation). No son contenido interno.
- `lista-verificacion-fork.md:14` habla de las entradas anteriores de SISBEN del compartido de forma genérica.
- La consola de los verificadores sí imprime nombres del compartido, como permite HF-158. Este informe no los reproduce.

**Sin hallazgo.**

## 4. Hallazgos

| ID | Prioridad | Ámbito | Etapa |
|---|---|---|---|
| AUD-SS5-01 | P2 | framework | Synthesis |
| AUD-SS5-02 | P2 | framework (condición en la corrida) | Synthesis y State Calculation |
| AUD-SS5-03 | P2 | corrida | Synthesis (y ART-070) |
| AUD-SS5-04 | P3 | corrida | las dos |
| AUD-SS5-05 | P3 | corrida | Synthesis |
| AUD-SS5-06 | P3 | corrida | State Calculation |
| AUD-SS5-07 | P3 | framework | State Calculation |

### AUD-SS5-01 (P2, framework) · `verificar-claves.py` da un falso «NO ESTÁ EN EL GDD» por las entradas omitidas

- **Evidencia.**
  - `python3 tools/verificar-claves.py --dir EXP/insumos` termina con salida 1: «X NO ESTÁ EN EL GDD 'isSISBEN' … llegaría con su defaultValue o null».
  - Con `--gdd-compartido <GDD de DOCKER>` da salida 0.
  - La herramienta toma ART-061 como el GDD de Synthesis, pero no lee `generacion.json` `omitidos_por_existir` ni `motor.gdd_destino` del insumo (`grep` sin resultados en `tools/verificar-claves.py`).
  - Ni la bitácora ni el estado registran una invocación con `--gdd-compartido`.
- **Impacto.** El gate de coherencia, obligatorio en la cadena, queda en rojo sobre un artefacto correcto. Su mensaje dice que la bandera llegaría nula, lo que es falso con el GDD real. El operador tiene dos salidas malas: ignorar el gate o volver a meter `isSISBEN` en ART-061, que la entrega omitiría de todos modos.
- **Corrección.**
  - Framework: con `motor.gdd_destino`, `verificar-claves.py` debe tratar como presentes las entradas de `omitidos_por_existir`, o exigir `--gdd-compartido` con un mensaje que lo diga.
  - Corrida: registrar la verificación con `--gdd-compartido <GDD destino>` (resultado: «claves coherentes»).

### AUD-SS5-02 (P2, framework; condición en la corrida) · Las omisiones se deciden en la generación contra una copia y la entrega no las vuelve a comprobar

- **Evidencia.**
  - El generador quita del artefacto las 5 entradas que existen en el GDD de DOCKER (`render_synthesis_colombia.py:148-173`).
  - ART-071 no declara `isSISBEN` porque existe en el foundation de DOCKER (`yaml-skill-statecalc.yaml:119`).
  - `tools/entrega_docker_colombia.py` y `tools/hocon_textual.py` (`insertar_campos_json`, `:351-383`) solo insertan lo que trae el artefacto. No leen `omitidos_por_existir` ni comprueban que esas entradas sigan en el destino (`grep` sin resultados).
  - Además, `generacion.json` de Synthesis guarda solo el nombre del GDD destino (`:21`), no su sha256. El de State Calculation sí guarda el del compartido.
  - La herramienta admite otro destino, la carpeta de repos de Bitbucket (`--destino`).
- **Impacto.** Si el destino real no tiene alguna de las entradas omitidas, la entrega no la agrega y nada avisa. Ese destino puede ser el fork de Bitbucket o una versión posterior de la rama. Para `isSISBEN` el efecto es silencioso y total: si falta en el GDD, Synthesis no la copia (`EventSynthesizer.scala:111-141`); si falta en el foundation, no entra al registro (`FoundationStateCalculator.scala:97-99`). En los dos casos el `where` descarta todo y cada PIN recibe `"sisben": []`. Con DOCKER no pasa, porque las 5 entradas y la bandera existen.
- **Corrección.**
  - Framework: dejar las entradas en el artefacto y que la entrega las omita al aplicar (`json_insertar_campos` ya omite las iguales), o registrar el sha256 del destino en `generacion.json` y que la entrega falle si el destino no tiene las entradas omitidas.
  - Corrida (condición): antes de entregar a un destino que no sea esta copia (GDD sha256 `37f8dfa7…`, foundation `6c8bfb51…`), regenerar con `--gdd-destino` / `--foundation-compartido` contra ese destino, o comprobar que las 5 entradas y la bandera existen allí iguales (`verificar-claves.py --gdd-compartido <destino>`).

### AUD-SS5-03 (P2, corrida) · El estado no registra las versiones nuevas ni la revisión §3c

- **Evidencia.** `estado-ingesta.json` conserva los hashes de las versiones anteriores:
  - ART-060 `:697` (`696654fd…`, v1.4.0);
  - ART-061 `:713` (`27fd6777…`);
  - ART-070 `:787` (`2342bc79…`).

  Los vigentes son `9c0f7c1d…`, `7e46947d…` y `93aad54d…`. Las dos `entrega.json` no figuran como artefactos. La diferencia del commit en estado y bitácora solo trae PA-020, PA-021 y BIT-0346 a BIT-0349. Ningún evento cubre la revisión de ART-060 v1.5.0 ni la regeneración de ART-061. Este último es un cambio **desplegable**: `domain`, `fieldType` de `advertenciasCuracion` y 5 entradas menos.
- **Impacto.** El estado dice que lo aprobado es lo anterior, y la entrega llevaría artefactos sin aprobación registrada. Rompe la trazabilidad de §3c.
- **Corrección.** Registrar ART-060 v1.5.0 y ART-061 (§3c, con este informe), ART-070 v1.3.0 (solo `motor`, no desplegable) y las dos `entrega.json` con sus hashes, en la bitácora y el estado, antes de ejecutar la entrega.

### AUD-SS5-04 (P3, corrida) · AJ-005 se cita pero no existe en la traza

- **Evidencia.**
  - `yaml-skill-synthesis.yaml:53` y `yaml-skill-statecalc.yaml:58` dicen «AJ-005 (traza-ajustes-experian.md …)».
  - La traza termina en AJ-004 (`traza-ajustes-experian.md:109-135`) y la plantilla (`:137`).
  - El estado y la bitácora también citan «traza AJ-005» (`estado-ingesta.json:2795`, `:2807`).
- **Impacto.** Las decisiones de AJ-005 quedan sin trazar: perfil, destino, paquete propio, catálogos y entrega.
- **Corrección.** Escribir la entrada AJ-005 en la traza.

### AUD-SS5-05 (P3, corrida) · ART-060 conserva textos y pendientes que la verificación contra el GDD real ya resuelve

- **Evidencia.**
  - `resumen_de_cierre.claves_si_generables` dice «35 entradas del GDD» (`yaml-skill-synthesis.yaml:253`). ART-061 tiene 30; las 35 son las del insumo.
  - Hay tres pendientes que siguen `[PM]` aunque ya se pueden afirmar `[C]` para DOCKER:
    - `gdd-nombres-existentes` (`:183`, `:246`, `:254`; `:183` dice además que el GDD «no se consultó»): las 5 existen iguales y no hay choques de mayúsculas;
    - `version-gdd-compartido` (`:248`, `:254`): el GDD declara `"version": 1` (`:3`);
    - `reglas-consistencia-tipos` (`:249`, `:254`): de los 35 nombres, las reglas de DOCKER solo usan dos de documento estandarizado, y con el mismo tipo.
  - `ASTUtil.scala:561` (`:58`, `:183`, `:249`): la línea que lee `fieldType` es la `:562`.
- **Impacto.** Solo documental: el insumo describe un estado anterior a la verificación.
- **Corrección.** Actualizar el texto: `[C]` en DOCKER, `[PM]` en el fork. Precisar que el artefacto lleva 30 entradas tras omitir 5, y corregir la cita.

### AUD-SS5-06 (P3, corrida) · `lista-verificacion-fork.md` no se actualizó con la verificación en DOCKER

- **Evidencia.** No se regeneró en el commit y desentona con DOCKER en cuatro puntos:
  - `:3` cita el insumo v1.2.0;
  - `:11` dice que `CalculationStateCalculator.scala:30` pide el motor `nashorn`, pero en DOCKER es `Graal.js`;
  - `:12` dice que ART-061 lleva `isSISBEN`, y ya no la lleva porque existe en el GDD real;
  - los puntos `:14` (secciones con datos SISBEN anteriores), `:20` (primer aggregate con `domain`) y `:21` (`aliasEnabled`) siguen `[PM]`, cuando en DOCKER ya están confirmados (§3.3 y §3.4).
- **Impacto.** El ingeniero del fork vería citas que no coinciden con su código y pendientes que ya están cerrados. Lo más importante: el riesgo real del `where` con Graal.js (excepción en `QueryFunctions.scala:55` si no se resuelve la propiedad del mapa) queda descrito con el motor equivocado.
- **Corrección.** Actualizar la lista: Graal.js con `allowHostAccess`, la bandera en el GDD real, y los tres `[PM]` marcados `[C]` en DOCKER y `[PM]` en el fork. Mantener el punto 1 como prueba obligatoria de ART-073.

### AUD-SS5-07 (P3, framework) · La entrega de State Calculation solo compara `name` y `dataType`

- **Evidencia.**
  - `insertar_campos_json` (`tools/hocon_textual.py:365-383`) indexa el destino por `name` y compara las claves de `comparar`, que en State Calculation son solo `dataType` (`entrega.json`). No revisa si los `aliases` de una entrada nueva ya existen como `name` o alias en el destino, ni si un `name` nuevo es alias de otra entrada.
  - Tampoco compara `type`: una entrada `CALCULATED` del compartido con el mismo `dataType` se daría por «igual» y se omitiría.
  - El generador sí revisa los alias, pero al generar y contra la copia de ese momento.
- **Impacto.** Hoy ninguno: no hay choques. Pero si el foundation cambia entre la generación y la entrega, un alias repetido se fusionaría sin aviso (`ContextUtils.scala:15-19`).
- **Corrección.** En la entrega de State Calculation, comparar también `type` y cruzar los alias contra los `name` y alias del destino. Cualquier choque debe ser error.

## 5. Lista corta para cerrar

1. Registrar §3c de ART-060 v1.5.0 y ART-061, más ART-070 v1.3.0 y las dos `entrega.json`, con sus hashes en el estado y la bitácora (AUD-SS5-03).
2. Registrar `verificar-claves.py --gdd-compartido <GDD destino>` (AUD-SS5-01). En el framework, hacer que lea `omitidos_por_existir`.
3. Antes de entregar a un destino distinto de esta copia, volver a cruzar las 5 entradas del GDD y la bandera del foundation contra ese destino (AUD-SS5-02).
4. Escribir AJ-005 en la traza (AUD-SS5-04), y actualizar ART-060 (AUD-SS5-05) y la lista del fork (AUD-SS5-06).
5. Framework: registrar el sha256 del GDD destino y cruzar los alias y el `type` en la entrega (AUD-SS5-02, AUD-SS5-07).
