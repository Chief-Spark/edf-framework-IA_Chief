# Changelog

## [1.11.3] — HF-184: nombres de salida estandarizados y campos de identificación publicados (QA de Experian)

Origen: revisión de Arley Montaña (QA de Experian): los campos salían con su nombre original en español y sin la
estandarización de tipo y número de documento que publican RSH y MURIC. Decidido por Francisco el 2026-12-20.

- Validation (estandar-colombia): el evento validado publica `standardizedIdType` y `standardizedIdNumber` con las
  constantes comunes de `common.constants.Constants`. Se calculan una vez en el processor y se pasan al evento, como
  `RSHValidatedEvent`. `subscriberRelation` se arma con esos mismos valores. Las dos claves quedan reservadas en
  `claves_salida`.
- `estandar_colombia.claves_salida` da la clave de salida (inglés, camelCase) de cada campo en la sección de
  config.json. El contrato Validation → Curation (`claves_evento_validado`) usa esas claves, y la columna field name
  del 199 también, como en RSH.
- `entrega/curation/codigos_error.<fuente>.yaml` trae `codigos_error` y `campos_entrada` con las claves de salida, más
  la lista de renombres del layout a la clave.
- edf-curation: `campos_entrada` acepta camelCase. El fixture sintético toma el tipo, el número y la fecha de asOfDate
  de la spec (`homologacion_tipo_documento.campo_origen`, el campo curado con transformación documento y el nuevo
  `parametros.campo_asofdate_etapa_anterior`), en lugar de nombres fijos de SISBEN.
- Ejemplo de SISBEN: los 17 campos comunes con el SISBEN anterior usan los nombres de su sección SISBEN (CCBR
  251223064); los 5 nuevos son personOrder, nationalId, entryDate, personUpdateDate y recordMark. Prueba `test_hf184_*`.

## [1.11.2] — HF-183: identificación estandarizada, rango por tipo y metadata para DOT (QA de Experian, 2026-12-18)

Origen: correo de Julio Morales (QA de Experian) sobre SISBEN IV. Todo es genérico y solo aplica con
`motor.estilo: estandar-colombia`; el motor genérico no cambia.

- `estandar_colombia.identificacion` (obligatoria): campo de tipo y de número, homologación del tipo (tabla, columna
  clave y columna con el tipo de Experian) y tabla de rangos. El validador genera `standardizedIdType`,
  `standardizedIdNumber` (sin espacios, sin ceros a la izquierda, en mayúscula), `idNumberInRange` y
  `subscriberRelation = standardizedIdType_standardizedIdNumber`, armado en Validation. Curation lo copia del evento.
- Regla nueva `rango_por_tipo` (una sobre el campo de número): el número debe estar en el rango de su tipo según el
  7_ID_TYPE_NH (minimum/maximum value, o minimum/maximum value 2). Es error de lookup (XX 02). No aplica si el tipo o
  el número ya tienen error, si viene en ceros, si no es numérico o si el tipo no tiene homologación.
- `estandar_colombia.metadata_dot` (obligatoria): la metadata pasa de `validator/<P>FileMetadata.scala` a
  `event/metadata/<P>MetaData.scala` con la estructura de SISBENMetaData (fileType, subSubscriber, minFrequency,
  additionalInformation con fileDataType, processType, fileSplitInd y subscriberCode, fileTag, fileLoadType). La entrega
  borra el archivo anterior.
- Ejemplo de SISBEN: RV-SIS-06 (SISBVB01502, severidad 1 por confirmar con Experian), fileType, processType y
  fileDataType = "SISBEN" (Julio Morales, 2026-12-18), frecuencia mensual. Prueba `test_hf183_*`.

## [1.11.0] — HF-176 a HF-182: hallazgos de QA de Experian sobre SISBEN IV (estándar de código de Colombia)

Origen: revisión de QA de Experian del paquete de SISBEN IV. El código generado con el motor genérico no sigue el
estándar de las ingestas de Colombia (RSH, MURIC, FNG). Todo es aditivo: sin `motor.estilo: estandar-colombia` la salida
de los generadores no cambia.

### HF-182 · Alineación a la spec 1.0.4 de SISBEN IV (la versión que revisó QA)
- Causa: la corrida e2e-v2 usó la spec 1.0.3 (PA-020 tabla propia, PA-021 lista fija); el código que fue a QA se
  ajustó a mano a la 1.0.4 (oxygen-validation d99f46a, oxygen-curation 5b77f61) y eso no volvió al framework.
- Capacidades genéricas: `hora_opcional` en fechas (Validation y Curation: «fecha HH:mm:ss[.SSS]», se usa solo la
  fecha); `correspondencia_catalogo` con `columnas_nombre_alternas`, `comparacion: divipola` y `nombre_corto`.
- Ejemplo de SISBEN e insumo de Curation alineados a la 1.0.4: PPT = 9 con la 202 (9 -> 6), estado contra el 203,
  municipio con nombre distinto = inconsistencia, fechas con hora, event type 41. Sin tabla nueva.
- Cabeceras reales de 102, 2, 202, 203 y 234 (CSV del Docker, revisados el 2026-12-16). El grupo se valida en `name`
  del 234 (`account_type` es el subgrupo 1-21): `tabla_existente.indices_nuevos` y la operación de entrega
  `hocon_agregar_indice_lookup` agregan el índice al registro existente sin tocar los demás.
- El 203 vigente (S3 de QA) trae todos los estados de la spec, incluido el 69.

### HF-181 · Mensajes del 199 con campo, razón y valor esperado (Experian, Andrés Pérez, 2026-12-16)
- Cada descripción (es y en) dice el nombre del campo, la razón del error (con el nombre del catálogo si es por
  catálogo) y qué debe traer el campo. Para XX 01 a 04 el texto común de la convención queda como prefijo.
- Nombre de archivo, header, registro y aceptación dicen qué se espera (formato, columnas y delimitador en palabras).
- La spec se rechaza si un texto propio (`textos`, `codigos_aceptacion`) no dice qué se espera o lleva «;».
- Steering 05 §4.4, SKILL de edf-validation, esquema y prueba `test_hf181_*`.

### HF-179 · Convención oficial de códigos de Experian (Confluence CCBR 251208659)
- Formato `AAAABBNNNXX` como regla general en el steering 05 §4.4 y en edf-validation, edf-analisis y edf-acceptance.
- `estandar_colombia.prefijo` = AAAA de 4 caracteres, tomado de la spec o la HU de cada ingesta (tabla oficial como
  referencia; nada escrito en el framework). `componentes_nombre_archivo` da el NNN de FN.
- XX por chequeo: 01 tipo de dato, 02 lookup, 03 obligatorio vacío, 04 longitud, con el texto común de la convención;
  los chequeos propios siguen desde 05. Header, registro y aceptación: `000` + consecutivo.
- `estandar_estado` pasa a `confirmado` por defecto (la convención existe). Ejemplo de SISBEN con `SISB` (tabla oficial).
- `MAX_ERRORES_CAMPO` corregido a 29 (FieldError.E_01..E_29 de la rama).
- `fuente.event_type` y `estandar_colombia.event_type` deben coincidir. Ejemplo de SISBEN con event type 41,
  confirmado por Experian.

### HF-180 · El estilo estándar también registra la fuente en el ambiente
- `render_estandar_colombia.py` agrega a `entrega.json` lo que el generador genérico con perfil ya producía y que el
  estilo estándar había dejado fuera: el elemento de `configs/validation-application.conf` (filePattern, processor,
  validate, metrics), los lookups nuevos de `configs/validation-lookup.conf` y el CSV de las tablas nuevas. Sin esto la
  fuente no corre en el Docker aunque el código esté. Verifica que el elemento registre el processor generado.

### HF-176 · Validation: generador del estándar Colombia
- `source-spec.schema.yaml`: `motor.estilo` (`generico` | `estandar-colombia`) y la sección `estandar_colombia`
  (prefijo y su estado, event type y su estado, sección del `config.json`, datos de las filas del 199, textos, códigos
  de aceptación, archivos que reemplaza).
- `scripts/render_estandar_colombia.py`: `<P>Constants.scala`, un validador por campo en `field/`, `<P>DelimitedConfig`,
  `<P>Validator`, processor con `addErrorSeverity`, pruebas por campo, sección del `config.json`, filas del 199 con sus
  21 columnas, plan de códigos nuevo ↔ anterior y `entrega.json` con `eliminar`, `pendientes_externos` y
  `bloquea_entrega_qa`. `render_templates.py` delega en él cuando el estilo es `estandar-colombia`.
- `--catalogo-199`: rechaza un prefijo que usa otra fuente o un código que ya existe en el 199 real.
- Curation: Validation escribe `entrega/curation/codigos_error.<fuente>.yaml` (código nuevo → campo) y el contrato de
  entrada de Curation (HF-162) toma los códigos del plan estándar: el insumo de Curation con `SISBEN_ERR/INC` falla.
- Ejemplo: `assets/examples/sisben/source-spec.sisben.estandar-colombia.yaml` (prefijo provisional `PEND`, event type
  41 propuesto; no se inventan valores pendientes).

### HF-177 · Compuerta previa a QA
- `tools/verificar-estandar-colombia.py`: códigos quemados (E1), severidad en el código (E2), processor sin
  `addErrorSeverity` (E3), sin `<P>Constants.scala` (E4), constantes fuera de él (E5), códigos que no están en el 199
  (E6); avisos sin `field/` (A1), uso de la Capa A genérica (A2) y código completo dentro del archivo de constantes (A3,
  como `RSHVB00607` en `RSHConstants`).

### HF-178 · Entrega a los repos
- `tools/entrega_docker_colombia.py`: `eliminar` (con sha256 y `git rm` en el mismo commit), config
  `json_insertar_seccion` (agrega la sección al final del objeto raíz sin reformatear el resto; sección distinta es
  error) y datos `catalogo_199_filas` (con `-Lookups`, agrega al 199 local solo las filas cuyo `code/text` falta, UTF-8
  sin BOM, con copia previa). `plan.md` muestra los pendientes externos y «No subir a QA todavía» si bloquean.
- Pruebas: `tests/test_regresion_hf176_hf178.py`.

## [1.10.3] — HF-170 a HF-175: hallazgos de framework de las auditorías AJ-005 (SISBEN v2)

Origen: las tres auditorías independientes de la corrida SISBEN v2 tras AJ-005 (Validation, Curation, Synthesis y State
Calculation). Todo es aditivo: sin perfil de rama ni las claves nuevas, la salida de los generadores no cambia (salvo el
texto de `verificar` de Validation con perfil, que ya no nombra perfiles de lookups que no existen).

### HF-170 · Curation: miembros que la rama puede declarar abstractos (AUD-C5-03, P2)
- Con `motor.perfil: colombia-java17`, el processor sobrescribe `readAcceptedEvent` (lanza `UnsupportedOperationException`:
  el motor no lo llama, la lectura va por `curateEvent`) y `curationService` (`(None: Option[Null]).orNull`, la forma del
  processor existente de la rama). Compila tanto si la rama los declara abstractos como si tienen valor por defecto.
- Perfil `edf-curation/assets/perfiles/colombia-java17.yaml`: `import_validated_event` y `sobrescribir_miembros`
  (identificadores).

### HF-171 · Curation: `fragmentos/` es referencia con perfil (AUD-C5-04, P2)
- Con perfil, cada `.conf` de `fragmentos/` empieza con «REFERENCIA (HF-171 …): no integrar desde aquí; integrar con
  entrega/ (HF-163)»; el de lookups deja de nombrar el tercer argumento de CurationApp (en el ambiente es otro inner) y
  nombra el destino real. `MANIFEST.json` gana `fragmentos_referencia`.

### HF-172 · Contenido real de las tablas nuevas para el lookupHome (AUD-V5-04, AUD-C5-06, P2)
- Validation y Curation: `catalogos[].contenido_para_ambiente: {evidencia}` (solo tabla nueva; incompatible con
  `tabla_existente`). Con perfil, el generador escribe `entrega/catalogos/<archivo>` (cabecera + filas) y `entrega.json`
  gana `datos: [{tipo: lookup_csv, tabla, origen, archivo, destino_relativo, evidencia}]`.
- Curation: `catalogos[].filas` opcional (filas completas en el orden de `columnas`). En el catálogo de homologación
  deben coincidir con `homologacion_tipo_documento.tabla` (error si no); el CSV de pruebas y el de entrega salen de ellas.
  Así el CSV es el MISMO que el de Validation.
- `tools/entrega_docker_colombia.py`: junta los `datos` de todas las etapas, los deduplica por archivo (el mismo archivo
  con otro contenido es error: el lookupHome es uno solo), los deja en `<salida>/datos/lookups/`, `plan.md` los lista y
  el PowerShell acepta `-Lookups <carpeta>` para copiarlos ANTES de tocar los repos (sin sobrescribir uno distinto salvo
  con `-Forzar`, que guarda una copia `.antes-<fecha>`); sin `-Lookups` solo avisa.
- Validation: el `verificar` de `entrega.json` nombra las tablas reutilizadas que deben estar en el lookupHome y las
  tablas nuevas que hay que copiar antes (antes hablaba de perfiles de lookups que el Docker no tiene).

### HF-173 · `verificar-claves.py` y las entradas omitidas por existir (AUD-SS5-01, P2)
- Lee `omitidos_por_existir` del `generacion.json` junto al GDD generado y las da por presentes en el cruce HF-132, con
  una NOTA (antes: «NO ESTÁ EN EL GDD» con salida 1 aunque la entrada existiera en el GDD destino).

### HF-174 · La entrega comprueba lo que se omitió al generar (AUD-SS5-02, P2)
- Synthesis con `--gdd-destino`: `generacion.json` guarda `gdd_destino_sha256`; la operación de `entrega.json` lleva
  `requiere_existentes` con las entradas omitidas.
- State Calculation con `where`: la operación del foundation lleva `requiere_existentes: [{name: <bandera>, dataType:
  BOOLEAN}]` (la bandera no la declara la ingesta).
- `tools/hocon_textual.py` (`insertar_campos_json`): si una entrada requerida no existe igual en el destino, error
  «volver a generar contra este destino». Sin esto, un destino sin la bandera daba la sección vacía para todo PIN sin
  aviso.

### HF-175 · Alias y `type` en la entrega del foundation; hash aprobado en el expediente (AUD-SS5-07 P3, AUD-V5-03 P2)
- `insertar_campos_json`: `aliases` (ningún alias nuevo puede ser name o alias existente, ni un name nuevo alias
  existente; sin distinguir mayúsculas) y `comparar_si_existe` (compara `type` solo si está en las dos entradas). La
  entrega de State Calculation los usa.
- `tools/validar-expediente.py` regla 7h: un artefacto `aprobado` con `hash` sha256 y `ruta` a un ARCHIVO que hoy tiene
  otro contenido es hallazgo («re-aprobar o volver a propuesto»). Las carpetas no se comprueban (su hash sigue la receta
  `--hash-de`, que el validador no reproduce); un archivo ausente es aviso.

### No hecho
- AUD-C5-05 (P3): prueba generada de la homologación por el lookup real. Exige un `OxygenLookup` falso con la API del
  JAR, que aquí no se puede verificar; queda para la prueba del lado del fork (runbook, AUD-C9).

### Pruebas
- `tests/test_regresion_hf170_hf175.py` (nuevo).

## [1.10.2] — HF-169: entrega de Acceptance a la rama de Colombia

Origen: piloto SISBEN (2026-12-03). En el Docker de la rama Alpha de Colombia (`feature/colombia_java17`), Acceptance lee `configs-colombia/acceptance-application.conf` (`pipeline.yaml`). Ese archivo tiene la lista `oxygen.stage.acceptance.configs` y NO tiene `fileConditions`, aunque el motor de la rama la soporta (`DatasetAcceptanceConfig.fileConditions`). edf-acceptance solo generaba los bloques para el inner de innersource y `tools/entrega_docker_colombia.py` no cubría la etapa: la ingesta no quedaba cableada en Acceptance. CONFIDENCIALIDAD: solo identificadores (archivo, listas y claves); las pruebas usan un HOCON sintético con la misma forma.

### HF-169 (P1) · Acceptance en la entrega
- edf-acceptance, insumo: clave opcional `motor: {perfil: colombia-java17, evidencia, destino?: {archivo, despues_de}}` (`destino.archivo` por defecto `configs-colombia/acceptance-application.conf`). Con `motor`, el generador escribe `entrega/acceptance-configs.<fuente>.elemento.conf`, un `entrega/acceptance-fileConditions.<name>.elemento.conf` por condición (sin el envoltorio `oxygen{stage{acceptance{...}}}`) y `entrega/entrega.json` (edf-entrega/1, repo `oxygen-acceptance`): copia de las pruebas `src/test/...`, `hocon_insertar_elemento` en `configs` (clave `filePattern`) y en `fileConditions` (clave `name`, `unico: [reasonCode]`, `crear_si_falta: oxygen.stage.acceptance`). Errores nuevos con `motor`: `severidades.habilitado: true` (la entrega no registra el lookup de ACC-TPL-03) y `name`/`reasonCode` repetidos. Sin `motor` la salida es la misma, byte a byte.
- `tools/hocon_textual.py`, `insertar_elemento_hocon`:
  - `crear_si_falta` (ruta `a.b.c`, admite claves con punto): si la lista no existe, la crea al final de ese objeto con la sangría de sus hijos; error claro si el objeto no existe o si su llave de cierre no está sola en su línea.
  - `unico`: claves que no pueden repetirse en OTRO elemento de la lista (el `reasonCode` de una condición global).
  - Corrección: al REEMPLAZAR un elemento (re-entrega), los comentarios de cabecera del bloque que ya estaban justo antes del elemento se reemplazan con él. Antes, cada re-entrega sumaba una copia del comentario, también en Validation y Curation.
- `tools/entrega_docker_colombia.py`: etapa `acceptance` (orden validation, acceptance, curation, synthesis, statecalc); pasa `crear_si_falta` y `unico`; los `verificar` de cada `entrega.json` salen en `plan.json`, `plan.md` («Verificar antes de aplicar») y en el plan del PowerShell (`VERIFICAR:`).
- edf-analisis SKILL: el bloque `motor` también en el insumo de Acceptance.
- Pruebas: `tests/test_regresion_hf169.py` (18): creación de `fileConditions` sin tocar lo ajeno (LF/CRLF, BOM), segunda condición e idempotencia, `reasonCode` repetido, ruta inexistente, claves con punto, llave de cierre compartida, generador con y sin `motor`, aplicación al HOCON sintético, entrega completa con la herramienta, re-entrega sin comentario duplicado.

## [1.10.1] — HF-167 y HF-168: catálogos contra el CSV real y regla `prefijo_de_codigo`

Origen: piloto SISBEN, decisiones humanas reales del usuario (2026-12-03, PA-020 y PA-021 de la corrida). La spec 1.0.3 §9 declaraba columnas que los catálogos reales del ambiente no tienen (`cod_dpto`, `cod_sisben`...; las reales son `name`, `code/text`, `type id homologated`...). Además, dos tablas reales usan otra codificación que la spec: mismo código con otro significado y códigos que la tabla no tiene. La etapa 0 solo verificaba que el nombre de la tabla estuviera registrado. Decisiones: la tabla de tipo de documento pasa a una **tabla propia** de la fuente, con la forma de la existente (la otra fuente la consulta solo por `code/text`, y agregar filas cambiaría lo que lee); estado y marca se validan solo con el dominio de la spec. CONFIDENCIALIDAD: al framework solo llegan nombres de columna; ninguna fila de un catálogo real. Sin las claves nuevas, la salida de los generadores no cambia, salvo el aviso HF-167 cuando una `tabla_existente` no declara `cabecera_real`.

### HF-167 (P1) · Catálogos cruzados contra el CSV real
- edf-validation y edf-curation, `catalogos[]`:
  - `tabla_existente.cabecera_real: [..]` es la cabecera literal del CSV real, en orden. Exige que `columnas == cabecera_real` y que toda columna consultada exista en ella. En Validation, las consultadas son `keys`, `campos[].catalogo.columna`, `columna_clave` y `columna_nombre`. En Curation, `claves`, `columna_clave` y `columna_valor` de la homologación y `campos_curados[].catalogo.columna`. Sin `cabecera_real`, aviso.
  - `cabecera_de: {tabla, evidencia, cabecera_real}` declara una tabla **nueva** con la forma de una existente (p. ej. una tabla propia de la fuente).
  - `nombre_pm: true` marca un nombre de tabla provisional, que lo fija el dueño de los catálogos. Sale en `catalogos_nombre_pm` de `manifest.json` / `MANIFEST.json` y de `entrega.json` [PM], con aviso. Las dos claves son incompatibles con `tabla_existente`.
- edf-curation: los nombres de columna de la homologación se escriben en `CurationSpec.scala` como literal escapado. Admiten espacios y `/` (`code/text`, `type id homologated`). En Validation (`CatalogoRef`, el CSV y los `keys[].index` del lookup) ya se escribían entre comillas; ahora hay prueba.
- edf-analisis, etapa 0 (SKILL.md paso 5, `inventario-rama-integracion.yaml.tpl`): cada catálogo registrado lleva `cabecera_real`, `evidencia_cabecera` y `codigos_comparados` (`igual` | `difiere` | `no_verificado`: cruce de los códigos de la spec contra el contenido real, sin copiar filas). Si difieren, lleva `pregunta` y `decision` (`tabla_propia` | `solo_dominio` | `reutilizar` | `agregar_filas`), además de `otras_fuentes_llave_parcial`.
- Reglas nuevas:
  - Nunca agregar filas a un catálogo compartido que otra fuente consulta por una llave parcial. El lookup devuelve todas las coincidencias, el código toma la primera y la otra fuente empieza a aceptar códigos ajenos.
  - Si la spec declara columnas que el CSV no tiene, el insumo usa las reales y declara la desviación.
- `tools/verificar-inventario-integracion.py`:
  - **Forma.** `codigos_comparados` es obligatorio. Con `igual` o `difiere` también lo son la cabecera y su evidencia. Con `difiere`, la pregunta y la decisión. `agregar_filas` con llave parcial es hallazgo.
  - **Coherencia con los insumos.** La `cabecera_real` del insumo debe ser igual a la del inventario. Con `tabla_propia`, el insumo no reutiliza la tabla y declara una nueva con `cabecera_de` igual a esa tabla. Con `solo_dominio`, el insumo no la consulta.

### HF-168 (P2) · Regla entre campos `prefijo_de_codigo` (edf-validation)
- `{id, tipo: prefijo_de_codigo, campo_codigo, longitud_codigo, campo_prefijo, longitud_prefijo, codigo, severidad, supuestos?}`. Sirve cuando el catálogo real no tiene la columna del prefijo: p. ej. el departamento son los 2 primeros dígitos del municipio DIVIPOLA de 5, como lo resuelve la implementación existente de la rama.
- Semántica:
  - Si un campo tiene error o está vacío, la regla no aplica.
  - Si no, rellena con ceros a la izquierda (sin espacios extremos) el código a `longitud_codigo` y el prefijo a `longitud_prefijo`.
  - Si el inicio del código no es el prefijo, el error va en `campo_prefijo` con causa `PREFIJO`.
- Implementación:
  - Esquema y `check_references`: campos existentes, `longitud_prefijo <= longitud_codigo` y campos distintos.
  - `render_regla` (`PrefijoDeCodigo` en la spec Scala de la fuente).
  - Capa A: `FieldSpec.scala.tpl` (case class), `FieldValidators.scala.tpl` (`Causa.Prefijo` y aplicación) y `FieldValidatorsSpec.scala.tpl` (prueba).
  - El validador Python de referencia que calcula los esperados del fixture (`prevalidar_archivo.py`).
  - `docs/codigos-error-*.csv`.
- El ejemplo SISBEN de la skill se regeneró: solo cambian las tres clases de la Capa A y sus sha256 en `manifest.json`.

### Pruebas
- Nuevo `tests/test_regresion_hf167_hf168.py`, todo sintético; solo usa la forma de las cabeceras.
- `test_regresion_hf160_hf166.py`: el inventario de prueba declara `codigos_comparados: no_verificado`.

## [1.10.0] — HF-160 a HF-166: integración con la rama de Colombia (perfil de motor, catálogos reutilizados, contrato V→C, destino real, nombres comunes, inventario y entrega)

