---
inclusion: manual
---

# 07 — Contratos de frontera

| Campo | Valor |
|---|---|
| Versión | 1.0.0 |
| Fecha | 2026-09-23 |
| Estado | PROPUESTO (pasa a APROBADO con firma humana) |
| Precedencia | Subordinado a `01-restricciones-principios.md`; flujo en `03-pipeline.md`; nombres en `02-lexico-edf.md` |
| Inclusión | **Manual.** Se carga al generar o revisar un artefacto de etapa |
| Fuentes | Las 6 fuentes vinculantes (abreviaturas en `02` §Pie) |
| Aprobador | PENDIENTE-MANUAL |

## 1. Objetivo y alcance

El contrato exacto de cada costura: qué entra, qué sale, en qué formato, con qué marcador, en qué ruta, quién produce y quién consume.

**Cubre:** contrato del archivo de entrada, contratos etapa-a-etapa, reglas de negocio de frontera, y las convenciones de ubicación del código generado.
**No cubre:** el flujo y las dependencias de alto nivel (`03-pipeline.md`), ni la definición de los términos (`02-lexico-edf.md`).

Regla de uso: **un artefacto de etapa no se genera sin leer la fila correspondiente de §4.** Si la fila está marcada `[A:<ID>]`, el artefacto no se genera (`01` §6).

## 2. Contrato del archivo de entrada — genérico `[C]`

El framework **no fija ningún valor** del contrato del archivo. Cada ingesta lo declara en su spec (`expedientes/<id>/fuentes/spec*`), y el Orquestador y `edf-analisis` lo toman de ahí. (Decisión del Desarrollador, 2026-11-17.)

| Dimensión | Valor | Regla |
|---|---|---|
| Patrón de nombre | El de la spec | — |
| **Delimitador** | **El carácter que declare la spec** (`;`, `\|`, `,`, tabulador u otro) | No hay delimitador por defecto. Validation lo recibe como parámetro (`archivo.delimitador` del `source-spec`) |
| Encoding | El de la spec | — |
| Encabezado / pie | Los de la spec | — |
| Tipo de evento | El de la spec | — |
| Número de campos | El de la spec | — |
| Formato | El de la spec | — |

Si la spec de una ingesta no declara alguna de estas dimensiones, es pregunta abierta bloqueante de la etapa 0. Ningún agente la completa con el valor de otra ingesta ni con un valor "típico".

Ejemplo de contrato completo: `expedientes/sisben/fuentes/spec-sisben.md` §2.

### 2.1 Campos que agrega el proceso

Los campos que el proceso agrega al evento curado (además de los de entrada) los declara la spec de cada ingesta en su lista de campos curados. Para SISBEN: `expedientes/sisben/fuentes/spec-sisben.md` §10.1, que es la lista completa.

## 3. Contrato de campo — dimensiones obligatorias `[C]`

Todo campo, de cualquier fuente, se documenta con estas nueve dimensiones. Es el contrato que el `mapeo-campos.md` de la etapa 0 debe satisfacer (`04-reglas-analisis.md` §4).

| # | Dimensión | Nota |
|---|---|---|
| 1 | Nombre en origen y nombre curado | Ambos, siempre |
| 2 | Clasificación **público / PII** | Determina enmascaramiento y exclusión de muestras (`08`) |
| 3 | Tipo de dato | En origen y en destino |
| 4 | Regla de transformación | Incluida la **regla EPOCH**: toda fecha a epoch UTC `Long` |
| 5 | Catálogo asociado | DIVIPOLA, 202 (tipo de documento), 111 y 103 (nombres estandarizados), estado/marca |
| 6 | Obligatoriedad | Y qué pasa si falta |
| 7 | Efecto de la violación de la regla | Ver §5.1 |
| 8 | Pertenencia a la llave de identidad | `tipo doc + número doc + nombre estandarizado` |
| 9 | Field Handler de reconciliación | LFP / LAP / EUC — semántica sin confirmar `[A:OQ-TR-3]` |

## 4. Contratos etapa a etapa

Formato de salida por ambiente: `text` en QA/STG, `avro` en Producción. `[C]`

