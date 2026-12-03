# Auditoría de la etapa Validation (AJ-005) — SISBEN, corrida v2

| Campo | Valor |
|---|---|
| Versión | 1.0.0 |
| Fecha | 2026-12-03 |
| Estado | Dictamen del auditor independiente. No aprueba: la aprobación la registra el Orquestador |
| Auditor | Auditor independiente de Validation (agente). Solo lectura; no participó en la regeneración |
| Cambio auditado | commit `b1e22d0` frente a `e76d7e2`: insumo `source-spec-validation.yaml` 1.2.0 → 1.3.0 (D-06 a D-09), `propuestas/validation/` regenerada con el framework 1.10.1 (paquete `sisbeniv`, clases `SisbenIv*`, `entrega/`), `analisis/inventario-rama-integracion.yaml` y las preguntas PA-020 y PA-021 |
| Fuentes de verdad | `EXP/fuentes/spec-sisben.md` y `EXP/fuentes/hu-sisben.md` 1.0.3; PA-019, PA-020 y PA-021 de `EXP/estado-ingesta.json`; copia de la rama de integración `feature/colombia_java17` de oxygen-validation (`RAMA`); SISBEN existente de la rama (`SIS`); cabeceras reales de los catálogos que leyó el usuario (`CAB`, notas fuera del repositorio) |

Rutas relativas a `ejecuciones/sisben-e2e-v2/` salvo las que empiezan por `.kiro/`, `tools/`, `RAMA/`, `SIS/` o `CAB`. `EXP` = `expedientes/sisben`; `PROP` = `EXP/propuestas/validation`; `INS` = `EXP/insumos/source-spec-validation.yaml`; `INV` = `EXP/analisis/inventario-rama-integracion.yaml`. `RAMA`, `SIS` y `CAB` son copias privadas: aquí solo se citan nombres de archivo y líneas, nunca su contenido ni su ruta local.

Escala: **P1** = bloquea la aprobación (una regla o decisión no queda respaldada, o el resultado sería incorrecto); **P2** = hay que corregirlo antes de entregar al Docker o de cerrar el §3c, pero no cambia el código generado; **P3** = observación o mejora.

## 1. Dictamen

**APROBADO CON CONDICIONES.**

El código y la configuración generados son correctos: reproducen el insumo 1.3.0 byte a byte, compilarían contra la rama por la evidencia disponible, no chocan con el SISBEN existente y el fixture da los 26 resultados esperados. Las desviaciones D-06 a D-09 no cambian ninguna regla de la spec en su efecto. RV-SIS-03 con `prefijo_de_codigo` es equivalente a «el municipio pertenece al departamento».

Condiciones:

1. **AUD-V5-01 (P1)**: las decisiones humanas que respaldan D-08 y D-09 no están registradas. PA-020 y PA-021 están cerradas con la respuesta `"None"`, y AJ-005 no existe en la traza. Hay que corregirlo antes de re-aprobar el insumo.
2. **AUD-V5-02 y AUD-V5-03 (P2)**: el §3c no está registrado en el expediente. ART-010 sigue `aprobado` con el hash de la 1.2.0, y el validador del expediente no lo detecta.
3. **AUD-V5-04 (P2)**: la entrega no lleva el CSV de la tabla nueva al `lookupHome` y no avisa que falta. Hay que resolverlo antes de aplicar el bloque en `configs/validation-lookup.conf` del Docker.

## 2. Verificaciones ejecutadas

