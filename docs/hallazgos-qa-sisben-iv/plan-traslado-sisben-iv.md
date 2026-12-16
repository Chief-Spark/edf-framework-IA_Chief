# Plan de traslado de SISBEN IV a los repos

Fecha: 2026-12-16 · Estado: **esperando aprobación de Francisco. No se ha trasladado nada.**

El framework 1.11.0 genera SISBEN IV con la convención oficial de códigos de Experian (prefijo `SISB`, 67 códigos).
Este plan dice qué se traslada a cada repo y cómo. La simulación sobre los configs del Docker aplica sin choques, pero
la ingesta todavía no corre de punta a punta: falta decidir el diccionario de Synthesis y hacer una corrida real.

## Respuestas de Experian (Julio Morales y Andrés Pérez, 2026-12-16)

| Pregunta | Respuesta | Efecto en el plan |
| --- | --- | --- |
| Prefijo `SISB` | «Deja el que traía»; ante la aclaración «Usaríamos entonces SISB», Julio respondió «perfecto» | Confirmado: `SISB`. No cambia nada en los códigos |
| Event type | 41 | Confirmado. El insumo queda con 41 y estado `confirmado`; la entrega ya no se bloquea por esto. Validation ya sale con 41; en Curation se cambia `outputEventType` de 30 a 41 (fragmento abajo). Pinning, Synthesis y State Calculation no usan el event type de SISBEN en su código ni en sus configs |
| Filas del 199 | Andrés: «sí van en la rama qa» | Confirmado: paso 3 a `qa` de `a_ctlg_err` |
| Mensajes del 199 | Andrés: cada mensaje lleva el nombre del campo, la razón del error o inconsistencia (si es por catálogo, el nombre del catálogo) y qué debería tener el campo para no generarlo | Hecho en el framework (HF-181, genérico para cualquier ingesta). Las 67 filas se regeneraron. Ejemplo: «Error de lookup: el valor del campo COD_DPTO no existe en el catálogo 102_DANE_DIVIPOLA_STATES_CODES_NH. Debe traer un valor de la columna code/text del catálogo 102_DANE_DIVIPOLA_STATES_CODES_NH.» Para XX 01 a 04 el texto común de la convención queda al inicio. Ver `plan-codigos-sisben.md` |

## Dónde va cada cosa

Hay tres destinos, y los tres tienen repo en Bitbucket con su espejo en GitHub. Ninguno se toca sin aprobación.

| Destino (Bitbucket → espejo GitHub) | Rama base | Qué lleva |
| --- | --- | --- |
| `oxygen-*` → `oxygen-*_chief` | `feature/colombia_java17` | Código Scala, `src/main/resources/config.json` y pruebas |
| `scgs/porygon_z_local` → `porygon_z_local_chief` | `qa` (sus configs son iguales a los de `main`, donde se simuló el traslado) | `configs/` y `configs-colombia/` de cada etapa en `PoryectoDocker/<repo>/<repo>`: registro de la fuente, lookups, condición de aceptación y configuración de State Calculation |
| Catálogo de errores → `a_ctlg_err_chief` | `qa` (la vigente; no `master`) | Las 67 filas nuevas al final de `colombia-lookup/199_ERROR_CODES_NH.csv`. Ese archivo es idéntico al 199 adjunto y no tiene ningún código `SISB` |

La tabla nueva `SISBEN_IV_PROCESS_ID_TYPE_HO.csv` no tiene repo: el catálogo de errores solo guarda el 199. Va al
lookupHome del Docker y, en dev y demo, a S3 por medio de Experian.

Pinning y Synthesis no llevan archivos. Pinning genera solo una lista de verificación sin claves. Synthesis tampoco
escribe claves, pero el framework genera 30 entradas para el diccionario de dominio (ver la verificación de punta a punta).

## Plan por repo, archivo por archivo

