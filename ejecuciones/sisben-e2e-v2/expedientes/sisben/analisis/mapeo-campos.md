# Mapeo de campos — SISBEN IV

| Campo | Valor |
|---|---|
| Ingesta | `sisben` |
| Versión / Fecha | 1.1.2 / 2026-11-29 (AUD-E0-08: marcador de D1; 1.1.1, revisión §3d por AUD-C-09: solo la fila D5 de la tabla §2, que pasa de `[A:PA-008]` a `[P]` SUP-APR-04 (D-C01); 1.1.2, AUD-C-12: estado del pendiente #1 a `[P]` SUP-APR-04 con RG-015 y nota de D5 «resuelta con SUP-APR-04 `[P]`») |
| Fuentes | `fuentes/spec-sisben.md` 1.0.3 §3 a §6, §9, §10, §12; `fuentes/hu-sisben.md` 1.0.3 §4 |
| Cobertura | **22 de 22** campos del contrato del archivo (`spec-sisben.md §2`, §3). Además, 10 campos que agrega el proceso (§2 de este documento; steering `07` §2.1) |

Una fila por campo de la fuente, con las **nueve dimensiones** de `07-contratos-frontera.md` §3. **No se mapea a XPM aquí** (`04` §4.4): la sección `#sisben` y sus preguntas (PA-004 a PA-007) se tratan en el insumo de State Calculation.

Convenciones de esta tabla:

- Tipos de origen y longitudes: `spec-sisben.md §3`. Tipos de salida y transformaciones: `spec-sisben.md §10.1`.
- **EPOCH**: toda fecha sale como epoch UTC en milisegundos del inicio del día en `America/Bogota` (`hu-sisben.md` R-23; `spec-sisben.md §10.1`).
- **Efecto de la violación** con los nombres de `07` §5.1. Las inconsistencias (sev. 3) se publican estandarizadas; si no se pueden transformar, salen nulas con advertencia `<campo curado>:<MOTIVO>` (`spec-sisben.md §10.4`).
- **Field Handler**: ningún campo declara handler; todos usan el comportamiento por defecto del motor, LFP, «valor del evento más reciente» (`spec-sisben.md §12`; `hu-sisben.md` R-25). La spec responde para esta ingesta lo que steering `07` §3 deja como `[A:OQ-TR-3]` (`deteccion-ambiguedades.md` §7).
- **Llave de identidad**: `standardizedIdType` + `standardizedIdNumber` + `standardizedIdName` (`spec-sisben.md §11`). Condición de unión: mismo tipo (1 y 2 equivalentes), mismo número y nombre igual o parecido (≥ 0,75); bloqueo solo por `standardizedIdNumber`.
- Fuente común de todas las filas: `spec-sisben.md §3` (fila por posición) y §10.1 (fila por origen); se citan además las reglas propias.

## 1. Campos de la fuente

| # | Nombre en origen | Nombre curado propuesto | Público / PII | Tipo origen → destino | Regla de transformación (incl. EPOCH) | Catálogo | Obligatorio (y qué pasa si falta) | Efecto de la violación (`07` §5.1) | ¿Llave de identidad? | Field Handler (LFP/LAP/EUC) | Estado | Fuente |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | `ide_ficha_origen` (EDF `ID_FICHA_ORIGEN`) | `idFichaOrigen` | Público | numérico (≤ 20, solo dígitos, puede empezar por 0) → texto | Ninguna; conserva el cero inicial | — | No; si falta: no se valida | Inconsistencia registrada (`SISBEN_INC_001`) | No | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 1, §10.1; `hu-sisben.md` R-09 |
| 2 | `ide_hogar` (`ID_HOGAR`) | `idHogar` | Público | numérico (≤ 20) → texto | Ninguna; no cabe siempre en un entero de 64 bits | — | No; si falta: no se valida | Inconsistencia registrada (`SISBEN_INC_002`) | No | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 2, §10.1; `hu-sisben.md` R-09 |
| 3 | `Cod_dpto` (`COD_DPTO`) | `codDepartamentoSisben` | Público | numérico (2) → texto | Ninguna | `102_DANE_DIVIPOLA_STATES_CODES_NH` (`cod_dpto`) | Sí; si falta: rechazo del registro | Rechazo del registro (`SISBEN_ERR_003`; `SISBEN_ERR_028` si el municipio es de otro departamento, RV-SIS-03) | No | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 3, §4, §9.1, §10.1; `hu-sisben.md` R-04, R-13 |
| 4 | `nom_dpto` (`NOM_DPTO`) | `nomDepartamento` | Público | alfanumérico (60) → texto | Estandarización de nombre (`spec-sisben.md §10.2`) | `102_…` (`nom_dpto`), sin distinguir mayúsculas ni tildes (RV-SIS-01) | Sí; si falta: rechazo del registro | Rechazo del registro (`SISBEN_ERR_004`) | No | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 4, §4, §10.1; `hu-sisben.md` R-13 |
| 5 | `Cod_mpio` (`COD_MPIO`) | `codMunicipioSisben` | Público | numérico (5, DDMMM) → texto | Ninguna | `2_DANE_DIVIPOLA_CITIES_CODES_NH` (`cod_mpio`) | Sí; si falta: rechazo del registro | Rechazo del registro (`SISBEN_ERR_005`; `SISBEN_ERR_028`, RV-SIS-03) | No | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 5, §4, §9.2, §10.1; `hu-sisben.md` R-04, R-13 |
| 6 | `nom_mpio` (`NOM_MPIO`) | `nomMunicipio` | Público | alfanumérico (60) → texto | Estandarización de nombre | `2_…` (`nom_mpio`, RV-SIS-02) | Sí; si falta: rechazo del registro | Rechazo del registro (`SISBEN_ERR_006`) | No | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 6, §4, §10.1; `hu-sisben.md` R-13 |
| 7 | `cod_clase` (`ID_CLASE`) | `idClase` | Público | numérico (1; `1`, `2`, `3`) → entero | A número | `201_SISBEN_ZONES_NH` (`cod_clase`) | Sí; si falta: rechazo del registro | Rechazo del registro (`SISBEN_ERR_007`) | No | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 7, §9.3, §10.1 |
| 8 | `ide_persona` (`ID_PERSONA_ORDEN`) | `idPersonaOrden` | **PII** | numérico (≤ 20) → texto | Ninguna | — | No; si falta: no se valida | Inconsistencia registrada (`SISBEN_INC_008`) | No | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 8, §10.1; `hu-sisben.md` R-09, R-28 |
| 9 | `ide_nacional` (`ID_NACIONAL`) | `idNacional` | **PII** | numérico (≤ 20) → texto | Ninguna | — | No; si falta: no se valida | Inconsistencia registrada (`SISBEN_INC_009`) | No | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 9, §10.1; `hu-sisben.md` R-09, R-28 |
| 10 | `pri_apellido` (`PRI_APELLIDO`) | `primerApellido` | **PII** | alfanumérico (30) → texto | Estandarización de nombre; si queda vacío: nulo y `primerApellido:NO_NORMALIZABLE` | — | Sí; si falta: rechazo del registro | Rechazo del registro (`SISBEN_ERR_010`) en Validation; nulo con advertencia (`NO_NORMALIZABLE`) en Curation | Sí: parte de `standardizedIdName` | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 10, §3.1, §10.1, §10.2; `hu-sisben.md` R-14, R-23, §5.3 |
| 11 | `seg_apellido` (`SEG_APELLIDO`) | `segundoApellido` | **PII** | alfanumérico (30) → texto | Estandarización de nombre; si queda vacío: nulo con advertencia | — | No; si falta: no se valida | Inconsistencia registrada (`SISBEN_INC_011`; se publica estandarizado); nulo con advertencia si no se puede estandarizar | Sí: parte de `standardizedIdName` | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 11, §10.1, §10.4; `hu-sisben.md §5.3` |
| 12 | `pri_nombre` (`PRI_NOMBRE`) | `primerNombre` | **PII** | alfanumérico (30) → texto | Estandarización de nombre; si queda vacío: nulo con advertencia | — | Sí; si falta: rechazo del registro | Rechazo del registro (`SISBEN_ERR_012`); nulo con advertencia en Curation | Sí: parte de `standardizedIdName` | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 12, §10.1, §10.2; `hu-sisben.md` R-14 |
| 13 | `seg_nombre` (`SEG_NOMBRE`) | `segundoNombre` | **PII** | alfanumérico (30) → texto | Estandarización de nombre | — | No; si falta: no se valida | Inconsistencia registrada (`SISBEN_INC_013`); nulo con advertencia si no se puede estandarizar | Sí: parte de `standardizedIdName` | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 13, §10.1, §10.4 |
| 14 | `tip_documento` (`TIP_DOCUMENTO`) | `tipoDocumento` (homologado) y `tipoDocumentoSisben` (original) | **PII** | alfanumérico (3; `1`–`8`, `PPT`) → entero (`tipoDocumento`) y texto (`tipoDocumentoSisben`) | Homologación con `202_…` (`cod_sisben` → `cod_experian`); `tipoDocumentoSisben` = valor original | `202_SISBEN_PROCESS_ID_TYPE_HO` (`cod_sisben`) | Sí; si falta: rechazo del registro | Rechazo del registro (`SISBEN_ERR_014`; tipo `7`: `SISBEN_ERR_023`); descarte silencioso (tipos `1` y `2`, menores, RF-02) | Sí: origen de `standardizedIdType` | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 14, §4, §5, §9.4, §10.1; `hu-sisben.md` R-15 a R-17 |
| 15 | `num_documento` (`NUM_DOCUMENTO`) | `numeroDocumento` (normalizado) y `numeroDocumentoOriginal` (original) | **PII** | alfanumérico (15, medido tras normalizar) → texto | Validation: quita espacios y ceros a la izquierda antes de medir. Curation: mayúsculas, sin espacios, sin ceros a la izquierda; `numeroDocumentoOriginal` = valor original | — | Sí; si falta: rechazo del registro | Rechazo del registro (`SISBEN_ERR_015`; solo ceros: `SISBEN_ERR_029`); marca de duplicado no aceptado (clave tipo + número, §6) | Sí: origen de `standardizedIdNumber` (llave de bloqueo) | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 15, §4, §6, §10.1; `hu-sisben.md` R-18, R-19 |
| 16 | `Grupo` (`ID_GRUPO`) | `grupoSisben` | Público | alfanumérico (1; `A`–`D`) → texto | Ninguna | `234_SISBEN_GROUP_SUBGROUP_NH` (`grupo`) | Sí; si falta: rechazo del registro | Rechazo del registro (`SISBEN_ERR_016`) | No | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 16, §9.5, §10.1; `hu-sisben.md` R-12 |
| 17 | `Nivel` (`ID_NIVEL`) | `nivelSisben` | Público | numérico (2; entero 1–21) → entero | A número | — (rango 1–21; la coherencia grupo-subgrupo no se valida) | Sí; si falta: rechazo del registro | Rechazo del registro (`SISBEN_ERR_017`) | No | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 17, §10.1; `hu-sisben.md` R-12 |
| 18 | `Fec_digitacion` (`FECHA_DIGITACION`) | `fechaDigitacion` | Público | fecha como texto (`yyyy-MM-dd` o `dd/MM/yyyy`) → largo | EPOCH (inicio del día en Bogotá); nulo si viene vacía o inválida | — | No; si falta: sin error y `fechaDigitacion` nula | Inconsistencia registrada (`SISBEN_INC_018`, inválida o futura); nulo con advertencia (`FORMATO_INVALIDO`) en Curation | No | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 18, §10.1, §10.4; `hu-sisben.md` R-05, R-06, §5.6 |
| 19 | `fec_actualizacion_persona` (`FECHA_ACTUALIZACION_PERSONA`) | `fechaActualizacionPersona` | Público | fecha como texto → largo | EPOCH; nulo si viene vacía o inválida | — | No; si falta: sin error | Inconsistencia registrada (`SISBEN_INC_019`); nulo con advertencia en Curation | No | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 19, §10.1; `hu-sisben.md` R-08, R-23 |
| 20 | `marca` (`ID_MARCA`) | `idMarca` | Público | numérico (`0`, `1`, `10`, `20`) → entero | A número; si no es número: nulo e `idMarca:FORMATO_INVALIDO` | `203_SISBEN_RECORD_STATUS_AND_MARK_NH` (`codigo`) | No; si falta: no se valida | Inconsistencia registrada (`SISBEN_INC_020`); nulo con advertencia en Curation. No filtra registros | No | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 20, §9.6, §10.1, §10.4; `hu-sisben.md` R-11, §5.3 |
| 21 | `Estado` (`ID_ESTADO`) | `idEstado` | Público | numérico (`0`, `10`, `40`–`43`, `60`, `61`, `69`, `70`, `90`, `91`) → entero | A número | `203_…` (`codigo`) | Sí; si falta: rechazo del registro | Rechazo del registro (`SISBEN_ERR_021`) | No | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 21, §9.6, §10.1; `hu-sisben.md` R-10 |
| 22 | `fec_actualizacion_cns` (`FECHA_ACTUALIZACION_CNS`) | `fechaActualizacionCns` | Público | fecha como texto → largo | EPOCH; es la *As-Of-Date* (guard-rail `asOfDate`) | — | Sí; si falta: rechazo del registro | Rechazo del registro (`SISBEN_ERR_022`, vacía, inválida o futura) | No (decide el duplicado que se conserva, §6) | LFP (por defecto) | `[C]` | `spec-sisben.md §3` pos. 22, §3 guard-rails, §6, §10.1; `hu-sisben.md` R-07 |

## 2. Campos que agrega el proceso

Lista completa del evento curado (`spec-sisben.md §10.1`: «no hay campos internos adicionales»). Se mapean aquí porque `contrato-curation-pinning.md` y los insumos de etapas posteriores los citan literalmente.

| # | Origen | Nombre curado | Público / PII | Tipo → destino | Regla de transformación | Catálogo | Obligatorio (y qué pasa si falta) | Efecto de la violación (`07` §5.1) | ¿Llave de identidad? | Field Handler | Estado | Fuente |
|---|---|---|---|---|---|---|---|---|---|---|---|---|
| D1 | Nombre del archivo | `fechaCorte` | Público | periodo `AAAAMM` → largo | EPOCH del último día del periodo (inicio del día en Bogotá) | — | Siempre presente (RA-01 rechaza el archivo sin nombre válido) | — (RA-01 garantiza un nombre válido antes de leer registros) | No | LFP (por defecto) | `[C]` | `spec-sisben.md §2`, §10.1; `hu-sisben.md §5.3` |
| D2 | Nombre del archivo | `tipoArchivo` | Público | → texto | Constante `REGULAR` | — | Siempre presente | — | No | LFP (por defecto) | `[C]` | `spec-sisben.md §2`, §10.1 |
| D3 | `tipoDocumento` | `standardizedIdType` | **PII** | → entero | = `tipoDocumento` | `202_…` (vía `tipoDocumento`) | Presente si el tipo homologa; con el catálogo de §9.4 todo tipo válido homologa | Nulo con advertencia (`HOMOLOGACION_PENDIENTE`) si no homologa: no se une con nadie y recibe PIN nuevo (§11) | **Sí** (condición de unión) | LFP (por defecto) | `[C]` | `spec-sisben.md §9.4`, §10.1, §11 |
| D4 | `numeroDocumento` | `standardizedIdNumber` | **PII** | → texto | = `numeroDocumento` | — | Siempre presente (número obligatorio y distinto de ceros en Validation) | — | **Sí** (condición de unión; única llave de bloqueo) | LFP (por defecto) | `[C]` | `spec-sisben.md §10.1`, §11 |
| D5 | `primerNombre`, `segundoNombre`, `primerApellido`, `segundoApellido` | `standardizedIdName` | **PII** | → texto | Concatenación de los campos ya curados en ese orden, omitiendo nulos o vacíos, con un espacio; nulo si todos faltan | — | Nulo si todas las partes quedan nulas al estandarizar: `[P]` SUP-APR-04 (D-C01): la clave se omite | Nulo con advertencia en las partes (`NO_NORMALIZABLE`) | **Sí** (confirma el par: igual o Jaro-Winkler ≥ 0,75) | LFP (por defecto) | `[P]` SUP-APR-04 (D-C01) | `spec-sisben.md §10.1`, §10.2, §10.4, §11; steering `11` §3 |
| D6 | `tipoDocumento` | `currentPartyType` | **PII** | → entero | = `tipoDocumento` | — | Como D3 | — | No | LFP (por defecto) | `[C]` | `spec-sisben.md §10.1` |
| D7 | `numeroDocumento` | `currentPartyIdNumber` | **PII** | → texto | = `numeroDocumento` | — | Como D4 | — | No | LFP (por defecto) | `[C]` | `spec-sisben.md §10.1` |
| D8 | — | `subscriberBlockStatus` | Público | → texto | Constante `NO_BLOQUEADO` | — | Siempre presente | — | No | LFP (por defecto) | `[C]` | `spec-sisben.md §10.1` |
| D9 | — | `subscriberBlockReason` | Público | → texto | Constante nula | — | Siempre nulo | — | No | LFP (por defecto) | `[C]` | `spec-sisben.md §10.1` |
| D10 | Curación del registro | `advertenciasCuracion` | Público | → lista de texto | Una advertencia por campo, `<campo curado>:<MOTIVO>`, sin el valor; motivos `NO_NORMALIZABLE`, `FORMATO_INVALIDO`, `NO_HOMOLOGABLE`, `HOMOLOGACION_PENDIENTE`, `ARCHIVO_NO_RECONOCIDO`; `registro:REGISTRO_ILEGIBLE`; vacía si no hay | — | Siempre presente (vacía si no hay advertencias) | — | No | LFP (por defecto) | `[C]` | `spec-sisben.md §10.1`, §10.4; `hu-sisben.md §5.3` |

Atributo del evento curado, no clave de §10.1: `subscriberRelation = <standardizedIdType>_<standardizedIdNumber>` `[C]` (`spec-sisben.md §10.1`). En Validation, `subscriberRelation = NUM_DOCUMENTO`, que Curation reemplaza `[C]` (`spec-sisben.md §3`, guard-rails).

## Notas por campo

- **#14 `tip_documento`.** El tipo `7` no tiene código Experian (`cod_experian` vacío) y se rechaza hasta que exista su tipo `[C]` (`hu-sisben.md` R-17; `spec-sisben.md §9.4`). Creación del tipo en Experian: dependencia `[A:OQ-TR-2b]` del framework (steering `07` §5.7), no bloquea esta ingesta porque el registro se rechaza.
- **#14 y D3.** La equivalencia «1 y 2» de la condición de unión es entre códigos **Experian** (`standardizedIdType`), no entre los códigos SISBEN `1` y `2`, que son de menores y se filtran `[C]` (`spec-sisben.md §9.4`, §11). Ningún `cod_experian` del catálogo 202 vale `2` `[C]` (`spec-sisben.md §9.4`).
- **#15 `num_documento`.** El escenario de duplicados de la HU usa `1000000199` y `0001000000199`; el fixture del Anexo A usa el mismo número normalizado en los dos casos. Las dos formas caen en la misma clave `[C]` (`hu-sisben.md §5.1`; `spec-sisben.md §6`).
- **#16 y #17 `Grupo`, `Nivel`.** Obligatorios con rechazo. Si los registros de salida del DNP no los traen, la salida no llega (RG-005). La muestra y el fixture del Anexo A solo tienen `Estado = 0` como valor válido `[C]` (muestra, columna 21; `spec-sisben.md` Anexo A, `registro_base`); el insumo de Validation agrega el caso `ESTADO_10` como desviación D-04.
- **#18 `Fec_digitacion`.** Con LFP gana el valor del evento más reciente, también si ese valor es nulo: un evento posterior sin `Fec_digitacion` deja `fechaDigitacion` nula `[C]` (`spec-sisben.md §12`; `hu-sisben.md §5.6`, «Fecha de encuesta ausente»).
- **#20 `marca`.** El mapeo del campo es `[C]`. Cómo se trata `marca = 1` en el XPM es PA-005 (State Calculation), no cambia esta fila.
- **#21 `Estado`.** El mapeo del campo es `[C]`. Si el XPM debe mostrar el estado es PA-004 (State Calculation), no cambia esta fila.
- **D5 `standardizedIdName`.** PA-008: contradicción entre spec §10.1 («nulo si todos faltan») y el contrato `[C]` de steering `11` §3 (claves de identidad ausentes, nunca `null`). Resuelta con SUP-APR-04 `[P]`.

## Uso aguas abajo

- El **nombre curado** de las tablas §1 y §2 es el que `source-spec-curation.yaml` usará como `campos_curados[].destino` y el que `contrato-curation-pinning.md` y los `yaml-skill-*.yaml` deben citar **exactamente** (steering `11` §6 #5). Los nombres son definitivos (`spec-sisben.md §10.1`, título).
- Los valores PII de esta tabla son nombres de campo y reglas, nunca valores reales.

## Pendientes de este documento

| # | Pendiente | Estado |
|---|---|---|
| 1 | Publicación u omisión de `standardizedIdName` nulo | `[P]` SUP-APR-04 (D-C01); falta la confirmación de los dueños reales: RG-015 |

## Pie de trazabilidad

- Fuentes: `fuentes/spec-sisben.md` 1.0.3 §2 a §12 y Anexo A; `fuentes/hu-sisben.md` 1.0.3 §4 y §5; muestra sintética de `fuentes/muestra/`.
- Dimensiones y efectos: steering `07` §3 y §5.1; formato de contrato: steering `05` §8.
- Última verificación de referencias: 2026-11-29.