| # | Verificación | Resultado |
|---|---|---|
| V1 | `render_templates.py --spec INS --solo-verificar --lookups-destino RAMA/configs/validation-lookup.conf` | `source-spec OK (22 campos, 29 códigos)`; único aviso: nombre provisional [PM] de `SISBEN_IV_PROCESS_ID_TYPE_HO` |
| V2 | Regeneración en el scratchpad y `diff -r` contra `PROP` | **Idéntico** (20 archivos). El `sha256` de `INS` es `a407dbe8…`, el mismo que `PROP/manifest.json` |
| V3 | `prevalidar_archivo.py` sobre el fixture con los CSV de `PROP/src/test/resources/sisbeniv/lookup`, `--hoy 2026-02-05` | Los 26 casos coinciden con su `esperado`. MPIO_OTRO_DPTO da solo `SISBEN_ERR_028`, ESTADO_10 sale sin códigos, SALVOCONDUCTO da solo `ERR_023`, TIPO_INEXISTENTE da `ERR_014` y PPT y PASAPORTE_ALFA salen válidos. Hay 3 filtrados y 1 duplicado |
| V4 | Inserción en seco con `tools/hocon_textual.py` de los dos bloques de `PROP/entrega/` sobre copias de `RAMA/configs/validation-application.conf` y `RAMA/configs/validation-lookup.conf` | Las dos dan `insertado`: el primero después del elemento `muric` y el segundo al final de `lookups` |
| V5 | `filePattern` del bloque frente a los 5 patrones de `RAMA/configs/validation-application.conf:34,56,76,96,113` | No hay solapamiento en ningún sentido: ningún patrón existente acepta un nombre SISBEN y el de SISBEN no acepta los demás |
| V6 | Destinos de `entrega.json` frente a `RAMA` y `SIS`, con comparación sin distinguir mayúsculas (Windows) | Ningún archivo ni directorio existe y no hay colisiones de mayúsculas. La rama no tiene `src/test/` |
| V7 | `tools/verificar-inventario-integracion.py --expediente EXP` | `inventario de la rama OK` |
| V8 | `tools/validar-expediente.py … --cruzado` | `EXPEDIENTE VALIDO`, pese a AUD-V5-02 (ver AUD-V5-03) |
| V9 | Búsqueda de fragmentos de código de la rama, rutas internas y filas reales en los archivos que cambió `b1e22d0` | No hay código copiado. Los CSV de `PROP` son la spec §9 más sintéticos. Hay excepciones menores en AUD-V5-09 |

## 3. Respuestas a las preguntas del encargo

### 3.1 Desviaciones D-06 a D-09 y equivalencia de RV-SIS-03

| Desviación | ¿Justificada? | ¿Cambia una regla sin decirlo? |
|---|---|---|
| D-06 (`INS:34-38`): columnas reales | Sí. `RAMA/configs/validation-lookup.conf` tiene el registro de 102 en :1122-1128, el de 2_ en :1115-1121, el de 201 en :1373-1379 y el de 234 en :1129-1135, y `CAB` da las cabeceras. La cabecera de 2_ está inferida, no leída (AUD-V5-06) | No. Las llaves tienen los mismos valores y solo cambia el nombre de columna |
| D-07 (`INS:39-41`): `prefijo_de_codigo` | Sí: 2_ no tiene columna de departamento (`CAB` línea 3; `INV:39`). La cita a `SIS/.../MunicipalityCode.scala:20-25` es inexacta (AUD-V5-05) | No. Es equivalente (análisis abajo) |
| D-08 (`INS:42-44`): `ID_MARCA` e `ID_ESTADO` solo con el dominio | En el fondo sí: el dominio de spec §3 (pos. 20-21) es un subconjunto de las filas de spec §9.6 con tipo `MARCA`/`AMBOS` y `ESTADO`/`AMBOS`. Con la 203 de la spec, quitar el catálogo no cambia ningún resultado; con la 203 real, mantenerlo rechazaría registros válidos. Pero la decisión PA-021 no está registrada (AUD-V5-01) | No en el efecto. Sí en la forma: spec §3 dice «Catálogo `203_…`» y la desviación debe ir a la spec (AUD-V5-07) |
| D-09 (`INS:45-48`): tabla propia `SISBEN_IV_PROCESS_ID_TYPE_HO` | En el fondo sí: su contenido es spec §9.4 y la 202 real trae otra codificación. Pero la decisión PA-020 no está registrada (AUD-V5-01) y la tabla todavía no existe en el ambiente (AUD-V5-04) | No en el efecto: valida lo mismo que spec §3 pos. 14 |

**RV-SIS-03.** La spec (`spec-sisben.md:105`) dice que `Cod_dpto` debe ser igual al `cod_dpto` del catálogo 2_ para `Cod_mpio`. El código generado (`PROP/.../common/FieldValidators.scala:251-259`) compara los 2 primeros dígitos de `COD_MPIO`, rellenado a 5 con ceros, con `COD_DPTO` rellenado a 2. Los dos son equivalentes por el invariante DIVIPOLA del DANE: el código de municipio es `DDMMM` y `DD` es el código del departamento. Caso por caso:

- **Vacíos**: si uno de los dos campos está vacío, la regla no se evalúa (`:254`). El campo vacío ya tiene `ERR_003` o `ERR_005` por obligatorio, que es lo que pide spec §4: «no se evalúa si alguno de sus campos ya tiene error».
- **Erróneos**: si el campo tiene un error de tipo (no son dígitos), de longitud (más de 2 o más de 5) o no está en el catálogo (`ERR_003`/`ERR_005`), queda en `conError` y la regla se salta (`:254`). Es lo mismo que haría la versión con catálogo.
- **Rellenos**: `COD_MPIO` de 4 dígitos (`5001`) o `COD_DPTO` de 1 (`5`) no llegan a la regla, porque el catálogo se consulta con el valor tal cual y el CSV guarda `05001`/`05`. `CSVLookupProcessor.preProcessKey` deja intactas las llaves numéricas (`RAMA/.../util/CSVLookupProcessor.scala:8-13`). Si el lookup real llegara a igualar `5` con `05`, el relleno da el resultado correcto (`05`), así que el relleno no abre ningún caso falso.
- **Longitud mayor que 5**: inalcanzable, porque `longitud_max: 5` falla antes.
- **Campo del error**: `SISBEN_ERR_028` queda en `COD_DPTO`, igual que en la 1.2.0 (`campo_nombre: COD_DPTO`).
- **Prueba**: MPIO_OTRO_DPTO (`INS:266`) da solo `ERR_028` (V3). `FieldValidatorsSpec.scala:195` cubre el caso vacío y el caso con error.

### 3.2 Columnas, llaves e índices frente al registro real y a las cabeceras

| Tabla | Consulta del código generado (`SisbenIvSpec.scala`) | Índice en `RAMA/configs/validation-lookup.conf` | Cabecera real (`CAB`) |
|---|---|---|---|
| 102 | `code/text` → existencia (:49); `code/text` → `name` (RV-SIS-01, :150) | `code/text` (:1127) | `name;code/text;description` ✓ |
| 2_ | `code/text` → existencia (:59); `code/text` → `name` (RV-SIS-02, :153) | `code/text` (:1120) | La única copia leída trae `name;code;description` (copia antigua). `code/text` sale del registro y del SISBEN existente (`SIS/.../MunicipalityCode.scala:33, :50`). **Sin confirmar** (AUD-V5-06) |
| 201 | `code/text` (:69) | `code/text` (:1378) | `name;code/text;description` ✓. `CAB` solo muestra los códigos 1 y 2: hay que confirmar que exista el 3 (AUD-V5-06) |
| 234 | `account_type` (:114) | `account_type` (:1134) | `code/text;name;full_name;account_type;subtype;description` ✓ |
| `SISBEN_IV_PROCESS_ID_TYPE_HO` | `code/text` (:104) | No existe. `PROP/entrega/validation-lookup.SISBEN_IV_PROCESS_ID_TYPE_HO.elemento.conf` lo agrega con `keys = [{index = "code/text"}]` y el `file` en `lookupHome`, igual que las demás entradas | La cabecera de la 202 real. `CAB` línea 5 la muestra con un `;` final; el CSV de prueba no lo lleva (AUD-V5-04) |

El bloque nuevo queda bien registrado: la lista es `oxygen.lookups`, el processor es el mismo `CSVLookupProcessor` que usan 140 de las 141 entradas, el delimitador es `;`, el índice `code/text` es el que consulta el processor y la tabla no está repetida. **Qué falta para que exista en el ambiente** (detalle en AUD-V5-04):

- el nombre definitivo, que es [PM] del dueño de catálogos;
- el CSV `SISBEN_IV_PROCESS_ID_TYPE_HO.csv` en `lookupHome`, que es `/data/colombia-lookup` (`RAMA/configs/env.conf:17`). Se monta desde `s3bucket/colombia-lookup` (`RAMA/run_validation_local.ps1:63, :146`). Debe llevar la cabecera de la 202 real y las 9 filas de spec §9.4, y debe estar ahí antes de insertar el bloque;
- el mismo CSV para Curation, que registra la tabla en su propia configuración;
- en QA y producción, la carga desde Collibra a S3.

### 3.3 Compilación contra la rama y choques

