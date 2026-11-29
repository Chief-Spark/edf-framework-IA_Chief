# Contexto de la ingesta — SISBEN IV

<!-- Compuerta de entrada superada: HU y spec presentes en fuentes/ (tools/verificar-insumos-etapa0.py --id sisben --raiz ejecuciones/sisben-e2e-v2 → OK). -->

| Campo | Valor |
|---|---|
| Ingesta (`id` del expediente) | `sisben` |
| Versión | 1.1.0 (ajustes de la auditoría de la etapa 0, `auditorias/analisis.md` §8: AUD-E0-01, 02, 05 a 08) |
| Fecha | 2026-11-29 |
| Fuentes | HU: `fuentes/hu-sisben.md` 1.0.3 (obligatoria) · Spec: `fuentes/spec-sisben.md` 1.0.3 (obligatoria) · Muestra sintética: `fuentes/muestra/SISBEN_EXPERIAN_202601.20260205093000-0500.txt` (opcional) · Layout: no hay documento aparte; el layout es spec §3. Decisiones humanas ya registradas (contexto, no fuente de la ingesta): `ejecuciones/sisben-e2e-v2/decisiones-externas/` (PA-001..PA-003) |
| Skill | `edf-analisis` (modo etapa 0, tipo T1) |

Rutas relativas a `ejecuciones/sisben-e2e-v2/expedientes/sisben/`. Citas: `hu-sisben.md §x` y `spec-sisben.md §x` son las fuentes de la ingesta. Una cita a `decisiones-externas/…` o a `PA-00x` es una decisión humana registrada (`estado-ingesta.json`, `preguntas_abiertas[]`, BIT-0003, BIT-0005 y BIT-0007) que la 1.0.3 ya incorpora.

**Objetivo y alcance.** Este documento fija la identidad de la fuente, el contrato del archivo, las reglas de negocio, las contradicciones, las preguntas abiertas y los riesgos de la etapa 0. No mapea a XPM (`04` §4.4). El mapeo por campo está en `mapeo-campos.md`.

## 1. Identidad de la fuente

| Atributo | Valor | Estado | Fuente |
|---|---|---|---|
| Entidad que entrega | DNP (datasource `DNP`, subscriber `999722`) | `[C]` | `hu-sisben.md §3`; `spec-sisben.md §1` |
| ¿Fuente oficial? — opcional, informativo | `mixto`: oficial y única para la clasificación socioeconómica (grupo, subgrupo, estado); no oficial para identidad | `[C]` | `hu-sisben.md §3`; `spec-sisben.md §1` |
| Posición en la jerarquía de best data para PIN — opcional, informativo | Para identidad, por debajo de Registraduría y Cámaras de comercio (nacionales) y de Migración (extranjeros) | `[C]` | `hu-sisben.md §3` |
| Business Light Code | `batch` | `[C]` | `hu-sisben.md §3`; `spec-sisben.md §1` |
| ¿Ingesta nueva? → `reusePIN` | Ingesta nueva en EDF (hoy la procesa el COBOL `BDIASISB.CBL`). Se pinea en el **job compartido** de Colombia (`innersource/pinning-common-application-inner.conf`), que usa `reusePin = true`: quien ya existe en EDF por otra fuente hereda su PIN. SISBEN no lleva configuración de pinning propia | `[C]` | `hu-sisben.md §3`, R-24; `spec-sisben.md §1`, §11; decisión PA-002 (`decisiones-externas/brief-herencia-pin.md §6`) |
| Periodicidad y volumen | Mensual. Volumen de referencia ~28 millones de registros por archivo (ver RG-007) | `[C]` | `spec-sisben.md §1`; `hu-sisben.md §3` |
| Tipo de carga (HF-89) | **`delta`**: cada archivo `REGULAR` trae solo los registros nuevos o modificados; no reemplaza lo anterior; nada se borra por no venir en el archivo | `[C]` | `hu-sisben.md §2`, §3, R-02; `spec-sisben.md §1`, §2, §10.3; decisión PA-003 (`decisiones-externas/Pregunta-R26.md §7`, Num2) |
| Cómo llegan las salidas (HF-89) | **Por cambio de estado**: las salidas del DNP llegan como cambio de `Estado` (`10` excluido fallecido; `40` a `91` verificación) y actualizan el registro. **No por ausencia.** Eliminaciones y bloqueos: **QP**, otra ingesta, fuera de alcance | `[C]` | `hu-sisben.md §2`, R-26; `spec-sisben.md §10.3`, §13; decisión PA-003 (`Pregunta-R26.md §7`, Num1, Num3, Num4) |
| Consecuencia del tipo de carga para Acceptance y Synthesis | `contextualOverride.inferDelete` deshabilitado, sin borrado explícito; `shouldFilterDeletedEvents` en su valor por defecto `false`. Pasa como `tipo_carga: delta` a `source-spec-acceptance.yaml` y a `yaml-skill-synthesis.yaml` (`carga.tipo_carga`) | `[C]` | `spec-sisben.md §10.3`; `SKILL.md` de `edf-analisis`, modo 1 paso 2 |
| Modo de Pinning | **Colombia**: `ColombiaIdentityMatcher` compartido, lista `identifying-attributes-new.json`, job compartido | `[C]` | `spec-sisben.md §11`; `hu-sisben.md` R-24 |
| Regla de identidad frente al matcher (HF-87) | La 1.0.3 ya no habla de «prioridad 1 / prioridad 2 por nombre»: describe la **condición de unión** del matcher (mismo tipo, 1 y 2 equivalentes; mismo número; nombre igual o Jaro-Winkler ≥ 0,75; bloqueo solo por `standardizedIdNumber`). Sin diferencia con `edf-pinning/references/comportamiento-colombia-matcher.md` §2-§4. El comportamiento del código del matcher sigue siendo `[P]` (verificación diferida, RG-004) | `[C]` | `spec-sisben.md §11`; `hu-sisben.md` R-24; decisión PA-001 (`decisiones-externas/propuesta-correccion-spec-11.md §6`) |
| Modo de Synthesis | **Colombia**: sin handlers propios, sin `SynthesisProcessor` ni `ConsistencyCheckProcessor` propios; la entrada es la salida HC del job compartido de Pinning | `[C]` | `spec-sisben.md §11`, §12; `hu-sisben.md` R-25, §6 |
| Modo de State Calculation | **Colombia**: configuración compartida de Colombia (un foundation y un calculation para todas las fuentes); SISBEN además alimenta NAMES, BEST NAME, IDENTIFICATIONS y BEST IDENTIFICATIONS con la configuración estándar, sin cambios | `[C]` | `spec-sisben.md §13`; steering `07` §5.7 |
| Runtime de State Calculation (HF-88) | **JDK 17**: no se usan campos `CALCULATED` ni filtros `where` (dependen de Nashorn) `[C]`. Consecuencias abiertas: separación por fuente sin `where` `[A:PA-006]`; sección con nulos para PIN sin eventos SISBEN `[A:PA-007]` | `[C]` JDK 17 · `[A:PA-006]` · `[A:PA-007]` | `spec-sisben.md §13`; `Pregunta-R26.md §2` («Restricción ya decidida») |
| Zona horaria | `America/Bogota` | `[C]` | `spec-sisben.md §1` |