Decisiones humanas reales del usuario (2026-12-03, piloto SISBEN): (1) la verdad del piloto es la HU/spec 1.0.3 (las reglas no cambian; la rama `feature/colombia_java17` aporta convenciones de integración); (2) el código generado va en un paquete propio (`sisbeniv`, clases `SisbenIv*`) para convivir con el SISBEN existente de la rama (mismo FQCN `SISBENValidationProcessor`; en Windows `SisbenCurationProcessor` y `SISBENCurationProcessor` chocan); (3) los catálogos ya registrados en la rama se reutilizan con sus columnas llave reales. Evidencia: los tres informes de comparación de la corrida SISBEN v2 contra la rama y el Docker local del usuario. CONFIDENCIALIDAD: de la rama solo se trajeron identificadores (FQCN de paquetes y clases base, nombres de miembros, claves y archivos de configuración, nombres de tabla y columnas llave), en `assets/perfiles/colombia-java17.yaml` de cada skill; ningún cuerpo de método. Todas las pruebas usan datos sintéticos. Sin las claves nuevas, la salida de todos los generadores es la de siempre, salvo el aviso HF-164 en el `MANIFEST.json` de Curation.

### HF-160 · Perfil de motor `colombia-java17` (Validation y Curation)
- Clave nueva `motor` en el source-spec: `perfil` (`generico` | `colombia-java17`), `evidencia`, `paquete`, `prefijo_clases`, `event_type_constante`, `inventario` (y en Curation `utilidades_compartidas`). Con el perfil, `paquete` y `prefijo_clases` son obligatorios y no pueden caer en un paquete que ya existe en la rama.
- edf-validation: los 4 imports de la rama (`domain.internal.processors.ProcessorContext`, `validation.ValidationContext`, `validation.{ValidatedEvent, ValidatedEventValueObject, ValidationProcessor}`, `validator.internal.{ObjectError, ValidationData, ValidationError, ValidationResult, ValidationSuccess}`), `ObjectError` posicional (marca de duplicado de 4 argumentos, errores de 5) y `outputEventType = Constants.EVENT_TYPE.<NOMBRE>` (`validation.util.constants`). Plantillas parametrizadas (`bloque_imports_framework`, `import_validated_event`, `marca_duplicado_scala`, `a_object_error_scala`, `output_event_type_scala`, `comentario_motor`).
- edf-curation: `curation.domain.CuratedEvent` en el processor y el evento curado, `domain.internal.Payload`, constante `Constants.EVENT_TYPE.<NOMBRE>` (`curation.common.util.constants`), processor en `paquetes.processor` (convención de la rama: bajo `curation.extension.processor`; ruta `rutas_destino.raiz_processor`) y eventos bajo `curation.common.event`; las rutas deben corresponder a los paquetes. `utilidades_compartidas` declara, para cada transformación `nombre` / `documento`, si se reutiliza `ColombiaCurator` de la rama. Para SISBEN la spec 1.0.3 exige otra regla (§10.2 normalización propia; §10.1 y HU R-18 documento sin truncar): `no_reutilizar` con el motivo; `reutilizar` no lo genera 1.10.0 (queda manual).
- El código se aísla con `motor.paquete` / `motor.prefijo_clases` (spec efectiva: las clases, las carpetas de recursos de prueba y los nombres de fragmento usan el prefijo).

### HF-161 · Catálogos reutilizados
- `catalogos[].tabla_existente` `{archivo_registro, indices, evidencia, columnas_pm}` en Validation y Curation: la tabla no se registra otra vez y solo se consulta por índices reales; si todas se reutilizan, no se escribe el archivo de lookups (las marcas de su plantilla no se exigen en `supuestos_resueltos`). `manifest.json` / `MANIFEST.json` listan `catalogos_reutilizados` (con las columnas [PM]).
- `--lookups-destino <archivo>` en los dos generadores: cruza contra el archivo de lookups real (lector textual que ignora comentarios). Una tabla_existente ausente o con un índice que no existe es error; una tabla nueva que ya está registrada también (pisaría la definición, HF-54).
- Con el perfil, una tabla nueva lleva el `processor` de lookups de la rama (`validation.util.CSVLookupProcessor` / `curation.common.util.CSVLookupProcessor`). El CSV sintético de homologación de Curation respeta el orden real de columnas.

### HF-162 · Contrato Validation → Curation derivado
- edf-validation expone `claves_evento_validado(spec)`: las claves que publica `validatedRecordJson` (`comoMapa`).
- edf-curation: `contrato_entrada: {generador: edf-validation, source_spec: <ruta>}` carga el generador de Validation y exige que `campos_entrada` (mismo orden), las claves del fixture y los códigos de error coincidan; C-CUR-07 queda RESUELTO con esa fuente y `MANIFEST.json` lleva `contrato_entrada`.
- `tools/verificar-claves.py` cruza los dos insumos: «X CONTRATO V->C» si Curation declara el contrato; aviso si no.

### HF-163 · Configuración en el destino real (carpeta `entrega/` y `entrega.json`)
- Validation (perfil): elemento para `oxygen.stage.validation.configs` de `configs/validation-application.conf` (después de MURIC) y un elemento por tabla nueva para `configs/validation-lookup.conf`.
- Curation (perfil): elementos de `configs` (después de `MuricCurationProcessor`) y `lookups` en `configs-colombia/curation-common-application-inner.conf`.
- Synthesis (`motor.perfil` + `motor.gdd_destino {archivo, domain}` en el insumo): `domain` del GDD destino (p. ej. `creditBureau`), listas como `Complex` (`verificar-claves.py` acepta String o Complex para el campo de advertencias), `--gdd-destino` omite las entradas que ya existen iguales (`generacion.json` `omitidos_por_existir`; choque de tipo o de handler, o solo mayúsculas, es error) y `entrega.json` hacia `configs-colombia/colombia-domain-dictionary-inner.json`. El `handler` LFP sigue explícito (AJ-003).
- State Calculation (`motor` en el insumo): `entrega.json` que inserta las entradas en `configs-colombia/statecalcAlpha-js-foundation-stage.json`, copia el aggregate a `configs-colombia/` y lo registra en `calculationConfigurations` después de `statecalc-aggregate-muric.json`.
- Toda inserción HOCON reemplaza el elemento con el mismo `filePattern` / `tableName` si ya existe (el motor indexa por esa clave). Nuevo módulo `tools/hocon_textual.py` (edición textual: respeta comentarios, cadenas, CRLF y BOM; no reformatea el archivo ajeno).

### HF-164 · Nombres comunes de Colombia
- Nueva lista `edf-analisis/assets/nombres-comunes-colombia.yaml`: `compartidos` (`standardizedId*`, `counterpartyIdType`, `counterpartyIdNumber`, `businessLineCode`, `subscriberBlockStatus`, `blockReason`, `fullName`, `fullNameid`, `cutoffDate`, `eventReceivedDate`...), `nombres_no_colombia` (`currentPartyType` → `counterpartyIdType`, `currentPartyIdNumber` → `counterpartyIdNumber`, `subscriberBlockReason` → `blockReason`, con la diferencia de significado) y `prefijos_compartidos`.
- edf-curation: HF-119 usa la lista (ya no trae `currentParty`) y `avisos_nombres_colombia` da ADVERTENCIA HF-164 (MANIFEST y consola); `nombres_comunes.desviaciones[] {nombre, cita}` la convierte en NOTA y se escala al PO. `verificar-claves.py` avisa igual.

### HF-165 · Etapa 0: inventario de la rama de integración
- Plantilla `edf-analisis/assets/templates/inventario-rama-integracion.yaml.tpl` (implementación existente y decisión, clases base, catálogos registrados con índices, archivos de configuración por etapa, runtime de las seis etapas, nombres compartidos) y paso 5 de la etapa 0 en SKILL.md.
- `tools/verificar-inventario-integracion.py --expediente <exp>`: obligatorio si un insumo declara `motor.perfil: colombia-java17`; forma completa y coherencia con los insumos (paquete y prefijo, `tabla_existente` dentro de los catálogos registrados, convivencia ⇒ `motor.paquete`).
- Plantillas de insumo de Synthesis y State Calculation con el bloque `motor`.

### HF-166 · Herramienta de entrega `tools/entrega_docker_colombia.py`
- Lee los `entrega.json` del expediente y la raíz de PoryectoDocker (`oxygen-<etapa>/oxygen-<etapa>`) o una carpeta de repos de Bitbucket (`oxygen-<etapa>`), SOLO lectura. Escribe en `--salida`: `archivos/<repo>/<ruta>` (código y configuración final con la inserción textual), `plan.json`, `plan.md` y `entregar-<fuente>.ps1` (UTF-8 con BOM).
- El script PowerShell verifica en todos los repos antes de tocar ninguno: rama `feature/sisben_agentico_java17` (`--rama`), que `origin/feature/colombia_java17` (`--rama-base`) exista y sea ancestro de HEAD, árbol limpio, sha256 de cada archivo del repo igual al que vio la herramienta e integridad de la entrega. Muestra el plan; `-Simular` termina ahí; si no, pide confirmación (`-SinConfirmar`), anota el commit previo en `rollback-<fecha>.txt`, copia, hace un commit por repo y **no** hace push. Si falla a mitad, deshace los repos tocados (`git reset --hard` al commit previo y borra los archivos creados). `-Fetch` opcional.
- Rechaza `--salida` dentro de los repos, una carpeta de salida ajena no vacía y un destino que en Windows chocaría solo por mayúsculas.

### Pruebas
- Nuevo `tests/test_regresion_hf160_hf166.py` (31 pruebas; todo sintético: ejemplos de las skills, fixtures de evals y un árbol PoryectoDocker mínimo inventado).
- Ajustes: `edf-curation` `test_correcciones_1922.py` y `test_render_templates.py` (aviso HF-164 y lista HF-119 sin `currentParty`); ejemplo `edf-curation/assets/examples/sisben/generated/MANIFEST.json` regenerado (solo cambian las advertencias); `test_regresion_hf154.py` normaliza el sha256 del generador de Synthesis en la cabecera de la corrida (el generador cambió). `test_regresion_hf159.py` ya no fija la versión exacta (exige la entrada 1.9.28 y una VERSION igual o posterior).

## [1.9.28] — HF-159: observaciones de las auditorías §3c (orden sin `plugin`, mayúsculas, `fieldType` del GDD generado, bandera en HF-119)

HF-159 (P3) agrupa las observaciones de framework de las auditorías §3c de Curation, Synthesis y State Calculation de la corrida SISBEN v2. Acompaña la decisión humana del usuario AJ-004 (AUD-SC3C-01), 2026-12-03: la sección de State Calculation de SISBEN va **sin** `plugin.recentBy` y el orden queda el del motor por defecto (`asOfPeriod`, `MostRecentValue.scala:17`, `:29`), como el aggregate del equipo. Todos los datos de las pruebas son sintéticos.

### State Calculation
- `campo_recent_by` es **opcional con `where`** en la plantilla del insumo, el generador y el verificador. Sin él y sin `valor_resultante.plugin.recentBy` no se escribe `plugin` y el orden es `asOfPeriod`. El motor pone `asOfPeriod` en todo registro (`FoundationStateCalculator.scala:50`): sin NPE ni deserialización de `plugin` que probar. Es la forma recomendada. Si solo viene `campo_recent_by`, el generador construye el `plugin`; si vienen los dos y difieren, error. Con `--insumo`, el verificador da hallazgo si el `plugin.recentBy` de la sección no es el `campo_recent_by` declarado. Los avisos explican el riesgo de `plugin.recentBy` sin `defaultValue`: un registro que pasa el `where` sin el campo (el registro vacío de último recurso de Curation, otra fuente con la bandera) lanza NPE (`MostRecentValue.scala:22`) y tumba la etapa compartida.
- AUD-SC3C-09: `render_statecalc_colombia.py` y `verificar-artefactos-etapa.py statecalc` cruzan los `name` y alias de la ingesta con el foundation compartido también **sin distinguir mayúsculas**. Decisión: un choque solo por mayúsculas es **aviso N4**, no hallazgo. El motor distingue mayúsculas (`CalculationUtils.scala:44`; el registro es un mapa por nombre exacto), así que en State Calculation no se pisan. Un consumidor que no las distinga (Spark SQL con `caseSensitive = false`, Hydration, Data Provisioning) sí puede confundirlos, por eso se escala. `[PM]` (AUD-DELTA-03): con la funcionalidad `STATECALC_OUTPUT_FOUNDATION` activa, State Calculation escribe el foundation con Spark (`StateCalcIOUtils.scala:100-103`, `:144-157`); con `caseSensitive = false` esa escritura podría fallar por columnas que solo difieren en mayúsculas. El aviso lo dice. Bloquear sería más estricto que el propio motor, que admite los dos nombres. En `generacion.json` el aviso no lleva el nombre del compartido (HF-158); la consola sí.
- El hallazgo de una bandera inexistente dice qué sale de verdad: `null` sin `groupBy` y la lista vacía `[]` con `groupBy` (`QueryFunctions.scala:61`; `CalculationStateCalculator.scala:130-142`). Si hay un nombre que solo difiere en mayúsculas, lo nombra.
- SKILL.md y `references/modo-colombia.md` §3-bis: orden por defecto `asOfPeriod`, `plugin.recentBy` opcional y el aviso de mayúsculas. En edf-analisis, la plantilla `yaml-skill-statecalc.yaml.tpl` (`campo_recent_by` opcional con `where`; `orden` documental) y `logica-statecalc.md`.

### Synthesis
- AUD-SYN3C-05: `verificar-claves.py` cruza el `fieldType` de cada entrada del GDD **generado** (ART-061) con el `tipo_salida` de Curation, no solo el del insumo. Distinto es «X FIELDTYPE GDD» (salida 1). El mensaje de `"version": 2` dice qué pasaría: los tipos quedarían `String` (`DomainDictionaryV2.java:51`) o Jackson fallaría por la propiedad desconocida `[PM]`. Lo mismo en SKILL.md y `diccionarios-oxygen-synthesis.md`.

### Curation
- AUD-CUR3C-03: sin `--dictionary-compartido`, la advertencia HF-119 del MANIFEST incluye **siempre** la bandera de fuente (`parametros.bandera_fuente`) como nombre común del ambiente compartido. Con `--dictionary-compartido` manda el cruce real. El ejemplo SISBEN de la skill no declara bandera y no cambia.
- AUD-CUR3C-05: el Spec de la fuente (`SourceProcessorSpec.scala.tpl`) comprueba que el registro ilegible también publica la bandera con `true` (hueco `bandera_fuente_assert_ilegible_scala`, vacío sin bandera: la salida sin bandera no cambia).

### Pruebas
- Nuevo `tests/test_regresion_hf159.py`. `test_regresion_hf155_hf157.py` ya no fija la versión exacta: exige la entrada 1.9.27 del CHANGELOG y una VERSION igual o posterior.

## [1.9.27] — HF-155 a HF-157: `where` según el ambiente, archivos de State Calculation del equipo y bandera de fuente

Decisiones humanas reales del usuario (AJ-004). Su ambiente de State Calculation **sí ejecuta `where`**: un aggregate del equipo corre con un `where` sobre una bandera de la fuente. Eso contradice la premisa de HF-88 («JDK 17 sin Nashorn») para ese ambiente. El usuario también fijó la forma y el nombre de los archivos que entrega la ingesta y cómo se separa por fuente. Los archivos reales del ambiente se consultaron solo como referencia y no se copian al repositorio: las pruebas usan un foundation compartido inventado.

### State Calculation
- HF-155 (P1): `where` según el ambiente. La regla de HF-88 queda como regla por defecto. Si el insumo declara `ambiente.soporta_where: true` con `ambiente.evidencia` (cita `[C]` de la decisión humana), se admite un solo `where` por sección, con la forma exacta `return (field.containsKey('<bandera>') && field.<bandera>)`. `<bandera>` es BOOLEAN y existe en el foundation compartido (`--foundation-compartido`) o en el de la ingesta, y es la `modo_colombia.separacion_por_fuente.bandera_fuente` del insumo. Con ese `where` no se exige `recentBy` con `defaultValue` ni la excepción HF-130 (siguen valiendo sin `where`). El `groupBy` plano va por los campos que pide el insumo, que también van en `select`. El orden es `plugin.recentBy` sobre un campo LONG o INTEGER de la fuente, sin `defaultValue`. Sin la declaración, un `where` sigue siendo hallazgo.
- `CALCULATED` sigue prohibido también con `soporta_where`. Decisión: el framework no genera JavaScript de transformación; un renombre es un DERIVED con `aliases` y una transformación es una decisión pendiente. `ambiente.soporta_calculated` es informativo.
- HF-156 (P2): `render_statecalc_colombia.py` escribe `statecalc-foundation-<fuente>.json` y `statecalc-aggregate-<fuente>.json` (fuente en minúsculas: `modo_colombia.fuente` o `documento.ingesta`), más `generacion.json`.
  - Foundation (ART-071): `domain` = `modo_colombia.foundation_compartido.domain`; entradas `name, description, dataType, aliases` en ese orden, con `dataType` siempre escrito. `defaultValue` solo sin `where`. Con `foundation_compartido` declarado, `description` es obligatoria.
  - Aggregate (ART-072): raíz solo `calculations` (sin `domain`). Sección `name, description, type, select, groupBy?, where?, plugin?`. `enabled` y `transient` no se escriben cuando valen el defecto (`true` y `false`, `CalculationSection.java:33`, `:35`).
  - Opción `--foundation-compartido <ruta>`: cruza nombres y alias. Un `name` que ya existe ahí con el mismo `dataType` (p. ej. la bandera) no se re-declara: se omite con aviso. Con otro `dataType`, o con un alias que ya existe, falla (N4). Avisa las entradas del compartido con la clave `datatype` en minúscula (el motor las lee STRING).
  - Compatibilidad: sin `where` el contenido es el de siempre (separación por `recentBy` con `defaultValue`, HF-130). Cambian para todos los casos los nombres y la forma. Decisión: unificar con la convención del equipo, porque es el destino de los archivos. La prueba de la corrida SISBEN v2 compara el contenido con la normalización.
- Plantillas: la entrada del foundation es `name, description, dataType, aliases, defaultValue, nullable`; la Opción A de la sección incluye `where` (comentado, solo HF-155).
- SKILL.md, `references/modo-colombia.md` (nuevo §3-bis y forma de los archivos en §4), `esquema-foundation-calculation.md` y `convenciones-oxygen-statecalc.md` §6.1 explican la regla y la forma.
- Evals 1.4.0: EVAL-SC-11 y EVAL-SC-14 valen sin la declaración; EVAL-SC-15 cubre el caso con `where`. Fixtures sintéticos nuevos: `yaml-skill-statecalc-where-sintetico.yaml` y `foundation-compartido-sintetico.json` (bandera `isFUENTEX`).

### Curation y Synthesis
- HF-157 (P2): el source-spec admite `parametros.bandera_fuente: <nombre>`. El processor generado la publica con `true` en cada evento curado, también en el registro vacío de último recurso, justo antes del campo de advertencias. Entra en `ClavesPublicadas`, en la salida esperada del fixture y en el fragmento del domain dictionary. No puede ser un campo curado ni el campo de advertencias. Sin la clave la salida no cambia; el ejemplo SISBEN se regeneró solo por el comentario nuevo de `CuratedEvent.scala`.
- Synthesis: el mapeo `tipo_salida` → `fieldType` suma `booleano` → `Boolean`. La bandera va en el GDD como `{"name": "<bandera>", "fieldType": "Boolean", "handler": "LFP"}`.

### Análisis y orquestador
- La plantilla `yaml-skill-statecalc.yaml.tpl` trae el bloque `ambiente` (`soporta_where`, `evidencia`, `soporta_calculated`), `modo_colombia.fuente`, `modo_colombia.foundation_compartido` (`domain`, `referencia`) y `separacion_por_fuente.mecanismo` y `bandera_fuente`. `campos_a_generar` lleva `description`; `valor_resultante` lleva `where` y `plugin`.
- `yaml-skill-synthesis.yaml.tpl`, `logica-synthesis.md`, `logica-statecalc.md` y los SKILL.md de análisis, Synthesis y Curation documentan la bandera y el tipo `Boolean`.
- Contrato 04, semilla y steering 02 y 07: la excepción HF-155 y los nombres de HF-156.

### Herramientas
- `verificar-artefactos-etapa.py statecalc`: lee `ambiente` y `bandera_fuente` de `--insumo`. Nueva opción `--foundation-compartido`: sus nombres y alias cuentan como existentes y como campos del registro. Da hallazgo por un `where` con otra forma, una bandera inexistente o no BOOLEAN, una bandera distinta de la del insumo, un `name` de sección que no sirve de sufijo JavaScript, un campo de `groupBy` fuera de `select` o un `recentBy` no numérico. `field.containsKey(...)` ya no cuenta como lectura de campo. La bandera de Curation cuenta como clave publicada.
- `verificar-claves.py`: la bandera de Curation es una clave publicada de tipo `booleano`. La bandera que usa State Calculation (la del insumo o la del `where`) debe ser la de Curation; si no, sale «X BANDERA» (salida 1). Si State Calculation la usa, el cruce HF-132 exige que esté en el GDD. Si Curation la declara y el GDD no la trae, sale un aviso.

### Pruebas
- Nuevo `tests/test_regresion_hf155_hf157.py`: `where` admitido solo con `soporta_where`, forma exacta, bandera inexistente o no BOOLEAN, nombres de archivo, aggregate sin `domain`, foundation con `description` y `dataType`, no re-declarar un nombre del compartido, Curation emite la bandera, GDD con `Boolean` y el cruce de `verificar-claves.py`. Todo con datos sintéticos.
- Se ajustaron `test_regresion_hf136_hf150.py` (orden de las plantillas, nombres y comparación normalizada con la corrida), `test_regresion_hf154.py` (mapeo con `booleano`) y `test_regresion_e2e_statecalc.py` (evals 1.4.0). Las pruebas que exigen «sin `where`» siguen cubriendo el caso sin declaración.

### HF-158 · sin datos internos del ambiente en lo que va al repositorio
- `generacion.json` de State Calculation ya no copia los nombres de las entradas del foundation compartido que traen `datatype` en minúscula. Solo da el número.
- Los nombres se muestran en la consola. El foundation compartido es configuración interna del ambiente y el repositorio puede ser público.

## [1.9.26] — HF-154: el GDD de Synthesis con el formato del diccionario del motor del equipo

Decisión humana real del usuario (AJ-003 de la corrida SISBEN v2). Cada entrada de `fields[]` del GDD (`domaindictionary.json`, ART-061) es exactamente `{ "name": "...", "fieldType": "Int", "handler": "LFP" }`, en ese orden y sin `description`. Cambia la regla «LFP = ausencia de la clave `handler`»: el handler va siempre escrito, también LFP. `"handler": null` sigue prohibido (HF-78).

El GDD pasa de `"version": 2` a `"version": 1` (decisión del orquestador sobre AJ-003). Esa forma es la de `DictionaryFieldV1` (`DomainDictionaryV1.java:44-51`). El motor elige el lector por `"version"` (`DomainDictionaryInternal.scala:90-96`) y `DictionaryFieldV2` no tiene `fieldType` (`DomainDictionaryV2.java:46-56`): con la versión 2 el tipo se perdería. El diccionario del motor del equipo también es versión 1. El aviso de deprecación de la versión 1 (`:94`) es aceptado.

### Synthesis
- HF-154 (P2): la plantilla `domaindictionary.json.template` tiene `"version": 1` y la entrada `name`, `fieldType`, `handler`.
- `render_synthesis_colombia.py` toma la versión de la plantilla y falla si no es 1. Escribe las tres claves siempre. Falla con un mensaje claro si falta el handler o es null, si no está en EUC, LAP o LFP (`DomainDictionaryInternal.scala:36-38`), si falta `fieldType` o no es un tipo del motor (`String`, `Int`, `Integer`, `Long`, `Double`, `Boolean`, `Complex`, `Period`; `:56-63`), o si la entrada trae `description`.
- SKILL.md y references (`diccionarios-oxygen-synthesis.md`, `decisiones-pendientes.md` §3) explican la forma nueva y la versión 1, con las claves de `DictionaryFieldV1`; la tabla de la versión 2 queda como referencia. `fieldType` lo lee el lector de la versión 1 (`DomainDictionaryV1.java:49`) y solo lo usa el DSL de consistencia (`ASTUtil.scala:561`).
- Evals 1.3.0: EVAL-SYN-04 espera `"version": 1`, `"handler": "LFP"` explícito y `fieldType`. Se ajustaron el fixture Jurad y `verificar-artefacto.ps1`, que ahora da FAIL si la versión no es 1.

