# Plan de códigos de SISBEN (estándar de Colombia, HF-176)

Prefijo en el 199: `PEND` (pendiente). Event type: 41 (propuesto). Evidencia: Revisión de hallazgos de QA con Experian (2026-12): el prefijo y el estándar de códigos los entrega Experian; SBEN es del SISBEN anterior. Event type 41 propuesto porque 30 lo usan SISBEN anterior y JUDICIAL_INFORMATION (util/constants/EventType.scala)

Estructura: `<PREFIJO>FN<5>` nombre de archivo, `<PREFIJO>VH<5>` header, `<PREFIJO>VB<campo 3><error 2>` campo por campo (campo 000 = registro), `<PREFIJO>FA<5>` aceptación de archivo. La severidad y la descripción las lee el motor del 199 (`ErrorSeverityUtil.addErrorSeverity`); el código Scala solo arma el código con `FieldError.E_nn` y el orden del campo.

> PENDIENTE PEXT-PREFIJO: prefijo de la fuente en el 199 (provisional: PEND). Bloquea: entrega a QA y carga del 199 en S3.
> PENDIENTE PEXT-EVENT-TYPE: event type de la fuente (propuesto: 41). Bloquea: entrega a QA.
> PENDIENTE PEXT-ESTANDAR: documento del estándar de códigos de Experian; la estructura sale de las ingestas de referencia del 199 (RSH, FNG, MURIC). Los códigos de registro (campo 000) son propuesta. Bloquea: entrega a QA.