## 2. Contrato del archivo (las seis dimensiones de `04` §4.2)

| Dimensión | Valor | Estado | Fuente |
|---|---|---|---|
| Patrón de nombre | `SISBEN_EXPERIAN_AAAAMM.yyyyMMddHHmmss±ZZZZ.txt` (extensión `txt` o `TXT`); regex y `filePattern` en spec §2. Prefijos `RT_` y `EP_` se rechazan | `[C]` | `spec-sisben.md §2`; `hu-sisben.md` R-01, R-02 |
| Delimitador | `;` | `[C]` | `spec-sisben.md §2`; `hu-sisben.md` R-03 |
| Encoding | UTF-8; un BOM inicial se ignora | `[C]` | `spec-sisben.md §2`; `hu-sisben.md` R-03 |
| Encabezado / pie | 1 fila de header (los 22 nombres de §3, en orden, sin distinguir mayúsculas ni tildes) / sin footer | `[C]` | `spec-sisben.md §2` (RA-05); `hu-sisben.md` R-03 |
| Tipo de evento | `30`; con `datasource = DNP` y `subscriber = 999722` identifica a SISBEN sin ambigüedad | `[C]` | `hu-sisben.md §3`; `spec-sisben.md §1` |
| Número de columnas | 22 por fila | `[C]` | `spec-sisben.md §2`, §3; `hu-sisben.md` R-03 |

Formato: texto delimitado (`formato: text` en el Anexo A) `[C]` (`spec-sisben.md` Anexo A). Las seis dimensiones coinciden con `ingesta.contrato_archivo` del expediente `[C]` (`estado-ingesta.json`).

## 3. Reglas de negocio extraídas

Las reglas se citan; su texto completo vive en la HU y la spec (`05` §7). Validation y Acceptance no cambiaron en la 1.0.3 (`spec-sisben.md`, cabecera «Cambios en 1.0.3»).