### Análisis (insumo de Synthesis)
- La plantilla `yaml-skill-synthesis.yaml.tpl` pide en `campos_a_generar` `name`, `fieldType` y `handler` (nunca null), y la cita del tipo en `fuente_fieldType`.
- `fieldType` sale del `tipo_salida` de Curation: texto → String, entero → Int, largo → Long. La lista de advertencias va como String `[P]`, porque el motor no tiene tipo lista. Otro `tipo_salida` es una pregunta abierta, no se elige.
- Se actualizaron `references/logica-synthesis.md` §5.1 (raíz con versión 1 y lector por versión), el SKILL.md y el ejemplo histórico de SISBEN (anotado `[S]`, no se rehace).

### Herramientas
- `verificar-artefactos-etapa.py synthesis`: cada entrada lleva `handler` en EUC, LAP o LFP y `fieldType` del motor, sin `description` y en el orden name, fieldType, handler. Un GDD con `fieldType` y `"version": 2` es hallazgo. En la versión 1 da hallazgo por las claves que `DictionaryFieldV1` no lee.
- `verificar-claves.py`: cruza el `fieldType` de `campos_a_generar` con el `tipo_salida` de Curation. Un tipo distinto, un `tipo_salida` sin mapeo o un handler fuera del motor sale «X FIELDTYPE» o «X HANDLER» (salida 1). La forma vieja (sin `fieldType`, handler null o con `description`) es aviso. Si el GDD generado (ART-061) lleva `fieldType` y no declara `"version": 1`, sale «X VERSION GDD» (salida 1).

### Orquestador y Curation
- El contrato 04, el prompt 00 y la semilla nombran ART-061 con `name`, `fieldType` y `handler` explícito; el contrato 04 y la semilla, con versión 1.
- `edf-curation` (C-CUR-06, `dsl-config-reference.md`): el fragmento `colombia-domain-dictionary-inner` no cambia; sus entradas `name` + `description` también son válidas en la versión 1. Si Curation y Synthesis traen el mismo `name`, gana la entrada de Synthesis.

### Pruebas
- Nuevo `tests/test_regresion_hf154.py`. Prueba la forma del GDD (versión 1) con el insumo de ejemplo y con el de la corrida, y los controles negativos: handler null o «XYZ», `fieldType` «Lista», `description` y versión 2 con `fieldType` (en el generador y en los dos verificadores).
- Se ajustaron las pruebas que daban por hecha la regla vieja (`test_verificar_artefactos_etapa.py`, `test_verificar_claves.py`, `test_regresion_hf124_hf135.py`, `test_regresion_hf136_hf150.py`, `test_regresion_e2e_synthesis.py`, `test_lote_final_framework.py`).

## [1.9.25] — HF-153: llamadas al logger que no compilan en Scala

Lo encontró la primera compilación real, en el ambiente de Experian, del código que genera la corrida SISBEN v2.

### Curation y Validation (plantillas)
- HF-153 (P1): `CurationProcessor.scala.tpl` llamaba al logger de SLF4J con marcadores `{}` y dos argumentos, por ejemplo `logger.warn("... {} ... {}", a, b)`. Desde Scala esa llamada es ambigua entre `warn(String, Object, Object)` y `warn(String, Object...)`, y la compilación falla con «ambiguous reference to overloaded definition». Las plantillas pasan a interpolación (`s"..."`), como el resto del motor.
- `ValidationProcessor.scala.tpl` usaba un solo argumento, que no es ambiguo. Igual se pasa a interpolación por consistencia.
- Se regeneraron los ejemplos de las dos skills.

### Pruebas
- `tests/test_regresion_hf153.py` (nuevo): ninguna plantilla `.scala.tpl` ni ningún ejemplo ni propuesta Scala llama al logger con un literal con marcadores `{}`. Incluye controles positivos y negativos del detector.

## [1.9.24] — Cierre de la corrida SISBEN v2: HF-136 a HF-150

### State Calculation (verificador)
- HF-136: la excepción de nombre repetido (HF-130) exige que a lo sumo una de las entradas lleve `defaultValue`.
- HF-137: el aviso dice que queda el último valor no nulo escrito (`put`, `:56`). El hallazgo «ya existe en el foundation compartido» sale una vez por `name`.
- HF-150: en modo Colombia, un `groupBy` en MRV sin decisión del PO registrada en el insumo es hallazgo (`CalculationStateCalculator.scala:116-143`).

### Pinning
- HF-138: el control de marcadores de HF-125 también revisa `instruccion_generacion`. Se ajustó el fixture sintético.
- HF-141: `render_bloque_colombia.py` ajusta a 78 columnas las líneas con huecos dentro de la línea. Respeta la sangría de VERIFICAR y no parte FQCN ni rutas.
- HF-142: queda una cita canónica del lector en el steering 11: `PinningIOUtils.scala:23-31`, con las ramas en `:24-25` y `:27-28`.

### Orquestador
- HF-139: en references/03 §3d-bis (d) se añade una excepción, como la de HF-83. No cuenta como cambio de dependencias que una PA resuelta pase a ser el riesgo §3e del mismo hecho, ya registrado y aprobado. Si el riesgo es nuevo, aplica §3c.
- HF-140: los prompts 02 y 03 documentan la aprobación por arista en las etapas con varias dependencias (regla 7a, HF-124).

### Herramientas
- HF-143: `verificar-claves.py --help` funciona.
- HF-144: el cruce de HF-132 acepta el GDD generado. Usa `--gdd-generado` o, si existe, `propuestas/synthesis/domaindictionary.json`.
- HF-145: `verificar-artefactos-etapa.py` toma la versión de `VERSION`.

### Generadores (nuevos)
- HF-146: `edf-synthesis/scripts/render_synthesis_colombia.py` genera ART-061 y ART-062.
- HF-149: `edf-statecalc/scripts/render_statecalc_colombia.py` genera ART-071 y ART-072.
- Los dos leen las plantillas (sin el assert de `//`) y verifican su salida con el verificador antes de escribir.
- Cada uno escribe `generacion.json` con la procedencia: script y su sha256, framework, insumo y su sha256, y archivos.
- El conf de ART-062 lleva en la cabecera el nombre y el hash del script.
- Los SKILL.md fijan los nombres de los archivos.

### Plantillas
- HF-147: la regla de `shouldFilterDeletedEvents` es ahora la del insumo, en la plantilla y en el SKILL.md de Synthesis. La clave es compartida. Con delta se confirma `[PM]` que ningún evento llega con `inferredAsDeleted`; si alguno llega, N4.
- HF-148: el `groupBy` de la Opción A de la plantilla de sección queda opcional y comentado, con su aviso.

### Pruebas
- Nuevo `tests/test_regresion_hf136_hf150.py`.
- Casos nuevos HF-136, HF-137 y HF-150 en `tests/test_verificar_artefactos_etapa.py`.
- Se ajustaron `test_hf88` (any) y `test_hf66` (texto normalizado tras HF-141).

## 1.9.23 — 2026-11-29

Lote de las auditorías de Curation, Pinning, State Calculation y Synthesis de la corrida E2E SISBEN v2: HF-122 a HF-135. No se tocaron `ejecuciones/` ni `Motor-Oxigen/`.

### State Calculation (`tools/verificar-artefactos-etapa.py`, `edf-statecalc`)
- **HF-130 (prioridad; PA-018 / SUP-APR-08).** Excepción estrecha a «`name` repetido en `fields[]` es hallazgo». Se admite solo si se cumplen todas las condiciones (`repetido_admitido`):
  1. todas las entradas son DERIVED de la ingesta;
  2. leen la misma clave curada (`name` literal igual) con el mismo `dataType`;
  3. difieren solo en `defaultValue` o `aliases`;
  4. el `name` no está en el `select` de ninguna sección (sí puede estar en `plugin.recentBy`);
  5. el `name` no existe en el foundation compartido (sin `--campos-existentes` en modo Colombia, aviso `[PM]`).

  Cualquier otro repetido sigue siendo hallazgo, con la condición que falla. El aviso cita el comportamiento del motor como `[P]`: fusión con `addAll` (`ContextUtils.scala:15-19`), las dos entradas procesadas (`FoundationStateCalculator.scala:52-58`), una entrada sin valor que no escribe (`:55`) y alias solo con valor (`:103-105`). Caso de uso, documentado en `references/modo-colombia.md` §3 y en `SKILL.md`: separar el campo de orden (con `defaultValue`, en `plugin.recentBy`) del campo publicado (sin `defaultValue`, cuyo alias va en `select`). `separacion_por_fuente` toma como campo de orden la entrada con `defaultValue`.
- **HF-128:** hallazgo si el `name` del campo de `recentBy` con `defaultValue`, o un alias de una entrada con `defaultValue`, está en `select`: publicaría el defecto en lugar de `null` (`FoundationStateCalculator.scala:54-57`, `:103-105`). Lo explican `modo-colombia.md` y la plantilla.
- **HF-129:** `plugin` en el esquema de referencia (`esquema-foundation-calculation.md`, `CalculationSection.java:46`) y en la plantilla de la sección.
- **HF-131:** la lista del fork pide verificar la deserialización de `plugin.recentBy` a `MostRecentValueConfig` (clase interna, `MostRecentValue.scala:29`; `CalculationStateCalculator.scala:66-72`, `type` exacto en `:68`; ningún fixture ni prueba del motor usa `plugin`), como `[PM]`.

### edf-curation
- **HF-122:** el aviso HF-119 también queda en `MANIFEST.json["advertencias"]`. Con `--dictionary-compartido`, la generación lo calcula contra el dictionary real. `SKILL.md` §3 lo explica.
- **HF-123:**
  - el comentario del fragmento del domain dictionary dice «NO DUPLICAR (HF-119, HF-123)»;
  - el paso 3 del runbook remite a HF-54 (no duplicar la tabla de lookup);
  - ejemplo regenerado (fragmento y MANIFEST).
- **HF-134 (con Synthesis):** `SKILL.md` fija qué se integra en el GDD compartido y quién lo integra:
  - lo integra el ingeniero del fork, en un solo paso;
  - una entrada por `name`; si las dos skills traen el mismo `name`, gana la de Synthesis (lleva el `handler`);
  - un `name` existente en el fork se conserva.

### edf-orquestador
- **HF-124:** `transicion_habilitada` es por etapa, no por arista. En `tools/validar-expediente.py`, cond. 4 (5c):
  - si hay aprobaciones `tipo: transicion` aprobadas desde N con `hacia_etapa`, la cond. 4 de N → M solo se evalúa para las M aprobadas;
  - sin `hacia_etapa` (expedientes anteriores), se evalúan todas las dependientes, como antes.

  Se documenta en `references/03` §3 cond. 4 y en la descripción del esquema. Los expedientes de `ejecuciones/sisben-e2e` y `ejecuciones/sisben-e2e-v2` siguen en `EXPEDIENTE VALIDO` con `--cruzado`.

### edf-pinning, edf-analisis y steering
- **HF-125:** reglas de marcado.
  - Lo leído en código sin ejecutarlo (copia de `Motor-Oxigen` o matcher del bureau) es `[P]`.
  - Lo que debe confirmarse en el fork es `[PM]` (RG-nnn).
  - `[C]` solo una decisión registrada con su cita.
  - Cabecera común (`marcado_heredado`) y `yaml-skill-pinning.yaml.tpl` coherentes.
  - `tools/verificar-insumo-pinning.py` da error si un segmento con `[C]` de `comportamiento_del_motor_a_tener_en_cuenta` o de `modo_colombia.umbral_y_matcher_determinista` no cita un ID de decisión (PA-, APR-, SUP-, INT-) ni la sección (§) de la spec, la HU o un documento de decisión.
- **HF-126:** `edf-pinning/SKILL.md` y steering `11` §6 #6: OQ-TR-6 solo bloquea a la ingesta cuya spec no la resuelve (SISBEN la resolvió: sin bandera).
- **HF-127:** valor único de una bandera de fuente ausente: `""` `[P]`.
  - Evidencia: `IdentityMatcher.scala:46-49`, el único código del workspace.
  - `pinning-muric.md` (nivel 3) dice `"false"`; en los dos casos no vale `"true"` y la regla 1 no aplica.
  - Corregido en `comportamiento-colombia-matcher.md` (§0 y §1) y en steering `11` §2.1.

### Synthesis
- **HF-132 (P1):** `tools/verificar-claves.py` cruza las claves que lee State Calculation con el GDD del insumo de Synthesis (`campos_a_generar` y `nombre_en_gdd` `[C]`):
  - qué claves: los DERIVED de `campos_a_generar`, los orígenes de nivel A y `plugin.recentBy` resuelto a su DERIVED;
  - el motor solo copia al sintetizado los campos del GDD (`EventSynthesizer.scala:105-141`), así que una clave que falta es `X NO ESTÁ EN EL GDD` (salida 1);
  - en modo Colombia, `--gdd-compartido <dictionary | nombres.txt>` cuenta los nombres del GDD compartido.
- **HF-133:** la lista VERIFICAR del modo Colombia (verificador, plantilla, `SKILL.md` y la lista de datos de `verificar-artefacto.ps1`) suma cuatro claves, de 11 a 15:
  - `shouldFilterDeletedEvents` (`:51`; ruta `[PM]`; con delta, `false`);
  - `deltaMode` (`:201`);
  - `deltaModeAccountLevel` (`:200`);
  - `paths.consistencyReferenceDir` (`:356-362`).
- **HF-134:** `edf-synthesis/SKILL.md` fija la integración del GDD compartido y cita HF-119. `verificar-artefactos-etapa.py synthesis --dictionary-compartido <dictionary | nombres.txt>` da hallazgo por cada `name` del GDD de la ingesta que ya existe en el compartido.
- **HF-135:** `edf-synthesis/SKILL.md` admite en `fields[]` una clave `[P]` creada por una decisión registrada que otra etapa necesita, con `decision_ref`.
  - Campo nuevo en `yaml-skill-synthesis.yaml.tpl`.
  - `verificar-claves.py` da `X SIN DECISIÓN` si una entrada no `[C]` de `campos_a_generar` no cita la decisión.

### Pruebas
- Nuevas:
  - `tests/test_regresion_hf124_hf135.py` (10);
  - `edf-curation/scripts/tests/test_correcciones_1923.py` (3);
  - en `tests/test_verificar_artefactos_etapa.py`, ocho pruebas de HF-128 a HF-131: HF-130 positiva, una negativa por cada condición que falla, `select` y foundation compartido, HF-128 y documentación.
- Ajustadas:
  - `tests/test_regresion_e2e_synthesis.py`: 15 VERIFICAR;
  - `edf-curation/scripts/tests/test_render_templates.py`: `advertencias` del MANIFEST con HF-119.
- Resultados: tests 347; validation 238; acceptance 181; curation 150; `tools/auditar-skills.py`: AUDITORIA OK.

### Efecto en la corrida v2
- `verificar-insumo-pinning.py --dir EXP/insumos` da ahora dos errores HF-125 en el insumo de Pinning: `comportamientos_fail_silent[2]` y `[3]` marcan `[C]` un comportamiento leído en código (`SparkPinner.scala:409`, HF-58). Deben pasar a `[P]`.
- `verificar-claves.py --dir EXP/insumos`: claves coherentes, sin error HF-132.

### Pendientes
- `verificar-artefacto.ps1` de Synthesis: solo se actualizó su lista de datos (15 claves); no se ejecutó (sin PowerShell).

## 1.9.22 — 2026-11-29

Lote de las auditorías de Acceptance (§5-§7) y de Curation (§2-§7) de la corrida E2E SISBEN v2: HF-112 a HF-121. No se tocaron `ejecuciones/` ni `Motor-Oxigen/`.

### edf-acceptance
- **HF-112:** `--audit` recorre todos los elementos de un bloque `cada` y de cada entrada `por_cada` del manifiesto, no solo el primero (`audit_nodes`, `audit`).
  - Un hueco vacío en otro elemento aparece como fila propia.
  - Las filas repetidas (mismo hueco y estado) se colapsan.
- **HF-113:** la plantilla de la prueba cita el rechazo automático en `SparkAcceptor.scala:193-200` (antes `:190-198`); también en `references/decisiones-y-abiertos.md` (AUD-A2).
- **HF-114:** `verify_spec` (`fixture_encuentra_configuracion`) rechaza dos casos, y por eso el generador no genera:
  - un directorio del fixture que no encuentra configuración (`removeFileExtension` + `filePattern`, `SparkAcceptor.scala:131`, `:152-157`; HF-111);
  - un `nombre_lineage` (el `lineage.fileName` de sus eventos) que no cumple el `filePattern` (`getAcceptanceInfo(lineage.fileName)`, `SparkAcceptor.scala:596`). La búsqueda está en oxygen-global, así que se compara tal cual.

  `simular_decision.py` devuelve `sin_configuracion_lineage` en el segundo caso.
- **Ejemplo:** `SISBENAcceptanceExpressionsSpec.scala` regenerado.

### edf-analisis
- **HF-115:** `contrato-curation-pinning.md.tpl`:
  - la columna se titula «¿Puede faltar? (nunca `null`, §3)», como steering `11` §4;
  - casilla nueva: las claves de identidad que pueden quedar nulas están en `parametros.omitir_si_nulas` (precedente: RG-019).

### edf-curation
- **HF-116:** el generador ya no exige ni copia el CSV sintético de los catálogos con `uso_curation: solo_validation` o `registrar_en_curation: false` (`catalogos_de_curation`); la tabla de homologación siempre entra. El ejemplo SISBEN pierde 6 CSV de `src/test/resources/sisben/lookups/` y su MANIFEST cambia en consecuencia.
- **HF-117:** el esquema declara `homologacion_tipo_documento.descripciones` (objeto código → texto), que ya alimenta la columna `descripcion` del CSV de homologación.
- **HF-118:** `references/decisiones-y-abiertos.md` tiene filas propias para CUR-PT02 (API de lookup y respaldo) y CUR-PT05 (nombre del campo de advertencias). La prueba de trazabilidad de las marcas `ASSUMPTION` exige ahora una fila con el ID en la primera celda, no una mención en el texto; así apareció también CUR-PT05.
- **HF-119 (P1):** el domain dictionary de Colombia es compartido y Synthesis lo indexa por `name` (`DomainDictionaryInternal.scala:47`).
  - El runbook (§1, paso 4) y el checklist exigen buscar cada `name` del fragmento antes de fusionar y, si existe, conservar la entrada existente.
  - `render_templates.py` avisa en stderr (`ADVERTENCIA HF-119`) con los nombres que coinciden con los prefijos comunes conocidos (`standardizedId`, `currentParty`, `subscriberBlock`).
  - Con `--dictionary-compartido <dictionary JSON | nombres.txt>` cruza el dictionary real. El MANIFEST no cambia.
- **HF-120:** manda el fragmento: `file = lookupHome + "/" + catalogos[].archivo`.
  - El motor lee exactamente esa ruta (`SparkOxygenLookup.scala:32-38` en la copia de oxygen-acceptance; la de Curation vive en oxygen-global, `[P]`).
  - El runbook ya no fija `lookupHome/sisben/`: el CSV va donde dice `catalogos[].archivo` (en el ejemplo, `sisben/`; en el insumo de la corrida, la raíz).
- **HF-121:** `Transformaciones.nombre` (plantilla Scala) y `curation_reference.nombre` normalizan a NFC antes de pasar a mayúsculas y quitar tildes: una `Ñ` descompuesta (N + U+0303) se conserva. Caso nuevo en `TransformacionesSpec.scala.tpl`.
- **Ejemplo:** regenerado (`Transformaciones.scala`, `TransformacionesSpec.scala`, MANIFEST, sin los 6 CSV de `solo_validation`).

### Salida con los insumos de la corrida (`diff -r` contra `EXP/propuestas/`)
- **Acceptance:** solo la cita `:190-198` → `:193-200` en dos comentarios de `SISBENAcceptanceExpressionsSpec.scala` (HF-113). HOCON y fixture iguales.
- **Curation:**
  - `Transformaciones.scala` (NFC, HF-121), `TransformacionesSpec.scala` (caso nuevo) y los dos sha256 correspondientes del `MANIFEST.json`;
  - ni `expected/` ni los fragmentos cambian;
  - el insumo ya solo traía el catálogo 202, así que HF-116 no cambia nada;
  - stderr da `ADVERTENCIA HF-119` con siete nombres: `standardizedIdType`, `standardizedIdNumber`, `standardizedIdName`, `currentPartyType`, `currentPartyIdNumber`, `subscriberBlockStatus` y `subscriberBlockReason`.

### Pruebas
- Nuevas:
  - `edf-acceptance/scripts/tests/test_correcciones_1922.py` (4);
  - `edf-curation/scripts/tests/test_correcciones_1922.py` (6);
  - `tests/test_regresion_hf115.py` (1).
- Ajustadas en `edf-curation/scripts/tests/test_render_templates.py`, por HF-116 y HF-118:
  - conteo de CSV y de archivos del MANIFEST;
  - «falta el lookup sintético» con un catálogo que Curation registra;
  - las pruebas de zona ignoran la línea `ADVERTENCIA HF-119` de stderr;
  - trazabilidad por fila propia.
- Resultados: tests 326; validation 238; acceptance 181; curation 147; `tools/auditar-skills.py`: AUDITORIA OK.

## 1.9.21 — 2026-11-29

Lote de la auditoría de Acceptance de la corrida E2E SISBEN v2 (`auditorias/acceptance.md`, AUD-A-02, -03 y -04): HF-109 a HF-111, todos en `edf-acceptance`. No se tocaron `ejecuciones/` ni `Motor-Oxigen/`.

### HF-109 (AUD-A-02): el cuerpo vacío es una decisión del insumo
- **`SKILL.md`:**
  - el contrato de salida ya no fija «Cuerpo vacío: no se acepta para SISBEN», que era un valor del ejemplo sin fuente; ahora depende de `rechazo_automatico.aceptar_cuerpo_vacio` del insumo;
  - la fila E4 nombra las dos formas;
  - el esquema lo describe en `rechazo_automatico`.
- **`render_templates.verify_spec` (`cuerpo_vacio_coherente`)** verifica los dos sentidos:
  - `isEmptyBodyFile` en `accept` con `false` es error, como antes;
  - con `true`, `accept` debe empezar por `isEmptyBodyFile or ` (sintaxis antigua; el motor detecta la palabra por subcadena, `SparkAcceptor.scala:198`) y no repetirla.
- **Generación con `true`:** sale `accept = "isEmptyBodyFile or <condición>"`.
- **Prueba generada (`AcceptanceExpressionsSpec.scala.tpl`):** en vez de afirmar siempre `!contains("isEmptyBodyFile")`, afirma lo que diga el insumo con `AceptarCuerpoVacio`:
  - la forma de `accept`;
  - que el marcador de cuerpo vacío se rechaza automáticamente solo si el insumo no lo acepta.
- **`simular_decision.py`:** evalúa `isEmptyBodyFile or <agg>` (verdadero para el marcador de cuerpo vacío).
- **Ejemplo SISBEN:** `SISBENAcceptanceExpressionsSpec.scala` regenerado. El insumo de ejemplo no cambia: sigue con `false`.

### HF-110 (AUD-A-03): supuestos del analista
- **Esquema:** `supuestos[].id` admite `S-ACC-nn` y `SUP-<tipo>-<NNN>` (steering `04` §6), con `dueno`, `estado` (marcador) y `fuente` opcionales.
- **`--audit` y el reporte** imprimen todos los supuestos, con esos campos si vienen (guardrail 8).

### HF-111 (AUD-A-04): configuración por `filePattern`
- **`simular_decision.py`:** cada directorio del fixture pasa por `removeFileExtension` (una extensión, o dos con `errorIn`) y por `filePattern`, como el motor (`SparkAcceptor.scala:131`, `:152-157`). Si no coincide, la decisión es `sin_configuracion` y el caso no coincide con lo esperado.
- **Prueba generada:** prueba nueva, «cada directorio del fixture encuentra configuración por filePattern (E3, HF-111)».
- **Checklist:** tres casillas nuevas, para HF-109, HF-110 y HF-111.

### Pruebas
- Nueva: `edf-acceptance/scripts/tests/test_correcciones_1921.py` (8).
- Resultados: tests 325; validation 238; acceptance 177; curation 141; `tools/auditar-skills.py`: AUDITORIA OK.
- Pendiente `[PM]` en el fork: que el parser real de `accept` (sintaxis antigua) evalúe `isEmptyBodyFile or …` en la prueba de decisión de archivo con un marcador de cuerpo vacío. Sin compilar no se puede verificar aquí.

## 1.9.20 — 2026-11-29

HF-107 (P1, AUD-V-12 de la re-auditoría de Validation de la corrida E2E SISBEN v2, `auditorias/validation.md` §9): contrato de nombres Validation → Acceptance. No se tocaron `ejecuciones/` ni `Motor-Oxigen/`.