Tipos de cambio: **nuevo** (archivo completo que no existe), **reemplazo** (archivo completo que sustituye al actual),
**fragmento** (texto que se inserta en un archivo existente, en el punto indicado; el resto queda igual byte a byte) y
**borrado**.

### oxygen-validation (espejo)

Rutas de código bajo `src/main/scala/com/experian/edf/oxygen/validation/source/sisbeniv/`.

| Archivo | Tipo | Detalle |
| --- | --- | --- |
| `SISBENIVConstants.scala` | Nuevo | Prefijo SISB, etapas, consecutivos, nombres de campo, reglas, lookups, event type |
| `field/<Campo>Validator.scala` (22 archivos) | Nuevo | Un validador por campo; devuelve el XX de la convención |
| `config/SISBENIVDelimitedConfig.scala` | Nuevo | Clase de configuración como RSH |
| `validator/SISBENIVValidator.scala` | Nuevo | Nombre de archivo, header, reglas entre campos, duplicados |
| `metrics/SISBENIVQualityScorePlaceHolder.scala` | Nuevo | Puntaje de calidad |
| `src/test/.../sisbeniv/SISBENIVFieldValidatorsSpec.scala` | Nuevo | Pruebas por campo |
| `processor/SISBENIVValidationProcessor.scala` | Reemplazo | Severidad y descripción desde el 199 (`addErrorSeverity`) |
| `SISBENIVValidatedEvent.scala` | Reemplazo | Evento validado del estándar |
| `validator/SISBENIVFileMetadata.scala` | Reemplazo | Metadatos del archivo |
| `config/SISBENIVSpec.scala`, `source/common/FieldSpec.scala`, `source/common/FieldValidators.scala`, `src/test/.../SISBENIVValidationTest.scala` | Borrado | Implementación que fue a QA |
| `src/main/resources/config.json` | Fragmento | Sección `"SisbenIv"` con 22 claves, al final del objeto raíz, después de `"COCHIDDEN"` |

### oxygen-curation (espejo)

Se recomienda tocar solo lo necesario: Curation ya pasó por QA y su estándar queda para la fase 2.

| Archivo | Tipo | Detalle |
| --- | --- | --- |
| `source/sisbeniv/config/SISBENIVCurationSpec.scala` | Fragmento | Reemplazar el bloque `val CodigosError ... = Map( ... )` (líneas 91 a 119 en `feature/colombia_java17`) por el mapa de 58 códigos SISB que genera Validation |
| `src/test/.../sisbeniv/SISBENIVCurationTest.scala` | Fragmento | Líneas 93 y 99: códigos SISB en lugar de `SISBEN_INC_020`, `SISBEN_INC_011` y `SISBEN_INC_006` |
| `source/sisbeniv/processor/SISBENIVCurationProcessor.scala` | Fragmento | Línea 54: `override val outputEventType: Int = 30` pasa a `41`, y el comentario de la línea 53 cita la confirmación de Experian |
| `common/util/constants/EventType.scala` | Fragmento (opcional) | `val SISBEN_IV = 41` después de `QPMURIC_FILE = 40`, para dejar registrado el número. El mismo fragmento aplica en `validation/util/constants/EventType.scala` |

Alternativa: trasladar la Curation que genera el framework (nueva, en `common/event/sisbeniv` y
`extension/processor/sisbeniv`) y borrar la actual. No se recomienda ahora porque cambia todo lo que QA ya revisó.

### oxygen-acceptance (espejo)

| Archivo | Tipo | Detalle |
| --- | --- | --- |
| `src/test/.../acceptance/source/sisben/SISBENAcceptanceExpressionsSpec.scala` y 9 eventos de prueba en `src/test/resources/sisben/validated/` | Nuevo (opcional) | Solo pruebas de la condición de aceptación |

### oxygen-statecalculation, oxygen-pinning, oxygen-synthesis (espejos)

Sin cambios.

### porygon_z_local (configuración del Docker, rama qa) y catálogo de errores