| Costura | Produce | Consume | Artefacto de salida | Ruta S3 | Marcador | Estado |
|---|---|---|---|---|---|---|
| Preparation → **Validation** | Externo al framework | Validation | Archivo preparado, con el delimitador que declara la spec de la ingesta | (entrada externa) | — | `[C]` frontera · `[PM]` verificación del delimitador real entregado |
| **Validation** → Acceptance | Validation | Acceptance | Registros validados + quality score por registro (el que define la spec de la ingesta; SISBEN: `RQS`) + reporte de inconsistencias | `validated/`, `reports/validation/` | `_SUCCESS` | `[C]` |
| **Acceptance** → Curation | Acceptance | Curation | Eventos aceptados; rechazados aparte; FQS del archivo; notificaciones sin PII | `accepted/` (permanece), `rejects/`, `reports/acceptance/` | `_SUCCESS` | `[C]` |
| **Curation** → Pinning | Curation | Pinning | Eventos curados en `flow` y `stock`; registro en el domain dictionary | `curated/` | `ready-curate` | `[A:OQ-IL-3]` parcial — contrato en `11-contrato-curation-pinning.md`; pendientes en su §6 |
| **Pinning** → Synthesis | Pinning | Synthesis | Eventos con PIN; fase HC aparte | `pinning/pinned/`, `pinning/pinned/{id}-pin-hc/`, `reports/pinning/` | `_SUCCESS` | `[C]` |
| **Synthesis** → State Calculation | Synthesis | State Calculation | Eventos sintetizados + resultados de consistencia | `consistency/synthesized/`, `reports/synthesis/` | `_SUCCESS` | `[C]` |
| **State Calculation** → Hydration | State Calculation | Hidratador (automático) | Estado calculado + configuración adicional de foundation | `statecalc/calculated/{id}`, `statecalc/additionalFoundation/`, `reports/statecalc/` | `_SUCCESS` | `[C]` |
| Hydration → XPM | Externo | Data Provisioning | Estado en HBase, consultable vía `getXPM` | HBase `<prefix>:states-batch` | — | `[C]` fuera de alcance |

Logs de ejecución de todas las etapas: `JobLogs/<fecha>/`. `[C]`

## 5. Reglas de negocio de frontera

### 5.1 Efecto de la violación de una regla `[C]`

Las reglas se expresan **por su efecto**, no por su código de severidad (el vocabulario de códigos está excluido del léxico, `02` §9).

| Efecto | Descripción | Etapa que lo produce | Suma al puntaje de calidad |
|---|---|---|---|
| **Rechazo del registro** | El registro no avanza | Validation lo marca; Acceptance no lo acepta | Sí |
| **Inconsistencia registrada** | Se anota y el registro avanza | Validation | No |
| **Vaciado del campo con preservación** | El campo se vacía y se crea `<campo>_original` con el valor recibido. **Sin soporte en `edf-curation`** (HF-41): su `niveles_anular` deja el campo nulo sin `<campo>_original`; si una spec lo pide, es pregunta abierta para el framework | Curation | No |
| **Nulo con advertencia** | El campo sale nulo y se anota una advertencia con el campo y el motivo, **sin** el valor recibido y sin `<campo>_original`. El registro avanza (ejemplo: `expedientes/sisben/fuentes/spec-sisben.md` §10.4) | Curation | No |
| **Descarte silencioso** | Un filtro saca el registro sin error: no se emite y **no cuenta** en el total del puntaje (ejemplo: menores de edad, `expedientes/sisben/fuentes/spec-sisben.md` §5) | Validation (filtro de la spec); Acceptance lo excluye del total | No (sale del total) |
| **Marca de duplicado no aceptado** | El registro se conserva con la marca de duplicado del motor y no se acepta; su puntaje por registro no cambia. Se acepta solo el más vigente (ejemplo: `expedientes/sisben/fuentes/spec-sisben.md` §6) | Validation lo marca; Acceptance no lo acepta | No |

El efecto de cada regla lo declara la spec de la ingesta. Ningún agente elige el efecto: si la spec no lo dice, es pregunta abierta (`04-reglas-analisis.md` §5). `mapeo-campos.md` usa estos nombres exactos.

### 5.2 Validation `[C]`

- Validación estructural: encabezado, pie, nombre de archivo, archivo vacío, llaves duplicadas, validación contextual cruzada entre campos.
- Validación declarativa por campo vía DSL `validate[]` / `metrics[]`.
- Catálogo inexistente en DIVIPOLA ⇒ rechazo.
- Tipo y número de documento **no pueden ser nulos** (integran la llave de identidad).
- Formatos de entrada soportados por el motor: DELIMITED, JSON, FIXED_LENGTH, XML, CUSTOM, AVRO, PARQUET.