### tools/verificar-claves.py
- Si la carpeta de insumos trae `source-spec-validation.yaml` y `source-spec-acceptance.yaml`, cruza los dos patrones. Los nombres de prueba son:
  - `fixture.nombre_archivo` y `fixture.nombres_invalidos`;
  - sus variantes con la extensión en mayúsculas y en minúsculas;
  - cada prefijo de `archivo.nombre.file_tag_por_prefijo`.
- Para cada nombre que el `file_pattern` de Validation selecciona (ruta completa, `SparkValidator.scala:176`):
  - arma las salidas de Validation: `<nombre>.<fileId>` y `<nombre>.errorIn<...>.<fileId>` (`:1092`);
  - les quita las extensiones como el motor, con réplicas de `FilenameUtils.removeExtension` y `SparkAcceptor.removeFileExtension`: una extensión, o dos si contiene «errorIn» (`SparkAcceptor.scala:152-157`);
  - exige que el `archivo.filePattern` de Acceptance acepte el resultado (`matches`, `:131`).
- Si no lo acepta, sale `X FILEPATTERN` con la explicación («No acceptance configuration found», `:144-146`; el marcador no llega a `rejected/files/`, `:544-555`) y la salida es 1.
  - Sin `source-spec-curation.yaml`, el cruce también da su resultado.
  - Sin los dos insumos de Validation y Acceptance, nada cambia.
- Con el insumo de Validation v1.2.0 de la corrida (D-05: marca de tiempo opcional y `TXT`) y la forma de ejemplo de Acceptance, el cruce reproduce AUD-V-12: `SISBEN_EXPERIAN_202601.txt` y las variantes `TXT` no las acepta Acceptance.

### Documentación
- `edf-acceptance/SKILL.md` (fila E3) y `assets/checklist-entrega.md`: el `filePattern` de Acceptance acepta todo nombre que selecciona el de Validation, incluida la salida de un marcador; se verifica con `verificar-claves.py`.
- `edf-analisis/SKILL.md`, Modo 2, paso 4: verificación del insumo de Acceptance contra el de Validation, y un caso de `claves_de_prueba` con la ruta del marcador.

### Pruebas
- `tests/test_verificar_claves.py`: cuatro pruebas nuevas.
  - Réplica de `removeExtension` y `removeFileExtension`.
  - Acceptance que no acepta el nombre sin marca ni las variantes `TXT`: error, y el nombre de otra fuente no cuenta.
  - Patrones coherentes que pasan, y el error también cuando hay Curation.
  - Los ejemplos de las skills son coherentes y el cambio está documentado.
- Resultados: tests 325; validation 238; acceptance 170; curation 141; `tools/auditar-skills.py`: AUDITORIA OK.

## 1.9.19 — 2026-11-29

- `edf-validation/scripts/render_templates.py`: el bloque `insumo` del manifiesto guarda una ruta portable (`insumos/<archivo>` o solo el nombre), no la ruta tal como se escribió; así no queda ninguna ruta absoluta del entorno en la salida (checklist, nota d1) y el sha256 del manifiesto no depende de cómo se invocó el generador (HF-108, corrida E2E v2 SISBEN). Prueba: `test_correcciones_1918.py::test_hf108_*`.

## 1.9.18 — 2026-11-29

Lote de la auditoría de Validation de la corrida E2E SISBEN v2 (`ejecuciones/sisben-e2e-v2/auditorias/validation.md`, AUD-V-02, -05, -06, -08, -09) y del Orquestador (BIT-0053/0054): HF-101 a HF-106. No se tocaron `ejecuciones/` ni `Motor-Oxigen/`.

### edf-validation
- **HF-101 (P1, AUD-V-02).**
  - Un caso del fixture con `columnas` mayor o igual al número de campos de la spec es **error** de `verify_spec`, porque no recorta nada.
  - Se eligió error y no relleno: rellenar inventaría valores que la spec no da, y para una fila con columnas de más ya existe `columnas_extra`, que es explícito. El mensaje lo propone.
  - El esquema documenta `columnas` y `columnas_extra`.
  - `--solo-verificar` (y la generación) contrasta cada caso del fixture con su `esperado` usando la réplica de `prevalidar_archivo.py`: filtrado, códigos en orden y marca de duplicado (modos EXTN, RANDOM y por defecto).
  - Avisa de cada diferencia, sin cambiar el código de salida (la réplica no certifica el motor). El ejemplo de forma no tiene diferencias.
- **HF-102 (AUD-V-05).** `SKILL.md` («Hechos del motor»), `references/interpretar-salida.md` y el checklist advierten que el motor descarta las filas filtradas (header, footer, `shouldFilterRow`) sin evento, código, métrica ni log (`SparkValidator.scala:1127-1131`).
  - Un contador por motivo no sale de Validation; si la spec lo pide, es una discrepancia para el Orquestador.
- **HF-103 (AUD-V-06).** `--solo-verificar` avisa de cada `fixture.nombres_invalidos` que no cumple `archivo.file_pattern` (ruta completa): el motor no selecciona ese archivo (sin marcador ni código) y la prueba generada solo ejercita la Capa A.
  - `SKILL.md` ya no atribuye ese comportamiento a una «decisión de la spec».
- **HF-104 (AUD-V-08).** Las pruebas generadas (`<F>ValidationProcessorSpec`) afirman además:
  - los valores que `parsearNombre` extrae del nombre válido del fixture: prefijo, periodo, recepción, offset y `fileTag`;
  - la `causa` de cada código de una regla con `causa` (p. ej. `TIPO_PENDIENTE_CREACION`);
  - el valor de cada quality score en todo caso con códigos (p. ej. `RQS = 1` con solo severidad 3).

  Ejemplo SISBEN regenerado: `SISBENValidationProcessorSpec.scala` (+25 líneas) y el hash de `manifest.json`.
- **HF-105 (AUD-V-09).** `manifest.json` registra `insumo: {ruta, sha256}` del source-spec del que sale.
  - La CLI lo pasa siempre.
  - `render_all(..., insumo=None)` por la API conserva la salida anterior, y el ejemplo versionado no cambia por esto.

### edf-orquestador (HF-106, BIT-0053/0054)
- **Esquema:** `preguntas_abiertas[].bloquea`, que admite `entrada` o `aprobacion`.
  - El valor por defecto es `entrada`; una pregunta sin el campo vale `entrada`, por compatibilidad.
  - Solo tiene efecto con `bloqueante: true`.
- **`tools/validar-expediente.py`:**
  - una pregunta `bloquea: aprobacion` ya no cuenta para la transición hacia su etapa, así que no hay que suspenderla;
  - sí cuenta para la etapa `aprobada` (regla 5);
  - regla nueva 5b: hallazgo si hay una aprobación `tipo: contexto` `aprobada` de la etapa (`desde_etapa`, `hacia_etapa` o el `ref_aprobacion` de la etapa) con `timestamp` posterior a `abierta_en` de una pregunta así abierta.
- **`references/03`:** la condición 4 se precisa y se agrega §3f, «Pregunta que bloquea aprobar una etapa ya iniciada».
- **Prompt `03`:** no registra la aprobación de una etapa con esas preguntas abiertas y no suspende la transición.

### Pruebas
- Nuevas: `edf-validation/scripts/tests/test_correcciones_1918.py` (9) y `tests/test_regresion_hf106.py` (7).
- Ajustada `test_aud_v02_sin_claves_el_nombre_no_cambia`: el bloque de pruebas del nombre trae ahora la prueba de valores (HF-104).
- Resultados: tests 321; validation 237; acceptance 170; curation 141; `tools/auditar-skills.py`: AUDITORIA OK.

## 1.9.17 — 2026-11-29

Lote de la corrida E2E SISBEN v2 (INT-001 y la auditoría de la etapa 0, `ejecuciones/sisben-e2e-v2/auditorias/analisis.md`): HF-93 a HF-100. No se tocaron `ejecuciones/` ni `Motor-Oxigen/`.

### edf-orquestador
- **HF-93 (P1):** la semilla (`templates/estado-ingesta.seed.json`) queda coherente con HF-88.
  - ART-071: «solo DERIVED … y aliases, nunca CALCULATED (JDK 17)».
  - ART-073 ya no cita Nashorn ni OQ-TR-2.
  - ART-073 ya no pide «PIN de otra fuente sin la sección», que sin `where` el motor no da. Los casos de prueba quedan así:
    - un PIN cuyo evento más reciente es de otra fuente conserva los valores de la ingesta;
    - un PIN sin eventos de la ingesta recibe la sección con nulos, salvo que el fork la descarte;
    - más el `[PM]` del campo de `recentBy` y del descarte de secciones nulas.
  - Mismo ajuste en `references/04-contratos-por-skill.md` (ART-073).
- **HF-94:** prompt `00`. En modo propio, una ingesta nueva lleva `reusePin = false` y se escribe. En modo Colombia el valor se hereda del job y no se escribe; en SISBEN es `true` (`brief-herencia-pin.md` §6).
- **HF-99:** prompt `08`. Fuera de la raíz se valida con `tools/validar-expediente.py <expediente>/estado-ingesta.json --cruzado <expediente>/bitacora.md`.

### steering
- **HF-94 (P1):** `reusePIN = false` deja de ser regla general para toda ingesta nueva (`02-lexico-edf.md`, `03-pipeline.md`, `07-contratos-frontera.md` §5.5).
  - `false` solo en el job propio de una ingesta nueva.
  - En un job compartido es global: se hereda, no se escribe (HF-57) y su valor vigente es un dato a verificar (SISBEN: `true`).
- **HF-95:** la validación binaria contra BDIIREGI deja de ser `[C]` en `02` (filas Pinning y BDIIREGI), `03` (tabla de etapas) y `07` §5.5.
  - No tiene implementación en el código de Pinning ni en la condición de unión del matcher: queda `[A:bdiiregi-pinning]` (`edf-pinning/references/decisiones-pendientes.md` §3).
  - Pendiente nuevo #15 en `07`.

### edf-analisis
- **HF-96:** `references/deteccion-ambiguedades.md` 1.1.0, paso 7c (JDK 17 en State Calculation):
  - ningún `CALCULATED` ni `where`;
  - en modo Colombia, separación por fuente sin `where` (`plugin.recentBy` con `defaultValue`, o decisión del PO);
  - un PIN sin eventos de la fuente recibe la sección con nulos (`CalculationStateCalculator.scala:146-163`), salvo descarte del fork (`[PM]`);
  - cada uno abre pregunta bloqueante de `state_calculation`, sin alternativas que propongan `CALCULATED`, `where` o un filtro de vigencia.
- **HF-97:** `assets/templates/contexto-ingesta.md.tpl`.
  - Supuestos con las siete columnas de `04` §6: ID `SUP-<tipo>-<NNN>`, «Por qué se asume», «Fecha límite» y «Artefactos que dependen de él».
  - Riesgos con nivel (`bajo` / `medio` / `alto` / `critico`), etapa afectada, estado y fuente, como `riesgos[]` del expediente.
- **HF-98:** `assets/templates/mapeo-campos.md.tpl`: sección «Campos que agrega el proceso» (`standardizedId*`, constantes, derivados, advertencias de Curation; steering `07` §2.1). No cuenta en la cobertura de campos de la fuente.
- **HF-99:** `SKILL.md` Modo 2, paso 4: `verificar-insumo-pinning.py --dir` y `verificar-claves.py --dir` para una corrida fuera de la raíz.
- **HF-100 (P1, AUD-E0-11):** `SKILL.md` Modo 2, paso 4. `--solo-verificar` no basta para el insumo de Validation: se aplica `edf-validation/assets/checklist-entrega.md` §1-§2:
  - `supuestos_resueltos`;
  - las reglas de fecha del nombre que pida la spec;
  - `tipo: solo_ceros`.

  Si se copia un anexo de la spec que no trae esas claves, se agregan con las claves vigentes y se declaran como desviación en la cabecera (nunca «Desviaciones: ninguna»).

### edf-validation
- **HF-100:** `scripts/render_templates.py` (`avisos_spec`) avisa, sin cambiar el código de salida, al verificar y al generar, en dos casos:
  - el regex tiene grupos `periodo` y `marca_tiempo` y ninguna regla de fecha está activa (`periodo_no_futuro`, `recepcion_no_futura`, `recepcion_desde_inicio_periodo`);
  - una regla `valor_con_codigo_propio` solo lista ceros: propone `tipo: solo_ceros`.

  Como el generador no sabe qué pide la spec, avisa siempre y explica cómo silenciar el aviso con una cita de la spec. Para eso el esquema tiene dos claves nuevas opcionales: `archivo.nombre.reglas_fecha_no_aplican` y `lista_literal_intencional` en la regla.
- `assets/checklist-entrega.md` §2 lo explica.
- El ejemplo de forma SISBEN da el aviso de las reglas de fecha (es histórico). Ningún artefacto generado cambia.

### Pruebas
- Nuevas: `tests/test_regresion_hf93_hf100.py` (8) y `edf-validation/scripts/tests/test_correcciones_1917.py` (6).
- Resultados: tests 314; validation 228; acceptance 170; curation 141; `tools/auditar-skills.py`: AUDITORIA OK.

## 1.9.16 — 2026-11-29

Fusión selectiva de mejoras de la rama paralela del usuario y de las decisiones del PO y del dueño del job de Pinning de Colombia (decisiones-externas de la corrida SISBEN v2: `propuesta-correccion-spec-11.md` §6, `brief-herencia-pin.md` §6, `Pregunta-R26.md` §7). No se fusionó la rama en bloque, no se ejecutó ningún script suyo y no se tocaron `ejecuciones/` ni `Motor-Oxigen/`. No se trajo la cadena R-26 de la rama paralela (`caso-r26-cadena.md`, fixtures 19-22, `golden/r26-cadena-arriba`, `inferDelete` habilitado) ni nada que escriba `reusePin = false` o `[A:herencia-pin]`.

### edf-pinning
- **HF-84:** `references/comportamiento-colombia-matcher.md` (nuevo, adaptado de la rama paralela).
  - Cita «código del workspace del bureau, según decisiones-externas», sin `linea-base/` ni `Repos-Oxygen/`.
  - El comportamiento leído en ese código (identidad, reglas 0-3, bloqueo solo por número, nombre ≥ 0,75 fijo) es `[P]`, con la nota de verificación diferida de `references/03` §3e.
  - Las decisiones de personas son `[C]` con su cita: job compartido (opción 2; opciones 1 y 3 descartadas), `reusePin = true` heredado, FQCN `com.experian.edf.oxygen.pinning.extension.ColombiaIdentityMatcher`, `innersource/pinning-common-application-inner.conf` e `identifying-attributes-new.json`.
  - §4 queda alineada con la opción A: se corrige la spec, no el matcher.
  - §5 enlaza el riesgo de la clave con `null` explícito con `omitir_si_nulas` (AUD-C4), steering `11` §3, el contrato Curation → Pinning y RG-019 de la corrida.
  - Enlazada desde `SKILL.md` y `edf-analisis/references/fuentes/pinning-muric.md`.
- **HF-85:** el insumo puede declarar `reusePin.valor_vigente_esperado`.
  - Es un texto `"true"` o `"false"`, con su `[C]` y su cita en `estado`; un booleano YAML es error en `tools/verificar-insumo-pinning.py`.
  - La plantilla del bloque y `render_bloque_colombia.py` lo copian en el `VERIFICAR` de `reusePin` («no declarado en el insumo» si falta).
  - `--verificar --insumo` exige que el bloque lo lleve.
  - El disparador N4 pasa a «solo si el valor vigente verificado difiere del declarado; sin valor declarado, si el vigente es false».
  - El bloque sigue sin líneas activas: `reusePin` nunca se escribe en modo Colombia.

### edf-curation
- **HF-86:** advertencia en `references/interpretar-salida.md` y nota en `decisiones-y-abiertos.md`.
  - Un registro con `HOMOLOGACION_PENDIENTE` sale con el tipo nulo, así que `standardizedIdType` se omite.
  - En el Pinning de Colombia no se une con nadie y recibe un PIN nuevo duplicado, sin error (`[P]`).

### edf-analisis
- **HF-87:** en modo Colombia, la «prioridad 2 por nombre» de una spec no existe en el matcher y se trata como ambigüedad bloqueante de `pinning`.
  - Documentado en `deteccion-ambiguedades.md` (patrón 2 y paso 7b) y en `SKILL.md`.
  - `tools/verificar-insumo-pinning.py` da error si `umbral_y_matcher_determinista.texto_spec` la menciona sin `diferencia` o con estado `[C]`.
- **HF-89:** pregunta obligatoria de apertura: ¿carga completa o delta?, y ¿cómo llegan las salidas (por ausencia, por cambio de estado o por QP)?
  - Va en `SKILL.md` Modo 1 paso 2, `deteccion-ambiguedades.md` §4 y paso 7a, y filas nuevas en `contexto-ingesta.md.tpl`.
  - Dato `tipo_carga` en los insumos: `yaml-skill-synthesis.yaml.tpl` (sección `carga`, con `shouldFilterDeletedEvents.decision_ref` y la ruta `[PM]`) y el esquema de Acceptance.
- `yaml-skill-pinning.yaml.tpl`: `valor_vigente_esperado` (HF-85) y nota de HF-87.
- `yaml-skill-statecalc.yaml.tpl`: `filtro_fuente` pasa a `separacion_por_fuente` (`campo_recent_by`, `decisiones_po`, `secciones_nulas_en_xpm: [PM]`); `tipo_foundation` es siempre DERIVED y se agrega `aliases` (HF-88).

### edf-statecalc (HF-88: JDK 17, nunca `CALCULATED` ni `where`)
- **Regla:** nunca `CALCULATED` ni `where`, porque Nashorn no existe en JDK 17. Los renombres se hacen con DERIVED + `aliases` (`aliasEnabled = true`, `[PM]` en el fork).
- **Modo Colombia, verificado en la copia del motor** (`references/modo-colombia.md` §2):
  - sin `where` entran los registros de todas las fuentes del PIN (`FoundationStateCalculator.scala:37-42`, `QueryFunctions.scala:63`);
  - MOST_RECENT_VALUE toma el más reciente de cualquier fuente y deja `null` en los campos ausentes (`MostRecentValue.scala:16-24`, `QueryFunctions.scala:22-29`);
  - un PIN sin eventos de la fuente recibe la sección con nulos (`CalculationStateCalculator.scala:146-163`);
  - `groupBy` convierte la sección en lista (`:123-143`);
  - `recentBy` sin `defaultValue` lanza NPE (`MostRecentValue.scala:22`).
- **Separación por fuente en modo Colombia:**
  - una sección sin mecanismo de separación es **hallazgo** (el producto es N4);
  - mecanismo admitido `[P]`: `plugin.recentBy` sobre un campo DERIVED que solo emite la fuente, `LONG` o `INTEGER`, con `defaultValue` entero;
  - otro mecanismo (p. ej. `groupBy [dataSource]`), solo si el insumo lo declara como decisión del PO con su cita (`modo_colombia.separacion_por_fuente.decisiones_po`, con `[C]` y `fuente`);
  - a la lista del fork, como `[PM]`: que solo la fuente emite el campo de `recentBy`, y si el XPM o Hydration descarta secciones con todos sus valores nulos.
- **Archivos:** `SKILL.md`, `references/modo-colombia.md` (reescrita), `esquema-foundation-calculation.md`, `decisiones-pendientes.md` §5 y las dos plantillas JSON.
- **R-26:** la regla del corte vigente de SISBEN queda `[S]` (`Pregunta-R26.md` §7; spec 1.0.3 §13).
- **Fixtures:** golden `sisben-camino-feliz` y `-corrida2` migrados a DERIVED + `aliases`.
  - Defectuosos nuevos, adaptados de la rama paralela solo como JSON: `16-calculated-nashorn`, `17-where-cualquiera` (el 21 generalizado a cualquier `where`), `18-calculated-lee-campo-sin-origen` y `19-select-alias-no-declarado`.
  - Descartado el 14 de la rama paralela: depende del perfil PowerShell EVAL-SC-04.
- **`evals.json` 1.3.0:** EVAL-SC-04, -07, -11 y -14 reescritos.
- **Otros archivos:** semilla del orquestador (ART-072), `references/04-contratos-por-skill.md` etapa 6, prompt `00` y `edf-analisis/references/logica-statecalc.md` (nota `[S]` parcial).
- **Steering:**
  - `07` §5.7 cierra OQ-TR-2 para la generación (JDK 17, `[C]`), y el patrón `isSisben` no aplica;
  - `06` fila 3 queda mitigada;
  - `02`: fila Nashorn.

### tools/verificar-artefactos-etapa.py
- **statecalc (HF-88):**
  - hallazgo por todo `where` y todo CALCULATED, en los dos modos;
  - se quita el hallazgo «sin `where` en modo Colombia»;
  - en modo Colombia, `separacion_por_fuente` da hallazgo si falta el mecanismo, si `recentBy` no tiene `defaultValue` o este no es entero, si el `dataType` no es numérico, si el campo es inyectado o si no es DERIVED. Da aviso `[P]`/`[PM]` cuando `recentBy` es correcto;
  - `--insumo yaml-skill-statecalc.yaml` lee las decisiones del PO;
  - `--campo-fuente` queda obsoleto y se acepta por compatibilidad.
- **synthesis (HF-91):** `--tipo-carga` / `--insumo yaml-skill-synthesis.yaml`. Hallazgo si `shouldFilterDeletedEvents = true` está activo:
  - con `delta`;
  - sin tipo de carga;
  - con `completa` sin `decision_ref`.

### edf-acceptance (HF-90)
- Esquema: `tipo_carga` opcional (`completa` | `delta`), para no invalidar insumos aprobados.
- `render_templates.verify_spec`:
  - error si `inferDelete.enabled = true` con `tipo_carga = delta`;
  - error si `inferDelete.enabled = true` sin `tipo_carga`;
  - con `completa`, nada se activa solo: sigue D2 / ACC-TPL-04.
- Aviso si hay `decision_humana` sin `tipo_carga`.
- `SKILL.md` (paso 5, E12), `decisiones-y-abiertos.md` (D2) e `inventario-plantillas.md` (IN-08).

### edf-synthesis (HF-91)
- La plantilla del bloque documenta `shouldFilterDeletedEvents`: no se escribe; prohibido con delta; con completa, solo con decisión registrada. Ruta HOCON `[PM]`.
- Cambios también en `SKILL.md` paso 4, `references/decisiones-pendientes.md` §7 y `edf-analisis/references/logica-synthesis.md`.

### Fuentes superadas y glosario (HF-92)
- `[S]` citando `Pregunta-R26.md` §7:
  - `edf-analisis/references/fuentes/curation-pinning-sisben.md` («Full Load / no hay delta / sin Synthesis»);
  - `edf-acceptance/references/especificacion-sisben.md` («se supone `inferDelete`»).
- Notas, sin rehacer los ejemplos: `yaml-skill-{pinning,synthesis,statecalc}.yaml` y `LEEME.md` de `edf-analisis/assets/examples/sisben/`, y `edf-acceptance/assets/examples/sisben/source-spec.sisben.yaml`.
- Steering `02`:
  - **QP**: otra ingesta de bloqueos permanentes o temporales; una skill no la diseña salvo que se pida;
  - **Carga completa / delta (`tipo_carga`)**;
  - `inferDelete` corregido: es de Acceptance y está prohibido con delta.

### Pruebas
- Nuevas: `tests/test_regresion_hf84_hf92.py` (17) y `edf-acceptance/scripts/tests/test_correcciones_1916.py` (9).
- `tests/test_verificar_artefactos_etapa.py`: HF-88 (`where`/CALCULATED, separación por fuente, `recentBy` sin `defaultValue`, decisión del PO, fixtures 16-19) y HF-91.
- Reescritas para la regla nueva: HF-75/76/77 de `tests/test_regresion_e2e_statecalc.py`, `test_verificar_artefactos_etapa.py` y `test_verificar_claves.py`, y la versión de `evals.json`.
- Resultados: tests 306; validation 222; acceptance 170; curation 141; `tools/auditar-skills.py`: AUDITORIA OK.

### Pendientes conocidos
- `edf-statecalc/evals/verificar-artefacto.ps1` y `probar-arnes.ps1` siguen con la regla anterior: P04 exige 2 CALCULATED y C07 admite `where` con `-PermitirWhere`. No se ejecutan ni se editaron (sin PowerShell). Los fixtures defectuosos 01-15 traen CALCULATED.
- La ruta HOCON exacta de `shouldFilterDeletedEvents` es `[PM]`: el parser está en oxygen-global.
- `[PM]` en el fork:
  - que el campo de `recentBy` solo lo emite la fuente;
  - si el XPM o Hydration descarta secciones nulas;
  - `aliasEnabled = true`.