| # | Regla | Etapa donde aplica | Estado | Fuente |
|---|---|---|---|---|
| 1 | Validation solo procesa archivos con la marca de tiempo que agrega la recepción | Validation | `[C]` | `hu-sisben.md` R-01; `spec-sisben.md §2` RA-01 |
| 2 | Un solo tipo de archivo, `REGULAR` (delta); `RT_` y `EP_` fuera de alcance y rechazados | Validation | `[C]` | `hu-sisben.md` R-02; `spec-sisben.md §2` |
| 3 | Reglas de archivo RA-01 a RA-05: si una falla, el archivo se rechaza sin leer registros (`SISBEN_ERR_024`, `SISBEN_ERR_025`). El Anexo A no activa RA-02 a RA-04: el insumo las activa como desviación D-01 (`archivo.nombre`), y RV-SIS-05 va como `solo_ceros` (D-02) | Validation | `[C]` | `spec-sisben.md §2`, §4; `hu-sisben.md §5.1`; `insumos/source-spec-validation.yaml` (cabecera, D-01 y D-02) |
| 4 | 22 columnas; fila con otro número → `SISBEN_ERR_026` (sev. 1) | Validation | `[C]` | `hu-sisben.md` R-03, §5.1; `spec-sisben.md §8` |
| 5 | Códigos DIVIPOLA con 2 y 5 dígitos | Validation | `[C]` | `hu-sisben.md` R-04 |
| 6 | Fechas en `yyyy-MM-dd` o `dd/MM/yyyy`; `Fec_digitacion` es texto con formato de fecha | Validation | `[C]` | `hu-sisben.md` R-05 |
| 7 | Obligatoriedad, severidad y código por campo (tabla de §3); orden de evaluación y un solo código por campo | Validation | `[C]` | `spec-sisben.md §3`; `hu-sisben.md` R-06 a R-14 |
| 8 | Reglas entre campos RV-SIS-01 a RV-SIS-05; no se evalúan si un campo ya tiene error | Validation | `[C]` | `spec-sisben.md §4`; `hu-sisben.md` R-13, R-17, R-18 |
| 9 | Menores (tipos `1` y `2`) y líneas vacías: descarte silencioso, fuera de RQS y FQS | Validation, Acceptance | `[C]` | `hu-sisben.md` R-16; `spec-sisben.md §5` |
| 10 | Tipo `7` (salvoconducto) → `SISBEN_ERR_023` hasta que exista su tipo en Experian | Validation | `[C]` | `hu-sisben.md` R-17; `spec-sisben.md §4` RV-SIS-04 |
| 11 | Duplicados por tipo + número normalizado; gana mayor `fec_actualizacion_cns` y luego mayor `eventId`; los demás `OxygenDuplicate`, no aceptados | Validation, Acceptance | `[C]` | `hu-sisben.md` R-19; `spec-sisben.md §6` |
| 12 | Dos severidades: sev. 1 rechaza el registro (RQS 0); sev. 3 es inconsistencia y no afecta el RQS; ningún valor se reemplaza | Validation | `[C]` | `hu-sisben.md` R-20; `spec-sisben.md §3`, §7 RQ-01 |
| 13 | FQS = registros con RQS 1 / (total − filtrados); los duplicados cuentan con su RQS | Acceptance | `[C]` | `hu-sisben.md` R-21; `spec-sisben.md §7` RQ-02 |
| 14 | Archivo aceptado si FQS ≥ 0.90 (parametrizable); si no, rechazo completo | Acceptance | `[C]` | `hu-sisben.md` R-22; `spec-sisben.md §7` RQ-03 |
| 15 | Regla de registro: `errorlevelNotIn("1") and errorcodeNotIn("OxygenDuplicate")`; marcadores de archivo con `errorlevelNotIn("1")` | Acceptance | `[C]` | `spec-sisben.md §7` RQ-04, RQ-05 |
| 16 | Carga delta: sin `inferDelete`, sin borrado explícito, `shouldFilterDeletedEvents = false` | Acceptance, Synthesis | `[C]` | `spec-sisben.md §10.3` |
| 17 | Estandarización de nombres, homologación del tipo, epoch UTC ms del inicio del día en Bogotá; un campo sev. 3 se publica estandarizado o sale nulo con advertencia | Curation | `[C]` | `hu-sisben.md` R-23; `spec-sisben.md §10.1`, §10.2, §10.4 |
| 18 | Lista completa de campos curados (§10.1); `subscriberRelation = <standardizedIdType>_<standardizedIdNumber>` | Curation | `[C]` | `spec-sisben.md §10.1` |
| 19 | `niveles_no_almacenar: []`, `niveles_anular: []` | Curation | `[C]` | `spec-sisben.md §10.4` |
| 20 | Pinning en el job compartido con `ColombiaIdentityMatcher`, sin bandera de fuente; condición de unión de §11; `reusePin = true` heredado | Pinning | `[C]` | `hu-sisben.md` R-24; `spec-sisben.md §11` |
| 21 | Evento sin tipo homologado: no se une y recibe PIN nuevo (`HOMOLOGACION_PENDIENTE`). Con el catálogo 202 completo de spec §9.4, un tipo válido siempre homologa | Pinning | `[C]` | `spec-sisben.md §11`, §9.4 |
| 22 | CC sin coincidencia en BDIIREGI → `PENDIENTE_VALIDACION_REGIS`, compra nocturna RNEC | Pinning | `[A:PA-009]` | `spec-sisben.md §11`; `hu-sisben.md §5.4` |
| 23 | Synthesis con el comportamiento por defecto del motor (LFP, gana el valor del evento más reciente); sin handlers propios | Synthesis | `[C]` | `hu-sisben.md` R-25; `spec-sisben.md §12` |
| 24 | Cada corte agrega o modifica; no quita. Un PIN que no viene conserva su `#sisben` con el valor más reciente | State Calculation | `[C]` | `hu-sisben.md` R-26, §5.6; `spec-sisben.md §13` |
| 25 | Las salidas llegan como cambio de `Estado` y actualizan el registro; cómo las ve el XPM | State Calculation | `[C]` la llegada · `[A:PA-004]` la visibilidad en el XPM | `hu-sisben.md` R-26; `spec-sisben.md §13` |
| 26 | `#sisben` con seis atributos, valor más reciente de cada campo; JDK 17 sin `CALCULATED` ni `where`; sin scoring; N4 | State Calculation | `[C]` · `[A:PA-006]` separación por fuente · `[A:PA-007]` PIN sin eventos SISBEN | `spec-sisben.md §13`; `hu-sisben.md §5.6` |
| 27 | Reportes con el reporting estándar de EDF; las skills no los generan | Transversal | `[C]` | `hu-sisben.md` R-27; `spec-sisben.md §14` |
| 28 | PII: nombres, apellidos, tipo y número de documento, `ide_persona`, `ide_nacional`; el resto es público | Transversal | `[C]` | `hu-sisben.md` R-28; `spec-sisben.md §10.1` |
| 29 | `marca` no filtra registros | Validation a State Calculation | `[C]` la regla · `[A:PA-005]` el caso `marca = 1` en el XPM | `hu-sisben.md` R-11 |