Rutas de `porygon_z_local` relativas a `PoryectoDocker/PoryectoDocker/`.

| Repo y archivo | Tipo | Punto exacto |
| --- | --- | --- |
| porygon: `oxygen-validation/oxygen-validation/configs/validation-application.conf` | Fragmento | Elemento de SISBEN IV en la lista `configs`, después del elemento de MURIC. Registra `...sisbeniv.processor.SISBENIVValidationProcessor` |
| porygon: `oxygen-validation/oxygen-validation/configs/validation-lookup.conf` | Fragmento | Lookup `SISBEN_IV_PROCESS_ID_TYPE_HO` al final de la lista `lookups` |
| porygon: `oxygen-validation/oxygen-validation/src/main/resources/config.json` | Fragmento | El mismo del espejo de Validation (hoy los dos archivos son idénticos) |
| porygon: `oxygen-acceptance/oxygen-acceptance/configs-colombia/acceptance-application.conf` | Fragmento | Elemento de SISBEN en `configs` y lista `fileConditions` nueva con `FQS_BAJO_UMBRAL_SISBEN`, `reasonCode = SISBFA00001` |
| porygon: `oxygen-curation/oxygen-curation/configs-colombia/curation-common-application-inner.conf` | Fragmento | Elemento `sisbeniv` en `configs` después de MURIC y lookup de homologación en `lookups`. Con la opción recomendada, su `processor` apunta a la clase actual `...curation.source.sisbeniv.processor.SISBENIVCurationProcessor` |
| porygon: `oxygen-statecalculation/oxygen-statecalculation/configs-colombia/statecalc-aggregate-sisben.json` | Nuevo | Agregado de SISBEN |
| porygon: `oxygen-statecalculation/oxygen-statecalculation/configs-colombia/statecalcAlpha-js-foundation-stage.json` | Fragmento | 8 campos al final de `fields` (exige que exista `isSISBEN`, y existe) |
| porygon: `oxygen-statecalculation/oxygen-statecalculation/configs-colombia/statecalculation-common-application-inner.conf` | Fragmento | `statecalc-aggregate-sisben.json` en `calculationConfigurations`, después de `statecalc-aggregate-muric.json` |
| a_ctlg_err (rama `qa`): `colombia-lookup/199_ERROR_CODES_NH.csv` | Fragmento | 67 filas al final (después de la línea 5400), mismas 21 columnas, fin de línea LF, UTF-8 |
| lookupHome del Docker (sin repo): `SISBEN_IV_PROCESS_ID_TYPE_HO.csv` | Nuevo | Tabla de homologación (nombre provisional, PA-020) |

## Cómo se traslada

Nada se copia ni se pega a mano. El código nuevo o reemplazado entra como archivo completo, tal como lo genera el
framework. Los fragmentos de configuración los inserta la herramienta de entrega en forma textual: busca la lista y el
punto de anclaje, inserta el bloque y deja el resto del archivo igual. Antes de tocar cada archivo verifica su sha256;
si cambió desde que se preparó la entrega, se detiene.

1. **Espejos de código.** Con aprobación, se aplican los archivos del plan en la rama `claude/project-thread-g8kwgq` de
   `oxygen-validation_chief` y `oxygen-curation_chief`, un commit por repo. Antes se resuelve qué hacer con los commits
   que ya están ahí (decisión 1).
2. **Configuración del Docker.** En `porygon_z_local_chief`, rama `claude/project-thread-g8kwgq` creada desde `qa`, se
   aplican los fragmentos de `configs/` y `configs-colombia/` con la herramienta de entrega, un commit.
3. **Catálogo de errores.** En `a_ctlg_err_chief`, la misma rama desde `qa`, se agregan las 67 filas al final del 199,
   un commit.
4. **Bitbucket.** Desde la máquina de Francisco se trae cada rama del espejo y se abre el pull request: código a
   `feature/colombia_java17`, Docker a `qa` de `porygon_z_local` y catálogo a `qa` del repo del 199 (confirmado por
   Andrés). Con el 199 en `qa`, Experian lo sube a S3 en dev y demo.