### 5.3 Acceptance `[C]`

- Umbral: `qualityThreshold = 0.90`, **parametrizable, nunca hardcodeado**.
- Fórmula del puntaje del archivo: `(total − menores − rechazados) / (total − menores)`.
- **Rechazo silencioso de menores** (efecto «descarte silencioso» de §5.1): los registros de menores salen del total sin sumar al puntaje. Qué valores identifican a un menor lo declara la spec de la ingesta, que manda sobre este documento; en SISBEN son los tipos de documento `1` y `2` **del archivo** (`expedientes/sisben/fuentes/spec-sisben.md` §5), cuyos códigos Experian homologados son `10` y `7`.
- Duplicados por llave documental: se conserva el registro más vigente.
- **El rechazo es a nivel de archivo completo**, no de registro.
- Notificaciones por SNS/SES: **sin PII**.

### 5.4 Curation `[C]`

- Transformaciones: estandarización, homologación por catálogo, conversión a epoch, enriquecimiento.
- Manejo de RT y EP.
- Registro de los campos curados en el domain dictionary de la ingesta.
- Regla de concatenación de nombres: la fija la spec de cada ingesta (orden de los campos y separador). `edf-curation` la genera con la transformación `concatenacion` desde la 1.7.0. Sin esa definición en la spec, **no implementar sin confirmar.** `[A:11/vision]`. SISBEN: resuelta por `spec-sisben.md` §10.1 (`standardizedIdName`)
- El manejo de EP se diseñó agnóstico a `inferDelete` de Pinning; posible colisión. `[A:PT-12]`

### 5.5 Pinning `[C]`

- `identitySufficiency` para SISBEN: `standardizedIdNumber`, `standardizedIdType`, `standardizedIdName`.
- Matching por `NearNeighborKeys`. La validación binaria contra Registraduría (`BDIIREGI`) que cita HU-006 **no tiene implementación** en el código de Pinning ni en la condición de unión del matcher de Colombia: no se genera y se confirma con el dueño de dominio `[A:bdiiregi-pinning]` (`edf-pinning/references/decisiones-pendientes.md` §3; HF-95).
- `reusePIN`: `false` solo en el **job propio** de una ingesta nueva (sin generación previa). En un **job compartido** (modo Colombia) `reusePin` es global de la aplicación: se hereda y no se escribe (HF-57); su valor vigente es un dato a verificar (en SISBEN, `true`: decisiones-externas, `brief-herencia-pin.md` §6) (HF-94).
- Tres fases, la tercera es HC.
- **Prohibido codificar** la regla "no cross subscriber validation special": fue retirada en vivo por su autor y no consta en ninguna HU. `[A:OQ-TR-1]`
- Cambios a `ColombiaIdentityMatcher`, `ColombiaClusterSplitter` e `IdentityImpl`: **mínimos y aditivos**, nunca eliminar lógica ni accesos existentes.
- Tópicos Kafka (`oxygen_pinned`, `oxygen_unpinned`, `oxygen_backout`, `oxygen_discovery`): solo High Frequency. **No aplican a SISBEN.**

### 5.6 Synthesis / Consistency `[C]`

- Field Handler por campo según el domain dictionary: LFP (Latest For Period), LAP (Latest Across Period), EUC (Earliest Until Correct). **Semántica sin confirmar por el equipo de dominio** `[A:OQ-TR-3]`.
- Reglas de consistencia declarativas en diccionario JSON, con ID `CONS-<INGESTA>-<NNN>`. **Las declara la spec de cada ingesta**; si la spec no declara ninguna, no se generan.
- Las reglas de consistencia son de advertencia: **registran la inconsistencia y no bloquean el procesamiento**.

### 5.7 State Calculation `[C]`

**Riesgo declarado MUY ALTO: el XPM es visible al cliente.** Toda generación aquí exige revisión reforzada (`06` §3).