| Código | Etapa | Sev. | Campo | Descripción | Código anterior |
|---|---|:-:|---|---|---|
| `PENDFN00001` | FN | 1 | Nombre Archivo | El nombre del archivo no cumple el formato SISBEN_EXPERIAN_AAAAMM.yyyyMMddHHmmss±ZZZZ.txt | SISBEN_ERR_024 |
| `PENDFN00002` | FN | 1 | Nombre Archivo | El periodo del nombre del archivo es posterior al mes actual | SISBEN_ERR_024 |
| `PENDFN00003` | FN | 1 | Nombre Archivo | La fecha de recepcion del nombre del archivo es posterior a la fecha del sistema | SISBEN_ERR_024 |
| `PENDFN00004` | FN | 1 | Nombre Archivo | La fecha de recepcion del nombre del archivo es anterior al inicio del periodo | SISBEN_ERR_024 |
| `PENDVH00001` | VH | 1 | Encabezado | Estructura de encabezado incorrecta | SISBEN_ERR_025 |
| `PENDVH00002` | VH | 1 | Encabezado | Encabezado vacio | SISBEN_ERR_025 |
| `PENDVB00001` | VB | 1 | Registro | El registro no tiene 22 columnas | SISBEN_ERR_026 |
| `PENDVB00002` | VB | 1 | Registro | Error interno al validar el registro | SISBEN_ERR_027 |
| `PENDVB00101` | VB | 3 | ide_ficha_origen | El campo ide_ficha_origen debe ser numerico | SISBEN_INC_001 |
| `PENDVB00102` | VB | 3 | ide_ficha_origen | Longitud maxima (20) incumplida en el campo ide_ficha_origen | SISBEN_INC_001 |
| `PENDVB00201` | VB | 3 | ide_hogar | El campo ide_hogar debe ser numerico | SISBEN_INC_002 |
| `PENDVB00202` | VB | 3 | ide_hogar | Longitud maxima (20) incumplida en el campo ide_hogar | SISBEN_INC_002 |
| `PENDVB00301` | VB | 1 | cod_dpto | El campo cod_dpto esta vacio | SISBEN_ERR_003 |
| `PENDVB00302` | VB | 1 | cod_dpto | El campo cod_dpto debe ser numerico | SISBEN_ERR_003 |
| `PENDVB00303` | VB | 1 | cod_dpto | Longitud maxima (2) incumplida en el campo cod_dpto | SISBEN_ERR_003 |
| `PENDVB00304` | VB | 1 | cod_dpto | El valor del campo cod_dpto no existe en el catalogo 102_DANE_DIVIPOLA_STATES_CODES_NH | SISBEN_ERR_003 |
| `PENDVB00305` | VB | 1 | cod_dpto | El campo cod_mpio no pertenece al cod_dpto reportado (los 2 primeros digitos no coinciden) | SISBEN_ERR_028 |
| `PENDVB00401` | VB | 1 | nom_dpto | El campo nom_dpto esta vacio | SISBEN_ERR_004 |
| `PENDVB00402` | VB | 1 | nom_dpto | Longitud maxima (60) incumplida en el campo nom_dpto | SISBEN_ERR_004 |
| `PENDVB00403` | VB | 1 | nom_dpto | El campo nom_dpto no corresponde al cod_dpto reportado segun el catalogo 102_DANE_DIVIPOLA_STATES_CODES_NH | SISBEN_ERR_004 |
| `PENDVB00501` | VB | 1 | cod_mpio | El campo cod_mpio esta vacio | SISBEN_ERR_005 |
| `PENDVB00502` | VB | 1 | cod_mpio | El campo cod_mpio debe ser numerico | SISBEN_ERR_005 |
| `PENDVB00503` | VB | 1 | cod_mpio | Longitud maxima (5) incumplida en el campo cod_mpio | SISBEN_ERR_005 |
| `PENDVB00504` | VB | 1 | cod_mpio | El valor del campo cod_mpio no existe en el catalogo 2_DANE_DIVIPOLA_CITIES_CODES_NH | SISBEN_ERR_005 |
| `PENDVB00601` | VB | 1 | nom_mpio | El campo nom_mpio esta vacio | SISBEN_ERR_006 |
| `PENDVB00602` | VB | 1 | nom_mpio | Longitud maxima (60) incumplida en el campo nom_mpio | SISBEN_ERR_006 |
| `PENDVB00603` | VB | 1 | nom_mpio | El campo nom_mpio no corresponde al cod_mpio reportado segun el catalogo 2_DANE_DIVIPOLA_CITIES_CODES_NH | SISBEN_ERR_006 |
| `PENDVB00701` | VB | 1 | cod_clase | El campo cod_clase esta vacio | SISBEN_ERR_007 |
| `PENDVB00702` | VB | 1 | cod_clase | El campo cod_clase debe ser numerico | SISBEN_ERR_007 |
| `PENDVB00703` | VB | 1 | cod_clase | Longitud maxima (1) incumplida en el campo cod_clase | SISBEN_ERR_007 |
| `PENDVB00704` | VB | 1 | cod_clase | El valor del campo cod_clase no esta entre los permitidos (1, 2, 3) | SISBEN_ERR_007 |
| `PENDVB00705` | VB | 1 | cod_clase | El valor del campo cod_clase no existe en el catalogo 201_SISBEN_ZONES_NH | SISBEN_ERR_007 |
| `PENDVB00801` | VB | 3 | ide_persona | El campo ide_persona debe ser numerico | SISBEN_INC_008 |
| `PENDVB00802` | VB | 3 | ide_persona | Longitud maxima (20) incumplida en el campo ide_persona | SISBEN_INC_008 |
| `PENDVB00901` | VB | 3 | ide_nacional | El campo ide_nacional debe ser numerico | SISBEN_INC_009 |
| `PENDVB00902` | VB | 3 | ide_nacional | Longitud maxima (20) incumplida en el campo ide_nacional | SISBEN_INC_009 |
| `PENDVB01001` | VB | 1 | pri_apellido | El campo pri_apellido esta vacio | SISBEN_ERR_010 |
| `PENDVB01002` | VB | 1 | pri_apellido | Longitud maxima (30) incumplida en el campo pri_apellido | SISBEN_ERR_010 |
| `PENDVB01101` | VB | 3 | seg_apellido | Longitud maxima (30) incumplida en el campo seg_apellido | SISBEN_INC_011 |
| `PENDVB01201` | VB | 1 | pri_nombre | El campo pri_nombre esta vacio | SISBEN_ERR_012 |
| `PENDVB01202` | VB | 1 | pri_nombre | Longitud maxima (30) incumplida en el campo pri_nombre | SISBEN_ERR_012 |
| `PENDVB01301` | VB | 3 | seg_nombre | Longitud maxima (30) incumplida en el campo seg_nombre | SISBEN_INC_013 |
| `PENDVB01401` | VB | 1 | tip_documento | El campo tip_documento esta vacio | SISBEN_ERR_014 |
| `PENDVB01402` | VB | 1 | tip_documento | Longitud maxima (3) incumplida en el campo tip_documento | SISBEN_ERR_014 |
| `PENDVB01403` | VB | 1 | tip_documento | El valor del campo tip_documento no esta entre los permitidos (1, 2, 3, 4, 5, 6, 7, 8, PPT) | SISBEN_ERR_014 |
| `PENDVB01404` | VB | 1 | tip_documento | El valor del campo tip_documento no existe en el catalogo SISBEN_IV_PROCESS_ID_TYPE_HO | SISBEN_ERR_014 |
| `PENDVB01405` | VB | 1 | tip_documento | El campo tip_documento trae un valor sin homologacion vigente (7) | SISBEN_ERR_023 |
| `PENDVB01501` | VB | 1 | num_documento | El campo num_documento esta vacio | SISBEN_ERR_015 |
| `PENDVB01502` | VB | 1 | num_documento | Longitud maxima (15) incumplida en el campo num_documento | SISBEN_ERR_015 |
| `PENDVB01503` | VB | 1 | num_documento | El campo num_documento viene en ceros | SISBEN_ERR_029 |
| `PENDVB01601` | VB | 1 | grupo | El campo grupo esta vacio | SISBEN_ERR_016 |
| `PENDVB01602` | VB | 1 | grupo | Longitud maxima (1) incumplida en el campo grupo | SISBEN_ERR_016 |
| `PENDVB01603` | VB | 1 | grupo | El valor del campo grupo no esta entre los permitidos (A, B, C, D) | SISBEN_ERR_016 |
| `PENDVB01604` | VB | 1 | grupo | El valor del campo grupo no existe en el catalogo 234_SISBEN_GROUP_SUBGROUP_NH | SISBEN_ERR_016 |
| `PENDVB01701` | VB | 1 | nivel | El campo nivel esta vacio | SISBEN_ERR_017 |
| `PENDVB01702` | VB | 1 | nivel | El campo nivel debe ser numerico | SISBEN_ERR_017 |
| `PENDVB01703` | VB | 1 | nivel | Longitud maxima (2) incumplida en el campo nivel | SISBEN_ERR_017 |
| `PENDVB01704` | VB | 1 | nivel | El valor del campo nivel esta fuera del rango 1 a 21 | SISBEN_ERR_017 |
| `PENDVB01801` | VB | 3 | fec_digitacion | Formato de fecha invalido en el campo fec_digitacion (se espera yyyy-MM-dd o dd/MM/yyyy) | SISBEN_INC_018 |
| `PENDVB01802` | VB | 3 | fec_digitacion | La fecha del campo fec_digitacion es posterior a la fecha del sistema | SISBEN_INC_018 |
| `PENDVB01901` | VB | 3 | fec_actualizacion_persona | Formato de fecha invalido en el campo fec_actualizacion_persona (se espera yyyy-MM-dd o dd/MM/yyyy) | SISBEN_INC_019 |
| `PENDVB02001` | VB | 3 | marca | El campo marca debe ser numerico | SISBEN_INC_020 |
| `PENDVB02002` | VB | 3 | marca | El valor del campo marca no esta entre los permitidos (0, 1, 10, 20) | SISBEN_INC_020 |
| `PENDVB02101` | VB | 1 | estado | El campo estado esta vacio | SISBEN_ERR_021 |
| `PENDVB02102` | VB | 1 | estado | El campo estado debe ser numerico | SISBEN_ERR_021 |
| `PENDVB02103` | VB | 1 | estado | El valor del campo estado no esta entre los permitidos (0, 10, 40, 41, 42, 43, 60, 61, 69, 70, 90, 91) | SISBEN_ERR_021 |
| `PENDVB02201` | VB | 1 | fec_actualizacion_cns | El campo fec_actualizacion_cns esta vacio | SISBEN_ERR_022 |
| `PENDVB02202` | VB | 1 | fec_actualizacion_cns | Formato de fecha invalido en el campo fec_actualizacion_cns (se espera yyyy-MM-dd o dd/MM/yyyy) | SISBEN_ERR_022 |
| `PENDVB02203` | VB | 1 | fec_actualizacion_cns | La fecha del campo fec_actualizacion_cns es posterior a la fecha del sistema | SISBEN_ERR_022 |
| `PENDFA00001` | FA | 1 | Archivo | El puntaje de calidad del archivo (FQS) es menor al umbral de 0.90 |  |
