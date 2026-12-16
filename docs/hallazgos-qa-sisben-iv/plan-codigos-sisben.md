# Plan de códigos de SISBEN (estándar de Colombia, HF-176)

Prefijo en el 199: `SISB` (confirmado). Event type: 41 (confirmado). Evidencia: Convención oficial «Error Codes Convention - Bureau Colombia» (Confluence CCBR 251208659): SISBEN = SISB; aprobado por Francisco (2026-12-16). SBEN, del SISBEN anterior en el 199, no se reutiliza. Event type 41 confirmado por Julio Morales (Experian) el 2026-12-16; 30 lo usan el SISBEN anterior y JUDICIAL_INFORMATION (util/constants/EventType.scala)

Convención oficial: Error Codes Convention - Bureau Colombia (Confluence CCBR 251208659). Código `AAAABBNNNXX`: AAAA tipo de archivo (`SISB`), BB etapa (FN nombre de archivo, VH header, VB cuerpo, FA aceptación de archivo), NNN posición del campo (000 = registro o archivo; en FN, el componente del nombre), XX chequeo: 01 tipo de dato, 02 lookup, 03 obligatorio vacío, 04 longitud y, desde 05, los chequeos propios de la ingesta. Los XX de header, registro y aceptación (NNN 000) no los fija la convención: son consecutivos. La severidad y la descripción las lee el motor del 199 (`ErrorSeverityUtil.addErrorSeverity`); el código Scala solo arma el código con `FieldError.E_nn` y el orden del campo.