## 1.9.15 — 2026-11-25

- `edf-orquestador/references/03` §3d-bis, condición (c), y prompt `03`: se precisa qué es un cambio de marcador (HF-83, AUD-P-32 y AUD-C-26 de la corrida E2E SISBEN). Cuenta poner, quitar o cambiar el marcador de un hecho del que depende un valor o una decisión. No cuenta el marcador que solo califica la evidencia citada cuando copia un estado que el expediente ya aprobó; la justificación nombra esa aprobación. Prueba: `tests/test_regresion_e2e_gobierno.py` (tests 279).

## 1.9.14 — 2026-11-25

- HF-81 (P1, AUD-P-26 de la re-auditoría de Pinning de la corrida SISBEN): `edf-pinning/scripts/render_bloque_colombia.py` ya no pierde los marcadores de la verificación diferida al generar el bloque de modo Colombia. Copia del insumo, literal, de forma determinista y en su orden: el `estado` y la `fuente` de `identifyingAttributesFile`, `identityMatcher` y `reusePin` (`claves_configuracion_pinning.bloque_oxygen_stage_pinning`) en su `VERIFICAR`; en el de `reusePin`, también las `pendientes_de_configuracion` que lo nombran y el `hallazgo_N4_escalado` de `alcance.precondiciones_bloqueantes`, que es el disparador del escalamiento; y una sección «Referencias de la ingesta» con el id y el estado de `precondiciones_bloqueantes` y `pendientes_del_mapeo`, más el resto de `pendientes_de_configuracion` (`edf-orquestador` `references/03` §3e, regla 2). La salida sigue siendo reproducible byte a byte: el ajuste de línea usa `textwrap` con ancho fijo y no corta `[PM]` ni `RG-nnn`. `--verificar` exige «Estado en el insumo» en esos tres `VERIFICAR`. `--verificar --insumo` exige además que el sha256 de la cabecera sea el del insumo y que cada `VERIFICAR` y cada referencia lleven los `[PM]`, `[A:*]` y `RG-nnn` que trae el insumo. La plantilla del bloque tiene cuatro huecos de párrafo nuevos y el disparador genérico «si el valor vigente ya es false, también se escala (N4)». La plantilla del insumo (`edf-analisis/assets/templates/yaml-skill-pinning.yaml.tpl`) añade la entrada `identityMatcher` y explica qué se copia. El generador rechaza un insumo sin la entrada `identityMatcher` o sin `estado`. Pruebas: `tests/test_regresion_hf81_hf82_pinning.py` (insumo sintético derivado del fixture de evals y mutaciones que borran los marcadores). El cruce con el insumo existe solo en Python: `evals/verificar-artefacto.ps1` no lo tiene.
- HF-82 (P2, AUD-P-27): la plantilla del bloque ya no cita «steering 11 §6 #7» como fuente del matcher (esa fila sigue abierta para otras ingestas). El `VERIFICAR` de `identityMatcher` toma la decisión y la fuente que declara el insumo (`estado` y `fuente` de su entrada), y `--verificar --insumo` marca la cita de steering cuando el insumo no la hace.

- Pendiente conocido: `edf-pinning/evals/verificar-artefacto.ps1` no hace el cruce con el insumo ni exige «Estado en el insumo» (su equivalente Python sí, `render_bloque_colombia.py --verificar --insumo`).

## 1.9.13 — 2026-11-25

Revisión no sustantiva de un insumo ya aprobado (HF-80, corrida E2E SISBEN; autorizada por el aprobador en INT-082). No se tocó nada de `ejecuciones/`.

### edf-orquestador
- **HF-80. `references/03` §3d-bis (nuevo).** §3c (insumo a `propuesto`, transición suspendida, N+1 a `no_iniciada`) obligaba, con N+1 aprobada y sucesoras aprobadas, a desaprobarlas en cascada (regla 7b) aunque el cambio del insumo fuera una clave de prueba, un comentario o una cita. §3d-bis lo resuelve para cambios **no sustantivos**, que cumplen todas: (a) los desplegables regenerados son idénticos a los aprobados quitando comentarios; (b) solo cambian pruebas, fixtures de prueba, comentarios, citas o metadatos del insumo; (c) no cambia ninguna decisión, alcance, riesgo ni marcador (`[C]`, `[P]`, `[PM]`, `[A:]`); (d) el insumo no gana ni pierde dependencias de preguntas o riesgos. Procedimiento: el insumo sigue `aprobado` con el hash anterior hasta la nueva aprobación (como §3d), re-auditoría por diferencia con evidencia de (a)-(d), nueva aprobación `tipo: artefacto` del insumo y de cada artefacto regenerado con el mismo riesgo, evento `correccion`, sin suspender transiciones ni re-aprobar etapas. Decide el aprobador de la etapa con justificación escrita; no aplica a insumos `critico` (ni a `state_calculation`): siempre §3c. Referencias cruzadas en §3c y §3d; `prompts/03-registrar-aprobacion.md` explica cómo registrarla.
- **Regla 7g en `tools/validar-expediente.py`.** Una aprobación `tipo: artefacto` (`decision: aprobada`) de un artefacto de `insumos/` que no es la primera del insumo, hecha mientras alguna dependencia de su etapa tiene `transicion_habilitada` y la última aprobación `tipo: transicion` de esa dependencia hacia la etapa es anterior a la re-aprobación (orden: `timestamp` y, a igualdad, número de APR), es hallazgo salvo que: `condiciones` traiga el marcador `revisión no sustantiva (§3d-bis)` (sin distinguir tildes ni mayúsculas), `justificacion` cite (a), (b), (c) y (d), el riesgo no sea menor que el de la primera aprobación y el actor sea `Desarrollador`, `PO` o `Aprobador designado`. Con el marcador también es hallazgo si el insumo es crítico (riesgo del artefacto o de alguna de sus aprobaciones, o etapa `state_calculation`) o si no hay aprobación anterior del insumo. La vía §3c sigue válida sin marcador: transición suspendida, o re-aprobada después del insumo (historial de la corrida: ART-010 APR-005 → APR-006, mismo timestamp). El expediente de la corrida sigue en `EXPEDIENTE VALIDO`.
- Pruebas: `tests/test_validar_expediente.py` (`test_7g_*`: aceptado, sin marcador rechazado, crítico rechazado, evidencia/riesgo/aprobador, vía §3c, transición suspendida, marcador sin aprobación anterior, marcador sin tildes, `main`) y `tests/test_regresion_e2e_gobierno.py` (`test_ref03_documenta_revision_no_sustantiva_de_insumo`).

## 1.9.12 — 2026-11-25

Lote final de la corrida E2E SISBEN (HF-13, 42, 44, 45, 47..55, 65..67, 78, 79; HF-56 queda como propuesta de diseño).

### Lote final de la corrida E2E SISBEN (defectos del framework; `ejecuciones/sisben-e2e/hallazgos-framework.md`)

**edf-validation**
- HF-13: `archivo.nombre` admite `supuestos` (IDs de `decisiones-y-abiertos.md`). El generador escribe `// ASSUMPTION <ID>` junto a `NombreArchivoSpec` (hueco `marcas_supuesto_nombre`, vacío sin la clave: el ejemplo no cambia), `manifest["supuestos"]` lo lista y `check_supuestos_resueltos` lo cruza. Pruebas: `test_hf13_*`.
- HF-42: `references/interpretar-salida.md` ya no fija `customReasonForAutomaticRejectionEnabled = true` (SISBEN histórico): lo fija el insumo de Acceptance.
- HF-54: advertencia en SKILL y checklist sobre la tabla de lookup duplicada si el fork comparte un `oxygen-lookup-inner.conf`.

**edf-acceptance**
- HF-44: el esquema declara la convención `ruta_` de `archivo.claves_de_prueba[].clave`. `verify_spec` falla con una clave `ruta_*` sin separador de directorio; un valor con ruta sin el prefijo da un aviso (no bloquea insumos ya aprobados: el de la corrida da el aviso por `otra_fuente`, AUD-A-19). El ejemplo renombra `otra_fuente` → `ruta_otra_fuente` y se regenera (`SISBENAcceptanceExpressionsSpec.scala`: el nombre de la clave y un comentario). Pruebas: `scripts/tests/test_lote_final.py`.

**edf-curation**
- HF-45: `resumen.json` separa `claves_omitidas_por_severidad` (niveles_no_almacenar) de `claves_omitidas_por_nulas` (omitir_si_nulas).
- HF-48: con `extension_subscriber_relation`, el Spec Scala trae un caso sintético FIJO del respaldo (componente faltante → aceptado + `subscriberRelation:COMPONENTE_FALTANTE`), fuera del fixture; sigue `copia_de` hasta el campo de entrada.
- HF-49: comentario de RF-CUR-10 según `NivelesNoAlmacenar`/`NivelesAnular`, no «severidad 3 / 0» fijo.
- HF-50: cita `runbook-ejecucion.md §2` en lugar de «§fork».
- HF-51: checklist: `outputEventType` = event type de la spec con `ASSUMPTION` o `RESUELTO CUR-PA04`.
- HF-52: la réplica Python sigue a Java: `String.trim` (solo ≤ U+0020, el NBSP se conserva) y regex ASCII (`re.ASCII`). Caso NBSP en las dos suites (`TransformationsSpec.scala.tpl` y `test_lote_final.py`).
- HF-53: `NIVEL_DESCONOCIDO` va con el campo curado (`<destino>:NIVEL_DESCONOCIDO`, uno por destino); `ERROR_INTERNO`, `NIVEL_DESCONOCIDO` y `COMPONENTE_FALTANTE` documentados como motivos defensivos fuera de la lista cerrada de la spec (anotar en PA-007).
- HF-54: misma advertencia de lookup duplicado en SKILL y checklist.
- HF-55: `MANIFEST.json` con `sha256` en cada entrada de `archivos` y de `marcas_sintetico` (que pasa a `{ruta, sha256}`).
- Ejemplo regenerado: MANIFEST (hashes), `resumen.json` (clave nueva vacía), `FieldMapping.scala` (comentario de motivos), `SISBENCurationProcessor.scala` (comentario y `NIVEL_DESCONOCIDO` con el destino), `TransformacionesSpec.scala` (caso NBSP), `SISBENCurationProcessorSpec.scala` (cita del runbook). `curated-events.json` no cambia.

**edf-pinning**
- HF-65: la sección «Modo Colombia» de la plantilla del bloque tiene cabecera propia y una VERIFICAR por ruta HOCON que lee el motor (`oxygen.stage.pinning.paths.*`, `identityMatcher`, `reusePin`, `nearNeighborBlockSize`, `pinningVleRange`, `groupSSR`, `paths.pinnedReferenceDir`, `oxygen.stage.curation.paths.curatedDir`, integración estática con HBase, `*-common-application.conf`; `clusterSplitter` e `INPUT_REF_DIR` con nombre `[PM]`); `[P]` en el mecanismo del colapso.
- HF-66: generador mínimo `scripts/render_bloque_colombia.py --insumo … [--contrato …]`: valida el insumo con `tools/verificar-insumo-pinning.py`, copia literal la sección y rellena sus huecos; reproducible.
- HF-67: `evals/verificar-artefacto.ps1` con `-Modo propio|colombia` y `-PropuestaDir`: `groupSSR` evaluado fuera de comentarios, chequeos de EVAL-PIN-12..14. Equivalente Python: `render_bloque_colombia.py --verificar <bloque> [--dir-propuesta <dir>]`. Pruebas: `tests/test_lote_final_framework.py`.

**edf-synthesis**
- HF-78: `evals/verificar-artefacto.ps1` con `-Modo propio|colombia` (en Colombia: 0 líneas activas y las 11 VERIFICAR, sin exigir la raíz) y chequeo de `"handler": null`; advertencia «nunca `handler: null` en el JSON» en el SKILL (paso 3) y en la plantilla del GDD.
- HF-79: cita del default local de `consistencyCheck` (`oxygen-config-default-local.conf:459-468`; `orchestration :460-464`, `datasetFormat :465-468`) en la plantilla del bloque.

**edf-analisis y transversal**
- HF-42: plantillas de la etapa 0 (`contexto-ingesta`, `mapeo-campos`, `dependencias`, `plan-de-ruta`) sin fila «Estado | PROPUESTO» (HF-32).
- HF-47: la cabecera de un insumo lleva la leyenda literal del steering `05` §3 (`[PM]` = pendiente-manual; lo que propone el modelo es `[P]`); leyenda en `contrato-curation-pinning.md.tpl`.
- HF-79: `precondiciones_bloqueantes` nombra la condición, no su valor del momento (`_cabecera-yaml-skill.yaml.tpl`); `python` → `python3` en los SKILL, references, checklists y LEEME de las skills (no en los hooks: los instaladores reescriben el intérprete, ni en `edf-statecalc`/`edf-orquestador`/`.kiro/specs`, fuera de este lote).

**No corregido en este lote**
- HF-56 (diseño, Orquestador) — propuesta: admitir en el esquema de `etapa` un `ref_aprobacion` por sucesora (`transiciones: [{a: <etapa>, habilitada, ref_aprobacion}]`) y que la regla 7a valide cada una.
  Mientras tanto, documentar en `references/03` que con dos sucesoras la segunda transición solo consta en `aprobaciones[]` y el validador debe buscarla ahí.

## 1.9.11 — 2026-11-25

Correcciones de la auditoría del insumo de State Calculation de la corrida E2E SISBEN (`ejecuciones/sisben-e2e/auditorias/statecalc.md` §3, HF-73 a HF-77). Mismo patrón que Pinning (1.9.8/1.9.9) y Synthesis (1.9.10). No se tocó nada de `ejecuciones/`.

### Herramientas
- **HF-73 (P1, defecto 1). `tools/verificar-artefactos-etapa.py statecalc`.** `select`/`groupBy`/`aggregates[].field` se cruzan con el registro Foundation: el nombre final de cada campo (un `name` `a.b` queda como `b`, `FoundationFunctions.scala:68-71`) y los inyectados; un `aliases[]` pasa con aviso «solo con aliasEnabled = true [PM]» (`FoundationStateCalculator.scala:103-105`). Antes rechazaba la configuración válida con alias y empujaba a un DERIVED con el nombre del alias. Opción nueva `--source-spec <source-spec-curation.yaml>`: un DERIVED cuyo `name` no es clave curada publicada es hallazgo (vale null siempre); un `value` en un DERIVED es aviso. También: `field.X` de un CALCULATED sin campo Foundation (o de un CALCULATED posterior), nombres repetidos en `fields[]` y `name` de un CALCULATED o de una sección con `where` que no sirve como sufijo de una función JavaScript (`QueryFunctions.scala:75-82`, `FoundationFunctions.scala:52-56`: una sección `#sisben` con `where` daba `ARTEFACTOS OK`). La salida imprime avisos `!` que no cambian el código. `verificar_calculation` sigue devolviendo solo hallazgos; `verificar_statecalc` devuelve hallazgos y avisos.
- **HF-74 (P1, defecto 2). `tools/verificar-claves.py`.** Un DERIVED se cruza por `name` (`FoundationFunctions.scala:24-35`; en `campos_a_generar` y el `nombre_en_foundation` de un DERIVED de `mapeo_campos`), no por `value`. Las referencias `field.X` de un CALCULATED se cruzan con los campos Foundation del insumo (DERIVED, no DERIVED declarados antes, alias con aviso) y los inyectados (`pin`, `dataSource`, `subscriber`, `subscriberRelation`, `asOfPeriod`, `parentEventIds`), no con las claves curadas: nueva salida `X NO ES CAMPO FOUNDATION` (rc 1). `field.pin` ya no se marca. Sobre el insumo de la corrida: `Claves publicadas por Curation: 34 · citas revisadas: 119` / `RESULTADO: claves coherentes.` (rc 0; las 4 citas nuevas son los `name` de sus 4 DERIVED).
- **HF-77. `verificar-artefactos-etapa.py statecalc --modo {propio,colombia}`** (por defecto `propio`). Con `--modo colombia`: toda sección habilitada tiene `where` y el `where` lee `dataSource`, `subscriber` o un campo de `--campo-fuente` (repetible); con `--campos-existentes` / `--secciones-existentes` (el foundation / calculation compartido en JSON, o un nombre por línea) ningún campo, alias ni sección repite un nombre existente; sin esas listas, aviso.

### edf-statecalc (HF-75, HF-77)
- **HF-75 (P1, defecto 3).** En un CALCULATED `field` es el registro Foundation (`FoundationStateCalculator.scala:52-63`): `return field.standardizedIdType` sin el DERIVED `standardizedIdType` vale null. El golden `sisben-camino-feliz` (y `-corrida2`) declara los DERIVED `standardizedIdType` (INTEGER) y `standardizedIdNumber` antes de los CALCULATED, como el fixture del motor (`statecalc-foundation-local.json:369-379`); igual los fixtures defectuosos que copian el camino feliz (siguen con un solo defecto). `references/esquema-foundation-calculation.md` §1, `edf-analisis/references/logica-statecalc.md` §5.1, `assets/foundation-fields.json.template` y el paso 2 del SKILL lo explican. `verificar-artefacto.ps1` (solo texto, no se ejecutó) espera en P04 4 campos (2 DERIVED de origen + 2 CALCULATED) y P07 admite los DERIVED; `probar-arnes.ps1` ajusta los patrones. `evals.json` 1.2.0 (EVAL-SC-04, -07).
- **HF-77 (P1, defecto nuevo). Modo Colombia.** `SKILL.md` sección «Modo Colombia» y `references/modo-colombia.md` (nuevo): la ingesta entrega (1) entradas `fields[]` para el foundation compartido sin repetir un `name` ni alias (un nombre duplicado gana para todas las fuentes, `ContextUtils.scala:15-19`), (2) secciones con `where` de filtro por fuente (sin él MOST_RECENT_VALUE toma el registro más reciente de cualquier fuente, `MostRecentValue.scala:20-24`; el `where` depende de `[A:OQ-TR-2]`) y `name` sin `#`, y (3) la lista de verificación del fork, con el **modo delta** (`SparkStateCalculator.scala:187-188, 207-213, 246-271`: un PIN sin cambios conserva su XPM anterior). Plantillas de Foundation y Calculation con la sección «MODO COLOMBIA». `esquema-foundation-calculation.md` §2.2 y `logica-statecalc.md` §5.6: con `groupBy`, un `where` vacío da `[]`, no `null`. EVAL-SC-14 nuevo.
- Se quitó la afirmación «para SISBEN ya se confirmó que el passthrough resuelve el caso» y la cita a `Diseño/templates-scala/statecalc/README.md` (no existe; contradice HU SISBEN R-26) del SKILL (descripción y «Qué nunca hace») y de `decisiones-pendientes.md` §5; el ejemplo histórico de `edf-analisis` la marca SUPERADO. El caso de 25 campos queda rotulado como ejemplo histórico del piloto.

### Orquestador y edf-analisis (HF-77)
- `templates/estado-ingesta.seed.json` trae el modo Colombia de State Calculation: ART-071 = entradas `fields[]` para el foundation compartido sin nombres existentes; ART-072 = secciones con `where` de filtro por fuente y `name` sin `#` (riesgo `critico`); ART-073 = CA1 en el XPM compartido con la lista de verificación del fork como precondición (nombres, modo delta, `aliasEnabled`, JDK/Nashorn). `references/04-contratos-por-skill.md`, etapa 6: tabla por modo y nombres de modo propio; DIF-4 ya no dice «passthrough confirmado para SISBEN». `prompts/00-iniciar-ingesta.md`, paso 2: «Modo de State Calculation» (si las fuentes no lo dicen, pregunta bloqueante de `state_calculation`).
- `edf-analisis/assets/templates/yaml-skill-statecalc.yaml.tpl` declara `modo_colombia` (`aplica`, `filtro_fuente`, `nombres_existentes_verificados`, `modo_delta`) y anota que un DERIVED se lee por `name` y que `field.X` necesita su DERIVED. `logica-statecalc.md` §5.6 remite al modo Colombia.

### Steering (HF-76, P2, defecto 4)
- `07` §5.7: el patrón de flag por ingesta (`isSisben`) queda **condicionado a `[A:OQ-TR-2]`** (solo filtra dentro de un `where` Nashorn); una configuración solo DERIVED no depende de Nashorn; el passthrough no basta para R-26. `migrate.md:12-16` (JDK 11 del motor InnerSource) figura como antecedente, no como cierre: faltan el JDK del runtime del fork de Colombia y la decisión de Experian. `06` §6 #3 lo repite.

### Pruebas
- `tests/test_verificar_artefactos_etapa.py` (`test_hf73_*`, `test_hf74_*`, `test_hf75_*`, `test_hf77_*`), `tests/test_verificar_claves.py` (`test_hf74_*`, `test_hf75_*`; `test_statecalc_derived_y_scripts` reescrita con la semántica nueva) y `tests/test_regresion_e2e_statecalc.py` (nuevo: textos, fixtures, `.ps1` como texto, `evals.json`, semilla contra el esquema y validador con una etapa `state_calculation` de modo Colombia aprobada, 04, 00 y la plantilla del insumo).

## 1.9.10 — 2026-11-25

Correcciones de la auditoría del insumo de Synthesis de la corrida E2E SISBEN (`ejecuciones/sisben-e2e/auditorias/synthesis.md` §2-§3, HF-68 a HF-72). Mismo patrón que Pinning en 1.9.8/1.9.9 (HF-57, HF-59, HF-63). No se tocó nada de `ejecuciones/`.

### edf-synthesis y Orquestador
- **HF-68 (P1, defecto 1). Modo Colombia de Synthesis.** Una corrida de Synthesis lee un solo GDD, un solo diccionario y un solo `customRulesFile` y procesa todo el HC de Colombia (`SparkConsistencyChecker.scala:241-245`); el SKILL y la plantilla suponían un bloque por ingesta. Ahora:
  - `SKILL.md`, sección nueva «Modo Colombia»: no se escribe ninguna clave compartida; la entrega es (1) las entradas del GDD de la ingesta (ART-061), que se integran en el GDD compartido sin duplicar ni modificar `name` existentes, (2) el bloque solo de comentarios con una línea `VERIFICAR <ruta HOCON completa>` por clave (ART-062), incluidas las lecturas `.get` sin valor por defecto (AUD-S-03), y (3) la verificación de las reglas compartidas (AUD-S-02). `references/decisiones-pendientes.md` §6.
  - `assets/consistency-application-block.conf.template`: sección «Modo Colombia» (todo comentario) con 11 claves `VERIFICAR oxygen.stage.consistencyCheck.*` y sección «Fuera de modo Colombia» con el bloque propio.
  - Orquestador: `templates/estado-ingesta.seed.json` trae el modo Colombia (ART-061 = entradas del GDD para el GDD compartido; ART-062 = lista de verificación, obligatorio, riesgo alto); `references/04-contratos-por-skill.md`, etapa 5: tabla de artefactos por modo y qué cambia en modo propio; `prompts/00-iniciar-ingesta.md`, paso 2: «Modo de Synthesis» (si las fuentes no lo dicen, pregunta bloqueante de `synthesis`). `edf-analisis/assets/templates/yaml-skill-synthesis.yaml.tpl` declara `modo_colombia.aplica`.
- **`tools/verificar-artefactos-etapa.py synthesis --modo {propio,colombia}`** (por defecto `propio`, que sigue exigiendo la raíz y `customRulesFile` no nulo). Con `--modo colombia` exige que el bloque sea solo comentarios, sin `{{huecos}}`, con cada clave de `CLAVES_VERIFICAR_COLOMBIA` en una línea `VERIFICAR` con su ruta completa; no exige raíz ni `customRulesFile`. El modo se indica explícitamente, no se detecta por un comentario del bloque. En modo propio, un bloque solo de comentarios da la pista «verifícalo con --modo colombia» (AUD-S-11).

### Semántica de claves (HF-69, P1, defecto 2)
- `eventTypeList` guarda **tipos de archivo** (`listFileTypes`, `SparkConsistencyChecker.scala:46`) y no filtra eventos: solo se usa con `checkFileTagEnabled` para el `voidIndicator` (`:87`, `:119-131`). `dateType` y `checkFileTagEnabled` no agrupan por periodo (el periodo sale de `getPeriod`, `HCUtil.scala:109-124`). Corregido en `edf-analisis/references/logica-synthesis.md` §4.1, `edf-synthesis/SKILL.md` paso 4, `references/convenciones-oxygen-synthesis.md` §2, la plantilla del bloque y la plantilla del insumo, que ya no pre-llena `["{{ingesta}}"]` (queda `""` con la explicación). `evals.json` EVAL-SYN-10 y el fixture Jurad hablan de fileTag.