- Agregación al XPM por sección, vía la familia `foundation-stage.json` (`statecalcAlpha-js-foundation-stage.json`). La configuración de State Calculation de Colombia es **compartida**: un foundation y un calculation para todas las fuentes del PIN (`ContextUtils.scala:15-19`); el modo Colombia de `edf-statecalc` dice cómo aporta la ingesta (HF-77).
- **Patrón «flag aditivo por ingesta» (`isSisben`): no aplica (HF-88).** El flag solo filtra dentro de un `where`, que es JavaScript Nashorn (`QueryFunctions.scala:49-82`; así lo usa el fixture del motor con `isRegistraduria`, `statecalc-calculation-local.json:149`), y el filtro por fuente con `field.dataSource`/`field.subscriber` también es un `where`: no se genera (ver la regla de JDK 17 de abajo). En modo Colombia la separación por fuente se hace sin `where` (`edf-statecalc/references/modo-colombia.md` §3). Una configuración **solo DERIVED** no depende de Nashorn: el motor compila JavaScript solo para los `CALCULATED` (`FoundationStateCalculator.scala:30`) y las secciones con `where` (`CalculationStateCalculator.scala:50-52`) (HF-76). **Desde 1.9.27 (HF-155) el patrón aplica** cuando el insumo declara que el ambiente ejecuta `where` (ver la excepción de abajo): la bandera la publica Curation (`parametros.bandera_fuente`, HF-157).
- Para SISBEN, la spec pide **passthrough** de los atributos (sin cálculos ni sumatorias propias). La regla del corte vigente (HU SISBEN R-26) que exigía filtrar por corte quedó `[S]` superada: la ingesta es delta y un PIN que no viene en el corte conserva su sección (decisiones-externas, `Pregunta-R26.md` §7; spec SISBEN 1.0.3 §13). `[A:CQ-006]` queda para otra lógica propia que pida una ingesta.
- **Certificación obligatoria de 4 dimensiones antes de producción:** completitud de mandatorios ≥90%, validez de tipo de dato 100%, unicidad 0% de duplicados por la llave de identidad que declare la spec de la ingesta, consistencia ≥90%.
- Sin PII en logs WARN/ERROR: enmascaramiento `***` obligatorio (`08`).
- **JDK 17: nunca `CALCULATED` ni `where` `[C]` (HF-88, 1.9.16).** State Calculation corre en JDK 17, donde Nashorn no existe: no se genera configuración que dependa de él (decisiones-externas, `Pregunta-R26.md` §2, «Restricción ya decidida»; spec SISBEN 1.0.3 §13). Cierra OQ-TR-2 para la generación. Antecedente histórico: `Motor-Oxigen/oxygen-statecalculation/migrate.md:12-16` (y `pom.xml:36`) prueban que el motor InnerSource se escribió para JDK 11, donde Nashorn existe y el motor lo instancia por defecto (`calculators/StateCalculator.scala:11`). Una configuración **solo DERIVED** (renombres con `aliases`) no depende de Nashorn (HF-76).
- **Excepción por ambiente `[C]` (HF-155, 1.9.27, decisión humana AJ-004).** El ambiente del equipo **sí ejecuta `where`**. Si el insumo de State Calculation declara `ambiente.soporta_where: true` con su `evidencia`, se genera un solo `where` por sección, con la forma exacta `return (field.containsKey('<bandera>') && field.<bandera>)`, sobre la bandera BOOLEAN de la fuente que publica Curation (HF-157) y que existe en el foundation compartido o en el de la ingesta. Sin la declaración, la regla de JDK 17 sigue igual. `CALCULATED` no se genera en ningún caso. Los archivos de la ingesta son `statecalc-foundation-<fuente>.json` y `statecalc-aggregate-<fuente>.json` (HF-156; `edf-statecalc/references/modo-colombia.md` §3-bis y §4).
- Tipo documental "Salvoconducto refugiado" (código 7): **no existe en el catálogo de Experian**; debe crearse antes del despliegue `[A:OQ-TR-2b]`.

## 6. Convención de ubicación del código generado `[C]`

Esta convención es **externa e inmutable**: pertenece al fork de Colombia y este pack no la redefine, solo la hace exigible.

| Elemento | Ubicación | Mutabilidad |
|---|---|---|
| Processor, validator, fields, metrics de la ingesta | `…/<stage>/source/<ingesta>/{fields,metrics,processor,validator}/` | Nuevo, aditivo |
| Constantes de la ingesta | `<Ingesta>Constants.scala` | Nuevo |
| Bloque de configuración de la ingesta | `env/application-conf/innersource/<stage>-common-application-inner.conf` | Aditivo |
| Archivo base de configuración | `<stage>-common-application.conf` | **INMUTABLE** |
| Catálogo propio de la ingesta | `<NÚMERO>_<NOMBRE>_NH.csv` | Nuevo |
| Domain dictionary | `colombia-domain-dictionary-inner.json` | Aditivo: sección nueva |
| Configuración de State Calculation | `foundation-stage.json` y familia | Aditivo: sección nueva |
| Clases compartidas (`Colombia*`) | Existentes | Cambio **mínimo y aditivo**, nunca eliminar |
| Módulos del repo | `modules/pinning/`, `modules/statecalculation/` (Synthesis no declara módulo) | `[PM]` módulo de Synthesis |