- **Imports**: coinciden uno a uno con los que usa la clase base (`RAMA/.../validation/ValidationProcessor.scala:3-9`) y con el SISBEN existente (`SIS/.../SISBENValidationProcessor.scala`). Se revisaron `ValidationContext` (fuente en la rama), `Util.getLookup` (`RAMA/.../utils/Util.scala:44`, devuelve `List[String]`, compatible con `Seq[String]` de `CatalogoDeConsulta`), `Constants.EVENT_TYPE.SISBEN` (`RAMA/.../util/constants/Constants.scala:17` y `EventType.scala:28`, `Int` = 30, el mismo acceso que `SIS` `SISBENValidationProcessor.scala:171`) y `lookupService` (`ValidationProcessor.scala:81`).
- **Clases del JAR**: `ValidatedEvent`, `ValidatedEventValueObject`, `TaggedValidatedEvent`, `FileMetadata`, `QualityScore` y `ObjectError` no tienen fuente en la rama. Su uso se corrobora con llamadas existentes: `TaggedValidatedEvent` de 17 argumentos en `RAMA/.../engines/Validator.scala:192-194`; `ValidatedEventValueObject` de 4 argumentos en `.../muric/processor/MuricEventValidationProcessor.scala:122`; `QualityScore(name=, score=)` en `.../extension/GenericJsonValidationProcessor.scala:89`; `ObjectError` posicional en `.../util/validation/ErrorSeverityUtil.scala:17`; y en `FileMetadata`, los mismos miembros que sobrescribe `SIS` `SISBENMetaData.scala`. Sin el JAR la compilación sigue **no certificada (F-01)**, pero no se ve ningún error.
- **Choques**: el paquete es `…validation.source.sisbeniv` y el prohibido es `…source.sisben` (`.kiro/skills/edf-validation/assets/perfiles/colombia-java17.yaml:36-37`). Ningún FQCN se repite. No hay colisión de rutas ni en Windows (V6): `sisbeniv/` frente a `sisben/` y `SisbenIv*` frente a `SISBEN*` son nombres distintos aun sin mayúsculas. El SISBEN existente no está cableado en `validation-application.conf` (`INV:21`, confirmado).
- **Riesgo de build** (AUD-V5-12): las pruebas generadas serían las primeras de la rama, y `build_validation.sh:11` las compila aunque no las ejecute.

### 3.4 Fixture y resultados esperados

El fixture sigue correcto con las columnas nuevas (V3):

- MPIO_OTRO_DPTO (`INS:266`) toma 11/BOGOTA D.C. con 05001/MEDELLIN. RV-SIS-01 y RV-SIS-02 pasan y RV-SIS-03 da `ERR_028`.
- ESTADO_10 (`INS:276`) es válido con el dominio solo (D-08).
- Tipo 6 (PASAPORTE_ALFA) y PPT son válidos contra la tabla nueva. El tipo 7 da solo `ERR_023` porque la fila 7 existe en la tabla. El tipo 9 da `ERR_014`.

Falta cubrir los tipos 5 y 8 (AUD-V5-08).

### 3.5 `entrega.json` y bloques

- `PROP/entrega/entrega.json:65-80` apunta a `configs/validation-application.conf` (lista `configs`, clave `filePattern`, después de `muric`) y a `configs/validation-lookup.conf` (lista `lookups`, clave `tableName`). Son los archivos que monta y pasa el Docker (`RAMA/run_validation_local.ps1:226-229`).
- El `filePattern` es único (V5) y es el mismo en el bloque, en `validate[]` y en `metrics[]`. El motor lo exige en los dos últimos (`RAMA/.../engines/SparkValidatorCustomMode.scala:1399-1413`).
- Las 14 rutas de `copiar` existen en `PROP` y no existen en la rama.
- Hay dos huecos (AUD-V5-04): el CSV no se entrega y el aviso de `verificar` no corresponde a este Docker.
- El runner de bash no carga `validation-lookup.conf` (AUD-V5-11).

### 3.6 Confidencialidad

`PROP` no tiene código de la rama ni filas reales: los CSV de prueba son la spec §9 más valores sintéticos. Las cabeceras reales son identificadores, que están permitidos. Hay tres excepciones menores, fuera de `PROP` (AUD-V5-09):

- la pregunta PA-020 y la bitácora parafrasean filas reales de la 202;
- el inventario repite parte de esas filas;
- el inventario expone la estructura de carpetas local del usuario.

## 4. Hallazgos