Conteo real de reglas (`04` §6): 28 reglas R-xx de la HU, 5 reglas de archivo (RA), 5 entre campos (RV), 2 filtros (RF), 5 de calidad (RQ) y 22 reglas de campo de spec §3 `[C]`.

## 4. Contradicciones entre fuentes (no se resuelven aquí)

PA-004 no figura aquí: spec §13 sí responde (seis atributos) y R-26 se cumple con ellos; es una confirmación de producto N4, no una contradicción (AUD-E0-06).

| # | Fuente A dice | Fuente B dice | Pregunta abierta |
|---|---|---|---|
| 1 | `hu-sisben.md` R-02: «incluidas las personas que cambian de estado (fallecido, en verificación, excluido de publicación)» | `spec-sisben.md §9.6`: «`1` · MARCA · EXCLUIDO DE PUBLICACION»; el dominio de `Estado` (§3) no tiene `1`; `hu-sisben.md` R-11: «`marca` (…) no filtra registros»; §13 no publica `idMarca` | PA-005 |
| 2 | `spec-sisben.md §13`: «La sección se genera para todo PIN con eventos SISBEN» | Motor sin `where`: a la sección entran todos los registros del PIN de todas las fuentes y un PIN sin eventos SISBEN también la recibe, con nulos (`edf-statecalc/references/modo-colombia.md` §2, `[P]`) | PA-007 |
| 3 | `spec-sisben.md §10.1`: `standardizedIdName` «nulo si todos faltan»; §10.4: «Ninguna clave de §10.1 se omite del evento curado por tener severidad 3»; `hu-sisben.md §5.3`: «el evento curado tiene todas las claves de spec-sisben.md §10.1» | Steering `11` §3 `[C]`: «Curation omite del evento las claves de identidad cuyo valor es nulo (…) por defecto todo `standardizedId*`» | PA-008 |
| 4 | `hu-sisben.md §5.4` y `spec-sisben.md §11`: CC sin coincidencia en BDIIREGI → `PENDIENTE_VALIDACION_REGIS` y compra nocturna RNEC | `spec-sisben.md §11` (condición de unión) y `comportamiento-colombia-matcher.md` §2 no incluyen esa validación; `edf-pinning/references/decisiones-pendientes.md` (línea 27): sin implementación en el código | PA-009 |

## 5. Supuestos

| ID | Supuesto | Dueño | Consecuencia si es falso |
|---|---|---|---|
| — | Ninguno. Lo que las fuentes no resuelven quedó como pregunta abierta (§6) o como riesgo (§7) | — | — |

## 6. Preguntas abiertas

PA-001 a PA-003 están **resueltas** por decisión humana (BIT-0003, BIT-0005, BIT-0007) y la 1.0.3 las incorpora `[C]`. Nuevas, propuestas para que el Orquestador las registre:

| ID | Pregunta | Etapa afectada | Bloqueante | Origen |
|---|---|---|:-:|---|
| PA-004 | ¿La sección `#sisben` debe publicar `idEstado` para que el XPM muestre una salida (`Estado = 10` o `40` a `91`), o la salida solo se ve como la actualización de los seis atributos de spec §13? | `state_calculation` | sí | `hu-sisben.md` R-26, §5.6; `spec-sisben.md §13`, §10.1 |
| PA-005 | ¿Un registro con `marca = 1` (EXCLUIDO DE PUBLICACION) llega a `#sisben` como cualquier otro, o es una salida que el XPM debe reflejar u ocultar? | `state_calculation` | sí | `hu-sisben.md` R-02, R-11; `spec-sisben.md §9.6`, §13 |
| PA-006 | ¿Qué campo curado que solo emite SISBEN ordena la sección `#sisben` (`plugin.recentBy`, entero con `defaultValue`), o qué otro mecanismo de separación por fuente decide el PO? | `state_calculation` | sí | `spec-sisben.md §13`; `edf-statecalc/references/modo-colombia.md` §3 |
| PA-007 | Sin `where`, ¿es aceptable que un PIN sin eventos SISBEN reciba `#sisben` con nulos, o debe garantizarse que solo la reciban los PIN con eventos SISBEN? | `state_calculation` | sí | `spec-sisben.md §13`; `hu-sisben.md §5.6`; `modo-colombia.md` §2 |
| PA-008 | Cuando `standardizedIdName` queda nulo, ¿la clave se publica con `null` (spec §10.1) o se omite del evento curado (steering `11` §3)? | `curation_flow` | sí | `spec-sisben.md §10.1`, §10.2, §10.4; `hu-sisben.md §5.3`; steering `11` §3 |
| PA-009 | ¿La validación contra Registraduría (BDIIREGI → `PENDIENTE_VALIDACION_REGIS` y compra nocturna RNEC) la hace el job compartido de Pinning de Colombia, otro proceso fuera de EDF, o no aplica a SISBEN? | `pinning` | sí | `hu-sisben.md §5.4`; `spec-sisben.md §11` |
| PA-010 | Si Acceptance rechaza un archivo delta completo (FQS < 0,90) o un registro con error de severidad 1, ¿el DNP vuelve a enviar esas novedades en el delta siguiente? | `acceptance` | no | `hu-sisben.md` R-22, §2; `spec-sisben.md §7` RQ-03, §2 |

