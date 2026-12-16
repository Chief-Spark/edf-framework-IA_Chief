# Plan de códigos de SISBEN (estándar de Colombia, HF-176)

Prefijo en el 199: `SISB` (confirmado). Event type: 41 (propuesto). Evidencia: Convención oficial «Error Codes Convention - Bureau Colombia» (Confluence CCBR 251208659): SISBEN = SISB; aprobado por Francisco (2026-12-16). SBEN, del SISBEN anterior en el 199, no se reutiliza. Event type 41 propuesto porque 30 lo usan SISBEN anterior y JUDICIAL_INFORMATION (util/constants/EventType.scala)

Convención oficial: Error Codes Convention - Bureau Colombia (Confluence CCBR 251208659). Código `AAAABBNNNXX`: AAAA tipo de archivo (`SISB`), BB etapa (FN nombre de archivo, VH header, VB cuerpo, FA aceptación de archivo), NNN posición del campo (000 = registro o archivo; en FN, el componente del nombre), XX chequeo: 01 tipo de dato, 02 lookup, 03 obligatorio vacío, 04 longitud y, desde 05, los chequeos propios de la ingesta. Los XX de header, registro y aceptación (NNN 000) no los fija la convención: son consecutivos. La severidad y la descripción las lee el motor del 199 (`ErrorSeverityUtil.addErrorSeverity`); el código Scala solo arma el código con `FieldError.E_nn` y el orden del campo.

> PENDIENTE PEXT-EVENT-TYPE: event type de la fuente (propuesto: 41). Bloquea: entrega a QA.