| ID | Sev. | Dónde | Hallazgo |
|---|:-:|---|---|
| AUD-V5-01 | P1 | Corrida (y su herramienta) | Las decisiones humanas PA-020, PA-021 y AJ-005 no están registradas |
| AUD-V5-02 | P2 | Corrida | El §3c de la 1.3.0 no está en el expediente |
| AUD-V5-03 | P2 | Framework | `validar-expediente.py` no compara el hash aprobado con el archivo |
| AUD-V5-04 | P2 | Framework y corrida | La entrega no lleva el CSV de la tabla nueva al `lookupHome` y su aviso no aplica |
| AUD-V5-05 | P3 | Corrida | La cita de D-07 al SISBEN existente es inexacta |
| AUD-V5-06 | P3 | Corrida | Las cabeceras de 2_ y el código 3 de 201 se dan por verificadas y no lo están |
| AUD-V5-07 | P3 | Corrida | La cabecera del insumo contradice los [PM] y no lleva D-06..D-09 a la spec |
| AUD-V5-08 | P3 | Corrida | Faltan casos para los tipos de documento 5 y 8 |
| AUD-V5-09 | P3 | Corrida | Contenido real de catálogo y rutas locales en el expediente |
| AUD-V5-10 | P3 | Corrida y framework | RV-SIS-01/02 contra los nombres del catálogo real sin cruzar |
| AUD-V5-11 | P3 | Corrida | El runner de bash no carga `validation-lookup.conf` |
| AUD-V5-12 | P3 | Corrida | Las primeras pruebas Scala de la rama pueden romper el build |

### AUD-V5-01 · P1 · Corrida (y herramienta de la corrida) — decisiones humanas PA-020, PA-021 y AJ-005 sin registrar

- **Evidencia**:
  - `EXP/estado-ingesta.json:2801` y `:2813` tienen `"respuesta": "None"`. `EXP/bitacora.md:5925` y `:5942` dicen «PA-020 resuelta: None» y «PA-021 resuelta: None», con «Quién: Usuario (humano)» y «Por qué: Respuesta del aprobador simulado con cita a las fuentes» (`:5928`, `:5945`), que se contradicen.
  - `traza-ajustes-experian.md` llega hasta AJ-004 (`:109`) y no tiene AJ-005. `registro-interacciones.md` tampoco lo tiene.
  - Aun así, `INS:42`, `:45`, `:192`, `:203`, `:214`, `:224` y `:236`, `INV:35-51` y el insumo de Curation citan «decisión humana del usuario 2026-12-03» y «traza AJ-005» como evidencia [C].
  - La causa técnica está en `herramientas/orquestador_e2e.py:267-273`: cierra una pregunta aunque `--respuesta` falte o sea un texto vacío, y pone por defecto el «por qué» del aprobador simulado.
- **Impacto**: D-08 quita un catálogo de la spec §3 y D-09 introduce una tabla que no está en la spec. Las dos cambian el Anexo A y se apoyan en decisiones que la fuente de verdad del expediente no contiene. Nadie puede verificar qué decidió el usuario, ni separar una decisión humana de una simulada.
- **Corrección**:
  - Cerrar de nuevo PA-020 y PA-021 con un evento de `correccion` (la bitácora no se edita) y el texto literal de cada decisión: «tabla propia de SISBEN IV con la cabecera de la 202 real y el contenido de spec §9.4; la 202 no se modifica» y «ID_ESTADO e ID_MARCA solo con el dominio de spec §3; la 203 no se usa».
  - Registrar AJ-005 en `traza-ajustes-experian.md`: qué leyó el usuario (cabeceras de los 6 catálogos, rama, zip), cuándo y qué decidió. Registrarlo también en `registro-interacciones.md`.
  - En la herramienta, exigir `--respuesta` no vacía (y distinta de `None`) al cerrar, y un «por qué» coherente con `--quien`.

### AUD-V5-02 · P2 · Corrida — el §3c de la 1.3.0 no está en el expediente

- **Evidencia**:
  - `INS:55` se declara «Revisión sustantiva (§3c)». Sin embargo, ART-010 sigue `aprobado` con `sha256:541b1a70…` (`EXP/estado-ingesta.json:165`, versión 1.2.0), mientras el archivo actual es `a407dbe8…`.
  - La etapa `validation` sigue `aprobada` con la transición habilitada (APR-010).
  - ART-011..ART-015 siguen con los nombres `SISBEN*` (`:170`, `:200`) y los hashes de la generación anterior.
  - La vista `estado-ingesta.md` no se regeneró (`:7`, 19:32, frente a `actualizado_en` 23:30).
  - `b1e22d0` no agrega ningún evento a la bitácora (los únicos nuevos son BIT-0346..0349, de `32432b8`).