### Herramientas (HF-70, P1, defecto 5)
- `tools/verificar-claves.py <ingesta-id>` sale con **2** si no existe `expedientes/<id>` o su carpeta `insumos/` en la raíz (antes: «nada que cruzar» con 0, falso verde), y `--dir <carpeta>` inexistente también da 2. «Nada que cruzar» (0) queda solo para una carpeta que existe sin pares. Los dos verificadores documentan `--dir` para corridas fuera de la raíz; `verificar-insumo-pinning.py` ya salía con 2 y ahora lo dice con la pista de `--dir`.

### GDD v2 (HF-71, P2, defectos 3 y 4)
- `logica-synthesis.md` §5.1 y `diccionarios-oxygen-synthesis.md` §1: raíz `"version": 2` y tabla de claves de `DictionaryFieldV2` (`DomainDictionaryV2.java:46-56`); v1, `struct` y `singleValued` solo como históricos.
- `campos_a_generar[]` tiene forma: `{name, description, handler}` en la plantilla del insumo. `verificar-claves.py` acepta `nombre_en_gdd` como alias deprecado (con aviso) y avisa de entradas sin nombre. El fixture `yaml-skill-synthesis-jurad-sintetico.yaml` usa `name` + `description`.

### Evals y references (HF-72, P2)
- `evals/evals.json` 1.2.0: EVAL-SYN-04 ya no espera un GDD vacío para SISBEN (spec §12, HU R-25: sus campos van LFP, sin `handler`); EVAL-SYN-13 cubre el modo Colombia. `verificar-artefacto.ps1` (solo texto) ya no presenta `-ExpectEmptyFields` como el caso SISBEN.
- `SKILL.md` y EVAL-SYN-02 ya no citan `Diseño/templates-scala/synthesis/README.md` (no existe): el precedente es la spec de la ingesta §12. El ejemplo SISBEN de `edf-analisis` se rotula histórico en el SKILL y en `LEEME.md`.
- `edf-analisis/references/fuentes/curation-pinning-sisben.md` §6 y §8 llevan la nota «SUPERADO PARA SISBEN (RG-010, HF-72)»: manda la spec.

### Pruebas
- `tests/test_regresion_e2e_synthesis.py` (nuevo: texto de SKILL, 04, 00 y plantillas; la semilla valida contra el esquema y el validador acepta una etapa `synthesis` de modo Colombia aprobada; `evals.json`; references), `tests/test_verificar_artefactos_etapa.py` (`test_hf68_*`: los dos modos, cada clave VERIFICAR, CLI) y `tests/test_verificar_claves.py` (`test_hf70_*`, `test_hf71_*`).

## 1.9.9 — 2026-11-25

Correcciones de la re-auditoría del insumo de Pinning de la corrida E2E SISBEN (`ejecuciones/sisben-e2e/auditorias/pinning.md` §6, AUD-P-14 a AUD-P-16): HF-57/HF-59 no habían llegado al Orquestador.

### Orquestador
- **HF-63 (P1, AUD-P-14). Artefactos de Pinning según el modo.** La semilla, el contrato de la etapa 4 y el prompt 00 exigían en modo Colombia un matcher propio, un `identifying-attributes.json` y un bloque «con reusePIN = false», que `edf-pinning` ya no genera: la etapa no se podía aprobar (regla 7e) o empujaba a generarlos. Ahora:
  - `templates/estado-ingesta.seed.json` trae el modo Colombia: ART-051 (matcher) y ART-052 (`identifying-attributes.json`) con `obligatorio: false` y «no aplica en modo Colombia»; ART-053 es el bloque HOCON de la ingesta sin claves compartidas, con la lista de verificación de las claves compartidas, sin redefinirlas ni escribir `reusePin` (obligatorio, riesgo alto).
  - `references/04-contratos-por-skill.md`, etapa 4: tabla de artefactos por modo (propio / Colombia) y qué cambia el Orquestador en modo propio (ART-051 y ART-052 obligatorios; ART-053 «con reusePin declarado»). `reusePIN` en modo Colombia es el valor de la fuente como dato; no se escribe.
  - `prompts/00-iniciar-ingesta.md`, paso 2: el modo se toma de la spec y la HU (matcher compartido de Colombia → modo Colombia; si no lo dicen, pregunta bloqueante de `pinning`); «ingesta nueva» ya no se traduce en escribir `reusePIN = false` en modo Colombia. `references/01-flujo-etapas.md` §5 dice lo mismo de `reusePIN`.
  - Prueba: `tests/test_regresion_e2e_pinning.py` (`test_hf63_*`: la semilla valida contra el esquema; el validador acepta una etapa `pinning` de modo Colombia aprobada sin matcher propio y la rechaza con 7e si el matcher es obligatorio; 04 y 00 nombran los dos modos).

### tools/verificar-insumo-pinning.py
- **HF-64 (AUD-P-15).** En modo Colombia, `valor_a_escribir` de una clave compartida debe **empezar** por «no se escribe» / «no se redefine»: `"false (no se escribe hasta cerrar PA-009)"` o `"0 (no se redefine)"` ya no pasan. El nombre de la clave se compara sin distinguir mayúsculas (`reusePIN` = `reusePin`). El insumo de la corrida sigue dando «insumo de Pinning OK». Pruebas: `tests/test_verificar_insumo_pinning.py` (`test_hf64_*`). No se revisa todavía `pendientes_de_configuracion` (sus entradas llevan `estado`, no `valor_a_escribir`).

### edf-analisis
- **HF-64 (AUD-P-16).** `assets/templates/yaml-skill-pinning.yaml.tpl`, `modo_colombia.umbral_y_matcher_determinista.estado`: `[A:<ID>]` mientras la pregunta siga abierta y bloquee la etapa; con verificación diferida (`edf-orquestador/references/03` §3e), `[PM] (RG-nnn)` con el riesgo que la registra; `[C]` solo con el código del fork citado. Prueba: `test_hf64_plantilla_distingue_a_de_pm_con_verificacion_diferida`.

## 1.9.8 — 2026-11-25

### Orquestador
- **HF-62. Verificación diferida de hechos fuera del repositorio** (`references/03` §3e): la parte no verificable de una pregunta (p. ej. una clase compartida del fork) pasa a un riesgo alto que bloquea la integración y la certificación, siempre que ningún artefacto dependa del hecho (corrida E2E SISBEN, PA-008). Prueba: `tests/test_regresion_e2e_gobierno.py`.

Correcciones de la auditoría del insumo de Pinning de la corrida E2E SISBEN (`ejecuciones/sisben-e2e/auditorias/pinning.md`, HF-57 a HF-61).

### edf-pinning
- **HF-57 (P1, AUD-P-01).** En modo Colombia la skill **nunca escribe `reusePin`**. La clave es global de la aplicación de Pinning (`SparkPinner.scala:223, 409`): `false` renumera los PIN de todas las fuentes (`:979-985`) y el escenario «persona existente recibe ese PIN» solo se cumple con `true` (`:888-905`). «ingesta nueva → `reusePIN = false`» significa que la ingesta no tiene generación previa propia; cambiar la clave de la aplicación compartida es N4 y se escala. Cambios: SKILL «Modo Colombia», `assets/pinning-application-block.conf.template` (sección «Modo Colombia», solo comentarios de verificación; el valor de la fuente va como dato, `{{REUSE_PIN_VALOR_FUENTE}}`), `edf-analisis/assets/templates/yaml-skill-pinning.yaml.tpl` (`valor_en_fuente` + `valor_a_escribir: "no se escribe en modo Colombia …"`, ya no un booleano) y `edf-analisis/references/logica-pinning.md` §4.1 y §8.0 (nuevo).
- **HF-58 (AUD-P-09).** Advertencia del colapso silencioso: con `ISIdentityMatcher` o la lista de ejemplo (`nationalId`, `firstName`, `cellPhone`) y eventos de Colombia, todos los atributos valen `""` y todas las identidades se agrupan en una antes de compararse (`SparkPinner.scala:1756-1770`; `:676`, `:719-723`). Nunca se heredan como «arranque» en modo Colombia. En el SKILL, la plantilla del bloque, `logica-pinning.md` §9 y la plantilla del insumo.
- **HF-59 (AUD-P-10, -11).** `SKILL.md` ya no se contradice: en modo Colombia no se redefine **ninguna** clave compartida (`identifyingAttributesFile`, `identityMatcher`, `reusePin`, `domainDictionaryFile`, `clusterSplitter`, `nearNeighborBlockSize`, `pinningVleRange`, `groupSSR`); solo se verifica. `evals/evals.json` 1.2.0 agrega EVAL-PIN-12 (reusePin), EVAL-PIN-13 (colapso) y EVAL-PIN-14 (claves compartidas), con el fixture `evals/fixtures/yaml-skill-pinning-colombia-sintetico.yaml`. `references/decisiones-pendientes.md` registra HF-57 a HF-59.

### Steering y edf-analisis
- **HF-60.** Steering `11` §1 y §6 #2: el lector está en `oxygen-pinning` del workspace (`PinningIOUtils.scala:23-46`, `OxygenIOReaderUtils.scala:72-75`, con la rama `INPUT_REF_DIR`); queda `[A:oxygen-core]` lo que vive en oxygen-core (`TaggedWritableEvent.toTaggedCuratedEvent`, construcción de `TaggedIdentity`). `yaml-skill-pinning.yaml.tpl` agrega `modo_colombia.umbral_y_matcher_determinista` (texto de la spec, lectura del matcher, diferencia, estado) y `reglas_matching_por_campo.aplica`. Modo 2 de `edf-analisis` documenta el verificador nuevo.
- **HF-61 (AUD-P-05).** El framework no citaba `EventPinner.scala:64-65` (solo los insumos de la corrida, que no se tocan). Steering `11` §1 y §3 dejan dicho que `EventPinner` no se usa en el batch y que la evidencia de «un `null` lanza» es `ISIdentityMatcher.scala:46-54`, solo para el matcher de referencia.

### Herramientas
- **Nuevo `tools/verificar-insumo-pinning.py` (HF-60).** `python3 tools/verificar-insumo-pinning.py <ingesta-id>` (o `--dir <carpeta>`, o `--archivo <yaml> [--contrato <md>]`). Errores: secciones de la plantilla, estado/aprobador en la cabecera, `valor_resultante` con slots no `[C]` o con `[A:*]`, en modo Colombia una clave compartida (también `reusePin`) con valor listo para escribir, el matcher o la lista de referencia, lista o pesos regenerados, y claves de identidad ausentes de la tabla §1 del contrato. Avisos: contrato ausente, claves del contrato no citadas, `reusePin` sin `valor_en_fuente`, citas de `EventPinner`. Sobre el insumo de la corrida reporta exactamente AUD-P-01.

### Pruebas
- `tests/test_regresion_e2e_pinning.py` (texto y plantillas de HF-57 a HF-61; `evals.json` válido con los casos nuevos) y `tests/test_verificar_insumo_pinning.py` (herramienta nueva).

## 1.9.7 — 2026-11-25

Correcciones de la corrida E2E SISBEN: lote de cierre (commit a205649) y Curation (commit 955bed3).

### Steering
- **HF-46. `09` §5.1 #2 (artefacto que depende de `[A:<ID>]`) se mide por la `etapa_afectada` de la pregunta**, como la condición 4 desde 1.9.1; un `[A:<ID>]` sin pregunta registrada bloquea siempre (corrida E2E SISBEN, INT-044). Prueba: `tests/test_regresion_e2e_gobierno.py`.

### Orquestador
- **HF-43. §3d no decía qué estado tiene el artefacto durante la revisión.** Sigue `aprobado` con el hash anterior hasta la nueva aprobación (regla 7e). Prueba: `tests/test_regresion_e2e_gobierno.py`.

### Corregido (lote de cierre de la corrida E2E SISBEN: HF-26, HF-27, HF-29 a HF-33)

- **HF-26 (`edf-acceptance`).** El schema admite `validatedRecordJson: null`, que es lo que emite Validation en los
  eventos marcador (`SparkValidator.scala:303`). La plantilla del fixture ya lo escribía como `null` (filtro `json`);
  `SKILL.md` lo documenta en el contrato «Marcadores». Los casos existentes no cambian. Pruebas: `test_hf26_*`
  (`scripts/tests/test_correcciones_197.py`).
- **HF-27 (`edf-validation`).** `references/interpretar-salida.md` tiene una sección nueva, «Comparar dos corridas»:
  se excluyen `eventId` y `keys` (UUID de los registros `SIN_CLAVE`) y se compara por `lineage.recordHash`
  (multiconjunto). Prueba: `tests/test_regresion_e2e_validation.py::test_hf27_*`.
- **HF-29 (`edf-acceptance`).** La tabla de supuestos de `decisiones-y-abiertos.md` es un catálogo genérico y ya no
  cita datos de un fixture («900005», «5 directorios»). El checklist pide declarar en la entrega los supuestos que
  imprime el generador para esa spec. Se ajustó `test_supuestos_de_la_spec_iguales_a_los_del_documento` y hay
  pruebas nuevas, `test_hf29_*`, que cubren una spec sin S-ACC-02 y con texto propio. El ejemplo usa el texto del
  catálogo.
- **HF-30 (`edf-acceptance`).** Los restos del SISBEN histórico quedan rotulados «ejemplo histórico (no es fuente)»
  en `inventario-plantillas.md`, `dsl-config-reference.md` §4 y `patrones.md`. F-07 a F-09 remiten a la spec de la
  ingesta. Prueba: `tests/test_regresion_e2e_acceptance.py::test_hf30_*`.
- **HF-31 (`edf-acceptance`).** El checklist acepta documentos sintéticos declarados como tales por la spec o con
  prefijo `SINT`, y mantiene `eventId` `SINT-*`. Prueba: `test_hf31_*`.
- **HF-32 (`edf-analisis`).** La cabecera de los insumos no lleva estado ni aprobador: el estado vive solo en
  `estado-ingesta.json`. Cambios: SKILL.md Modo 2, `_cabecera-yaml-skill.yaml.tpl`, `contrato-curation-pinning.md.tpl`
  y `yaml-skill-synthesis.yaml.tpl`. Los ejemplos quedan rotulados como históricos (`LEEME.md` y un comentario en la
  cabecera). Prueba: `tests/test_regresion_e2e_analisis.py`.
- **HF-33 (`edf-acceptance`, AUD-A-16, -17).** ACC-TPL-05 construye `AcceptanceCondition` con el quinto argumento
  `result = false` explícito y tiene una prueba nueva del `filePattern` con `archivo.claves_de_prueba`, que usa el
  mismo recorte de extensión del motor (`FilenameUtils.removeExtension`, dos veces con `errorIn`) y `String.matches`.
  Se regeneró el ejemplo `assets/examples/sisben/generated/.../SISBENAcceptanceExpressionsSpec.scala`. Pruebas:
  `test_hf33_*`.

### edf-curation y tools/verificar-claves.py (auditoría de Curation, corrida E2E SISBEN)

#### Corregido
- **HF-34 (AUD-C-01, P1):** la transformación `original` ya no recorta espacios. Publica el valor recibido tal cual y solo da nulo si falta o es `null`. Por eso el escenario de HU SISBEN §5.3 da `numeroDocumentoOriginal = " 0001000000101"`. Hay `Transformaciones.original` y `<F>AcceptedRecord.crudo` en Scala, y `original()` en `curation_reference.py`. Las demás transformaciones siguen recortando. La prueba Scala generada ahora espera el valor con su espacio.
- **HF-35 (AUD-C-05):** el override `subscriberRelation` descarta los `errorCode` nulos, como `curateEvent`, y hace toda la extracción dentro del `try`, así que ya no lanza. Además reutiliza el registro que acaba de curar `curateEvent` (memoria por hilo, `relacionDesde`) y no cura cada registro dos veces.
- **HF-37 (AUD-C-08):** `tools/verificar-claves.py` lee del contrato solo la tabla de §1 (desde `## 1` hasta el siguiente `## `; sin esa sección, la primera tabla). No toma en cuenta `subscriber`, `subscriberRelation` ni el resto de los campos inyectados. `parametros.campo_advertencias` cuenta como clave publicada.
- **HF-39 (AUD-C-10):** `MANIFEST.json` y las 11 plantillas firman `edf-curation`, no `edf-curation-stage`.
- **HF-40 (AUD-C-04, -07):** en el fixture generado, `lineage.fileAsOfDate` es el último día del periodo AAAAMM a las 00:00 en `zona_asofdate_etapa_anterior` y `fileTag` sale de `tipo_por_prefijo`, como los emite Validation. Si el nombre no coincide quedan en `0` y `""`. `references/especificacion-sisben.md`, `dsl-config-reference.md`, el SKILL y `curation-block.conf.tpl` rotulan las referencias del SISBEN del piloto como históricas, y el SKILL ya no las cita como fuente.
- **HF-41 (AUD-C-13):** el efecto «Vaciado del campo con preservación» (`<campo>_original`) queda documentado como no soportado por `edf-curation`, en el SKILL, en `references/alcance-y-glosario.md` y en la tabla de efectos de steering `07` §5.1.

#### Nuevo
- **HF-36 (AUD-C-06):** clave opcional `supuestos_resueltos: [{id, fuente}]`, el mismo mecanismo que `edf-validation` 1.9.2 (AUD-V-08). Cada marca `ASSUMPTION <ID>` sale como `RESUELTO <ID> (<fuente>)`, sin su «; confirmar …» o «; verificar …», y `MANIFEST.json["supuestos_resueltos"]` lista los IDs con su fuente. La generación falla si el ID no tiene marca en la salida, si se repite o si es `C-CUR-02`. Las marcas de las plantillas se normalizaron a `ASSUMPTION <ID>: …`. Sin la clave, nada cambia.
- **HF-38 (AUD-C-09):** `homologacion_tipo_documento.tabla` admite un valor vacío o `null` para un código que esté en `pendientes` (p. ej. `"7": null`). Si el código no está en `pendientes`, la generación falla. El CSV sintético trae la fila con `cod_experian` vacío. El comportamiento no cambia: ese código no entra a la tabla embebida ni se consulta en el lookup.

#### Ejemplo regenerado
- `assets/examples/sisben/generated` y `expected`: cambian por la firma de la skill, el texto de las marcas, el código nuevo (HF-34, HF-35) y las pruebas Scala nuevas. En `fileAsOfDate`/`fileTag` del fixture cambian por HF-40. El CSV 202 trae la fila `7` porque el ejemplo declara ahora `"7": null` (HF-38). Los `curatedRecordJson` no cambian.

#### Pruebas
- `edf-curation/scripts/tests/test_correcciones_197.py` (HF-34, HF-35, HF-36, HF-38, HF-39, HF-40), `tests/test_regresion_e2e_curation.py` (texto de HF-40 y HF-41, claves nuevas y el escenario cur-0004 de la corrida E2E) y cuatro pruebas nuevas de HF-37 en `tests/test_verificar_claves.py`.

## 1.9.6 — 2026-11-25

### Corregido
- **HF-28 (AUD-A-14). Comentario engañoso sobre `customReasonForAutomaticRejectionEnabled`** en `edf-acceptance/assets/templates/acceptance-block.conf.tpl`: ahora explica qué hace con `true` y con `false` (default del motor). Ejemplo de referencia regenerado. Prueba: `test_hf28_comentario_e4_no_engana`.

## 1.9.5 — 2026-11-25


### Orquestador
- **HF-25. Revisión de artefactos de una etapa ya aprobada** (corrida E2E SISBEN: las correcciones HF-16..18 cambian código de Validation ya aprobado). `references/03` §3d: regenerar, re-auditar por diferencia y nueva aprobación `tipo: artefacto` con hashes nuevos; la etapa no se desaprueba si no cambian insumo, alcance ni riesgo. Prueba: `tests/test_regresion_e2e_gobierno.py`.
Defectos del framework que encontró la corrida E2E SISBEN en la etapa Acceptance (`ejecuciones/sisben-e2e/auditorias/acceptance.md` §2-§3) y el lote pendiente de la re-auditoría de Validation (`validation.md` §7). Las claves nuevas son opcionales y la clave vieja sigue aceptada: el insumo de Validation de la corrida sigue dando `source-spec OK (22 campos, 29 códigos)` y el de Acceptance genera con `--audit` (rc 0) y simula 9/9. Las propuestas de `ejecuciones/` no se regeneraron.

### Corregido (`edf-acceptance`)
- **HF-19 (corrida E2E SISBEN, AUD-A-10 / defecto 1). La skill presentaba otra versión de SISBEN como «SISBEN».** La columna de la tabla de expresiones del `SKILL.md` pasa a «Ejemplo de forma (no es fuente)» y dice que los valores salen de la HU y la spec de la ingesta. `references/especificacion-sisben.md` queda rotulada «EJEMPLO HISTÓRICO» (como AUD-V-13 en Validation), ya no fija precedencias y el SKILL no la cita como fuente. Se quitó «prellenado» de la descripción. Prueba: `tests/test_regresion_e2e_acceptance.py`.
- **HF-20 (defecto 2).** Plantillas, `manifest.yaml`, el schema, `render_templates.py` y el ejemplo firman `edf-acceptance` (antes `edf-acceptance-stage`), como AUD-V-10. Prueba: `test_hf20_*`.
- **HF-21 (defecto 3).** El schema genérico exigía `expresiones_propuestas_sisben`. La clave es `expresiones_propuestas`; la vieja se acepta como alias deprecado (una de las dos, no ambas) y el generador imprime `aviso  expresiones_propuestas_sisben está deprecada…`. Prueba: `test_hf21_*`.
- **HF-22 (defecto 4).** Con `severidades.habilitado: false` basta `{habilitado, estado}`; el resto se exige solo al habilitarla (`if/then`, como `contextual_override`). Prueba: `test_hf22_*`.
- **HF-23 (AUD-A-01 / defecto 5). Umbral alternativo.** Clave opcional `fixture.umbrales_alternativos: [{umbral, casos: [{id, registros_validos, registros_totales, esperado: aceptado|rechazado, reason_code_esperado?}]}]`. ACC-TPL-05 genera la prueba «umbral alternativo …», que evalúa `accept` y las condiciones con el umbral sustituido sobre registros sintéticos con QS binario, sin otra configuración desplegable. `simular_decision.py` evalúa los mismos casos. La regla de una sola escala de la configuración no cambia. El generador exige que el umbral esté en [0, 1], sea distinto de `calidad.umbral` y se pueda sustituir, y que `registros_validos <= registros_totales`. `reason_code_esperado` es obligatorio con `rechazado`. Sin la clave, la salida es igual. Prueba: `test_hf23_*` (HU §5.2: con 0.95, 19/20 se acepta y 47/50 se rechaza con `SISBFA00001`).
- **HF-24 (AUD-A-08, -09).** `simular_decision.py` compara cada archivo con `decision_esperada`, `reason_code_esperado` y el `esperado_registro` de cada evento: agrega `coincide`/`diferencias` a la salida JSON, imprime un resumen en stderr y sale con 1 si algo no coincide. El comentario de ACC-TPL-05 ya no dice que con `customReasonForAutomaticRejectionEnabled` el motor siempre registra el `reasonCode`: lo registra solo si alguna condición de `reject` es verdadera sobre los eventos del marcador. Prueba: `test_hf24_*`.

### Corregido (`edf-validation`)
- **HF-16 (corrida E2E SISBEN, AUD-V-27).** Sin tipo o sin número, la clave de duplicado era el contenido de la fila, así que dos filas idénticas sin número se agrupaban (spec §6, VAL-SP03). Ahora es única por registro: `claveDuplicado(spec, valores, unico)` y la sobrecarga del processor con un UUID (el motor la calcula una vez por registro), y en la réplica el número de línea. Pruebas: Scala en `FieldValidatorsSpec` y `<Fuente>ValidationProcessorSpec`; Python `test_hf16_dos_filas_identicas_sin_numero_no_se_agrupan`.
- **HF-17 (AUD-V-28).** Ninguna prueba aislaba RA-02. `nombres_de_prueba` deriva ahora un nombre que viola solo RA-02, con offset adelantado (`+1400`, el 1.º del mes siguiente a las 00:00:00 y el reloj en el último día del mes de referencia). Cada prueba generada del nombre comprueba además que sin su regla el nombre es válido. `FieldValidatorsSpec` prueba las tres reglas aisladas. Pruebas: `test_hf17_*` (generador y réplica, incluido `SISBEN_EXPERIAN_202612.20261201000000+1400.txt` con reloj 2026-11-30).
- **HF-18 (AUD-V-29).** `Campos.separar` y `split_row` quitan solo el `\r` final de una línea CRLF antes de partir. Con `encoding`, el motor parte el archivo por `"\n"` (`SparkValidator.scala:503`) y dejaba el `\r` en el último campo de `validatedRecordJson`. Pruebas: Scala en `FieldValidatorsSpec`; Python `test_hf18_*`, donde CRLF da lo mismo que LF.