5. **Corrida local.** Se traen las ramas a `PoryectoDocker` y se corre el pipeline. `entregar-sisben.ps1 -Simular`
   sirve antes para confirmar que los archivos locales no cambiaron.

## Verificación de punta a punta

Se simuló el traslado completo sobre los configs del Docker: todas las inserciones encuentran su lista y su punto de
anclaje. Con el event type resuelto queda un bloqueo probable (el diccionario de Synthesis) y nada se ha ejecutado en Spark.

| Etapa | Asegurado | No asegurado | Bloqueo |
| --- | --- | --- | --- |
| Validation | Compila contra clases sustitutas y pasan 25 pruebas; la compuerta da 0 errores; el elemento, el lookup nuevo y `config.json` se insertan; las tablas 102, 2, 201, 234 y 199 están registradas y en el perfil de lookups `vital`; event type 41 confirmado | Compilación contra el artifactory de Experian; corrida en Spark | Ninguno (prefijo `SISB` confirmado) |
| Acceptance | El elemento y la condición `FQS_BAJO_UMBRAL_SISBEN` se insertan; `SISBFA00001` está en las filas del 199 | Decisión real con el FQS de un archivo | Ninguno |
| Curation | El insumo con los códigos SISB pasa el contrato con Validation; con los códigos viejos el framework falla | El elemento generado apunta a la clase de la Curation generada; con la opción recomendada hay que apuntarlo a la clase actual | Ninguno, si se aplica el fragmento de `outputEventType` (41) |
| Pinning | No escribe claves: lee todas las fuentes de `curatedDir/*/*` con la configuración compartida | Que la lista compartida de atributos de identificación traiga `standardizedIdType`, `standardizedIdNumber` y `standardizedIdName` | Ninguno visto |
| Synthesis | No escribe claves de `consistencyCheck` | Qué hace el motor con nombres que no están en el diccionario | Probable: los 30 nombres curados de SISBEN IV no están en el diccionario de Synthesis, ni en el de Pinning ni en el de State Calculation. El framework genera esas 30 entradas (`domaindictionary.json`) |
| State Calculation | Se aplican las tres operaciones (agregado, 8 campos de foundation, registro en `calculationConfigurations`) | Que el agregado llegue al XPM (`statecalcAlpha-xpm-version.json`) | Depende de Synthesis |
| XPM | Nada sin una corrida | Todo | Los anteriores |

Otros pendientes que no bloquean el código: el nombre definitivo de la tabla `SISBEN_IV_PROCESS_ID_TYPE_HO` (PA-020) y
la carga del 199 en S3, que hace Experian.

## Decisiones antes de trasladar

Los commits que ya están en `claude/project-thread-g8kwgq` (Validation `43b322d`, Curation `ee51383`) usan el prefijo
provisional `PEND` y la numeración anterior.

| # | Decisión | Opciones | Recomendación |
| --- | --- | --- | --- |
| 1 | Commits con `PEND` | a) Rehacer la rama desde `feature/colombia_java17` y aplicar este plan. b) Dejarlos y agregar un commit encima con SISB | a): la rama no se ha fusionado y el historial queda limpio |
| 2 | Curation | a) Solo el mapa de códigos y la prueba. b) La Curation generada completa y borrar la actual | a): QA ya revisó la actual |
| 3 | Event type | Resuelto por Experian: 41. Solo cambian Validation (ya generado) y Curation (fragmento) | — |
| 4 | Diccionario de Synthesis | a) Incluir las 30 entradas generadas en los diccionarios del Docker. b) No incluirlas y probar si el motor las necesita | a), si se busca llegar al XPM en la primera corrida |
| 5 | Pruebas de Acceptance en el espejo | a) Incluirlas. b) Dejarlas fuera | a): son solo pruebas |