- **Impacto**: según `.kiro/skills/edf-orquestador/references/03-gobierno-riesgo-aprobacion.md` §3c (pasos 1-2), el insumo debió volver a `propuesto` con un evento `correccion`, y la transición validation → acceptance debió suspenderse antes de regenerar. Hoy el expediente certifica como aprobado algo que ya no existe en el repositorio.
- **Corrección**:
  - Registrar §3c pasos 1-2 (ART-010 v1.3.0 `propuesto` con hash `a407dbe8…`, bloqueo de la transición y estado de las etapas siguientes).
  - Usar esta auditoría como paso 3 y re-aprobar (paso 4).
  - Actualizar ART-011..015 con los nombres `SisbenIv*` y los hashes de `PROP/manifest.json`, y regenerar la vista.

### AUD-V5-03 · P2 · Framework — `validar-expediente.py` no compara el hash aprobado con el archivo

- **Evidencia**: V8 da `EXPEDIENTE VALIDO` aunque el hash registrado de ART-010 no coincide con el del archivo (AUD-V5-02).
- **Impacto**: un insumo aprobado puede cambiar sin que salte ninguna regla. El guardarraíl de §3c (reglas 7b/7g) depende de que alguien lo registre a mano.
- **Corrección**: agregar al validador una regla opcional (`--verificar-hashes`) que compare el `hash` de cada artefacto `aprobado` con el contenido del archivo, o con el `manifest.json` en el caso de los directorios, y falle si difieren sin un evento `propuesta`/`correccion` posterior.

### AUD-V5-04 · P2 · Framework y corrida — la entrega no lleva el CSV de la tabla nueva al `lookupHome` y su aviso no aplica

- **Evidencia**:
  - `PROP/entrega/entrega.json:74-80` inserta el registro de `SISBEN_IV_PROCESS_ID_TYPE_HO` en `configs/validation-lookup.conf`, pero ni `copiar` ni `config` llevan el CSV al `lookupHome` del ambiente: `/data/colombia-lookup` (`RAMA/configs/env.conf:17`), que se monta desde `s3bucket/colombia-lookup` (`RAMA/run_validation_local.ps1:63`; `run_local_test.sh:96`).
  - `catalogos_nombre_pm` (`:88-95`) solo lo informa.
  - El único aviso, `verificar` (`:120-122`), está escrito fijo en `.kiro/skills/edf-validation/scripts/render_templates.py:1585-1586` y habla de los perfiles «parity» y «certification-vital», que no existen en el Docker de Validation. No menciona la tabla nueva.
- **Impacto**: el comportamiento de `LookupProcessor` (JAR) ante un archivo que falta no se puede verificar. Si falla al cargar la lista, cae el job de Validation de **todas** las fuentes del Docker, no solo SISBEN. Si no falla, cada registro SISBEN saldría con `SISBEN_ERR_014`, y el archivo se rechazaría por FQS.
- **Corrección**:
  - Framework: para cada `catalogos_nombre_pm` o catálogo nuevo, `entrega.json` debe traer una operación `colocar_catalogo` con el archivo de origen, el destino relativo a `lookupHome`, la cabecera y la orden de hacerlo **antes** de insertar el bloque. `entrega_docker_colombia.py` debe mostrarla como paso del plan. El texto fijo de `verificar` sale del perfil `colombia-java17` (o se condiciona).
  - Corrida: antes de la primera corrida, poner en `s3bucket/colombia-lookup/` un `SISBEN_IV_PROCESS_ID_TYPE_HO.csv` con la cabecera de la 202 real (confirmar si lleva el `;` final, como en `CAB` línea 5) y las 9 filas de spec §9.4. `abbreviation` y `file type` son [PM]: el insumo usa `SISBEN_IV` (`INS:225`) y la 202 real usa otro valor, y ninguno de los dos está marcado [PM] en el insumo. Poner el mismo CSV para Curation. Pedir el nombre definitivo al dueño de catálogos (Collibra → S3 en QA y producción).

### AUD-V5-05 · P3 · Corrida — la cita de D-07 al SISBEN existente es inexacta