### Pruebas
- Acceptance 146 + 1 omitida (antes 127 + 1), 147 con `pyhocon`. Validation 220 + 7 omitidas (antes 209 + 7), 227 con `pyhocon`. Curation 106 + 2, sin cambios. Herramientas 126 (antes 123). `auditar-skills.py`: 0 silencios y 0 obsoletas.
- Ejemplos regenerados. En Acceptance (`assets/examples/sisben/generated/`) cambian la firma de las cabeceras (HF-20) y el comentario del Spec (AUD-A-09); `expected-output.yaml` no cambia. En Validation cambian `FieldValidators.scala` (HF-16, HF-18), `FieldValidatorsSpec.scala` (pruebas de HF-16, -17 y -18), `SISBENValidationProcessorSpec.scala` (prueba de HF-16) y los hashes de `manifest.json`; `resumen-prevalidacion.json` no cambia.

### Sin corregir aquí
- AUD-A-02..07 y AUD-A-11 son del insumo o del expediente, AUD-A-12 es del motor y PA-006 la decide el Desarrollador. Para cubrir AUD-A-01 en la corrida, el insumo debe declarar `fixture.umbrales_alternativos` y la propuesta debe regenerarse.
- La compilación de los Scala generados sigue sin certificar (F-01).

## 1.9.4 — 2026-11-24

### Corregido
- **HF-14. La suite de `edf-validation` dependía del insumo de la corrida E2E.** `test_insumo_e2e_sigue_verificando_y_acepta_las_claves_nuevas` fallaba con `KeyError: 'valores'` en cuanto el insumo pasó a la v2. Ahora sirve con v1 y v2.
- **HF-15. Supuesto resuelto que seguía pidiendo confirmación.** Al marcar `RESUELTO <ID>`, `resolver_supuestos` quita el «; confirmar …» de la misma línea (lo dejaba en `lookups-<fuente>.conf`, F-12). Prueba: `test_hf15_supuesto_resuelto_no_pide_confirmacion`.

## 1.9.3 — 2026-11-24

### Corregido
- **HF-12. Revisión de un insumo ya aprobado** (corrida E2E SISBEN, Validation). El framework no decía qué hacer cuando el insumo de una etapa que ya empezó tiene que cambiar: el validador (regla 7b) rechazaba el expediente y no había procedimiento. `edf-orquestador/references/03-gobierno-riesgo-aprobacion.md` §3c lo define: el insumo vuelve a `propuesto`, se suspende la transición y la etapa siguiente vuelve a `no_iniciada`, se re-aprueba el insumo y luego la transición. Prueba: `tests/test_regresion_e2e_gobierno.py`.

## 1.9.2 — 2026-11-24

Defectos del framework que encontró la auditoría independiente de la etapa Validation de la corrida E2E SISBEN (`ejecuciones/sisben-e2e/auditorias/validation.md`, dictamen RECHAZADO). Las claves nuevas del source-spec son opcionales: el insumo actual de la corrida sigue dando `source-spec OK (22 campos, 29 códigos)` y su prevalidación sigue igual a la spec §15. Para que la propuesta cambie hay que regenerarla.

### Corregido (P0)
- **AUD-V-01. `validate[]` y `metrics[]` sin `filePattern`** (corrida E2E SISBEN, AUD-V-01). El motor elige cada elemento con `data.filePattern.get` (`SparkValidator.scala:1436-1449`, `:955`): sin la clave fallaba en cada archivo. `validation-block.conf.tpl` lo emite en `validate[0]` y `metrics[0]`, `dsl-config-reference.md` lo marca obligatorio y `verificar_hocon.py` falla si falta (la propuesta rechazada ahora da «HOCON con problemas»).

### Corregido (P1)
- **AUD-V-02. Reglas de fecha del nombre de archivo.** Claves opcionales en `archivo.nombre`: `periodo_no_futuro`, `recepcion_no_futura` y `recepcion_desde_inicio_periodo`. Usan los grupos `periodo`, `marca_tiempo` y `offset` del regex y, si no se cumplen, dan `codigos_especiales.nombre_archivo`. Capa A: `NombreArchivoSpec` con las tres banderas (por defecto `false`) y `RecordValidator.validarNombre(spec, ruta, ahora)`. El processor usa `Instant.now()`, `prevalidar_archivo.py` usa `--hoy` (fin del día en la zona de la fuente) y las pruebas generadas usan `fixture.fecha_referencia`. Se genera una prueba por regla activa con un nombre derivado del fixture, y el generador comprueba que el fixture cumpla las reglas.
- **AUD-V-03. «Solo ceros» sobre el valor normalizado.** Nuevo tipo de regla `solo_ceros` (`ReglaEntreCampos.SoloCeros`). Da el código si el valor sin espacios no está vacío y es solo `0`: 16 ceros y `00 00` ahora lo dan. `valor_con_codigo_propio` no cambia.
- **AUD-V-05. `validatedRecordJson` con el valor recibido.** `comoMapa` usa `Campos.crudo`, sin trim. La validación sigue con `Campos.valor`.
- **AUD-V-06. Lookups con `lookupHome`.** `file = ${oxygen.application.paths.lookupHome}"/<archivo>"`, la forma de todos los confs del motor. `catalogos[].archivo` es una ruta relativa, y una absoluta o con `..` se rechaza. `verificar_hocon.py` resuelve la sustitución con un valor sintético. Cómo resuelve oxygen-core un nombre relativo sigue sin verificar: no está en el repo.

### Corregido (P2)
- **AUD-V-08.** Clave opcional `supuestos_resueltos: [{id, fuente}]`. Si la spec de la ingesta ya fija un valor, la marca sale como `RESUELTO <ID> (<fuente>)` y el ID no queda en `manifest["supuestos"]`. Se reescribieron sin «provisional» ni «inferido» las marcas F-11, VAL-PA04 y VAL-SP07.
- **AUD-V-09 (parte framework).** `fixture.casos[].esperado.grupo_duplicado` (una prueba por grupo, por ejemplo con ceros a la izquierda), `fixture.nombres_invalidos` (prueba generada y verificada) y prueba del header con los nombres fuente.
- **AUD-V-10.** `manifest.skill` y las cabeceras dicen `edf-validation`.
- **AUD-V-11.** La regla dura 7, el checklist §1 y el Paso 1 mandan las discrepancias de una ingesta a la entrega al Orquestador, nunca a `.kiro/`.
- **AUD-V-12.** El checklist tiene una nota vigente del generador Python. Las notas Java y de la corrida priorizada quedan rotuladas como históricas, y ADR-04 como superado.
- **AUD-V-13.** `especificacion-sisben.md` queda rotulada «ejemplo histórico» y el Paso 1 ya no la cita como fuente. Se actualizaron `interpretar-salida.md`, la fila F-08 y el runbook («7 tablas»).
- **AUD-V-15.** `07-contratos-frontera.md` §4 dice «quality score por registro» y §5.3 dice menores = tipos `1` y `2` del archivo (la spec de la ingesta manda). Mismo ajuste en `02-lexico-edf.md`.
- **AUD-V-16.** `prevalidar_archivo.py` valida el offset como `ZoneOffset.of`: `-2500` se rechaza.
- **AUD-V-17.** `listDuplicateEvents` reconstruye `TaggedValidatedEvent` con los 17 argumentos del motor (`Validator.scala:208-210`): se conservan `inferredAsDeleted` y `fileTag`. Compilación no certificada (F-01).
- **AUD-V-19.** `codigos-error-<fuente>.csv` se genera en `docs/`, fuera de la carpeta que se pega en el fork, y lista `OxygenDuplicate`.
- **AUD-V-21.** El inner se llama `validation-common-application-inner.conf` también en `10-piloto-sisben.md`.

### Pruebas
- Validation: 215 (antes 165 con `pyhocon`). Sin `pyhocon`: 208 pasan y 7 se omiten. Pruebas nuevas en `test_render_templates.py`, `test_prevalidar_archivo.py` y `test_verificar_hocon.py`. El ejemplo `assets/examples/sisben/generated/` se regeneró: cambian las cabeceras, el HOCON (`filePattern` y `lookupHome`), la Capa A, el evento, el processor, las pruebas, los hashes y la ruta `docs/codigos-error-sisben.csv`. `resumen-prevalidacion.json` no cambia.
- `tests/test_regresion_e2e_validation.py` (nuevo, 7 pruebas): las correcciones de texto. Herramientas: 121 (antes 114). Acceptance 127 y Curation 106, sin cambios. `auditar-skills.py`: 0 silencios y 0 obsoletas.

### Sin corregir aquí
- AUD-V-04, -07, -14, -18 y -20 son de la spec o del insumo y los decide el PO. AUD-V-09 también tiene una parte de insumo: los casos que falten en el Anexo A.
- No se regeneró la propuesta de `ejecuciones/`. Hay que regenerarla con el insumo actualizado.

## 1.9.1 — 2026-11-24

Cinco defectos del framework que encontró la etapa 0 de la corrida E2E SISBEN y que confirmó un auditor independiente (AUD-E0-10, -11, -13, -14 y -15).

### Corregido (P1)
- **AUD-E0-10. El bloqueo era global y no por etapa.** `edf-analisis/references/deteccion-ambiguedades.md` §4 trataba como bloqueante de la etapa 0 toda pregunta que cambiara «ningún insumo de etapa», y el gate de `edf-orquestador/references/04-contratos-por-skill.md` (y `01-flujo-etapas.md`) no distinguía etapa. Ahora el bloqueo se mide por `etapa_afectada`: una pregunta bloqueante detiene solo su etapa (el insumo, la generación, la aprobación y la transición hacia ella). El gate de la etapa 0 considera solo `etapa_afectada` ∈ {`analisis`, `validation`}. Una pregunta sin `etapa_afectada` cuenta para todas. Se alinearon la condición 4 de `03-gobierno-riesgo-aprobacion.md` («`etapa_afectada` N o N+1»), la plantilla `estado-ingesta.template.md` y el Paso 0 de `edf-analisis/SKILL.md`. `tools/validar-expediente.py`, regla 5: antes contaba las preguntas listadas en cada etapa y solo al aprobarla. Ahora cuenta las bloqueantes abiertas por `etapa_afectada` y revisa también la transición N → N+1 (preguntas de N o de N+1).
- **AUD-E0-11. Las skills mandaban partir del ejemplo SISBEN.** `edf-validation/SKILL.md` («Modo SISBEN pre-llenado») y `edf-analisis/SKILL.md` («Parte del ejemplo SISBEN de la etapa») contradecían `00-framework-edf.md` §6. El ejemplo difiere de la spec 1.0.2 (prefijos RT/EP, `SISBEN_ERR_001`, catálogo). Ahora el ejemplo es solo referencia de forma: los valores salen siempre de la HU y la spec, y nunca se copian del ejemplo, tampoco para SISBEN. El mismo ajuste se hizo en `edf-acceptance/SKILL.md` y `edf-curation/SKILL.md`, que tenían la misma instrucción, y en sus `LEEME`/`alcance-y-glosario.md`. Los seis ejemplos SISBEN de insumo empiezan con la cabecera `EJEMPLO DE FORMA, NO ES FUENTE`.

### Corregido (P2)
- **AUD-E0-13. Varios hechos por celda en `mapeo-campos.md.tpl`.** `05-convenciones.md` §8 declara la excepción explícita para la tabla de mapeo (formato de contrato). La plantilla explica en su cabecera el marcador `[A:*]`/`[PM]` por dimensión dentro de la celda, y que `Estado` resume la fila.
- **AUD-E0-14. Faltaban efectos en `07-contratos-frontera.md` §5.1.** Se agregan «nulo con advertencia» (sin `<campo>_original`), «descarte silencioso» (filtro) y «marca de duplicado no aceptado», más la columna «Etapa que lo produce». La plantilla de mapeo usa ese vocabulario exacto.
- **AUD-E0-15. Faltaba una casilla en `contexto-ingesta.md.tpl`.** El checklist de cierre empieza ahora por «Insumos obligatorios presentes y leídos» (`04-reglas-analisis.md` §4.3).

### Pruebas
- `tests/test_validar_expediente.py`: 7 pruebas nuevas de la regla 5. Una bloqueante de `state_calculation` no frena `analisis` ni la transición a `validation`, pero sí la transición `synthesis` → `state_calculation` y la aprobación de esa etapa.
- `tests/test_regresion_e2e_etapa0.py` (nuevo, 22 pruebas): comprueba en los archivos las cinco correcciones.
- Herramientas: 114 (antes 85). Validation 160, Acceptance 127 y Curation 106, sin cambios. `auditar-skills.py`: 0 silencios y 0 obsoletas.

## 1.9.0 — 2026-11-24

Auditoría de defectos del framework en todas las skills, las herramientas, los hooks y los instaladores. Detalle completo en `auditoria/informe-auditoria.md`: 37 hallazgos, 35 corregidos con prueba de regresión, 1 descartado tras verificarlo y 1 conocido y documentado.

### Nuevo
- `tools/auditar-skills.py`: auditoría repetible. Reporta errores silenciados sin la marca `SILENCIO-INTENCIONAL <ID>` y referencias al generador Java deprecado. Línea base: 19 y 11; al final, 0 y 0.
- `tools/verificar-artefactos-etapa.py`: reglas del motor para los artefactos de Synthesis (GDD v2, `customRulesFile`) y State Calculation (AGGREGATES).
- `auditoria/prompt-comparacion-manual.md`: revisión contra las implementaciones manuales, para hacer en el workspace con acceso a Bitbucket.

### Corregido (P0)
- Validation: un filtro que fallaba validaba menores de edad; `asOfDate` caía a 1970 sin avisar al motor.
- Curation: el domain dictionary usaba claves que el motor ignora; la red de seguridad tragaba errores sin log; `subscriberRelation` mezclaba formatos sin aviso; claves de identidad nulas que Pinning no tolera.
- Synthesis y State Calculation: nombres de campo errados que el motor no reporta (`verificar-claves.py` los cruza).
- Orquestador: el validador del expediente no exigía dependencias, insumo aprobado, evidencia o evidencia diferida, ni State Calculation crítico.
- Hooks: con un intérprete inexistente la compuerta de la etapa 0 fallaba abierta; los instaladores ahora configuran el que existe (y copian desde `.kiro/`, antes no copiaban nada).

### Corregido (P1 y P2)
- Footer de Validation, severidades y `manualReview` de Acceptance, lookup parcial y nivel nulo en Curation, claves de Pinning, `customRulesFile` de Synthesis, reglas AGGREGATES, validador más estricto (`--permisivo` para jsonschema ausente o PII), contadores de la bitácora, pruebas y documentación.

### Pruebas
- Validation 160 (antes 148), Acceptance 127 (116), Curation 106 (88), herramientas 85 (42).

### Sin verificar aquí
- Compilación y pruebas Scala, `instalar.ps1` y los verificadores `.ps1` (no hay JAR del framework ni PowerShell en este entorno).

## 1.8.0 — 2026-11-24

Dos defectos de `edf-validation` encontrados al comparar lo generado con la implementación manual de `oxygen-validation` (rama `feature/colombia_ifr_java17`).

### Corregido
- **El catálogo ocultaba las fallas del lookup.** `OxygenCatalogo` envolvía la consulta en `Try(...).getOrElse(false)`: si el lookup real fallaba, el registro salía como "valor fuera de catálogo" y nunca con el código interno de ADR-01. Ahora la lógica está en `CatalogoDeConsulta` (Capa A, sin `Try`), que propaga la falla a `validarRegistro`; `OxygenCatalogo` solo le pasa `Util.getLookup`. Dos pruebas nuevas en `FieldValidatorsSpec` usan ese adaptador con una consulta que responde y con una que lanza (antes las pruebas usaban catálogos en memoria y no pasaban por este código). ADR-01b.

### Nuevo
- **`archivo.metadata` en el source-spec (opcional)** para los miembros de `FileMetadata` que la plantilla no generaba: `min_frequency`, `sub_subscriber` y `additional_information` (firmas de la clase base del motor) y `miembros_adicionales` (miembro, tipo, valor y fuente) para lo que la clase base conocida no tiene, como `fileLoadType = FULLLOAD`. El framework no inventa firmas: las declara la spec, tomadas de la implementación de referencia. Sin el bloque, `FileMetadata` sale igual que antes. Validación de coherencia: un miembro no puede repetirse ni pisar los que ya genera la plantilla. ADR-05.
- Pruebas de la skill: 148 en verde, 4 omitidas sin `pyhocon` (antes 139). En el ejemplo SISBEN cambian `FieldSpec.scala`, el processor, `FieldValidatorsSpec.scala` y los hashes de `manifest.json`.

## 1.7.2 — 2026-11-18

### Corregido (`edf-curation`)
- **Comentarios del código generado que contradecían la spec.** El cierre del processor y de su prueba ya no es texto fijo: depende de la spec (`parte_manual_comentario`, `pruebas_pendientes_comentario`). Con una spec sin campos abiertos y con el nombre completo concatenado, no aparece ningún `TODO(manual)` y el comentario dice cómo se genera el nombre. Con la spec de ejemplo (que deja `nombreCompleto` y el enriquecimiento abiertos) salen los mismos `TODO(manual)` de antes.
- Comentario de `ConservarEnie` neutro (true conserva la Ñ, false la translitera), comentario del bloque HOCON sin tipos de archivo fijos (`REGULAR, RT y EP`) y nombre de la prueba de la Ñ.
- Lo anterior y `lookups_dir` (relativo a la carpeta de `fixture.entrada`) documentados en el esquema; el error de lookup faltante muestra la ruta buscada.
- Pruebas: 88 en verde, 2 omitidas sin `pyhocon`.

### Fuentes de SISBEN 1.0.2 (fuera de git)
- Formato de las advertencias de curación: `<campo curado>:<MOTIVO>`, sin el valor del dato (spec §10.1, §10.2 y §10.4; HU §5.3). Era un ejemplo de redacción distinto al que genera la skill (PA-005). Sin cambios de reglas.

## 1.7.1 — 2026-11-18

### Corregido (`edf-curation`)
- **`reglas_documento.por_tipo` vacío rompía la generación** ("huecos con valor vacío: reglas_documento_scala"; RG-014 de SISBEN). Es válido: significa la misma regla para todos los tipos. Ahora genera `ReglasDocumento` como `Map()` con un comentario.
- **`--solo-verificar` no detectaba fallas de generación.** Ahora hace en memoria el mismo cálculo que `--out` (fixture, lookups, salida esperada y las 12 plantillas rellenas) sin escribir nada: si pasa, la generación también pasa.
- Pruebas: 87 en verde, 2 omitidas sin `pyhocon`. El ejemplo SISBEN sale idéntico.

## 1.7.0 — 2026-11-18

La skill `edf-curation` solo genera artefactos: ya no compila nada ni necesita Java ni Maven. Con esto, ninguna skill del framework compila. Además, Curation puede concatenar campos curados (nombre completo) y la spec de cada ingesta fija qué pasa con los campos de severidad 3.

### Cambios
- **Generador en Python.** `scripts/render_templates.py` y `scripts/curation_reference.py` se reescribieron como traducción de `RenderTemplates.java` y `Referencia.java`. **Equivalencia comprobada:** con la spec de ejemplo de SISBEN, los 23 archivos salen idénticos byte a byte a la salida Java versionada, incluidos `MANIFEST.json` y `expected/`.
- **Transformación `concatenacion`** (RG-013 de SISBEN): une, en orden, los valores ya curados de campos anteriores con un separador, omitiendo nulos y vacíos; si todos faltan, nulo sin advertencia propia. Cambian el esquema, `FieldMapping`, `Transformaciones` (`concatenar`), el processor y `TransformacionesSpec`. `standardizedIdName` ya no va en `campos_abiertos`.
- **Política de severidad 3** documentada en el esquema y en `SKILL.md`: un nivel en `niveles_no_almacenar` omite la clave; en `niveles_anular`, la publica nula; fuera de las dos listas, la publica estandarizada (nula con advertencia si no se puede transformar). No requirió cambio de código.
- Generación todo o nada: se valida todo antes de borrar `--out`. Nuevo `--solo-verificar` (valida el source-spec sin escribir); `edf-analisis` lo usa para verificar el insumo de Curation.
- `SKILL.md`: regla "generar, nunca compilar"; pasos 3, 4 y 6 con Python; integración y compilación quedan al ingeniero en el fork. Actualizados `runbook-ejecucion.md` §0, `checklist-entrega.md`, `alcance-y-glosario.md`, `inventario-plantillas.md`, `decisiones-y-abiertos.md` (C-CUR-05, P2/CUR-PA01) y comentarios de las plantillas.
- Pruebas: `tests/test_render_templates.py` y `tests/test_curation_reference.py` traducen las suites Java y agregan concatenación, opción B y todo o nada; reemplazan `test_render.py` y `test_reference.py`. Suite del skill: 85 en verde, 2 omitidas sin `pyhocon`. Cobertura: `render_templates.py` 98,7 %, `curation_reference.py` 99,6 %, `hocon_check.py` 86,2 %.
- `scripts/java/` queda como referencia histórica (`NO-USAR.md`, `DEPRECADOS.md`).
- Steering `07`: la regla de concatenación de nombres la fija la spec de cada ingesta; para SISBEN queda resuelta. README: requisitos sin Java.

### Corregido
- `SKILL.md` de Curation citaba la ruta `.kiro/steering/…`, que su propia prueba de portabilidad prohíbe (fallaba desde la versión base).

### Fuentes de SISBEN (en `expedientes/sisben/fuentes/`, fuera de git)
- `spec-sisben.md` 1.0.1: §10.4 nuevo (los campos con severidad 3 se publican estandarizados; ninguna clave se omite) y §10.1 precisa `standardizedIdName`. `hu-sisben.md` 1.0.1: R-23 y un escenario nuevo en §5.3. Cierran PA-003 y RG-013 de Curation.

## 1.6.0 — 2026-11-18

La skill `edf-acceptance` solo genera artefactos: ya no compila nada ni necesita Java ni Maven. Mismo criterio que Validation en la 1.4.0.

### Cambios
- **Generador en Python.** `scripts/render_templates.py` pasa a ser el oficial. Se le agregó lo que tenía el generador Java: listado de supuestos (AC-27), regla "umbral en [0, 1]" (AC-04), regla "QS por registro binario" (AC-ACC-05), reporte de spec mal formada sin excepción, `jsonschema` obligatorio y lectura con o sin BOM.
- **Equivalencia comprobada:** con la spec de ejemplo de SISBEN (con y sin `--audit`), mismos archivos byte a byte y mismo reporte que Java; con 22 variantes de error, mismo código de salida y mismos errores en las mismas rutas.
- `SKILL.md`: regla "generar, nunca compilar"; el paso 2 usa Python; el paso 5 deja integración, compilación y ejecución al ingeniero. `runbook-ejecucion.md` §0 con Python.
- Pruebas: `tests/test_render_templates.py` vuelve a la suite con los casos de la suite Java. Suite del skill: 116 en verde, 1 omitida sin `pyhocon`. Cobertura: `render_templates.py` 94,46 %, `simular_decision.py` 96,40 %, `hocon_check.py` 100 %.
- Referencias actualizadas: `inventario-plantillas.md`, `decisiones-y-abiertos.md`, `checklist-entrega.md`, comentario del esquema, `simular_decision.py`. README: requisitos.
- `scripts/java/` queda como referencia histórica (`NO-USAR.md`, `DEPRECADOS.md`).

### Corregido
- Al ejemplo versionado `assets/examples/sisben/generated/` le faltaba `src/` (la prueba Scala y los eventos del fixture que cita `expected-output.yaml`). Se repuso con la salida generada. Explica las fallas de la suite Java de Acceptance registradas como F-FW-5.

### Pendiente
- `edf-curation` sigue con generador Java.

## 1.5.1 — 2026-11-18

Corrige el orden de la evidencia diferida de la 1.5.0, que dejaba un bloqueo circular.