**Gate de la etapa 0** (`references/deteccion-ambiguedades.md` §4): ninguna pregunta bloqueante tiene `etapa_afectada` ∈ {`analisis`, `validation`}. Las bloqueantes frenan su etapa, no la etapa 0. Lo que el Anexo A no implementaba (RA-02 a RA-04, RV-SIS-05 con espacios internos o más de 15 ceros) lo resuelven la HU y la spec: se corrigió en el insumo como desviación declarada (D-01, D-02), no como pregunta.

### PA-004 · ¿La sección `#sisben` debe publicar `idEstado` para que el XPM muestre una salida, o la salida solo se ve como la actualización de los seis atributos de §13?

| Dato de la ficha | Contenido |
|---|---|
| Patrón | 1 (dato no confirmado): spec §13 responde con seis atributos y R-26 se cumple con ellos; falta que el PO confirme la consecuencia de producto |
| Bloqueante | sí: el producto es N4 y rige la regla de la duda (`deteccion-ambiguedades.md` §4) |
| Campo o atributo afectado | `Estado` → `idEstado` (`mapeo-campos.md` #21) |
| Etapa afectada | `state_calculation` |
| Qué dice cada fuente | HU R-26: «Las salidas que reporta el DNP llegan como cambio de `Estado` (p. ej. `10`, excluido fallecido, o los estados de verificación `40` a `91`) y actualizan el registro de esa persona» · HU §5.6: «Given un PIN presente en 202512 que llega en 202601 con Estado = 10 / Then el registro de ese PIN se actualiza con los valores del corte 202601 (R-25)» · Spec §13: seis atributos (`grupoSisben`, `nivelSisben`, `fechaEncuesta`, `fechaModificacion`, `codDepartamentoSisben`, `codMunicipioSisben`) · Spec §10.1: `idEstado`, entero, público |
| Por qué no la resuelvo | Agregar un atributo al XPM es mapear a XPM (`04` §4.4) y decidir el producto N4 visible al cliente. Con §13 tal como está, una persona con `Estado = 10` sigue mostrando su grupo y su subgrupo; solo cambia `fechaModificacion`. Nada en la sección distingue la salida `[P]` (lectura de spec §13 y §10.1) |
| Alternativas | (a) Publicar `idEstado` en `#sisben`: un DERIVED más en el insumo de State Calculation y cambio de spec §13. (b) Mantener seis atributos: el consumidor no ve la salida; un fallecido conserva su clasificación visible. ~~(c) Que la salida retire o anule la sección~~: **excluida por PA-003** (el corte «no quita información»; quitarla «correspondería a un QP», `Pregunta-R26.md §7` Num1 y Num4) |
| Dirigida a | Desarrollador, que escala al PO (`06` §5) |
| Qué desbloquea | Lista de campos y secciones de `yaml-skill-statecalc.yaml`; escenario «Cambio de estado» de HU §5.6 |

### PA-005 · ¿Un registro con `marca = 1` (EXCLUIDO DE PUBLICACION) llega a `#sisben` como cualquier otro, o es una salida que el XPM debe reflejar u ocultar?

| Dato de la ficha | Contenido |
|---|---|
| Patrón | 2 |
| Bloqueante | sí |
| Campo o atributo afectado | `marca` → `idMarca` (`mapeo-campos.md` #20) |
| Etapa afectada | `state_calculation` |
| Qué dice cada fuente | HU R-02: «incluidas las personas que cambian de estado (fallecido, en verificación, excluido de publicación)» · Spec §9.6: código `1`, tipo `MARCA`, «EXCLUIDO DE PUBLICACION»; el dominio de `Estado` (§3) no incluye `1` · HU R-11: «`marca` (…) es opcional (sev. 3) y no filtra registros» · Spec §13: no publica `idMarca` |
| Por qué no la resuelvo | La HU cuenta la exclusión de publicación entre los cambios de estado; el catálogo la define como marca, que no filtra. Elegir una lectura decide si un dato que el proveedor excluye de publicación llega al XPM visible al cliente. Validation no cambia: el dominio de `Estado` y el de `marca` son `[C]` en spec §3 y en el Anexo A |
| Alternativas | (a) `marca = 1` es solo un dato: el registro llega a `#sisben` igual (R-11), sin cambios. (b) Publicar `idMarca` en `#sisben` para que el consumidor decida. ~~(c) Ocultar o retirar la sección~~: **excluida por PA-003** (`Pregunta-R26.md §7` Num1 y Num4) |
| Dirigida a | Desarrollador, que escala al PO |
| Qué desbloquea | Campos de `yaml-skill-statecalc.yaml`; caso de prueba de CA1 (ART-073) |

### PA-006 · ¿Qué campo curado que solo emite SISBEN ordena la sección `#sisben` (`plugin.recentBy`), o qué otro mecanismo de separación por fuente decide el PO?

| Dato de la ficha | Contenido |
|---|---|
| Patrón | 6 (dimensión ausente) |
| Bloqueante | sí |
| Campo o atributo afectado | Campo de orden de `#sisben`; candidatos `fechaActualizacionCns`, `fechaCorte` (`mapeo-campos.md` #22 y D1) |
| Etapa afectada | `state_calculation` |
| Qué dice cada fuente | Spec §13: «State Calculation corre en JDK 17: no se usan campos `CALCULATED` ni filtros `where`»; «toma el valor más reciente de cada campo (§12)». La spec no nombra un campo de orden ni un mecanismo de separación · HU §5.6: sin mención · Framework: en modo Colombia toda sección lleva separación por fuente; sin ella MOST_RECENT_VALUE toma el evento más reciente de **cualquier** fuente y la sección sale con nulos sin error; «La elección del campo sale de la spec o del PO» (`edf-statecalc/references/modo-colombia.md` §3) |
| Por qué no la resuelvo | Elegir el campo cambia el significado de «más reciente» y es un valor del producto N4. No hay fuente que lo fije |
| Alternativas | (a) `recentBy` sobre `fechaActualizacionCns` (largo, obligatorio en SISBEN; es el `asOfDate`). (b) `recentBy` sobre `fechaCorte` (largo, constante por archivo; empates dentro del mismo corte). (c) `groupBy [dataSource]`: la sección pasa a ser una lista con un elemento por fuente. ~~(d) Aceptar la sección con nulos cuando el evento más reciente es de otra fuente~~: **incompatible con R-26** (el PIN conserva «el valor más reciente que haya llegado») y con el escenario «Persona que no viene en el corte» de HU §5.6. En (a) y (b) queda `[PM]` que el campo solo lo emite SISBEN |
| Dirigida a | Desarrollador, que escala al PO |
| Qué desbloquea | ART-071 (campo de orden con `defaultValue`) y ART-072 (sección con su separación) |

### PA-007 · Sin `where`, ¿es aceptable que un PIN sin eventos SISBEN reciba `#sisben` con nulos?

| Dato de la ficha | Contenido |
|---|---|
| Patrón | 2 (la spec describe un comportamiento que la pieza compartida no tiene) |
| Bloqueante | sí |
| Campo o atributo afectado | Sección `#sisben` completa |
| Etapa afectada | `state_calculation` |
| Qué dice cada fuente | Spec §13: «La sección se genera para todo PIN con eventos SISBEN» · HU §5.6: «Given un PIN con al menos un evento SISBEN / Then el XPM tiene la sección "#sisben"» · Motor `[P]`: sin `where`, «Un PIN **sin** eventos de la ingesta también recibe la sección (con nulos)» (`modo-colombia.md` §2; `CalculationStateCalculator.scala:146-163`) |
| Por qué no la resuelvo | Elegir entre aceptar la sección nula y exigir su ausencia decide qué ve el cliente en el XPM de todos los PIN de Colombia. Depende además de un `[PM]` del fork (si el XPM o Hydration descarta secciones con todos sus valores nulos) |
| Alternativas | (a) Aceptar: todo PIN de Colombia muestra `#sisben` con nulos. (b) Confirmar en el fork que el XPM o Hydration descarta las secciones nulas: la configuración no cambia. (c) Exigir la ausencia con otro mecanismo (`groupBy`, código propio `[A:CQ-006]`) |
| Dirigida a | Desarrollador, que escala al PO y al dueño del fork |
| Qué desbloquea | ART-073 (caso de PIN de otra fuente sin la sección) |

### PA-008 · Cuando `standardizedIdName` queda nulo, ¿la clave se publica con `null` o se omite del evento curado?

| Dato de la ficha | Contenido |
|---|---|
| Patrón | 2 |
| Bloqueante | sí |
| Campo o atributo afectado | `standardizedIdName` (derivado de `pri_nombre`, `seg_nombre`, `pri_apellido`, `seg_apellido`; `mapeo-campos.md` D5). Por extensión, `standardizedIdType` si llegara nulo |
| Etapa afectada | `curation_flow` |
| Qué dice cada fuente | Spec §10.1: «nulo si todos faltan» · Spec §10.4: «Ninguna clave de §10.1 se omite del evento curado por tener severidad 3» · HU §5.3: «el evento curado tiene todas las claves de spec-sisben.md §10.1» · Spec §10.2 paso 5 y HU §5.3: un nombre que queda vacío al estandarizar sale nulo (`pri_apellido "!!!"`) · Steering `11` §3 `[C]`: «Curation omite del evento las claves de identidad cuyo valor es nulo: `parametros.omitir_si_nulas` (…) por defecto todo `standardizedId*`» · `comportamiento-colombia-matcher.md` §5 `[P]`: una clave presente con `null` detendría el job compartido |
| Por qué no la resuelvo | Es una contradicción directa entre la letra de la spec y el contrato `[C]` del framework (`04` §4.4). `primerNombre` y `primerApellido` son obligatorios en Validation, pero pueden quedar nulos al estandarizar; si las cuatro partes quedan nulas, el nombre es nulo. Precedente: en la corrida anterior la omisión quedó como desviación aceptada RG-019 (`comportamiento-colombia-matcher.md` §5) |
| Alternativas | (a) Omitir la clave (contrato del framework): desviación de la letra de §10.1, a registrar. (b) Publicar `null`: riesgo `[P]` de detener el job compartido de Pinning de Colombia para todas las fuentes |
| Dirigida a | Desarrollador, que escala al dueño de la spec y al dueño del job de Pinning |
| Qué desbloquea | `parametros.omitir_si_nulas` de `source-spec-curation.yaml`; tabla §1 de `contrato-curation-pinning.md` |

### PA-009 · ¿Quién hace la validación contra Registraduría (BDIIREGI) para SISBEN?

| Dato de la ficha | Contenido |
|---|---|
| Patrón | 2 |
| Bloqueante | sí |
| Campo o atributo afectado | `standardizedIdType = 1` (cédula); estado `PENDIENTE_VALIDACION_REGIS` (no figura en la lista completa de spec §10.1) |
| Etapa afectada | `pinning` |
| Qué dice cada fuente | HU §5.4: «Given standardizedIdType = 1 sin coincidencia en BDIIREGI / Then el registro queda en "PENDIENTE_VALIDACION_REGIS" y entra al proceso nocturno de compra RNEC» · Spec §11: «CC sin coincidencia en BDIIREGI · Estado `PENDIENTE_VALIDACION_REGIS`; entra al proceso nocturno de compra RNEC (2 a. m.)» · Spec §11, condición de unión: no la incluye · `comportamiento-colombia-matcher.md` §2 `[P]`: ninguna regla de `doesMatch` consulta Registraduría · `edf-pinning/references/decisiones-pendientes.md`: sin implementación en el código; se declara pendiente con el dueño de dominio |
| Por qué no la resuelvo | La spec atribuye a Pinning un comportamiento que la pieza compartida no muestra, y SISBEN no tiene configuración de pinning propia |
| Alternativas | (a) Lo hace el job compartido (en una pieza que no se ha leído): se verifica en el fork y se prueba el escenario. (b) Lo hace otro proceso fuera de EDF: el escenario sale de la definición de terminado de Pinning. (c) No aplica a SISBEN: se corrige la spec |
| Dirigida a | Desarrollador, que escala al dueño del job de Pinning de Colombia |
| Qué desbloquea | Lista de verificación del job compartido (ART-053) y la prueba del escenario de HU §5.4 |

### PA-010 · Si Acceptance rechaza un delta completo o un registro, ¿el DNP vuelve a enviar esas novedades?

| Dato de la ficha | Contenido |
|---|---|
| Patrón | 6 |
| Bloqueante | no: la respuesta no cambia el umbral, la regla de registro ni `tipo_carga` del insumo de Acceptance; cambia la operación |
| Campo o atributo afectado | Archivo completo y registros con sev. 1 |
| Etapa afectada | `acceptance` |
| Qué dice cada fuente | HU R-22 y spec RQ-03: rechazo del archivo completo si FQS < 0,90 · HU R-02 y spec §10.3: delta, solo registros nuevos o modificados · HU §2 y spec §2: archivos de reenvío (`RT`) fuera de alcance · Spec §14: `RPT_SISBEN_VALIDATION_INCONSISTENCIAS` y `RPT_SISBEN_ACCEPTANCE_RECHAZADOS` se envían al DNP |
| Por qué no la resuelvo | En una carga completa el archivo siguiente repone lo rechazado; en un delta, no necesariamente. Las fuentes no dicen si el DNP reenvía |
| Alternativas | (a) El DNP incluye las novedades rechazadas en el delta siguiente: sin acción. (b) No las reenvía: las novedades de un archivo rechazado, salidas incluidas, no llegan nunca; requiere reenvío (`RT`) o reproceso, hoy fuera de alcance |
| Dirigida a | Desarrollador, que escala al PO |
| Qué desbloquea | Mitigación de RG-006 |

## 7. Riesgos

RG-001 (mapeo incompleto por specs ambiguas, `analisis`) y RG-002 (`reusePIN` mal declarado, `pinning`) vienen de la semilla (`edf-orquestador/templates/estado-ingesta.seed.json`, `riesgos[]`, mismo texto) `[C]`. Nuevos, propuestos:

| ID | Riesgo | Impacto | Mitigación |
|---|---|---|---|
| RG-003 | Mismo documento con un nombre que no coincide ni parcialmente (digitación, apellidos invertidos, nombres incompletos): el job compartido crea un PIN nuevo con el mismo tipo y número (`brief-herencia-pin.md §6.3`; `hu-sisben.md §5.4`) | Alto (N3) · `pinning`: identidad duplicada en EDF; además incumple la certificación de **unicidad 0 % de duplicados por la llave de identidad** que se exige antes de producción (steering `07` §5.7) | Medir en demo cuántos registros SISBEN generan PIN nuevo con un documento que ya existe en EDF (`brief-herencia-pin.md §6.3`) y llevar ese conteo a la certificación de cuatro dimensiones; un resultado mayor que 0 % lo decide el PO antes de producción |
| RG-004 | Verificación diferida del matcher de Colombia: la condición de unión es `[C]` como texto de la spec, pero el comportamiento del código es `[P]` (leído fuera de `Motor-Oxigen/`, sin compilar ni ejecutar) | Alto (N3) · `pinning` | Todo hecho del insumo de Pinning que dependa del comportamiento del código va `[PM]`; verificación en el fork antes de aprobar Pinning (`comportamiento-colombia-matcher.md`, «Verificación diferida») |
| RG-005 | `Grupo` y `Nivel` son obligatorios (sev. 1). Si un registro de salida (`Estado = 10` o `40` a `91`) llega sin ellos, se rechaza y la salida no llega al XPM. La muestra y el fixture del Anexo A no tienen ningún registro válido con `Estado` ≠ `0`; el insumo agrega el caso `ESTADO_10` (D-04) | Medio (N2) · `validation` | Confirmar con el DNP que los registros de salida traen `Grupo` y `Nivel`; proponer al dueño de la spec que lleve el caso `ESTADO_10` al Anexo A |
| RG-006 | Con carga delta, una novedad rechazada (archivo con FQS < 0,90 o registro sev. 1) no la repone el archivo siguiente, salvo que el DNP la reenvíe; `RT` está fuera de alcance | Alto (N3) · `acceptance`: salidas y cambios que no llegan al XPM | PA-010; seguimiento de `RPT_SISBEN_ACCEPTANCE_RECHAZADOS` (spec §14) |
| RG-007 | El volumen de referencia (~28 millones de registros por archivo, spec §1) es del orden de toda la población que cubre el archivo (steering `08`: «~28M personas»). O la cifra es de la base y no del delta, o el delta trae casi toda la base cada mes | Medio (N2) · `validation`: dimensionamiento de todas las etapas y del job compartido de Pinning | Confirmar con el DNP el volumen real de un delta mensual; no cambia `tipo_carga`, que es decisión humana (PA-003) |
| RG-008 | Choque de nombres en el foundation y el calculation compartidos de Colombia: un `name` o alias repetido (p. ej. `fechaEncuesta`, `fechaModificacion`) gana para todas las fuentes. Además, «SISBEN alimenta NAMES, BEST NAME, IDENTIFICATIONS y BEST IDENTIFICATIONS (…) sin cambios» depende de que esa configuración lea claves que SISBEN publica | Alto (N3) · `state_calculation` (el producto de la etapa es N4) | Lista de verificación del fork `[PM]` antes de ART-071 y ART-072 (nombres existentes, claves que leen NAMES e IDENTIFICATIONS, `aliasEnabled`) |
| RG-009 | Con carga delta, Curation Stock solo reconstruye el estado completo si entran **todos** los deltas aceptados desde el primero. Si `acceptance/accepted/` no los retiene todos, una recuración en stock pierde personas y su `#sisben`. Retirar un archivo de aceptación es la única forma de quitar información (`Pregunta-R26.md §7` Num1) | Medio (N2) · `curation_stock` | Confirmar con plataforma la retención de `accepted/` (todos los deltas, sin expiración) antes de aprobar Curation Stock (`dependencias.md` §2 #15) |
| RG-010 | Curation publica `subscriberBlockStatus = NO_BLOQUEADO` como constante (spec §10.1) y Synthesis toma el valor del evento más reciente (LFP, spec §12). Si QP bloquea a una persona escribiendo ese atributo, un delta posterior de SISBEN podría revertir el bloqueo, incluso uno permanente (`Pregunta-R26.md §7` Num3). Depende de dónde aplica QP el bloqueo: en el evento sintetizado o en la consulta de Data Provisioning | Alto (N3) · `synthesis`: un bloqueo de QP que deja de verse en el XPM o en Data Provisioning | Confirmar con el dueño de QP y de Data Provisioning (online y batch, HU §5.6) dónde se aplica el bloqueo y si la constante de SISBEN compite con él (`dependencias.md` §2 #16). QP está fuera de alcance: no bloquea ninguna etapa |

## Checklist de cierre (`04` §4.3)

- [x] Insumos obligatorios presentes y leídos (HU y spec 1.0.3; compuerta OK). Muestra sintética leída.
- [x] Todos los campos mapeados con las nueve dimensiones (`mapeo-campos.md`: 22 de 22, más los 10 que agrega el proceso).
- [x] Contrato del archivo completo (seis dimensiones, §2).
- [x] Reglas de negocio extraídas y trazadas (§3).
- [x] Dependencias listadas con dueño (`dependencias.md`).
- [x] Toda afirmación con marcador de estado y cita.
- [x] Ambigüedades registradas como preguntas abiertas con ID (PA-004 a PA-010).
- [x] Supuestos con dueño y consecuencia (ninguno declarado; §5).
- [x] Contradicciones explicitadas, no resueltas (§4).
- [x] Clasificación público/PII campo a campo completa (`mapeo-campos.md`).
- [x] Solo fixtures sintéticos (spec, cabecera «Datos»; muestra sintética).
- [x] Plan de ruta propuesto (`plan-de-ruta.md`).
- [x] Riesgos con impacto y mitigación (§7: RG-003 a RG-010).

Ninguna pregunta bloqueante afecta `analisis` ni `validation`, y el insumo de Validation implementa RA-02 a RA-04 y RV-SIS-05 (D-01, D-02): la etapa 0 queda lista para someterse a aprobación. Las bloqueantes PA-004 a PA-009 frenan `curation_flow`, `pinning` y `state_calculation`.

## Pendientes de este documento

| # | Pendiente | Estado |
|---|---|---|
| 1 | Registro de PA-004 a PA-010 y RG-003 a RG-010 en el expediente | `[PM]` (Orquestador) |
| 2 | Aprobación de la etapa 0 | `[PM]` (Desarrollador) |
| 3 | Propuesta al dueño de la spec: llevar al Anexo A las desviaciones D-01 a D-04 del insumo de Validation y actualizar la cabecera de verificación (`render-templates.jar` está deprecado) | `[PM]` (dueño de la spec) |

## Pie de trazabilidad

- Fuentes leídas completas: `fuentes/hu-sisben.md` 1.0.3, `fuentes/spec-sisben.md` 1.0.3, la muestra sintética (22 líneas), `estado-ingesta.json` y los tres documentos de `decisiones-externas/`.
- Referencias del framework: steering `04`, `05`, `06`, `07`, `08`, `11`; `edf-analisis/references/deteccion-ambiguedades.md`; `edf-pinning/references/comportamiento-colombia-matcher.md`, `decisiones-pendientes.md`; `edf-statecalc/references/modo-colombia.md`.
- La cabecera de la spec dice que el Anexo A se verificó con `render-templates.jar`; esta etapa lo verificó con el generador vigente `edf-validation/scripts/render_templates.py --solo-verificar` (`source-spec OK (22 campos, 29 códigos)`).
- Última verificación de referencias: 2026-11-29.