- **Evidencia**: `INS:40-41` dice «como el SISBEN existente de la rama (MunicipalityCode.scala:20-25)». Esas líneas de `SIS` **arman** el código de 5 dígitos: si el municipio llega con 3 o menos, le anteponen el departamento; si no, lo rellenan a 5. Después solo consultan que exista (`:33`). El SISBEN existente no compara municipio con departamento: no implementa RV-SIS-03.
- **Impacto**: la regla es correcta (§3.1), pero su justificación se lee como si la rama ya hiciera esa validación. Además, el SISBEN anterior aceptaba municipios de 3 dígitos. Si el DNP enviara así el SISBEN IV, cada registro daría `ERR_005` (spec §3 pide 5 dígitos `DDMMM`; la muestra de §15 los trae de 5).
- **Corrección**: reescribir D-07 con la evidencia real: «invariante DIVIPOLA (DANE): los 2 primeros dígitos del código de municipio son el departamento; el SISBEN existente se apoya en el mismo invariante para armar el código (MunicipalityCode.scala:20-25)». Llevar al PO la pregunta de si el archivo real puede traer municipios de 3 dígitos.

### AUD-V5-06 · P3 · Corrida — cabeceras de 2_ y código 3 de 201 dadas por verificadas sin estarlo

- **Evidencia**:
  - `INS:203` dice «cabecera: CSV real» para 2_, pero la única copia leída trae `name;code;description` (`CAB` línea 3). `code/text` se infiere del registro (`RAMA/configs/validation-lookup.conf:1120`) y del SISBEN existente. `INV:38` lo reconoce y aun así lo marca [C].
  - Para 201, `CAB` línea 4 solo muestra los códigos 1 y 2, mientras `INV:41` afirma `codigos_comparados: igual`.
- **Impacto**: si el CSV del ambiente trae `code` en lugar de `code/text`, o le falta el código 3 (RURAL DISPERSO), todos los registros afectados dan `ERR_005` o `ERR_007` (sev. 1) y el archivo se rechaza.
- **Corrección**: marcar [P] lo inferido. Antes de la primera corrida, confirmar en `s3bucket/colombia-lookup/` la cabecera de `2_DANE_DIVIPOLA_CITIES_CODES_NH.csv` y que `201_SISBEN_ZONES_NH.csv` tenga el código 3.

### AUD-V5-07 · P3 · Corrida — la cabecera del insumo contradice los [PM] y no lleva D-06..D-09 a la spec

- **Evidencia**:
  - `INS:11-13` dice «Todo el contenido es [C] … Ningún valor depende de una pregunta abierta». Sin embargo, `INS:215`, `:220` y `:224` marcan [PM] el nombre de la tabla y `abbreviation`, y `file type` = `SISBEN_IV` (`:225`) es un valor propuesto sin marca.
  - `INS:49` solo pide llevar D-01..D-05 al Anexo A. D-06..D-09 cambian spec §9 (columnas y llaves), §4 (la forma de RV-SIS-03), §3 (catálogo 203 de pos. 20-21) y §9.4 (nombre de la tabla).
- **Impacto**: la spec 1.0.3 y el insumo divergen sin un plan para alinearlos, y el marcador global oculta dos [PM].
- **Corrección**: ajustar `INS:11-13` («todo [C] salvo los [PM] de `catalogos[SISBEN_IV_…]`»), marcar [PM] `file type` y extender `INS:49` a D-06..D-09 (spec 1.0.4).

### AUD-V5-08 · P3 · Corrida — faltan casos para los tipos de documento 5 y 8

- **Evidencia**: el fixture (`INS:252-278`) ejercita los tipos 1, 2 (filtrados), 3, 4, 6, 7, 9 y PPT. Los tipos 5 (DNI) y 8 (PEP) no se prueban. Spec §15 (`spec-sisben.md:389`) pide registros válidos de los tipos 3, 5, 6 y 8.
- **Impacto**: si al CSV de la tabla nueva le faltara la fila 5 u 8, las pruebas no lo detectarían.
- **Corrección**: agregar los casos `DNI_5` y `PEP_8` (`esperado: {codigos: []}`). Es un cambio no sustantivo (§3d-bis).
- **Observación menor**: las `filas_sinteticas` de 234 (`INS:231`) ponen `subtype` = `nivel_max`, pero la tabla real tiene una fila por subgrupo (`CAB` línea 7). No afecta la prueba, porque solo se consulta `account_type`.

### AUD-V5-09 · P3 · Corrida — contenido real de catálogo y rutas locales en el expediente