### Corregido
- En la 1.5.0 la evidencia diferida se declaraba al aprobar la transición N → N+1. Pero esa transición exige el insumo de N+1 aprobado (condición 3), y el insumo de N+1 no se puede aprobar mientras la etapa N no esté `aprobada` (prompt `08`, paso 1). Ninguno de los tres pasos podía ir primero.
- Ahora (`edf-orquestador/references/03` §3b) la evidencia diferida se declara al **aprobar la etapa N** (`tipo: contexto`, riesgo `alto`, justificación del Desarrollador). La etapa pasa a `aprobada` con la evidencia en `null`; luego se aprueba el insumo de N+1 y luego la transición. Es el mismo orden de la etapa 0. Ajustados también `prompts/02`, `prompts/03` y `references/01` §6.

## 1.5.0 — 2026-11-18

El riesgo alto (N3) lo aprueba el Desarrollador con justificación escrita, y se puede avanzar de etapa con la evidencia del pipeline diferida. Decisión del Desarrollador.

### Cambios
- **Aprobación N3 sin visado obligatorio.** Basta la aprobación del Desarrollador con justificación escrita; el visado de los dueños del patrón (Ingesta 3) es opcional, solo si el Desarrollador lo pide. Archivos: `steering/06` §3 y §4, `steering/03` §8, `edf-orquestador/references/03` §2, `prompts/03-registrar-aprobacion.md`.
- **Evidencia diferida** (`edf-orquestador/references/03` §3b): una transición puede aprobarse sin evidencia del pipeline (condición 5) con riesgo `alto` y justificación del Desarrollador que diga "evidencia diferida". La etapa queda `aprobada` con la evidencia en `null` y se abre un riesgo "evidencia diferida de <etapa>" hasta reportarla (prompt `05`). `references/01` §6 y `prompts/02` la mencionan como vía prevista.
- Esquema y `validar-expediente.py` sin cambios: ya aceptaban una aprobación `alto` del Desarrollador con justificación.

### Sin cambios
- State Calculation (N4) sigue requiriendo `PO` o `Aprobador designado`.

## 1.4.0 — 2026-11-18

La skill `edf-validation` solo genera artefactos: ya no compila nada ni necesita Java ni Maven. Decisión del Desarrollador.

### Cambios
- **Generador en Python.** `scripts/render_templates.py` se reescribió como traducción del generador Java vigente (marcas `ASSUMPTION` con ID, supuestos del `manifest.json` derivados de las marcas, generación todo o nada, verificación de métricas) y pasa a ser el generador oficial. Con el ejemplo de SISBEN y con el Anexo A de `spec-sisben.md`, produce los mismos archivos byte a byte que la versión Java, incluido `manifest.json`.
- `scripts/spec_utils.py` y `prevalidar_archivo.py` verifican el source-spec con el generador Python; ya no llaman a ningún `.jar`. El prevalidador ahora muestra los errores del spec.
- `SKILL.md`: nueva regla "generar, nunca compilar" (prohibido `mvn`, `javac`, `java -jar`, `sbt`, `spark-submit`, Docker); los pasos 2 y 3 usan Python; el paso 7 deja la copia al fork, la compilación y la ejecución al ingeniero.
- `references/runbook-ejecucion.md`: tabla de quién hace cada paso (§1 a §3 la skill, con Python; §4 a §7 el ingeniero, en el fork).
- `scripts/java/` queda como referencia histórica (`NO-USAR.md`, `DEPRECADOS.md`).
- Pruebas: `tests/test_render_templates.py` traduce la suite Java (52 casos) y vuelve a la suite y a la cobertura. Suite del skill: 139 pruebas en verde, 4 omitidas sin `pyhocon`. Cobertura: `render_templates.py` 99 %, `spec_utils.py` 100 %, `prevalidar_archivo.py` 96 %, `verificar_hocon.py` 97 %.
- Referencias actualizadas: `checklist-entrega.md`, `inventario-plantillas.md`, `assets/examples/sisben/LEEME.md`, comentario del esquema, `edf-analisis/SKILL.md` (verificación mecánica) y `edf-orquestador/references/04-contratos-por-skill.md` (evidencia de Validation). README: requisitos.

### Corregido
- Al ejemplo versionado `assets/examples/sisben/generated/` le faltaba `processor/SISBENValidationProcessor.scala`, aunque su `manifest.json` lo listaba. Se repuso con la salida generada. Era la falla de "1 de 39" de `mvn verify` en Validation registrada como F-FW-5.

### Pendiente
- `edf-acceptance` y `edf-curation` siguen con generador Java: hay que pasarlos a Python igual que Validation.

## 1.3.1 — 2026-11-17

Cierra los huecos que la etapa 0 de SISBEN encontró con la versión 1.3.0.

### Cambios
- **Precedencia de los datos de la ingesta** (`steering/00` §6): cuando el steering o una `reference` dejan abierto un dato de la ingesta (`[A:*]`, `[PM]`, `OQ-*`) y la HU o la spec lo responden, la respuesta es `[C]` para esa ingesta. Ya no se registra como supuesto. `edf-analisis/references/deteccion-ambiguedades.md` §7 agrega ese caso y el de los ejemplos del framework a "qué no es una ambigüedad".
- **Registro global de preguntas** (`steering/01` §0.4): no viaja con el framework; si no está en el workspace, los IDs `OQ-*`, `PT-*`, `CQ-*` se citan como constan, sin reportarlo como hallazgo.
- `steering/07` §2.1: los campos que agrega el proceso los declara la spec de cada ingesta (se quitan los "3 campos internos sin nombre" de SISBEN).
- `steering/11` §5 y §6: el ejemplo curado se alinea con la spec de SISBEN (identificadores como texto, `standardizedId*`, `subscriberRelation`); los pendientes #4 a #8 quedan resueltos para SISBEN por su spec.
- `steering/03` §9 #11 (`OQ-TR-4`): resuelto para SISBEN por su spec (sí pasa por Synthesis).

## 1.3.0 — 2026-11-17

Flexibiliza el framework: cada ingesta se configura solo con su HU y su spec. Se quitan los valores y las preguntas pegados al piloto SISBEN. Decisión del Desarrollador.

### Cambios
- **Contrato del archivo genérico.** El framework no fija delimitador ni ningún otro valor del contrato: los declara la spec de cada ingesta (cualquier carácter). Si la spec no declara una dimensión, es pregunta abierta bloqueante. Archivos: `steering/07` §2 y §4, `steering/04` §9, `edf-orquestador/prompts/00` paso 2, `edf-analisis/SKILL.md`.
- **Fuente oficial informativa.** Deja de ser pregunta de apertura obligatoria y bloqueante; si las fuentes no la declaran se registra `indeterminado` sin abrir pregunta. Declararla o cambiarla ya no eleva el riesgo a alto. Archivos: `edf-orquestador/prompts/00` y `02`, `references/03` §1, `SKILL.md`, `templates/estado-ingesta.schema.json` (descripción), `steering/02`, `edf-analisis/references/deteccion-ambiguedades.md`, `assets/templates/contexto-ingesta.md.tpl`.
- **Sin preguntas predefinidas.** El Orquestador ya no siembra PA-001..PA-004 en SISBEN: registra solo las preguntas que dejan abiertas la HU y la spec. Archivos: `prompts/00` paso 4, `steering/10`, `specs/orquestador/certificacion.md` (C-1 a C-4), `specs/orquestador/tasks.md`.
- **Datos de apertura desde las fuentes.** El Orquestador toma de la HU y la spec los datos de apertura y pregunta solo los que falten. Business Light Code y rutas desconocidas quedan `null`.
- **Plantilla del expediente genérica.** `templates/estado-ingesta.seed.json` ya no trae valores de SISBEN (contrato, rutas, jerarquía, preguntas); los artefactos usan `<Fuente>`. Sigue validando contra el esquema 1.1.0.
- **`steering/10-piloto-sisben.md`** pasa a ser contexto histórico: no fija valores; remite a `expedientes/sisben/fuentes/`.
- **`steering/07` §5.6 y §5.7:** las reglas de consistencia y la llave de unicidad las declara la spec de cada ingesta (se quitan `CONS-SISBEN-001/002` y los nombres legados `NUMERO_IDENTIFICACION`/`TIPO_IDENTIFICACION`).

### Sin cambios
- Gobierno: aprobaciones, bitácora, checklist de bloqueo, riesgo de State Calculation (N4) y compuerta de la etapa 0.
- Esquema del expediente (sigue en 1.1.0) y skills de etapa.

## 1.2.0 — 2026-11-13

Hace cumplir la compuerta de entrada de la etapa 0: la HU y la spec de Confluence son obligatorias. Hasta ahora solo existía como texto (`docs/Compuertas-Entrada-Insumos.md` §2, A1 a A12) y en `sisben-e2e` el análisis arrancó sin la spec (SUP-T-010).

### Nuevo
- `tools/verificar-insumos-etapa0.py`: busca en `expedientes/<id>/fuentes/` un archivo que empiece por `HU` y otro por `spec` (sin distinguir mayúsculas, no vacíos). Si no están, acepta las rutas que el usuario indique y que se registren en `fuentes/rutas-fuentes.json` (`{"hu": "...", "spec": "..."}`). Si falta alguno, sale con código 2 y dice cuál o cuáles faltan.
- `.kiro/hooks/compuerta-etapa0.json` (formato `v1`, acción `command`):
  - `PromptSubmit`: bloquea el prompt que pide iniciar o continuar una ingesta si falta algún insumo. Bloquea solo en el IDE.
  - `PreToolUse` (`fs_write|str_replace|fs_append`): bloquea la escritura en `expedientes/<id>/` mientras falte algún insumo. `expedientes/<id>/fuentes/` está exenta para poder colocar las fuentes y registrar sus rutas.
- `tests/test_verificar_insumos.py` y `tests/test_hook_compuerta.py` (`python -m unittest discover -s tests`).

### Cambios
- Texto estándar de la compuerta en A1 a A12: "La HU y la spec de Confluence son obligatorias. Si falta alguna, el análisis no arranca: se dice cuál falta y se detiene." Archivos: `steering/00`, `03`, `04` (§3 paso 1 y casilla nueva en §4.3), `09` (§5.2), `edf-analisis/SKILL.md` (descripción, Paso 0, Modo 1), `references/deteccion-ambiguedades.md`, `assets/templates/contexto-ingesta.md.tpl`, `edf-orquestador/references/04-contratos-por-skill.md` y `prompts/00-iniciar-ingesta.md`.
- `steering/00` §2: el layout pasa a opcional en la columna de insumos (contradicción C6).
- `instalar.ps1` e `instalar.sh`: los mensajes listan el hook y el script nuevos.

### Corregido (alineación de los skills con `Motor-Oxigen/`)
- **Versión de Java del motor.** Los runbooks de `edf-validation`, `edf-acceptance` y `edf-curation` decían JDK 17 (y que el `pom.xml`/`Dockerfile` del repo lo exigían). Los `pom.xml` (`maven.compiler.source/target = 11`), los `Dockerfile` (`openjdk-11-jdk`), los README y los `migrate.md` de las seis etapas dicen JDK 11. Java 17 queda como requisito solo del generador de cada skill (`scripts/java/`).
- **Descripciones de `edf-synthesis` y `edf-statecalc`.** El front-matter tenía los acentos y la flecha convertidos en `?` ("configuraci?n", "campo?handler"). Es el texto con el que se decide cuándo activar cada skill.
- **Clave HOCON del domain dictionary en `edf-curation`.** Se citaba `oxygen.stage.consistency.paths.domainDictionaryFile`, que es la ruta del objeto Scala (`SparkCurator.scala`). La clave HOCON real es `oxygen.stage.consistencyCheck.paths.domainDictionaryFile` (`oxygen-config-default-local.conf`). Se corrigió en `curation-block.conf.tpl`, en el fragmento de ejemplo generado y en `references/dsl-config-reference.md`.

### Limitaciones
- El hook `PreToolUse` no cubre escrituras hechas con comandos de shell.
- El hook `PromptSubmit` deduce el id de la ingesta del texto del prompt. Si pide iniciar o continuar sin id, deja pasar con un aviso y el hook `PreToolUse` bloquea la primera escritura.
- Los expedientes que ya existen sin `fuentes/` (por ejemplo `sisben-e2e`) quedan bloqueados para escribir hasta tener la HU y la spec en `fuentes/` o su ruta en `rutas-fuentes.json`. Decisión del usuario: no se creó manifiesto para `sisben-e2e`.
- Siguen pendientes R1 y R2 del documento de compuertas (regla en `validar-expediente.py` y campo `fuentes_entrada[]` en el esquema).

## 1.1.2 — 2026-11-06

Versiona las correcciones que se hicieron al generador de `edf-curation` durante la prueba E2E de SISBEN (`expedientes/sisben-e2e/`, BIT-0052). Hasta ahora estaban aplicadas en `.kiro/skills/edf-curation/` sin subir `VERSION` ni `CHANGELOG`. Informe: `docs/resultados-e2e-2026-11-06.md`.

### Corregido
- **F-FW-10.** El esquema `source-spec` y el generador admiten fechas ISO `uuuu-MM-dd` en `parametros.formatos_fecha`. El fixture y la implementación de referencia Java también las leen.
- **F-FW-11.** El processor generado sobrescribe `subscriberRelation` con `<standardizedIdType>_<standardizedIdNumber>` cuando el `source-spec` declara `extension_subscriber_relation`, y conserva el del evento aceptado si falta algún componente (decisión D14). La firma del gancho `CurationProcessor.subscriberRelation(event)` **no se verificó** contra Oxygen (F-01): si es otra, el Scala no compila.
- **F-FW-13.** El generador acepta `pendientes: []` en la homologación de tipo de documento y genera `Set()`.
- **F-FW-14.** `Transformaciones.documento` convierte a mayúsculas el número de documento (plantilla `Transformations.scala.tpl` y referencia Java, con pruebas en Scala y en Java). `conservar_original` no cambia.

### Archivos afectados
- Según BIT-0052 y las marcas de fecha del archivo (el workspace no es un repositorio git y no hay diff): `edf-curation/SKILL.md`, `assets/checklist-entrega.md`, `assets/schema/source-spec.schema.yaml`, `assets/templates/` (`CurationProcessor`, `SourceProcessorSpec`, `Transformations`, `TransformationsSpec`), `references/` (`decisiones-y-abiertos`, `especificacion-sisben`, `interpretar-salida`, `patrones`), `scripts/java/src/` (`Referencia`, `RenderTemplates` y sus pruebas) y las salidas esperadas de `assets/examples/sisben/` (regeneradas).
- La versión de la skill (`0.1.0` en `source-spec` y en `MANIFEST.json`) no cambia.

### Conocido, sin resolver
- **F-FW-12.** El generador no puede publicar un campo llamado `NUM_DOCUMENTO_SISBEN` (patrón de nombres). La prueba lo resolvió por decisión (`numeroDocumentoOriginal`), no por un cambio del generador.
- **F-FW-3.** `edf-curation/scripts/tests/test_hocon_y_portabilidad.py` falla: `SKILL.md` contiene `.kiro/`, que el propio test prohíbe. Vigente.
- **F-FW-5.** `mvn verify` falla en Validation (1 de 39) y Acceptance (2 de 54). Causa sin determinar.
- Hallazgos F-FW-15 a F-FW-17 y F-DOC-6 a F-DOC-8 del informe: sin cambios en esta versión.

### Sin propagar
- Este workspace no contiene la carpeta `kiro/` del repositorio fuente (solo la instalada, `.kiro/`). Si el repositorio fuente existe en otro lugar, debe recibir los cambios de `edf-curation` antes de la siguiente iteración.

## 1.1.1 — 2026-11-05

Integra en `edf-analisis` la skill externa `deteccion-ambiguedades` del paquete `analisis-edf`, como referencia. Es lo único del paquete externo que entra al framework.

### Nuevo
- `edf-analisis/references/deteccion-ambiguedades.md`: los seis patrones de ambigüedad, el criterio bloqueante / no bloqueante (en la duda, bloqueante), el formato de la pregunta abierta `PA-nnn` alineado con `preguntas_abiertas[]` y el gate de la etapa 0, y la sección de lo que no es una ambigüedad. Adaptada a las nueve dimensiones por campo (`07` §3), a los marcadores de `05` §3 y a las citas de `05` §6. Los casos reales se referencian a `04` §5.1, no se copian.

### Cambios
- `edf-analisis/SKILL.md` pasa de 1.0.0 a 1.1.0. Solo se añadieron líneas: fila en la tabla Referencias, remisión a la referencia en el Modo 1 (paso 3) y el Modo 2 (paso 2), y la regla explícita de que sin HU o sin spec de Confluence el análisis no arranca (`04` §3, paso 1; el SKILL no la decía).

### No entra
- Del paquete `analisis-edf` no se integró: el agente `analisis-requerimiento-edf`, la skill `mapeo-campos-edf`, el steering `07-reglas-por-campo-edf`, las plantillas, `certificacion.md`, `validar-analisis.py` ni el instalador. Decisión del usuario.
- Sin cambios en plantillas, steerings, esquema del expediente, `tools/` ni instaladores. Los cuatro artefactos de la etapa 0 conservan sus nombres.

### Sin ejecutar
- Ninguna herramienta `.py` (la máquina no tiene Python).

## 1.1.0 — 2026-11-04

Cierra lo que se pudo cerrar con la información disponible y deja el resto como bloqueos explícitos. Estado frente a las E2E: `docs/estado-e2e.md`.

### Nuevo
- **Omisión de etapa con firma del PO:** estado `omitida` + aprobación `tipo: omision` (actor PO o Aprobador designado, con justificación) en el esquema, el validador (regla 2d), `references/03` §4b y el prompt `09-omitir-etapa.md`. `omitida` no cuenta como aprobada por defecto. El Paso 0 de las 6 skills y el steering `00` §3 la reconocen.
- `tools/verificar-claves.py`: cruza las claves curadas entre `source-spec-curation.yaml`, `contrato-curation-pinning.md` y los tres `yaml-skill-*.yaml`.
- `edf-analisis/references/fuentes/`: `curation-pinning-sisben.md`, `curation-muric.md`, `pinning-muric.md` (copias de las fuentes aportadas por el usuario).
- `edf-analisis/assets/examples/sisben/LEEME.md`: desviaciones conocidas de los YAML originales.
- `docs/estado-e2e.md`.

### Cambios
- `edf-curation`: requisito de claves `standardizedIdType` y `standardizedIdNumber` (opción A, DA-11, DA-13); `standardizedIdName` y `NUM_DOCUMENTO_SISBEN` declarados en `campos_abiertos` porque el generador no concatena. El ejemplo SISBEN no se tocó (sus salidas esperadas se regeneran con Maven).
- `edf-pinning`: modo Colombia — reutiliza matcher y lista de atributos compartidos, no genera `IdentityMatcher` (P1, DA-12); se detiene en la bandera de fuente (`OQ-TR-6`).
- `edf-acceptance`: diseño de `MANUAL_REVIEW` a nivel archivo (DIF-1, DA-14); sin configurar hasta cerrar DIF-1.2/1.3/1.4.
- Plantilla `yaml-skill-pinning.yaml.tpl`: sección `modo_colombia`.
- Steering `03` §9: `OQ-TR-4`, `OQ-TR-5`, `OQ-TR-6`. Steering `11`: §2.1 (patrón MURIC) y §6 #3 cerrada, #5 decidida, #6–#8 nuevas.
- `references/04`: DIF-4 cerrada (scoring fuera de alcance, decisión del PO); DIF-1 parcial.
- El esquema sigue en 1.1.0: la 1.0.0 del framework no llegó a instalarse, así que no hay expedientes que migrar.

### Corregido
- Caracteres mal codificados introducidos por un script en el Paso 0 de las 6 skills.

### Sin ejecutar
- `validar-expediente.py`, `validar-expedientes.py` y `verificar-claves.py` no se han corrido (la máquina no tiene Python). Tampoco los generadores Java ni las pruebas pytest.

## 1.0.0 — 2026-11-04

Primera versión unificada. Integra en un solo paquete instalable las piezas que vivían en `Ingesta-edf/`, `transformacion-edf/` y `orquestador-edf/`. Las carpetas originales **no** se modificaron.

### Estructura
- Nuevo repo `edf-framework-IA/` con `kiro/` (se instala como `.kiro/`), `tools/`, `docs/`, `instalar.ps1`, `instalar.sh`, `VERSION`.
- Skills renombradas a `edf-<etapa>` (`name` del frontmatter = nombre de carpeta):
  `edf-validation-stage` → `edf-validation` · `edf-acceptance-stage` → `edf-acceptance` · `edf-curation-stage` → `edf-curation` ·
  `skill-configgen-pinning` → `edf-pinning` · `skill-configgen-synthesis` → `edf-synthesis` · `skill-configgen-statecalc` → `edf-statecalc` ·
  `orquestador-ingestas-edf` → `edf-orquestador`.
- No se copiaron `scripts/java/target/`, `__pycache__/` ni `.pytest_cache/` (se regeneran con `mvn verify` / `pytest`).

### Nuevo
- Skill `edf-analisis`: etapa 0 y análisis técnico por etapa. Produce los `source-spec-*.yaml` y los `yaml-skill-*.yaml`. Incluye `logica-pinning.md`, `logica-synthesis.md`, `logica-statecalc.md` (desde `transformacion-edf/Diseño/`), los tres YAML reales de SISBEN como ejemplo, y plantillas.
- Steering `00-framework-edf.md` (mapa de piezas, modelo de etapas, regla de habilitación, correspondencia de riesgo).
- Steering `11-contrato-curation-pinning.md` (contrato de frontera con la información aportada el 2026-11-04).
- Hook `validar-expediente.json` y `tools/validar-expedientes.py`.
- Paso 0 de habilitación en las 6 skills de etapa (lee el expediente; no lo escribe).
- `docs/arquitectura.md`, `docs/contratos/README.md`.

### Cambios de modelo
- **6 etapas + etapa 0**: se retiró `reception` del expediente (decisiones H-3/H-4). Esquema `estado-ingesta.schema.json` 1.0.0 → **1.1.0** (8 entradas de etapa, nivel de riesgo `critico`, roles `Dueno del patron` y `Aprobador designado`).
- Riesgo: taxonomía N1–N4 del steering `06`; `critico` (N4) exige justificación y aprobación del PO o del Aprobador designado (esquema + validador).
- State Calculation: compromiso Éxito y riesgo fijo N4. La regla de corte aplica también a `state_calculation`.
- Etapa 0: riesgo N1 `bajo` (clasificación fija de `06` §2.2).
- El steering propio del Orquestador (`00`–`04`) pasa a `edf-orquestador/references/`; `05-piloto-sisben` pasa a steering `10`.
- Contrato por skill (`references/04-contratos-por-skill.md`) alineado a lo que generan las skills reales; las diferencias con la especificación de requerimientos quedan como DIF-1..DIF-5.
- Steering `04` §1: el análisis también produce los `.yaml` de insumo (decisión del usuario, `[P]`).
- Steering `09` §3: apunta al esquema vigente y propone separar preguntas de ingesta (expediente) de preguntas del framework (registro único) `[P]`.

### Conocido / no cambiado
- Los generadores Java/Python y las plantillas de Validation, Acceptance y Curation siguen escribiendo la etiqueta histórica `generado por edf-<etapa>-stage` y `artifactId edf-<etapa>-stage-tools`. No se cambiaron porque no se pudieron correr las pruebas Maven/pytest en esta máquina (sin JDK 17 ni Maven ni Python). Es solo una etiqueta.
- Los `evals.json`, fixtures, `verificar-artefacto.ps1` y la plantilla `IdentityMatcher.scala.template` de transformación conservan `skill-configgen-*` / `Skill-ConfigGen-*` como dato de prueba o etiqueta de generación. Los `yaml-skill-*.yaml` reales de SISBEN conservan `skill_destino: "Skill-ConfigGen-*"` (son el ejemplo histórico; las plantillas nuevas usan `edf-*`).
- Hallazgo sin resolver: los nombres de campo curado no coinciden entre Curation (`numeroDocumento`, `primerNombre`) y los `yaml-skill-*.yaml` de SISBEN (`standardizedIdNumber`, `PRI_NOMBRE`). Registrado en steering `11` §6 #5 como bloqueante de punta a punta.
- `validar-expediente.py` y el esquema 1.1.0 no se ejecutaron en esta máquina (sin Python). La semilla `estado-ingesta.seed.json` se verificó solo como JSON válido con 8 etapas.
- Las referencias a `Diseño/templates-scala/`, `Docs-General/` y `Product-Definition/` son citas del workspace de origen; esos archivos no vienen en el paquete.