Conexión del processor: por nombre de clase completo (FQCN) en HOCON — `configs[].processor`, `identityMatcher`, `relationshipMigrationProcessorClassName`, `appenders[].processor`. `[C]`

Convenciones de código confirmadas: contexto inyectado por constructor; `@transient lazy val logger = getLogger(this.getClass)`; excepciones `OxygenException` y `MalformedFileException`. `[C]`

### 6.1 Antipatrones del material de referencia `[C]`

Los ejemplos `Credit*` del corpus genérico **contienen defectos conocidos**. No copiarlos:

- Logs de depuración emitidos con nivel `error`.
- Puntajes de calidad generados aleatoriamente.
- `ISIdentityMatcher` leyendo `firstName` donde debería leer `firstLastName`.

Regla: el material de referencia aporta **estructura**, no contenido. `[C]`

### 6.2 Decisión de factorización `[A:OQ-T-03]`

Si el código auxiliar común entre ingestas se duplica por repo o se factoriza en un módulo **no está decidido**. Hasta que se decida, el agente **propone las dos opciones y no elige**.

## Pendientes de este documento

| # | Pendiente | Estado |
|---|---|---|
| 1 | Nombre, tipo, etapa y propósito de los 3 campos internos (§2.1) | `[PM]` |
| 2 | Contrato de entrada que Pinning espera de Curation | `[A:OQ-IL-3]` |
| 3 | Semántica de los Field Handlers LFP / LAP / EUC | `[A:OQ-TR-3]` |
| 4 | Regla de concatenación de nombres en Curation | `[A:11/vision]` para una ingesta cuya spec no la define. SISBEN: resuelta (`spec-sisben.md` §10.1) |
| 5 | Si SISBEN usa `inferDelete` o solo EP | `[A:PT-12]` |
| 6 | Si State Calculation de SISBEN requiere lógica propia en el enricher | `[A:CQ-006]` |
| 7 | Uso de Nashorn en State Calculation | `[C]` cerrada para la generación: JDK 17, nunca `CALCULATED` ni `where` (HF-88); excepción HF-155: `where` de la bandera de fuente si el insumo declara `ambiente.soporta_where` con evidencia |
| 8 | Creación del tipo documental "Salvoconducto refugiado" (código 7) | `[A:OQ-TR-2b]` |
| 9 | Realidad de la regla "no cross subscriber validation special" | `[A:OQ-TR-1]` |
| 10 | Módulo del repo para Synthesis | `[PM]` |
| 11 | Duplicar vs factorizar el código auxiliar común | `[A:OQ-T-03]` |
| 12 | Listas de valores de los catálogos de SISBEN (pre-condición de F8a) | `[A:DR-03]` |
| 13 | Configuración SISBEN heredada que podría colisionar en Pinning | `[A:OQ-TR-3b]` |
| 14 | Verificación del delimitador que Preparation entrega realmente | `[PM]` |
| 15 | Validación contra BDIIREGI en Pinning: la cita HU-006, sin implementación en el código (HF-95) | `[A:bdiiregi-pinning]` |

## Pie de trazabilidad

- Contrato del archivo, campos y delimitador: decisión H-5 (2026-09-23); `12/vision` §Reglas y criterios; `PD/open-questions` OQ-10, PT-08.
- Reglas de Validation y Acceptance: `11/vision` §Feature Areas; `12/tech` §Testing; `PD/tech` §Input Validation.
- Reglas de Curation: `11/vision`, `11/tech`; `PD/tech` §Example Code.
- Reglas de Pinning, Synthesis y State Calculation: `13/tech` §Input Validation, §Architecture, §Example Code; `13/vision` §Feature Areas, §Risks; HU-SISBEN-006/007/008 citadas vía 13/*.
- Convención de ubicación y antipatrones: `PD/tech` §Project Structure, §Example Code; `13/tech` §Project Structure.
- Última verificación de referencias: 2026-09-23.