| Código | Etapa | Sev. | Campo | Descripción | Código anterior |
|---|---|:-:|---|---|---|
| `SISBFN00001` | FN | 1 | Nombre Archivo | El nombre del archivo no cumple el formato SISBEN_EXPERIAN_AAAAMM.yyyyMMddHHmmss±ZZZZ.txt | SISBEN_ERR_024 |
| `SISBFN00301` | FN | 1 | Nombre Archivo | El periodo del nombre del archivo es posterior al mes actual | SISBEN_ERR_024 |
| `SISBFN00401` | FN | 1 | Nombre Archivo | La fecha de recepcion del nombre del archivo es posterior a la fecha del sistema | SISBEN_ERR_024 |
| `SISBFN00402` | FN | 1 | Nombre Archivo | La fecha de recepcion del nombre del archivo es anterior al inicio del periodo | SISBEN_ERR_024 |
| `SISBVH00001` | VH | 1 | Encabezado | Encabezado vacio o ausente | SISBEN_ERR_025 |
| `SISBVH00002` | VH | 1 | Encabezado | Estructura de encabezado incorrecta | SISBEN_ERR_025 |
| `SISBVB00001` | VB | 1 | Registro | El registro no tiene 22 columnas | SISBEN_ERR_026 |
| `SISBVB00002` | VB | 1 | Registro | Error interno al validar el registro | SISBEN_ERR_027 |
| `SISBVB00101` | VB | 3 | ide_ficha_origen | Error de tipo de dato | SISBEN_INC_001 |
| `SISBVB00104` | VB | 3 | ide_ficha_origen | Error de longitud del campo | SISBEN_INC_001 |
| `SISBVB00201` | VB | 3 | ide_hogar | Error de tipo de dato | SISBEN_INC_002 |
| `SISBVB00204` | VB | 3 | ide_hogar | Error de longitud del campo | SISBEN_INC_002 |
| `SISBVB00303` | VB | 1 | cod_dpto | Campo obligatorio vacio | SISBEN_ERR_003 |
| `SISBVB00301` | VB | 1 | cod_dpto | Error de tipo de dato | SISBEN_ERR_003 |
| `SISBVB00304` | VB | 1 | cod_dpto | Error de longitud del campo | SISBEN_ERR_003 |
| `SISBVB00302` | VB | 1 | cod_dpto | Error de lookup | SISBEN_ERR_003 |
| `SISBVB00305` | VB | 1 | cod_dpto | El campo cod_mpio no pertenece al cod_dpto reportado (los 2 primeros digitos no coinciden) | SISBEN_ERR_028 |
| `SISBVB00403` | VB | 1 | nom_dpto | Campo obligatorio vacio | SISBEN_ERR_004 |
| `SISBVB00404` | VB | 1 | nom_dpto | Error de longitud del campo | SISBEN_ERR_004 |
| `SISBVB00405` | VB | 1 | nom_dpto | El campo nom_dpto no corresponde al cod_dpto reportado segun el catalogo 102_DANE_DIVIPOLA_STATES_CODES_NH | SISBEN_ERR_004 |
| `SISBVB00503` | VB | 1 | cod_mpio | Campo obligatorio vacio | SISBEN_ERR_005 |
| `SISBVB00501` | VB | 1 | cod_mpio | Error de tipo de dato | SISBEN_ERR_005 |
| `SISBVB00504` | VB | 1 | cod_mpio | Error de longitud del campo | SISBEN_ERR_005 |
| `SISBVB00502` | VB | 1 | cod_mpio | Error de lookup | SISBEN_ERR_005 |
| `SISBVB00603` | VB | 1 | nom_mpio | Campo obligatorio vacio | SISBEN_ERR_006 |
| `SISBVB00604` | VB | 1 | nom_mpio | Error de longitud del campo | SISBEN_ERR_006 |
| `SISBVB00605` | VB | 1 | nom_mpio | El campo nom_mpio no corresponde al cod_mpio reportado segun el catalogo 2_DANE_DIVIPOLA_CITIES_CODES_NH | SISBEN_ERR_006 |
| `SISBVB00703` | VB | 1 | cod_clase | Campo obligatorio vacio | SISBEN_ERR_007 |
| `SISBVB00701` | VB | 1 | cod_clase | Error de tipo de dato | SISBEN_ERR_007 |
| `SISBVB00704` | VB | 1 | cod_clase | Error de longitud del campo | SISBEN_ERR_007 |
| `SISBVB00702` | VB | 1 | cod_clase | Error de lookup | SISBEN_ERR_007 |
| `SISBVB00801` | VB | 3 | ide_persona | Error de tipo de dato | SISBEN_INC_008 |
| `SISBVB00804` | VB | 3 | ide_persona | Error de longitud del campo | SISBEN_INC_008 |
| `SISBVB00901` | VB | 3 | ide_nacional | Error de tipo de dato | SISBEN_INC_009 |
| `SISBVB00904` | VB | 3 | ide_nacional | Error de longitud del campo | SISBEN_INC_009 |
| `SISBVB01003` | VB | 1 | pri_apellido | Campo obligatorio vacio | SISBEN_ERR_010 |
| `SISBVB01004` | VB | 1 | pri_apellido | Error de longitud del campo | SISBEN_ERR_010 |
| `SISBVB01104` | VB | 3 | seg_apellido | Error de longitud del campo | SISBEN_INC_011 |
| `SISBVB01203` | VB | 1 | pri_nombre | Campo obligatorio vacio | SISBEN_ERR_012 |
| `SISBVB01204` | VB | 1 | pri_nombre | Error de longitud del campo | SISBEN_ERR_012 |
| `SISBVB01304` | VB | 3 | seg_nombre | Error de longitud del campo | SISBEN_INC_013 |
| `SISBVB01403` | VB | 1 | tip_documento | Campo obligatorio vacio | SISBEN_ERR_014 |
| `SISBVB01404` | VB | 1 | tip_documento | Error de longitud del campo | SISBEN_ERR_014 |
| `SISBVB01402` | VB | 1 | tip_documento | Error de lookup | SISBEN_ERR_014 |
| `SISBVB01405` | VB | 1 | tip_documento | El campo tip_documento trae un valor sin homologacion vigente (7) | SISBEN_ERR_023 |
| `SISBVB01503` | VB | 1 | num_documento | Campo obligatorio vacio | SISBEN_ERR_015 |
| `SISBVB01504` | VB | 1 | num_documento | Error de longitud del campo | SISBEN_ERR_015 |
| `SISBVB01505` | VB | 1 | num_documento | El campo num_documento viene en ceros | SISBEN_ERR_029 |
| `SISBVB01603` | VB | 1 | grupo | Campo obligatorio vacio | SISBEN_ERR_016 |
| `SISBVB01604` | VB | 1 | grupo | Error de longitud del campo | SISBEN_ERR_016 |
| `SISBVB01602` | VB | 1 | grupo | Error de lookup | SISBEN_ERR_016 |
| `SISBVB01703` | VB | 1 | nivel | Campo obligatorio vacio | SISBEN_ERR_017 |
| `SISBVB01701` | VB | 1 | nivel | Error de tipo de dato | SISBEN_ERR_017 |
| `SISBVB01704` | VB | 1 | nivel | Error de longitud del campo | SISBEN_ERR_017 |
| `SISBVB01705` | VB | 1 | nivel | El valor del campo nivel esta fuera del rango 1 a 21 | SISBEN_ERR_017 |
| `SISBVB01801` | VB | 3 | fec_digitacion | Error de tipo de dato | SISBEN_INC_018 |
| `SISBVB01805` | VB | 3 | fec_digitacion | La fecha del campo fec_digitacion es posterior a la fecha del sistema | SISBEN_INC_018 |
| `SISBVB01901` | VB | 3 | fec_actualizacion_persona | Error de tipo de dato | SISBEN_INC_019 |
| `SISBVB02001` | VB | 3 | marca | Error de tipo de dato | SISBEN_INC_020 |
| `SISBVB02002` | VB | 3 | marca | Error de lookup | SISBEN_INC_020 |
| `SISBVB02103` | VB | 1 | estado | Campo obligatorio vacio | SISBEN_ERR_021 |
| `SISBVB02101` | VB | 1 | estado | Error de tipo de dato | SISBEN_ERR_021 |
| `SISBVB02102` | VB | 1 | estado | Error de lookup | SISBEN_ERR_021 |
| `SISBVB02203` | VB | 1 | fec_actualizacion_cns | Campo obligatorio vacio | SISBEN_ERR_022 |
| `SISBVB02201` | VB | 1 | fec_actualizacion_cns | Error de tipo de dato | SISBEN_ERR_022 |
| `SISBVB02205` | VB | 1 | fec_actualizacion_cns | La fecha del campo fec_actualizacion_cns es posterior a la fecha del sistema | SISBEN_ERR_022 |
| `SISBFA00001` | FA | 1 | Archivo | El puntaje de calidad del archivo (FQS) es menor al umbral de 0.90 |  |