| Código | Etapa | Sev. | Campo | Descripción | Código anterior |
|---|---|:-:|---|---|---|
| `SISBFN00001` | FN | 1 | Nombre Archivo | El nombre del archivo no cumple el formato. Debe ser SISBEN_EXPERIAN_AAAAMM.yyyyMMddHHmmss±ZZZZ.txt | SISBEN_ERR_024 |
| `SISBFN00301` | FN | 1 | Nombre Archivo | El periodo del nombre del archivo es posterior al mes actual. Debe ser el mes actual o uno anterior | SISBEN_ERR_024 |
| `SISBFN00401` | FN | 1 | Nombre Archivo | La fecha de recepción del nombre del archivo es posterior a la fecha del sistema. Debe ser igual o anterior a la fecha de proceso | SISBEN_ERR_024 |
| `SISBFN00402` | FN | 1 | Nombre Archivo | La fecha de recepción del nombre del archivo es anterior al inicio del periodo. Debe ser igual o posterior al primer día del periodo | SISBEN_ERR_024 |
| `SISBVH00001` | VH | 1 | Encabezado | El archivo no trae encabezado. La primera línea debe traer los 22 nombres de columna separados por punto y coma | SISBEN_ERR_025 |
| `SISBVH00002` | VH | 1 | Encabezado | El encabezado no trae las columnas esperadas. Debe traer los 22 nombres de columna de la especificación, en su orden | SISBEN_ERR_025 |
| `SISBVB00001` | VB | 1 | Registro | El registro no tiene 22 columnas. Debe traer 22 columnas separadas por punto y coma | SISBEN_ERR_026 |
| `SISBVB00002` | VB | 1 | Registro | Error interno al validar el registro. Debe revisarse el log de Validation con el número de línea | SISBEN_ERR_027 |
| `SISBVB00101` | VB | 3 | ide_ficha_origen | Error de tipo de dato: el campo ID_FICHA_ORIGEN trae caracteres no numéricos. Debe traer solo dígitos. | SISBEN_INC_001 |
| `SISBVB00104` | VB | 3 | ide_ficha_origen | Error de longitud del campo: el campo ID_FICHA_ORIGEN supera la longitud máxima de 20 caracteres. Debe traer máximo 20 caracteres. | SISBEN_INC_001 |
| `SISBVB00201` | VB | 3 | ide_hogar | Error de tipo de dato: el campo ID_HOGAR trae caracteres no numéricos. Debe traer solo dígitos. | SISBEN_INC_002 |
| `SISBVB00204` | VB | 3 | ide_hogar | Error de longitud del campo: el campo ID_HOGAR supera la longitud máxima de 20 caracteres. Debe traer máximo 20 caracteres. | SISBEN_INC_002 |
| `SISBVB00303` | VB | 1 | cod_dpto | Campo obligatorio vacio: el campo COD_DPTO es obligatorio y llegó vacío. Debe traer un valor. | SISBEN_ERR_003 |
| `SISBVB00301` | VB | 1 | cod_dpto | Error de tipo de dato: el campo COD_DPTO trae caracteres no numéricos. Debe traer solo dígitos. | SISBEN_ERR_003 |
| `SISBVB00304` | VB | 1 | cod_dpto | Error de longitud del campo: el campo COD_DPTO supera la longitud máxima de 2 caracteres. Debe traer máximo 2 caracteres. | SISBEN_ERR_003 |
| `SISBVB00302` | VB | 1 | cod_dpto | Error de lookup: el valor del campo COD_DPTO no existe en el catálogo 102_DANE_DIVIPOLA_STATES_CODES_NH. Debe traer un valor de la columna code/text del catálogo 102_DANE_DIVIPOLA_STATES_CODES_NH. | SISBEN_ERR_003 |
| `SISBVB00305` | VB | 1 | cod_dpto | El campo COD_DPTO no coincide con los primeros 2 dígitos del campo COD_MPIO. Debe ser igual a los primeros 2 dígitos del campo COD_MPIO. | SISBEN_ERR_028 |
| `SISBVB00403` | VB | 1 | nom_dpto | Campo obligatorio vacio: el campo NOM_DPTO es obligatorio y llegó vacío. Debe traer un valor. | SISBEN_ERR_004 |
| `SISBVB00404` | VB | 1 | nom_dpto | Error de longitud del campo: el campo NOM_DPTO supera la longitud máxima de 60 caracteres. Debe traer máximo 60 caracteres. | SISBEN_ERR_004 |
| `SISBVB00405` | VB | 1 | nom_dpto | El campo NOM_DPTO no corresponde al COD_DPTO reportado según el catálogo 102_DANE_DIVIPOLA_STATES_CODES_NH. Debe traer el nombre que el catálogo 102_DANE_DIVIPOLA_STATES_CODES_NH asocia al valor del campo COD_DPTO. | SISBEN_ERR_004 |
| `SISBVB00503` | VB | 1 | cod_mpio | Campo obligatorio vacio: el campo COD_MPIO es obligatorio y llegó vacío. Debe traer un valor. | SISBEN_ERR_005 |
| `SISBVB00501` | VB | 1 | cod_mpio | Error de tipo de dato: el campo COD_MPIO trae caracteres no numéricos. Debe traer solo dígitos. | SISBEN_ERR_005 |
| `SISBVB00504` | VB | 1 | cod_mpio | Error de longitud del campo: el campo COD_MPIO supera la longitud máxima de 5 caracteres. Debe traer máximo 5 caracteres. | SISBEN_ERR_005 |
| `SISBVB00502` | VB | 1 | cod_mpio | Error de lookup: el valor del campo COD_MPIO no existe en el catálogo 2_DANE_DIVIPOLA_CITIES_CODES_NH. Debe traer un valor de la columna code/text del catálogo 2_DANE_DIVIPOLA_CITIES_CODES_NH. | SISBEN_ERR_005 |
| `SISBVB00603` | VB | 1 | nom_mpio | Campo obligatorio vacio: el campo NOM_MPIO es obligatorio y llegó vacío. Debe traer un valor. | SISBEN_ERR_006 |
| `SISBVB00604` | VB | 1 | nom_mpio | Error de longitud del campo: el campo NOM_MPIO supera la longitud máxima de 60 caracteres. Debe traer máximo 60 caracteres. | SISBEN_ERR_006 |
| `SISBVB00605` | VB | 1 | nom_mpio | El campo NOM_MPIO no corresponde al COD_MPIO reportado según el catálogo 2_DANE_DIVIPOLA_CITIES_CODES_NH. Debe traer el nombre que el catálogo 2_DANE_DIVIPOLA_CITIES_CODES_NH asocia al valor del campo COD_MPIO. | SISBEN_ERR_006 |
| `SISBVB00703` | VB | 1 | cod_clase | Campo obligatorio vacio: el campo ID_CLASE es obligatorio y llegó vacío. Debe traer un valor. | SISBEN_ERR_007 |
| `SISBVB00701` | VB | 1 | cod_clase | Error de tipo de dato: el campo ID_CLASE trae caracteres no numéricos. Debe traer solo dígitos. | SISBEN_ERR_007 |
| `SISBVB00704` | VB | 1 | cod_clase | Error de longitud del campo: el campo ID_CLASE supera la longitud máxima de 1 carácter. Debe traer máximo 1 carácter. | SISBEN_ERR_007 |
| `SISBVB00702` | VB | 1 | cod_clase | Error de lookup: el valor del campo ID_CLASE no está entre los valores permitidos (1, 2, 3) o no existe en el catálogo 201_SISBEN_ZONES_NH. Debe traer uno de estos valores: 1, 2, 3, presente en la columna code/text del catálogo 201_SISBEN_ZONES_NH. | SISBEN_ERR_007 |
| `SISBVB00801` | VB | 3 | ide_persona | Error de tipo de dato: el campo ID_PERSONA_ORDEN trae caracteres no numéricos. Debe traer solo dígitos. | SISBEN_INC_008 |
| `SISBVB00804` | VB | 3 | ide_persona | Error de longitud del campo: el campo ID_PERSONA_ORDEN supera la longitud máxima de 20 caracteres. Debe traer máximo 20 caracteres. | SISBEN_INC_008 |
| `SISBVB00901` | VB | 3 | ide_nacional | Error de tipo de dato: el campo ID_NACIONAL trae caracteres no numéricos. Debe traer solo dígitos. | SISBEN_INC_009 |
| `SISBVB00904` | VB | 3 | ide_nacional | Error de longitud del campo: el campo ID_NACIONAL supera la longitud máxima de 20 caracteres. Debe traer máximo 20 caracteres. | SISBEN_INC_009 |
| `SISBVB01003` | VB | 1 | pri_apellido | Campo obligatorio vacio: el campo PRI_APELLIDO es obligatorio y llegó vacío. Debe traer un valor. | SISBEN_ERR_010 |
| `SISBVB01004` | VB | 1 | pri_apellido | Error de longitud del campo: el campo PRI_APELLIDO supera la longitud máxima de 30 caracteres. Debe traer máximo 30 caracteres. | SISBEN_ERR_010 |
| `SISBVB01104` | VB | 3 | seg_apellido | Error de longitud del campo: el campo SEG_APELLIDO supera la longitud máxima de 30 caracteres. Debe traer máximo 30 caracteres. | SISBEN_INC_011 |
| `SISBVB01203` | VB | 1 | pri_nombre | Campo obligatorio vacio: el campo PRI_NOMBRE es obligatorio y llegó vacío. Debe traer un valor. | SISBEN_ERR_012 |
| `SISBVB01204` | VB | 1 | pri_nombre | Error de longitud del campo: el campo PRI_NOMBRE supera la longitud máxima de 30 caracteres. Debe traer máximo 30 caracteres. | SISBEN_ERR_012 |
| `SISBVB01304` | VB | 3 | seg_nombre | Error de longitud del campo: el campo SEG_NOMBRE supera la longitud máxima de 30 caracteres. Debe traer máximo 30 caracteres. | SISBEN_INC_013 |
| `SISBVB01403` | VB | 1 | tip_documento | Campo obligatorio vacio: el campo TIP_DOCUMENTO es obligatorio y llegó vacío. Debe traer un valor. | SISBEN_ERR_014 |
| `SISBVB01404` | VB | 1 | tip_documento | Error de longitud del campo: el campo TIP_DOCUMENTO supera la longitud máxima de 3 caracteres. Debe traer máximo 3 caracteres. | SISBEN_ERR_014 |
| `SISBVB01402` | VB | 1 | tip_documento | Error de lookup: el valor del campo TIP_DOCUMENTO no está entre los valores permitidos (1, 2, 3, 4, 5, 6, 7, 8, PPT) o no existe en el catálogo SISBEN_IV_PROCESS_ID_TYPE_HO. Debe traer uno de estos valores: 1, 2, 3, 4, 5, 6, 7, 8, PPT, presente en la columna code/text del catálogo SISBEN_IV_PROCESS_ID_TYPE_HO. | SISBEN_ERR_014 |
| `SISBVB01405` | VB | 1 | tip_documento | El campo TIP_DOCUMENTO trae un valor sin homologación vigente (7). Debe traer un valor con homologación vigente. | SISBEN_ERR_023 |
| `SISBVB01503` | VB | 1 | num_documento | Campo obligatorio vacio: el campo NUM_DOCUMENTO es obligatorio y llegó vacío. Debe traer un valor. | SISBEN_ERR_015 |
| `SISBVB01504` | VB | 1 | num_documento | Error de longitud del campo: el campo NUM_DOCUMENTO supera la longitud máxima de 15 caracteres. Debe traer máximo 15 caracteres. | SISBEN_ERR_015 |
| `SISBVB01505` | VB | 1 | num_documento | El campo NUM_DOCUMENTO viene en ceros. Debe traer un valor distinto de ceros. | SISBEN_ERR_029 |
| `SISBVB01603` | VB | 1 | grupo | Campo obligatorio vacio: el campo ID_GRUPO es obligatorio y llegó vacío. Debe traer un valor. | SISBEN_ERR_016 |
| `SISBVB01604` | VB | 1 | grupo | Error de longitud del campo: el campo ID_GRUPO supera la longitud máxima de 1 carácter. Debe traer máximo 1 carácter. | SISBEN_ERR_016 |
| `SISBVB01602` | VB | 1 | grupo | Error de lookup: el valor del campo ID_GRUPO no está entre los valores permitidos (A, B, C, D) o no existe en el catálogo 234_SISBEN_GROUP_SUBGROUP_NH. Debe traer uno de estos valores: A, B, C, D, presente en la columna account_type del catálogo 234_SISBEN_GROUP_SUBGROUP_NH. | SISBEN_ERR_016 |
| `SISBVB01703` | VB | 1 | nivel | Campo obligatorio vacio: el campo ID_NIVEL es obligatorio y llegó vacío. Debe traer un valor. | SISBEN_ERR_017 |
| `SISBVB01701` | VB | 1 | nivel | Error de tipo de dato: el campo ID_NIVEL trae caracteres no numéricos. Debe traer solo dígitos. | SISBEN_ERR_017 |
| `SISBVB01704` | VB | 1 | nivel | Error de longitud del campo: el campo ID_NIVEL supera la longitud máxima de 2 caracteres. Debe traer máximo 2 caracteres. | SISBEN_ERR_017 |
| `SISBVB01705` | VB | 1 | nivel | El valor del campo ID_NIVEL está fuera del rango permitido. Debe traer un valor entre 1 y 21. | SISBEN_ERR_017 |
| `SISBVB01801` | VB | 3 | fec_digitacion | Error de tipo de dato: el campo FECHA_DIGITACION no es una fecha válida. Debe traer una fecha en formato yyyy-MM-dd o dd/MM/yyyy. | SISBEN_INC_018 |
| `SISBVB01805` | VB | 3 | fec_digitacion | La fecha del campo FECHA_DIGITACION es posterior a la fecha del sistema. Debe traer una fecha igual o anterior a la fecha de proceso. | SISBEN_INC_018 |
| `SISBVB01901` | VB | 3 | fec_actualizacion_persona | Error de tipo de dato: el campo FECHA_ACTUALIZACION_PERSONA no es una fecha válida. Debe traer una fecha en formato yyyy-MM-dd o dd/MM/yyyy. | SISBEN_INC_019 |
| `SISBVB02001` | VB | 3 | marca | Error de tipo de dato: el campo ID_MARCA trae caracteres no numéricos. Debe traer solo dígitos. | SISBEN_INC_020 |
| `SISBVB02002` | VB | 3 | marca | Error de lookup: el valor del campo ID_MARCA no está entre los valores permitidos (0, 1, 10, 20). Debe traer uno de estos valores: 0, 1, 10, 20. | SISBEN_INC_020 |
| `SISBVB02103` | VB | 1 | estado | Campo obligatorio vacio: el campo ID_ESTADO es obligatorio y llegó vacío. Debe traer un valor. | SISBEN_ERR_021 |
| `SISBVB02101` | VB | 1 | estado | Error de tipo de dato: el campo ID_ESTADO trae caracteres no numéricos. Debe traer solo dígitos. | SISBEN_ERR_021 |
| `SISBVB02102` | VB | 1 | estado | Error de lookup: el valor del campo ID_ESTADO no está entre los valores permitidos (0, 10, 40, 41, 42, 43, 60, 61, 69, 70, 90, 91). Debe traer uno de estos valores: 0, 10, 40, 41, 42, 43, 60, 61, 69, 70, 90, 91. | SISBEN_ERR_021 |
| `SISBVB02203` | VB | 1 | fec_actualizacion_cns | Campo obligatorio vacio: el campo FECHA_ACTUALIZACION_CNS es obligatorio y llegó vacío. Debe traer un valor. | SISBEN_ERR_022 |
| `SISBVB02201` | VB | 1 | fec_actualizacion_cns | Error de tipo de dato: el campo FECHA_ACTUALIZACION_CNS no es una fecha válida. Debe traer una fecha en formato yyyy-MM-dd o dd/MM/yyyy. | SISBEN_ERR_022 |
| `SISBVB02205` | VB | 1 | fec_actualizacion_cns | La fecha del campo FECHA_ACTUALIZACION_CNS es posterior a la fecha del sistema. Debe traer una fecha igual o anterior a la fecha de proceso. | SISBEN_ERR_022 |
| `SISBFA00001` | FA | 1 | Archivo | El puntaje de calidad del archivo (FQS) es menor al umbral de 0.90. Debe ser igual o mayor a 0.90: revisar los errores de campo del archivo |  |