- **Evidencia**:
  - La pregunta PA-020 (`EXP/estado-ingesta.json:2794`; `EXP/bitacora.md:5891`) parafrasea las filas reales de la 202: código, significado y `file type`. `INV:45` repite una parte.
  - `INV:6` y `INV:12` exponen la estructura de carpetas local del Docker del usuario, y `INV:38` el nombre de una copia de ambiente.
  - Esto contradice la regla del propio inventario (`INV:3-4`: «Ningún código, fila de catálogo ni ruta interna»).
- **Impacto**: bajo. Es la codificación del SISBEN anterior, en buena parte pública del DNP, pero el repositorio es público y la regla de la corrida no lo permite.
- **Corrección**: en `INV`, sustituirlo por «la 202 real usa otra codificación (p. ej. el código 1 no es registro civil)» y por «`<raíz del Docker>/oxygen-<etapa>`». La bitácora es de solo agregar, así que no se reescribe; no repetirlo en eventos nuevos.

### AUD-V5-10 · P3 · Corrida y framework — RV-SIS-01/02 contra los nombres del catálogo real sin cruzar

- **Evidencia**: el cruce HF-167 compara solo códigos (`INV:36-52`, `codigos_comparados`). RV-SIS-01 y RV-SIS-02 comparan `NOM_DPTO` y `NOM_MPIO` con `name` del CSV real usando `Texto.comparable` (`FieldValidators.scala:37-41`), que quita tildes y mayúsculas pero no puntuación.
- **Impacto**: si los nombres del catálogo del bureau difieren de los que escribe el DNP (spec §9.1, por ejemplo en puntuación o en nombres largos), cada registro afectado da `ERR_004`/`ERR_006` (sev. 1) y el FQS puede caer por debajo de 0.90. El SISBEN existente también comparaba nombres (`SIS/.../MunicipalityCode.scala:50`), lo que hace pensar que son compatibles, pero no está probado.
- **Corrección**: antes de la primera corrida, ejecutar en local `prevalidar_archivo.py --lookups <CSV reales>` sobre un archivo real del DNP, sin subir nada al repositorio. En el framework, que HF-167 compare también la columna de nombre cuando el insumo tiene `correspondencia_catalogo`.

### AUD-V5-11 · P3 · Corrida — el runner de bash no carga `validation-lookup.conf`

- **Evidencia**: `RAMA/run_local_test.sh:106-108` pasa a `spark-submit` solo `env.conf`, `validation-application.conf` y `spark.conf`. `run_validation_local.ps1:226-229` también pasa `validation-lookup.conf`.
- **Impacto**: con el script de bash, el registro de lookups de `configs/` (incluida la tabla nueva) no se carga, y el resultado de SISBEN cambia según el runner.
- **Corrección**: que el plan de entrega indique que la prueba en Docker se hace con `run_validation_local.ps1`, o con el script de bash agregando `validation-lookup.conf`.

### AUD-V5-12 · P3 · Corrida — las primeras pruebas Scala de la rama pueden romper el build

- **Evidencia**: la rama no tiene `src/test/` (V6). `RAMA/pom.xml:239-245` compila las pruebas (`testCompile`) aunque `build_validation.sh:11` use `-DskipTests`. Las pruebas generadas usan `scalatestplus-junit` 1.0.0-M2 junto a scalatest 3.2.15 (`pom.xml:31`, `:170-173`), una combinación que la rama nunca ha compilado.
- **Impacto**: un error de compilación en las pruebas rompería el JAR de Validation de todas las fuentes.
- **Corrección**: compilar primero en la rama de trabajo (`feature/sisben_agentico_java17`) antes de integrar. Si falla, entregar las pruebas en un paso aparte.

## 5. Ruta para cerrar

1. AUD-V5-01: registrar las decisiones y AJ-005, y corregir la herramienta.
2. AUD-V5-02: registrar el §3c. Con AUD-V5-01 cerrado, esta auditoría sirve de paso 3.
3. AUD-V5-07 y AUD-V5-08: cambios menores en el insumo (§3d-bis), que se pueden juntar con el punto anterior.
4. Antes de entregar al Docker: AUD-V5-04, y las verificaciones de AUD-V5-06, AUD-V5-10, AUD-V5-11 y AUD-V5-12.
5. Framework: AUD-V5-03, AUD-V5-04 (parte de la entrega) y AUD-V5-10 (cruce de nombres).
