# Registro de interacciones de la corrida autónoma

Cada mensaje enviado a un agente (analista, generador, auditor, aprobador simulado), con lo que se le pidió, lo que respondió y la decisión que se tomó. `INT-nnn` se enlaza con el evento `BIT-nnnn` del expediente.

## INT-001 · Analista (edf-analisis) · `analisis`

- **Cuándo:** 2026-11-29T12:04:37-05:00
- **Pedido:** Modo 1 (4 documentos de etapa 0, con las preguntas obligatorias de 1.9.16: delta/salidas, prioridad 2 por nombre, JDK 17) y Modo 2 (source-spec-validation.yaml) desde hu-sisben.md y spec-sisben.md 1.0.3.
- **Respuesta:** 4 documentos en analisis/ (22 campos + 10 del proceso), insumo = Anexo A byte a byte; --solo-verificar OK (22 campos, 29 códigos); prevalidación coincide con spec §15; preguntas obligatorias 1.9.16: delta [C], prioridad 2 ya no existe en 1.0.3, JDK 17 [C] con consecuencias abiertas. Propone PA-004..PA-010 (6 bloqueantes, ninguna de analisis/validation) y RG-003..RG-008; reporta 7 posibles defectos del framework.
- **Decisión:** Registrar ART-001..004 y ART-010 prevalidados, PA-004..PA-010 y RG-003..RG-008 (BIT-0010..BIT-0022); defectos como HF-93..HF-99 para el auditor; pasar a auditoría.
- **Bitácora:** —

## INT-002 · Auditor independiente (etapa 0 e insumo de Validation) · `analisis`

- **Cuándo:** 2026-11-29T12:19:08-05:00
- **Pedido:** Auditar ART-001..004 y ART-010 contra HU/spec 1.0.3, edf-analisis 1.9.16, steering y la muestra; validar PA-004..PA-010, RG-003..RG-008 y los defectos HF-93..HF-99.
- **Respuesta:** ART-001 AJUSTES, ART-002 APROBADO (P2), ART-003 APROBADO, ART-004 AJUSTES, ART-010 AJUSTES. P1: AUD-E0-01 (RA-02..04 sin implementar: faltan las claves de fecha), AUD-E0-02 (RV-SIS-05 lista literal en vez de solo_ceros), AUD-E0-11 → HF-100 (la verificación del Modo 2 se queda en --solo-verificar). P2: supuestos_resueltos, fixture, alternativas que reabren PA-003, PA-004 fuera de §4, RG-009/RG-010 nuevos, marcadores, RG-007 (AUD-E0-09), evento propuesta (AUD-E0-10 → HC-07). HF-93..99 confirmados. auditorias/analisis.md.
- **Decisión:** Ajustes al Analista; HF-93..HF-100 al corrector del framework (1.9.17); HC-07 y RG-007 corregidos por el Orquestador.
- **Bitácora:** —

## INT-003 · Analista (edf-analisis) · ajustes etapa 0 · `analisis`

- **Cuándo:** 2026-11-29T12:32:50-05:00
- **Pedido:** AUD-E0-01..08: claves de fecha, solo_ceros, supuestos_resueltos, fixture, alternativas, RG-009/010, marcadores; checklist-entrega §1-§2.
- **Respuesta:** ART-010 v1.1.0 (0b373e65…) con desviaciones D-01..D-04 (claves de fecha, solo_ceros, supuestos_resueltos con F-12, fixture ampliado); ART-001 v1.1.0 (31209840…), ART-002 (739291c8…), ART-003 (a562aeb9…), ART-004 (736315a3…). --solo-verificar OK; generación 18 archivos; muestra = §15; V5 y V7 repetidos ahora rechazan; checklist §1-§2 aplicado (casilla de ASSUMPTION [PM] para el técnico). RG-003 ampliado, RG-009 y RG-010 nuevos.
- **Decisión:** Registrar RG-003/009/010; re-auditoría por diferencia.
- **Bitácora:** —

## INT-004 · Corrector del framework (HF-93..HF-100) · `analisis`

- **Cuándo:** 2026-11-29T12:32:50-05:00
- **Pedido:** Lote 1.9.17: semilla, reusePIN en steering, BDIIREGI, paso JDK 17, plantillas de contexto y mapeo, --dir, checklist en Modo 2 y avisos de --solo-verificar.
- **Respuesta:** HF-93..HF-100 corregidos con pruebas: semilla ART-071/073; reusePIN por tipo de job; BDIIREGI [A:bdiiregi-pinning]; paso 7c JDK 17; plantillas de contexto y mapeo; --dir; checklist en el Modo 2 y avisos de --solo-verificar. tests 314, validation 228, acceptance 170, curation 141; auditar-skills OK.
- **Decisión:** Commit 1d11187 (1.9.17).
- **Bitácora:** —

## INT-005 · Auditor independiente · re-auditoría etapa 0 · `analisis`

- **Cuándo:** 2026-11-29T12:36:52-05:00
- **Pedido:** Re-auditar por diferencia ART-001..004 y ART-010 v1.1.0.
- **Respuesta:** ART-001..004 y ART-010 1.1.0 APROBADOS; AUD-E0-01..09 cerrados; AUD-E0-10 parcial; AUD-E0-11 depende de HF-100 (ya en 1.9.17). Nuevos P2: AUD-E0-12 (registrar las 1.1.0 con el hash 0b373e65…), AUD-E0-13 (RG-003 como corrección), AUD-E0-14 (origen de PA-005, PA-007..010). auditorias/analisis.md §11.
- **Decisión:** AUD-E0-12..14 corregidos por el Orquestador (BIT-0029..BIT-0036); pasar al aprobador simulado.
- **Bitácora:** —

## INT-006 · Aprobador simulado SIM-DEV-01 (v2) · `analisis`

- **Cuándo:** 2026-11-29T12:39:34-05:00
- **Pedido:** Decidir ART-001..004 (artefacto), etapa analisis (contexto), ART-010 (artefacto) y transición analisis → validation con checklist c1..c6.
- **Respuesta:** Aprueba ART-001..004 (bajo, con sha256), la etapa analisis (contexto, bajo; cierre formal del PO [PM]), ART-010 v1.1.0 (medio; D-01..D-04 como desviaciones declaradas; SUP-APR-01: prevalecen cuerpo de la spec y HU sobre los literales del Anexo A) y la transición analisis → validation (medio; c1..c4 cumplen, c5 y c6 no aplican).
- **Decisión:** Registradas APR-001..APR-004 (BIT-0037..BIT-0041); ref_aprobacion de analisis = APR-004; validation en_progreso.
- **Bitácora:** —

## INT-007 · Generador (edf-validation) · `validation`

- **Cuándo:** 2026-11-29T12:42:13-05:00
- **Pedido:** Generar la propuesta de Validation desde ART-010 v1.1.0 en propuestas/validation/; checklist de entrega, verificar_hocon, prevalidación de la muestra y escenarios de HU §5.1; reportar ART-011..015.
- **Respuesta:** 18 archivos + manifest (6f9b2565…), árbol 60fd53d9…, reproducible; --solo-verificar OK; verificar_hocon OK; muestra = spec §15; checklist §1-§2 OK; 10 ASSUMPTION abiertos. Defecto: TRUNCADA_23 se genera con 22 columnas (render_templates.py:190-191 recorta sin avisar; la Spec fallará en el fork). Discrepancias: contador de menores (HU §5.1) no implementado; archivo sin marca de tiempo no recibe ERR_024 en el motor (AUD-V-04).
- **Decisión:** ART-011..015 prevalidados (BIT con HC-07); defecto como HF-101 pendiente; auditoría.
- **Bitácora:** —

## INT-008 · Auditor independiente (edf-validation) · `validation`

- **Cuándo:** 2026-11-29T12:46:59-05:00
- **Pedido:** Auditar ART-011..015 generados desde ART-010 v1.1.0 contra HU/spec 1.0.3, skill, checklist y Motor-Oxigen; confirmar HF-101 y las discrepancias del generador.
- **Respuesta:** ART-011 APROBADO, ART-012 APROBADO, ART-013 AJUSTES (AUD-V-01: TRUNCADA_23, insumo), ART-014 AJUSTES (AUD-V-03), ART-015 APROBADO. P1: AUD-V-01 (insumo: columnas_extra), AUD-V-03 y AUD-V-04 (spec: ERR_024 sin marca de tiempo; contador de menores), AUD-V-02 = HF-101. P2 framework: AUD-V-05, -06, -08, -09; AUD-V-10 (ruta de ART-014). auditorias/validation.md.
- **Decisión:** PA-011 y PA-012 al aprobador (bloquean validation); AUD-V-01 al analista por §3d-bis; HF-101..HF-105 al corrector (1.9.18); ruta de ART-014 corregida; regenerar y re-auditar.
- **Bitácora:** —

## INT-009 · Analista (edf-analisis) · §3d-bis ART-010 · `validation`

- **Cuándo:** 2026-11-29T12:58:04-05:00
- **Pedido:** AUD-V-01: TRUNCADA_23 con columnas_extra; evidencia (a)-(d) de §3d-bis.
- **Respuesta:** (sustituido) El encargo §3d-bis se reemplazó por §3c v1.2.0 al decidir PA-011 (INT-011).
- **Decisión:** Ver INT-011.
- **Bitácora:** —

## INT-010 · Corrector del framework (HF-101..HF-105) · `validation`

- **Cuándo:** 2026-11-29T12:58:04-05:00
- **Pedido:** Lote 1.9.18: columnas sin efecto, contrastar fixture con esperado, aviso de filtrados sin contar, nombres fuera del file_pattern, pruebas generadas, insumo en el manifest.
- **Respuesta:** HF-101..HF-106 corregidos con pruebas: error con columnas >= campos; contraste del fixture con su esperado; aviso de filtrados sin contar; aviso de nombres fuera del file_pattern; pruebas generadas con valores del nombre, causa y RQS; insumo en el manifest; bloquea: entrada|aprobacion y regla 5b. tests 321, validation 237, acceptance 170, curation 141.
- **Decisión:** Commit f48df0f (1.9.18).
- **Bitácora:** —

## INT-011 · Aprobador simulado SIM-DEV-01 (v2) · `validation`

- **Cuándo:** 2026-11-29T12:58:04-05:00
- **Pedido:** Decidir PA-011 (ERR_024 sin marca de tiempo) y PA-012 (contador de menores) con HU/spec 1.0.3.
- **Respuesta:** PA-011: SUP-APR-02, opción (a) ampliar el filePattern (D-05); cambio sustantivo → §3c; la etapa queda aprobable con desviación aceptada tras regenerar y re-auditar. PA-012: resuelta en parte (el contador es del reporting estándar, desviación aceptada del paso «el log incrementa»); sigue abierta no bloqueante; abrir riesgo medio.
- **Decisión:** PA-011 resuelta (supuesto); PA-012 parcial; RG-011; §3c: ART-010 a propuesto, transición suspendida, validation no_iniciada. Encargo del analista cambiado a v1.2.0 (AUD-V-01 + D-05).
- **Bitácora:** —

## INT-012 · Analista (edf-analisis) · §3c ART-010 v1.2.0 · `validation`

- **Cuándo:** 2026-11-29T13:00:22-05:00
- **Pedido:** ART-010 v1.2.0: AUD-V-01 (columnas_extra) y D-05 (filePattern ampliado, SUP-APR-02); generación y prevalidación.
- **Respuesta:** ART-010 v1.2.0 (541b1a70…): TRUNCADA_23 con columnas_extra; D-05 filePattern .*SISBEN_EXPERIAN_\d{6}(\.\d{14}[+-]\d{4})?\.(txt|TXT); regex de RA-01 sin cambio; entre los desplegables solo cambian las 3 líneas filePattern; muestra = §15; fixture 26/26; el archivo sin marca llega al processor y se rechaza por RA-01. La 1.1.1 queda sustituida sin registrarse.
- **Decisión:** ART-010 prevalidado; re-auditoría del insumo (§3c paso 3).
- **Bitácora:** —

## INT-013 · Auditor (edf-validation) · re-auditoría de ART-010 v1.2.0 (§3c) · `validation`

- **Cuándo:** 2026-11-29T13:01:46-05:00
- **Pedido:** Re-auditar el insumo v1.2.0: AUD-V-01 y D-05 (filePattern).
- **Respuesta:** ART-010 v1.2.0 APROBADO (§9): solo cambian file_pattern y TRUNCADA_23; entre los desplegables solo las 3 líneas filePattern; el archivo sin marca se selecciona (SparkValidator.scala:176) y recibe marcador errorInFileName con SISBEN_ERR_024; RT_/EP_/QP_ pasan el filePattern y los rechaza RA-01; muestra = §15; fixture 26/26; suite 244. Nuevos: AUD-V-12 (P1 framework: el filePattern de Acceptance debe cubrir el de Validation; verificar-claves no lo cruza), AUD-V-13 (P2 spec: nombre del archivo QP), AUD-V-14 (P2: el hash registrado es el de la v1.1.0 hasta la nueva aprobación, §3c paso 1). Siguen AUD-V-04 y AUD-V-07.
- **Decisión:** AUD-V-12 → HF-107 (y condición para el insumo de Acceptance); AUD-V-13 a pregunta no bloqueante; pasar al aprobador la re-aprobación del insumo y la transición (§3c pasos 3-4).
- **Bitácora:** —

## INT-014 · Aprobador simulado SIM-DEV-01 (v2) · `validation`

- **Cuándo:** 2026-11-29T13:05:52-05:00
- **Pedido:** §3c pasos 3-4: re-aprobar ART-010 v1.2.0 y la transición analisis → validation.
- **Respuesta:** Re-aprueba ART-010 v1.2.0 (medio, 6 condiciones) y la nueva transición analisis → validation (medio; c1..c4 cumplen; condición 2: AUD-V-12/HF-107 frena el insumo de Acceptance; condición 4: conciliar AUD-V-04/PA-012 con el auditor antes de aprobar la etapa).
- **Decisión:** Registradas APR-005 y APR-006; ref_aprobacion de analisis = APR-006; validation en_progreso; regenerar ART-011..015 con 1.9.18.
- **Bitácora:** —

## INT-015 · Generador (edf-validation) · regeneración con ART-010 v1.2.0 y 1.9.18 · `validation`

- **Cuándo:** 2026-11-29T13:07:45-05:00
- **Pedido:** Regenerar propuestas/validation/ con el insumo v1.2.0 y el framework 1.9.18; mismas verificaciones.
- **Respuesta:** Regenerado con v1.2.0 y 1.9.18: --solo-verificar sin avisos; controles nuevos comprobados (columnas 23 → error; esperado alterado → aviso; filePattern viejo → aviso HF-103); reproducible; HOCON OK; muestra = §15; fixture 26/26 (TRUNCADA_23 con 23 columnas); cambian 4 archivos (filePattern D-05, fixture, Spec con HF-104, manifest con insumo). Sigue abierto el contador de menores (PA-012). Defecto: el manifiesto guarda la ruta absoluta del insumo.
- **Decisión:** HF-108 corregido en 4035dc3 (1.9.19); regenerar una vez más (solo cambia manifest.json).
- **Bitácora:** —

## INT-016 · Generador (edf-validation) · regeneración con 1.9.19 · `validation`

- **Cuándo:** 2026-11-29T13:11:08-05:00
- **Pedido:** Regenerar con 1.9.19 (ruta portable del insumo en el manifest).
- **Respuesta:** Solo cambia manifest.json (ruta insumos/source-spec-validation.yaml); sin rutas absolutas; reproducible con ruta absoluta o relativa. manifest a8acf157…, árbol f982aa58….
- **Decisión:** ART-011..015 prevalidados; re-auditoría por diferencia de Validation.
- **Bitácora:** —

## INT-017 · Auditor (edf-validation) · re-auditoría de la propuesta · `validation`

- **Cuándo:** 2026-11-29T13:11:38-05:00
- **Pedido:** Re-auditar por diferencia ART-011..015 regenerados con v1.2.0 y 1.9.19; conciliar AUD-V-04/PA-012 con la postura del aprobador.
- **Respuesta:** ART-011..015 APROBADOS; la etapa se puede aprobar (§10). Cerrados AUD-V-01, -02, -05, -06, -09; AUD-V-03 cerrado en Validation (de punta a punta depende de HF-107); AUD-V-08 cerrado en el framework (P2: tipos 5 y 8 sin prueba Scala); AUD-V-10 parcial (hashes al aprobar). AUD-V-04 baja a P2 y deja de bloquear (C1: el paso «el log incrementa» va a la certificación de Log_Sisben; C2: RG-011 reabre Validation por §3c si hay que cambiar el processor; C3: si los dueños reales exigen el contador en Validation vuelve a P1 con bloquea: aprobacion).
- **Decisión:** RG-011 con C1-C2; aprobación de ART-011..015 y de la etapa al aprobador; HF-107 al corrector; insumo de Acceptance al analista.
- **Bitácora:** —

## INT-018 · Aprobador simulado SIM-DEV-01 (v2) · `validation`

- **Cuándo:** 2026-11-29T13:14:39-05:00
- **Pedido:** Aprobar ART-011..015 y la etapa validation con evidencia diferida (§3b).
- **Respuesta:** Aprueba ART-011..015 (medio; compila = null por F-01) y la etapa validation con evidencia diferida (alto, N3): abre RG-012 con criterio de cierre (a) DAG, (b) conteos §15, (c) ERR_024 del archivo sin marca, (d) fork, (e) Zephyr; 12 condiciones (RG-005, RG-007, C1-C3, SUP-APR-02, HF-107, PA-013, transición alta).
- **Decisión:** Registradas APR-007 y APR-008, RG-012; validation aprobada (BIT-0084..BIT-0089). Siguiente: insumo de Acceptance y transición validation → acceptance.
- **Bitácora:** —

## INT-019 · Corrector del framework (HF-107) · `acceptance`

- **Cuándo:** 2026-11-29T13:14:39-05:00
- **Pedido:** verificar-claves.py: el filePattern de Acceptance debe cubrir los nombres que selecciona Validation (marcador sin dos extensiones).
- **Respuesta:** verificar-claves.py cruza los filePattern: simula la salida en validated/ (validado y marcadores errorIn…), quita las extensiones como el motor y exige que Acceptance la acepte (X FILEPATTERN). Reproduce AUD-V-12 con el insumo de la corrida y el filePattern de ejemplo. Documentado en edf-acceptance (E3, checklist) y edf-analisis (Modo 2). tests 325.
- **Decisión:** Commit cdae7b3 (1.9.20).
- **Bitácora:** —

## INT-020 · Analista (edf-analisis) · insumo de Acceptance · `acceptance`

- **Cuándo:** 2026-11-29T13:14:39-05:00
- **Pedido:** ART-020 source-spec-acceptance.yaml desde HU/spec 1.0.3 con tipo_carga delta, filePattern que cubra el archivo sin marca (HF-107, condición 2 de APR-006) y las verificaciones de edf-acceptance.
- **Respuesta:** ART-020 v1.0.0 (a4592622…): tipo_carga delta (inferDelete y explicitDelete deshabilitados), umbral 0.90, recordAcceptance de RQ-04, IN-05 desde Validation v1.2.0, 10 claves de prueba (ruta del marcador sin marca, HF-107), fixture de 6 archivos y 2 umbrales; D-A01 filePattern = el de Validation v1.2.0. Verificaciones: --audit rc 0, simular_decision 6/6 y 2/2, hocon OK, verificar-claves coherente y control negativo. Supuestos SUP-T2-001 [A:PA-014], SUP-T2-002, SUP-T2-003. Propone PA-014 (bloqueante, cuerpo vacío) y RG-013.
- **Decisión:** ART-020 prevalidado; PA-014 y RG-013 registrados; auditoría del insumo y decisión de PA-014 en paralelo.
- **Bitácora:** —

## INT-021 · Auditor independiente (edf-acceptance) · insumo · `acceptance`

- **Cuándo:** 2026-11-29T13:20:12-05:00
- **Pedido:** Auditar ART-020 v1.0.0 contra HU/spec 1.0.3, insumo de Validation v1.2.0, edf-acceptance y Motor-Oxigen.
- **Respuesta:** ART-020 AJUSTES, sin P0. Condición 2 de APR-006 cumplida (recorrido en el motor; 150/150 salidas de Validation encuentran configuración; con el patrón de spec §2 fallan 50). P1: AUD-A-01 (rechazo_automatico abierto por PA-014), AUD-A-02 (framework, P1 solo si PA-014 = b). P2: AUD-A-03, -04 (framework), -05, -08, -09 (insumo), -06, -07 (preguntas), -10 (hash del prevalidado). auditorias/acceptance.md.
- **Decisión:** PA-014 = (a) cierra AUD-A-01 y deja AUD-A-02 en P2 (HF-109); HF-110, HF-111; PA-015, PA-016 no bloqueantes; ajustes del insumo al analista; lote 1.9.21 al corrector.
- **Bitácora:** —

## INT-022 · Aprobador simulado SIM-DEV-01 (v2) · `acceptance`

- **Cuándo:** 2026-11-29T13:20:12-05:00
- **Pedido:** Decidir PA-014 (delta sin novedades: rechazar o aceptar vacío).
- **Respuesta:** SUP-APR-03 [P]: opción (a), rechazar el cuerpo vacío; sin cambios desplegables en ART-020; solo SUP-T2-001 pasa de [A:PA-014] a [P] SUP-APR-03; condiciones: el PO confirma antes de certificar; si elige (b), §3c alto; RG-013 con mitigación de reporting; sin reenvío; el fixture agrega el caso «solo menores».
- **Decisión:** PA-014 resuelta (supuesto); RG-013 con mitigación; ajustes de ART-020 al analista junto con lo que pida el auditor.
- **Bitácora:** —

## INT-023 · Analista (edf-analisis) · ajustes de ART-020 · `acceptance`

- **Cuándo:** 2026-11-29T13:31:07-05:00
- **Pedido:** SUP-APR-03 (PA-014), AUD-A-05, AUD-A-08, AUD-A-09, caso «solo menores»; v1.1.0.
- **Respuesta:** ART-020 v1.1.0 (cdba97f1…): SUP-T2-001 → [P] SUP-APR-03; rechazo_automatico cerrado; marcadores con asOfDate y errorCodes como Validation (AUD-A-05); D-A01 depende de SUP-APR-02 (AUD-A-08); casos 910011 (aceptado con duplicado), 910012 (FQS 0.89, rechazado) y 910013 (solo menores, cuerpo vacío). HOCON idéntico a v1.0.0; --audit rc 0; simulador 9/9 y 2/2; verificar-claves coherente; suite 170.
- **Decisión:** Re-auditoría por diferencia (en paralelo con el lote 1.9.21).
- **Bitácora:** —

## INT-024 · Corrector del framework (HF-109..HF-111) · `acceptance`

- **Cuándo:** 2026-11-29T13:31:07-05:00
- **Pedido:** Lote 1.9.21: cuerpo vacío sin valor fijo de SISBEN; supuestos del analista en el esquema; el simulador comprueba la selección por filePattern.
- **Respuesta:** HF-109 (aceptar_cuerpo_vacio decide; verificación en los dos sentidos; accept con isEmptyBodyFile or …), HF-110 (supuestos SUP-… en el esquema y en --audit), HF-111 (el simulador y la prueba generada comprueban la selección por filePattern). acceptance 177; tests 325. Pendiente [PM]: que el parser del motor evalúe isEmptyBodyFile or … (no se compila).
- **Decisión:** Commit 9574ae6 (1.9.21). El insumo de la corrida sigue pasando --audit y el simulador con 1.9.21.
- **Bitácora:** —

## INT-025 · Auditor (edf-acceptance) · re-auditoría del insumo · `acceptance`

- **Cuándo:** 2026-11-29T13:33:00-05:00
- **Pedido:** Re-auditar ART-020 v1.1.0 por diferencia.
- **Respuesta:** ART-020 v1.1.0 APROBADO, sin P0/P1; HOCON byte a byte igual a v1.0.0; simulador 9/9 y 2/2; hf107.py 150/150; verificar-claves coherente; suite 170. Cerrados AUD-A-01, -05, -08, -09; AUD-A-02 en el framework (HF-109). Nuevos P2: AUD-A-10 (hash al aprobar), AUD-A-11 (lista de preguntas de la etapa).
- **Decisión:** HC-08 corregido; aprobación del insumo y de la transición validation → acceptance al aprobador.
- **Bitácora:** —

## INT-026 · Aprobador simulado SIM-DEV-01 (v2) · `acceptance`

- **Cuándo:** 2026-11-29T13:35:13-05:00
- **Pedido:** Aprobar ART-020 v1.1.0 y la transición validation → acceptance (alto, §3b paso 3).
- **Respuesta:** Aprueba ART-020 v1.1.0 (medio, 5 condiciones) y la transición validation → acceptance (alto, §3b paso 3; c1..c6 cumplen; c6 con impacto, reversión y no afectación).
- **Decisión:** AUD-A-11 corregido (BIT-0104); APR-009 y APR-010 registradas; acceptance en_progreso; generación de Acceptance.
- **Bitácora:** —

## INT-027 · Generador (edf-acceptance) · `acceptance`

- **Cuándo:** 2026-11-29T13:36:42-05:00
- **Pedido:** Generar propuestas/acceptance/ desde ART-020 v1.1.0 con 1.9.21; --audit, simulador, hocon_check, checklist, reproducibilidad, HU §5.2.
- **Respuesta:** 12 archivos (ACC-TPL-03 omitido); simulador 9/9 y 2/2 con selección por filePattern; hocon OK; verificar-claves coherente; suite 177; reproducible; sin 0.95/0.94 en .conf. ART-021 b06b642c…, ART-022 50f964b8…, ART-023 árbol src/test b9f283ea…. HF-110 sin cumplir en el insumo (SUP-T2 en comentarios); supuestos copiados con dueño. Defecto D-1: --audit solo mira el primer elemento de cada/por_cada.
- **Decisión:** ART-021..023 prevalidados con sus rutas; HF-112; auditoría de la generación.
- **Bitácora:** —

## INT-028 · Auditor (edf-acceptance) · generación · `acceptance`

- **Cuándo:** 2026-11-29T13:40:56-05:00
- **Pedido:** Auditar ART-021..023 generados desde ART-020 v1.1.0 con 1.9.21.
- **Respuesta:** ART-021, ART-022 y ART-023 APROBADOS, sin P0/P1 (§7): regeneración idéntica, hashes coinciden, simulador 9/9 y 2/2 (HF-111 detecta el patrón de spec §2), hf107.py 150/150, suite 177, HOCON igual al aprobado; la prueba cubre HU §5.2 y evalúa reject antes que accept como el motor; HF-110 en el insumo no bloquea (copiar SUP-T2 al bloque no cambia ningún artefacto). Nuevos P2: AUD-A-12 (la condición 5 debe nombrar SUP-T2-001), AUD-A-13 (hashes al aprobar), AUD-A-14 (cita de línea), AUD-A-15 (lineage.fileName vs filePattern).
- **Decisión:** HF-113, HF-114; aprobación de ART-021..023 y de la etapa acceptance (diferida) y decisión de PA-008 al aprobador.
- **Bitácora:** —

## INT-029 · Aprobador simulado SIM-DEV-01 (v2) · `acceptance`

- **Cuándo:** 2026-11-29T13:45:05-05:00
- **Pedido:** Aprobar ART-021..023 y la etapa acceptance (evidencia diferida); decidir PA-008 (standardizedIdName nulo: publicar null u omitir) para Curation.
- **Respuesta:** Aprueba ART-021..023 (medio; hashes; condición 5 de APR-009 con SUP-T2-001; compila null), la etapa acceptance con evidencia diferida (alto; RG-014 con cierre (a)-(e) después de RG-012; 8 condiciones) y resuelve PA-008 con SUP-APR-04 (omitir la clave standardizedId* nula; desviación de spec §10.1; abrir RG-015 alto).
- **Decisión:** Registradas APR-011, APR-012, RG-014, PA-008 resuelta, RG-015 (BIT-0117..BIT-0126); acceptance aprobada; insumos de Curation al analista.
- **Bitácora:** —

## INT-030 · Analista (edf-analisis) · insumos de Curation · `curation_flow`

- **Cuándo:** 2026-11-29T13:47:02-05:00
- **Pedido:** ART-030 source-spec-curation.yaml y ART-034 contrato-curation-pinning.md desde HU/spec 1.0.3, Acceptance aprobado y SUP-APR-04 (omitir_si_nulas).
- **Respuesta:** ART-030 v1.0.0 (beff7ae3…) con D-C01 (omitir_si_nulas en las tres standardizedId*, SUP-APR-04), fixture propio en insumos/fixture-curation/ (13 eventos), filePattern de spec §2 (a Curation solo llegan aceptados con marca); ART-034 v1.0.0 (4dcdaefa…) «puede faltar, nunca null», [C]/[P] del matcher, citas verificadas sin EventPinner. --solo-verificar OK; generación 12 artefactos; hocon OK; suite 141; verificar-claves coherente; nombre vacío → clave ausente y 4 NO_NORMALIZABLE; HOMOLOGACION_PENDIENTE → standardizedIdType ausente; HU §5.3 cumplidos. Posibles defectos: plantilla del contrato y CSV por catálogo.
- **Decisión:** ART-030 y ART-034 prevalidados; HF-115, HF-116 para el lote de cierre; auditoría de los insumos.
- **Bitácora:** —

## INT-031 · Auditor independiente (edf-curation) · insumos · `curation_flow`

- **Cuándo:** 2026-11-29T13:53:31-05:00
- **Pedido:** Auditar ART-030 y ART-034 contra HU/spec 1.0.3, insumos aprobados, edf-curation, steering 11 y Motor-Oxigen.
- **Respuesta:** ART-030 APROBADO (sin P0/P1; omitir_si_nulas cubre las tres standardizedId* y SISBEN no publica otras claves de la lista del matcher; filePattern de spec §2 correcto para Curation); ART-034 AJUSTES por AUD-C-01 (P1: la omisión marcada [C] en vez de [P] con RG-015). P2: AUD-C-02 (D-C01/RG-015 sin standardizedIdType), -03 (comentario del filePattern), -04 (riesgo de ART-030 y hashes), -05 (tipos 4, 5 y 8 en el fixture), -06 (descripciones de la 202; framework), -07, -08 (ART-034), -09 (mapeo-campos D5 con [A:PA-008]); HF-115, HF-116 confirmados.
- **Decisión:** RG-015 ampliado; HF-117; ajustes de ART-030 y ART-034 y de ART-002 (§3d) al analista.
- **Bitácora:** —

## INT-032 · Analista (edf-analisis) · ajustes de Curation · `curation_flow`

- **Cuándo:** 2026-11-29T14:04:25-05:00
- **Pedido:** AUD-C-01..09: ART-034 v1.1.0 ([P] RG-015, otras claves del matcher, oxygen-core [A:]); ART-030 v1.1.0 (D-C01 con standardizedIdType, comentario del filePattern, tipos 4/5/8, descripciones de la 202); ART-002 D5 por §3d.
- **Respuesta:** ART-030 v1.1.0 (95944b72…): D-C01 con standardizedIdType y standardizedIdName, comentario del filePattern, tipos 4/5/8 (evt-0014..0016), descripciones de la 202 (el esquema no las declara, HF-117). ART-034 v1.1.0 (8ca943ac…): omisión [P] SUP-APR-04/RG-015, sin otras claves del matcher, «atributo ausente» [P] + [A:oxygen-core]. ART-002 v1.1.1 (d318bb9a…): solo D5 (quedan :76 y :87 citando PA-008 abierta). Ningún desplegable cambia; verificaciones OK.
- **Decisión:** ART-030 y ART-034 prevalidados; ART-002 §3d en propuesta; re-auditoría por diferencia.
- **Bitácora:** —

## INT-033 · Auditor (edf-curation) · re-auditoría de insumos y ART-002 · `curation_flow`

- **Cuándo:** 2026-11-29T14:06:30-05:00
- **Pedido:** Re-auditar por diferencia ART-030 v1.1.0, ART-034 v1.1.0 y ART-002 v1.1.1 (§3d).
- **Respuesta:** ART-030 v1.1.0 y ART-034 v1.1.0 APROBADOS (§6); ningún desplegable cambia (src/main y fragmentos idénticos); verificaciones OK; AUD-C-01..03, -05..-08 cerrados; AUD-C-06 en el framework (HF-117). ART-002 v1.1.1 AJUSTES: AUD-C-12 (:87 sigue con [A:PA-008]); :76 aceptable. Abiertos: AUD-C-04 y AUD-C-13 (hashes y riesgo, Orquestador).
- **Decisión:** ART-002 v1.1.2 al analista; luego aprobación de ART-002 (§3d), ART-030, ART-034 y la transición acceptance → curation_flow.
- **Bitácora:** —

## INT-034 · Analista (edf-analisis) · ART-002 v1.1.2 · `analisis`

- **Cuándo:** 2026-11-29T14:08:55-05:00
- **Pedido:** AUD-C-12: estado de PA-008 en la tabla de pendientes (:87).
- **Respuesta:** ART-002 v1.1.2 (511b96ed…): :87 con el estado «[P] SUP-APR-04 (D-C01); falta la confirmación de los dueños reales: RG-015»; :76 «Resuelta con SUP-APR-04 [P]». Confirmación del auditor: APROBADO; AUD-C-09 y AUD-C-12 cerrados; AUD-C-13 (hash) al aprobar.
- **Decisión:** Consulta al aprobador.
- **Bitácora:** —

## INT-035 · Aprobador simulado SIM-DEV-01 (v2) · `curation_flow`

- **Cuándo:** 2026-11-29T14:09:37-05:00
- **Pedido:** Aprobar ART-002 v1.1.2 (§3d), ART-030 y ART-034 v1.1.0 y la transición acceptance → curation_flow (alta, §3b paso 3).
- **Respuesta:** Aprueba ART-002 v1.1.2 (§3d, bajo), ART-030 v1.1.0 (sube a alto por D-C01 y la frontera de identidad), ART-034 v1.1.0 (alto) y la transición acceptance → curation_flow (alto, §3b paso 3; c1..c6 cumplen).
- **Decisión:** Registradas APR-013..APR-016 (BIT-0136..BIT-0142); curation_flow en_progreso; generación de Curation.
- **Bitácora:** —

## INT-036 · Generador (edf-curation) · `curation_flow`

- **Cuándo:** 2026-11-29T14:11:22-05:00
- **Pedido:** Generar propuestas/curation/ desde ART-030 v1.1.0 con 1.9.21; checklist, hocon_check, verificar-claves, reproducibilidad, HU §5.3.
- **Respuesta:** 12 artefactos; --solo-verificar OK; hocon OK; verificar-claves 34 coherentes; suite 141; auditar-skills OK; reproducible (árbol 2faed984…); HU §5.3 8/8; nombre vacío y tipo 7 con la clave ausente; tipos 4/5/8 homologados; Spec = expected 16/16. ART-031 src/main 6a248797…, ART-032 fragmentos 9c0ae574…, ART-033 src/test 28ba87bf…, MANIFEST 7faadd29…. Supuestos abiertos C-CUR-05, C-CUR-07, CUR-PT01, CUR-PT02. Defecto: CUR-PT02 sin fila propia.
- **Decisión:** ART-031..033 y ART-040 prevalidados con sus rutas; HF-118 (lote de cierre); auditoría de la generación.
- **Bitácora:** —

## INT-037 · Auditor (edf-curation) · generación · `curation_flow`

- **Cuándo:** 2026-11-29T14:15:11-05:00
- **Pedido:** Auditar ART-031..033 (y ART-040 por referencia) generados desde ART-030 v1.1.0 con 1.9.21.
- **Respuesta:** ART-031, ART-033 y MANIFEST APROBADOS; ART-032 APROBADO con condiciones de integración (HF-54: una sola entrada de la 202; AUD-C-14 P1: nombres del domain dictionary compartido); ART-040 AJUSTES (sin archivos propios ni evidencia: retención, curatedDir propio, lambdaSync, DAG). Framework: AUD-C-14 (P1), HF-118 confirmado, AUD-C-15 (ruta del lookup), AUD-C-16 (Ñ descompuesta, NFC). §7.
- **Decisión:** ART-040 a ausente; HF-119..HF-121; lote 1.9.22 con HF-112..HF-121 antes de aprobar Curation (HF-121 cambia código generado); regenerar Curation y revisar ART-023 de Acceptance por §3d si HF-113 cambia la prueba.
- **Bitácora:** —

## INT-038 · Corrector del framework (HF-112..HF-121) · `curation_flow`

- **Cuándo:** 2026-11-29T14:20:30-05:00
- **Pedido:** Lote 1.9.22: HF-112..HF-121 (Acceptance, Analisis y Curation).
- **Respuesta:** HF-112..HF-121 corregidos con pruebas (tests 326, validation 238, acceptance 181, curation 147). Con los insumos de la corrida: Acceptance cambia solo la cita en dos comentarios del Spec (ART-023); Curation cambia Transformaciones.scala (NFC), TransformacionesSpec.scala (caso nuevo) y MANIFEST; expected/ y fragmentos iguales; aviso HF-119 de siete nombres comunes.
- **Decisión:** Commit c4aead3 (1.9.22). Regenerar Curation (no aprobada) y ART-023 de Acceptance por §3d; re-auditar por diferencia.
- **Bitácora:** —

## INT-039 · Generador (edf-acceptance) · §3d de ART-023 con 1.9.22 · `acceptance`

- **Cuándo:** 2026-11-29T14:30:24-05:00
- **Pedido:** Regenerar propuestas/acceptance/ con 1.9.22 (solo cambia la cita del Spec).
- **Respuesta:** Solo cambian las líneas 251 y 306 del Spec (cita :193-200); .conf y fixture idénticos; --audit recorre todos los casos; simulador 9/9 y 2/2; verificar-claves coherente (ahora cruza también Curation); reproducible; suite 181. ART-021 b06b642c… y ART-022 50f964b8… sin cambio; ART-023 árbol 11776824….
- **Decisión:** ART-023 en revisión §3d (sigue aprobado con el hash anterior); re-auditoría por diferencia.
- **Bitácora:** —

## INT-040 · Generador (edf-curation) · regeneración con 1.9.22 · `curation_flow`

- **Cuándo:** 2026-11-29T14:30:24-05:00
- **Pedido:** Regenerar propuestas/curation/ con 1.9.22 (NFC).
- **Respuesta:** Solo cambian Transformaciones.scala (NFC), TransformacionesSpec.scala (Ñ descompuesta) y MANIFEST; fragmentos y expected iguales; verificaciones OK; suite 147; 16/16. ART-031 src/main d904d033…, ART-032 9c0ae574… (sin cambio), ART-033 src/test b902ef99…, MANIFEST 5c8401af…. Aviso HF-119 (7 nombres; cruzar con --dictionary-compartido en el fork). Defecto: el aviso no queda en el MANIFEST ni en SKILL.md §3.
- **Decisión:** ART-031..033 prevalidados; HF-122 (lote de cierre); re-auditoría por diferencia junto con Acceptance.
- **Bitácora:** —

## INT-041 · Auditor (edf-acceptance) · §3d de ART-023 · `acceptance`

- **Cuándo:** 2026-11-29T14:31:49-05:00
- **Pedido:** Re-auditar por diferencia ART-023 regenerado con 1.9.22.
- **Respuesta:** ART-023 (1.9.22) APROBADO (§8): solo cambian dos comentarios del Spec (cita :193-200); .conf y fixture sin cambios; Spec 517682b7…, árbol 11776824…; simulador 9/9 y 2/2; hf107 150/150; suite 181; HF-112 sin defectos nuevos; HF-114 detecta los dos controles negativos. AUD-A-12..15 cerrados; AUD-A-16: registrar la re-aprobación §3d con 11776824….
- **Decisión:** Re-aprobación de ART-023 al aprobador junto con Curation.
- **Bitácora:** —

## INT-042 · Auditor (edf-curation) · re-auditoría de la generación · `curation_flow`

- **Cuándo:** 2026-11-29T14:31:50-05:00
- **Pedido:** Re-auditar por diferencia ART-031..033 regenerados con 1.9.22.
- **Respuesta:** ART-031 (d904d033…), ART-032 (9c0ae574…, con condiciones HF-54 y HF-119), ART-033 (b902ef99…) y MANIFEST (5c8401af…) APROBADOS (§8); NFC no cambia ningún valor esperado (muestra, HU, fixture en NFC); runbook cumple HF-119 y HF-120; HF-122 confirmado; residuo AUD-C-18 (P2: comentario del dictionary y runbook sin HF-54). Registrar hashes (AUD-C-17).
- **Decisión:** HF-123 (lote de cierre); aprobación de ART-023 (§3d), ART-031..033, curation_flow y decisión sobre curation_stock al aprobador.
- **Bitácora:** —

## INT-043 · Aprobador simulado SIM-DEV-01 (v2) · `curation_flow`

- **Cuándo:** 2026-11-29T14:34:16-05:00
- **Pedido:** Re-aprobar ART-023 (§3d); aprobar ART-031..033 y curation_flow (diferida); decidir curation_stock (ART-040, RG-009).
- **Respuesta:** Re-aprueba ART-023 (§3d, medio); aprueba ART-031..033 (alto: ART-031 alto, ART-032 alto, ART-033 medio; condiciones HF-54 y HF-119 [PM]) y la etapa curation_flow con evidencia diferida (alto; RG-016 con cierre (a)-(f) después de RG-014). curation_stock: camino (b), sigue bloqueada por RG-009 y §7.6; escalamiento a plataforma; §3e posible con riesgo alto cuando se resuelva PA-009, verificando 1-3 antes de correr collection-stock.
- **Decisión:** Registradas APR-017 (ART-023), APR-018 (ART-031..033), APR-019 (curation_flow), RG-016, PA-017 (plataforma; bloquea: aprobacion por HF-124) y el bloqueo de curation_stock (BIT-0155..BIT-0166).
- **Bitácora:** —

## INT-044 · Aprobador simulado SIM-DEV-01 / SIM-PO-01 (v2) · `pinning`

- **Cuándo:** 2026-11-29T14:37:15-05:00
- **Pedido:** Decidir PA-009 (BDIIREGI) y, como PO (N4), PA-004..PA-007 de State Calculation.
- **Respuesta:** PA-009: SUP-APR-05, dependencia externa en verificación diferida (§3e), riesgo alto. PA-004: no se publica idEstado (seis atributos de §13). PA-005: marca = 1 llega como cualquier otro, riesgo alto de producto. PA-006: plugin.recentBy = fechaActualizacionCns (DERIVED LONG, defaultValue 0). PA-007: SUP-APR-06, se acepta la sección todo nula para PIN sin eventos SISBEN. Todo N4 a confirmar por el PO real.
- **Decisión:** PA-004..PA-007 y PA-009 resueltas; RG-017 y RG-018; insumos de Pinning, Synthesis y State Calculation al analista.
- **Bitácora:** —

## INT-045 · Analista (edf-analisis) · insumos de Pinning, Synthesis y State Calculation · `pinning`

- **Cuándo:** 2026-11-29T14:39:37-05:00
- **Pedido:** ART-050 (yaml-skill-pinning), ART-060 (yaml-skill-synthesis) y ART-070 (yaml-skill-statecalc) en modo Colombia con las decisiones PA-001..PA-009.
- **Respuesta:** ART-050 (bacac322…): job compartido sin claves escritas, reusePin vigente esperado "true" [C], matcher FQCN [C] y comportamiento [P], lista [C]/[PM], pendientes de RG-004 (incluido AUD-P-31), BDIIREGI [PM]. ART-060 (12b7f1ca…): delta, shouldFilterDeletedEvents por defecto, GDD de 34 entradas LFP, pendientes [PM]. ART-070 (7ee530a1…): sección sisben MOST_RECENT_VALUE, seis DERIVED con aliases, recentBy fechaActualizacionCns (LONG, defaultValue 0), sin where ni CALCULATED; D-S01 (SUP-APR-06). Verificadores OK. Propone PA-018 (bloqueante: el defaultValue 0 sale como fechaModificacion = 0 en PIN sin eventos SISBEN).
- **Decisión:** ART-050, ART-060, ART-070 prevalidados; PA-018 al PO simulado; auditorías de los tres insumos en paralelo.
- **Bitácora:** —

## INT-046 · Auditor independiente (edf-pinning) · insumo · `pinning`

- **Cuándo:** 2026-11-29T14:46:34-05:00
- **Pedido:** Auditar ART-050 contra HU/spec 1.0.3, decisiones del expediente, la skill y Motor-Oxigen.
- **Respuesta:** ART-050 AJUSTES, sin P0: herramientas OK; ninguna clave compartida escrita; reusePin solo como valor vigente esperado [C]; pendientes de RG-004 completos; BDIIREGI [PM]. P1 AUD-P-01: el colapso silencioso de HF-58 marcado [C] (debe ser [P] con RG-004). P2: AUD-P-02..06 (marcado desigual, cita SparkPinner.scala:979-985, segundo conf de Colombia, OQ-TR-6 resuelta, PA-008 en la cabecera), AUD-P-07 (ART-034 cita ART-030 v1.0.0 y [A:PA-009]). Framework: AUD-P-08..10.
- **Decisión:** HF-125..HF-127; ajustes de ART-050 (y AUD-P-07 en ART-034, §3d-bis) al analista junto con los de Synthesis y State Calculation.
- **Bitácora:** —

## INT-047 · Auditor independiente (edf-synthesis) · insumo · `synthesis`

- **Cuándo:** 2026-11-29T14:46:34-05:00
- **Pedido:** Auditar ART-060 contra HU/spec 1.0.3, decisiones del expediente, la skill y Motor-Oxigen.
- **Respuesta:** ART-060 AJUSTES, sin P0: delta sin shouldFilterDeletedEvents; sin claves compartidas ni CONS-* propias; GDD de 34 LFP igual a Curation; RG-010 [PM]; verificador OK y controles negativos fallan. Ruta de shouldFilterDeletedEvents: prefijo [P], nombre [PM] (AUD-S-06). P1 AUD-S-01 (ordenSisben en el GDD) solo si se mantenía SUP-APR-07. P2 AUD-S-02..07 (AUD-S-03: ART-061 duplica los 34 nombres del fragmento de Curation). Framework: AUD-S-F1 (P1), F2..F4.
- **Decisión:** AUD-S-01 cerrado por SUP-APR-08 (no hay ordenSisben); HF-132..HF-135 al lote 1.9.23; ajustes P2 de ART-060 al analista.
- **Bitácora:** —

## INT-048 · Auditor independiente (edf-statecalc) · insumo · `state_calculation`

- **Cuándo:** 2026-11-29T14:46:34-05:00
- **Pedido:** Auditar ART-070 contra HU/spec 1.0.3, decisiones del expediente, la skill y Motor-Oxigen.
- **Respuesta:** ART-070 AJUSTES (lo esencial correcto). Condición de SUP-APR-07: SÍ hay alternativas sin cambiar Curation: (A) dos DERIVED con la misma clave fechaActualizacionCns (uno con defaultValue 0 sin alias para recentBy, otro sin defaultValue con alias fechaModificacion), que el motor admite pero choca con la regla de name repetido; (B) recentBy = fechaCorte, ya publicada ([PM] que ninguna otra fuente la emita; orden por corte). Base de SUP-APR-07 confirmada [P]. P1: AUD-SC-01 (ART-070 anterior a SUP-APR-07), AUD-SC-02 (PA-018 con opciones incompletas; con el 0 ninguna sección queda toda nula). P2 AUD-SC-03 (deserialización de plugin.recentBy). Framework F1..F4.
- **Decisión:** HF-128..HF-131; el PO simulado vuelve a decidir PA-018 con las alternativas A y B antes de abrir §3c de Curation.
- **Bitácora:** —

## INT-049 · Aprobador simulado SIM-PO-01 (v2) · `state_calculation`

- **Cuándo:** 2026-11-29T14:46:34-05:00
- **Pedido:** Decidir PA-018 (defaultValue 0 del campo de orden).
- **Respuesta:** SUP-APR-07 [P], opción (b): clave técnica ordenSisben (LONG) solo para ordenar; recentBy ordenSisben con defaultValue 0 fuera de la sección; fechaModificacion sin defaultValue → seis nulos. Descarta (a) (dato inventado en el XPM) y (c) (sin candidato). Implica §3c de Curation, §3d de ART-002 y GDD. Condición: el §3c espera la revisión del auditor de State Calculation.
- **Decisión:** PA-018 resuelta (condicionada); RG-019; se reanudan los tres auditores de insumos, cortados por el límite de uso.
- **Bitácora:** —

## INT-050 · Aprobador simulado SIM-PO-01 (v2) · `state_calculation`

- **Cuándo:** 2026-11-29T16:17:35-05:00
- **Pedido:** Revisar PA-018 con las alternativas A y B del auditor (condición 2 de SUP-APR-07).
- **Respuesta:** SUP-APR-08 [P], alternativa (A): dos DERIVED de fechaActualizacionCns (uno con defaultValue 0 sin alias para recentBy; otro sin defaultValue con alias fechaModificacion); SUP-APR-07 queda [S]; sin §3c de Curation. Condición: el framework cambia antes la regla de name repetido (HF-130) con una excepción estrecha y su prueba; aliasEnabled = true pasa a ser precondición crítica.
- **Decisión:** PA-018 actualizada (BIT nuevo), RG-019 reescrito; lote 1.9.23 del framework con HF-122..HF-131 (HF-130 primero); luego ajustes de ART-050 y ART-070.
- **Bitácora:** —

## INT-051 · Corrector del framework (HF-122..HF-131) · `state_calculation`

- **Cuándo:** 2026-11-29T16:18:46-05:00
- **Pedido:** Lote 1.9.23: excepción estrecha de name repetido (HF-130) y HF-122..HF-129, HF-131.
- **Respuesta:** HF-122..HF-135 corregidos con pruebas (tests 347, validation 238, acceptance 181, curation 150): excepción estrecha de name repetido (HF-130), verificar-claves cruza State Calculation con el GDD (HF-132), marcado de Pinning verificado (HF-125), cond. 4 por transición aprobada (HF-124), etc. Efecto en la corrida: verificar-insumo-pinning da dos errores HF-125 en ART-050 (comportamientos_fail_silent[2] y [3] en [C]); verificar-claves coherente.
- **Decisión:** Commit f69577e (1.9.23). Ajustes de ART-050, ART-060 y ART-070 al analista.
- **Bitácora:** —

## INT-052 · Analista (edf-analisis) · ajustes de ART-050, ART-060, ART-070 · `pinning`

- **Cuándo:** 2026-11-29T16:30:49-05:00
- **Pedido:** Ajustes de las auditorías de Pinning, Synthesis y State Calculation; SUP-APR-08; 1.9.23.
- **Respuesta:** ART-050 v1.1.0 (e8f79eee…), ART-060 v1.1.0 (5b68e09d…), ART-070 v1.1.0 (411b2da5…) con SUP-APR-08, ART-034 v1.1.1 (4d1cac10…) por §3d-bis con evidencia (a)-(d) ((d) discutible: el pendiente pasa de PA-009 a RG-017). Verificaciones OK (verificar-insumo-pinning sin errores HF-125, verificar-claves con HF-132, synthesis y statecalc OK, control negativo HF-128).
- **Decisión:** Prevalidados; ART-034 en §3d-bis; RG-010 a state_calculation; nombre de ART-073; re-auditorías por diferencia.
- **Bitácora:** —

## INT-053 · Usuario (humano) · `curation_stock`

- **Cuándo:** 2026-11-29T16:37:49-05:00
- **Pedido:** PA-017: retención de accepted/, directorios propios o compartidos, lambdaSync.
- **Respuesta:** 1) sí retiene todos los deltas; 2) accepted/ y curatedDir son compartidos con las otras fuentes; 3) tras la explicación de lambdaSync: SISBEN entra al Stock compartido de Colombia y la configuración lambdaSync existe.
- **Decisión:** PA-017 resuelta como decisión humana (BIT-0187); RG-009 cerrado; RG-020 (stock compartido); ART-040 se audita por referencia.
- **Bitácora:** —

## INT-054 · Auditor (edf-pinning) · re-auditoría ART-050 y §3d-bis ART-034 · `pinning`

- **Cuándo:** 2026-11-29T16:37:49-05:00
- **Pedido:** Re-auditoría por diferencia.
- **Respuesta:** ART-050 v1.1.0 APROBADO, sin P0/P1 (§6): AUD-P-01..06 cerrados; verificar-insumo-pinning OK (y detecta AUD-P-01 en la v1.0.0); bloque OK con 0 líneas activas. AUD-P-11 (P2: textos previos a HF-125). ART-034 v1.1.1: procede §3d-bis, (a)-(d) cumplen ((c) por HF-83; (d) RG-017 es el mismo hecho de PA-009, no una dependencia nueva). Framework: AUD-P-12, AUD-P-13.
- **Decisión:** HF-138, HF-139; consulta consolidada al aprobador (ART-034, Stock, ART-050, ART-060, ART-070 y transiciones).
- **Bitácora:** —

## INT-055 · Auditor (edf-synthesis) · re-auditoría ART-060 · `synthesis`

- **Cuándo:** 2026-11-29T16:37:50-05:00
- **Pedido:** Re-auditoría por diferencia.
- **Respuesta:** ART-060 v1.1.0 APROBADO (§6), sin P0/P1; GDD igual (34 LFP); AUD-S-01..07 cerrados, F1..F4 en HF-132..135; verificadores OK y controles negativos fallan como deben; la cita original de AUD-S-06 (:1105-1126) era correcta. Nuevo AUD-S-08 (P2, solo citas, para la próxima versión). Observación: RG-010 colgado de synthesis.
- **Decisión:** HC-09 (RG-010 a state_calculation); AUD-S-08 como condición de la aprobación.
- **Bitácora:** —

## INT-056 · Auditor (edf-statecalc) · re-auditoría ART-070 · `state_calculation`

- **Cuándo:** 2026-11-29T16:37:50-05:00
- **Pedido:** Re-auditoría por diferencia.
- **Respuesta:** ART-070 v1.1.0 APROBADO (§7), sin P0/P1; AUD-SC-01..06 y F1..F4 cerrados; verificador OK con HF-130 (también en orden inverso); controles negativos con hallazgo; verificar-claves coherente; por lectura del motor: seis nulos y ningún 0 sin depender del orden. Framework P3: AUD-SC-F5, F6.
- **Decisión:** HF-136, HF-137 para el lote de cierre; aprobación N4 del insumo al PO simulado junto con las demás.
- **Bitácora:** —

## INT-057 · Auditor (edf-curation) · ART-040 en el Stock compartido · `curation_stock`

- **Cuándo:** 2026-11-29T16:37:50-05:00
- **Pedido:** Re-auditoría por diferencia.
- **Respuesta:** ART-040 APROBADO por referencia a ART-031/ART-032 con evidencia diferida (§9): selección por lineage.fileName confirmada (SparkCurator.scala:269-276); NonFatal capturado y el motor descarta el evento (:277-284); lambdaSync no afecta. RG-020 reducido no cerrado (AUD-C-19: LinkageError o clase ausente tumban el job). Evidencia a pedir: DAG collection-stock compartido con SISBEN y otra fuente, evento ilegible, compilación y flow, reversión probada. Nuevo AUD-C-20 (P2: spec §14 da rutas propias y ART-034 marca [C] la ruta de entrada a Pinning).
- **Decisión:** ART-040 prevalidado; RG-020 con AUD-C-19; AUD-C-20 al dueño de la spec y como [PM] en la próxima versión de ART-034; aprobación de curation_stock al aprobador.
- **Bitácora:** —

## INT-058 · Aprobador simulado SIM-DEV-01 / SIM-PO-01 (v2) · `curation_stock`

- **Cuándo:** 2026-11-29T16:42:03-05:00
- **Pedido:** Consulta 13: ART-034 v1.1.1 (§3d-bis); Stock (ART-040, transición, etapa diferida); ART-050 y transición a pinning; ART-060; ART-070 (N4, PO).
- **Respuesta:** Aprueba ART-034 v1.1.1 (§3d-bis, alto), ART-040 por referencia (alto), la transición acceptance → curation_stock (alto), ART-050 (alto), ART-060 (alto) y, como PO simulado, ART-070 (crítico, N4, con escalamiento: no habilita fork, certificación ni producción). Deja condicionales la etapa curation_stock (RG-021) y la transición hacia pinning hasta que el auditor de Curation confirme que §9.4 es el criterio de cierre de la evidencia diferida.
- **Decisión:** Registradas APR-020..APR-025 y el escalamiento N4 (BIT-0203..BIT-0213); curation_stock en_progreso; confirmación de §9.4 al auditor de Curation.
- **Bitácora:** —

## INT-059 · Auditor (edf-curation) · alcance de §9.4 · `curation_stock`

- **Cuándo:** 2026-11-29T16:45:08-05:00
- **Pedido:** Confirmar si §9.4 es el criterio de cierre de la evidencia diferida (§3b) o un requisito previo a aprobar curation_stock.
- **Respuesta:** Lectura (1): §9.4 es el criterio de cierre de la evidencia diferida; curation_stock se puede aprobar ya con RG-021; RG-021 y RG-020 son condición de integración al inner compartido de producción, no de aprobación.
- **Decisión:** Registradas APR-026 (curation_stock, diferida), RG-021, APR-027 y APR-028 (transición hacia pinning, una por arista, HF-140); pinning en_progreso.
- **Bitácora:** —

## INT-060 · Generador (edf-pinning) · modo Colombia · `pinning`

- **Cuándo:** 2026-11-29T16:46:17-05:00
- **Pedido:** Generar ART-053 (bloque de verificación en modo Colombia) desde ART-050 v1.1.0 con render_bloque_colombia.py; ART-051/052 no aplican.
- **Respuesta:** ART-053 (4ad85381…, 142 líneas, todas comentario): BLOQUE OK; pyhocon {}; 0 líneas activas; reproducible; 13 VERIFICAR (RG-004 con curatedDir, HBase y *-common-application.conf; segundo conf de Colombia; reusePin esperado true sin escribirlo; BDIIREGI [PM]). ART-051/052 no aplican en modo Colombia. Defectos menores: ajuste de líneas, cita PinningIOUtils, texto de prevalidación de ART-034.
- **Decisión:** ART-053 prevalidado; HF-141, HF-142; auditoría de ART-053 junto con ART-034 v1.1.2.
- **Bitácora:** —

## INT-061 · Analista (edf-analisis) · ART-034 v1.1.2 (AUD-C-20) · `curation_flow`

- **Cuándo:** 2026-11-29T16:46:17-05:00
- **Pedido:** Ruta de entrada a Pinning [C] → [PM] por PA-017 (directorios compartidos); AUD-P-11 en ART-050 si aplica.
- **Respuesta:** ART-034 v1.1.2 (cbef63b1…): solo la casilla :58 (ruta de entrada a Pinning [C] → [PM], cita PA-017) y la fila de cambios; (a)-(d) cumplen ((c) por HF-83: copia PA-017, decisión humana BIT-0187). Señala que ART-050 :161 y :174 citan rutas propias de spec §14 (próxima versión, con AUD-P-11). Verificaciones OK.
- **Decisión:** Re-auditoría §3d-bis al auditor de Pinning junto con la generación de ART-053.
- **Bitácora:** —

## INT-062 · Auditor (edf-pinning) · generación ART-053 y §3d-bis ART-034 v1.1.2 · `pinning`

- **Cuándo:** 2026-11-29T16:48:05-05:00
- **Pedido:** Auditar ART-053 y la revisión §3d-bis de ART-034 v1.1.2.
- **Respuesta:** ART-053 APROBADO (§7): regeneración idéntica (también con el contrato v1.1.2); verificadores OK; 0 líneas activas, 13 VERIFICAR; [C] con cita; curatedDir compartido declarado [PM]. AUD-P-14 (P2: el pendiente copiado de INS:161 cita la ruta de §14 sin PA-017) y AUD-P-15 (P2: INS:174) para la próxima versión de ART-050. ART-034 v1.1.2: procede §3d-bis ((c) por HF-83 y por la condición 4 de APR-020). AUD-P-16 (P2) para la próxima versión de ART-034.
- **Decisión:** Aprobación de ART-034 v1.1.2, ART-053, la etapa pinning (diferida) y la transición pinning → synthesis al aprobador.
- **Bitácora:** —

## INT-063 · Aprobador simulado SIM-DEV-01 (v2) · `pinning`

- **Cuándo:** 2026-11-29T16:51:38-05:00
- **Pedido:** Consulta 14: ART-034 v1.1.2 (§3d-bis), ART-053, etapa pinning (diferida) y transición pinning → synthesis.
- **Respuesta:** Aprueba ART-034 v1.1.2 (§3d-bis, alto), ART-053 (alto), la etapa pinning con evidencia diferida (alto; RG-022 con cierre 1-5) y la transición pinning → synthesis (alto).
- **Decisión:** Registradas APR-029..APR-032 y RG-022 (BIT-0230..BIT-0240); synthesis en_progreso; generación de Synthesis.
- **Bitácora:** —

## INT-064 · Generador (edf-synthesis) · modo Colombia · `synthesis`

- **Cuándo:** 2026-11-29T16:53:13-05:00
- **Pedido:** Generar ART-061 (entradas del GDD) y ART-062 (bloque de verificación) desde ART-060 v1.1.0.
- **Respuesta:** ART-061 domaindictionary.json (65d9e32a…): 34 fields LFP sin handler, iguales a las 34 claves de ART-030; ART-062 consistency-application-block.sisben.conf (2606f789…): 0 líneas activas, 15 VERIFICAR (HF-133). Verificador OK, verificar-claves coherente, cruce HF-132 sobre el archivo generado, reproducible, control negativo rechazado. Supuesto: domain «sisben». Defectos: --help de verificar-claves, HF-132 contra el insumo, versión 1.9.0 en verificar-artefactos-etapa, Synthesis sin generador.
- **Decisión:** ART-061 y ART-062 prevalidados; HF-143..HF-146; auditoría de la generación.
- **Bitácora:** —

## INT-065 · Auditor (edf-synthesis) · generación · `synthesis`

- **Cuándo:** 2026-11-29T16:55:45-05:00
- **Pedido:** Auditar ART-061 y ART-062 generados desde ART-060 v1.1.0.
- **Respuesta:** ART-061 y ART-062 APROBADOS (§7), sin P0/P1: regeneración con gen_synthesis.py idéntica; verificadores OK; las seis claves de State Calculation y el recentBy están en el GDD generado; las 15 VERIFICAR correctas contra el motor; sin claves activas ni PII. HF-144 confirmado (no detecta una clave ausente en el GDD generado). P2: AUD-S-09 (regla de shouldFilterDeletedEvents de la plantilla ≠ insumo), AUD-S-10 (trazabilidad del script; supuesto domain sin declarar). Framework: AUD-S-F5.
- **Decisión:** HF-147; aprobación de ART-061, ART-062, la etapa synthesis (diferida) y la transición synthesis → state_calculation al aprobador.
- **Bitácora:** —

## INT-066 · Aprobador simulado SIM-DEV-01 / SIM-PO-01 (v2) · `synthesis`

- **Cuándo:** 2026-11-29T16:58:51-05:00
- **Pedido:** Consulta 15: ART-061, ART-062, etapa synthesis (diferida) y transición synthesis → state_calculation (N4).
- **Respuesta:** Aprueba ART-061 y ART-062 (alto), la etapa synthesis con evidencia diferida (alto; RG-023 con cierre 1-6) y, como PO simulado, la transición synthesis → state_calculation (crítico, N4: solo habilita generar y auditar ART-071/072). State Calculation no se aprueba en esta corrida: ART-073 solo se puede hacer en el fork y la aprobación de la etapa la da el PO real.
- **Decisión:** Registradas APR-033..APR-035, RG-023 y el escalamiento N4 (BIT-0243..BIT-0253); state_calculation en_progreso; generación de ART-071 y ART-072.
- **Bitácora:** —

## INT-067 · Generador (edf-statecalc) · modo Colombia · `state_calculation`

- **Cuándo:** 2026-11-29T17:00:27-05:00
- **Pedido:** Generar ART-071 (fields de la ingesta) y ART-072 (sección sisben) desde ART-070 v1.1.0 con SUP-APR-08.
- **Respuesta:** ART-071 statecalc-foundation-local.json (98c7292d…): siete DERIVED (dos fechaActualizacionCns de SUP-APR-08 en el orden pedido); ART-072 statecalc-calculation-local.json (3faa1747…): sección sisben MOST_RECENT_VALUE, select con los seis publicados, plugin.recentBy fechaActualizacionCns, sin where ni groupBy. Verificador OK (HF-130); controles negativos con hallazgo; reproducible; verificar-claves y cruce P6 OK. Lista del fork de 9 puntos (aliasEnabled crítica). Defectos: groupBy en la plantilla, nombre de ART-071 en el expediente, MostRecentValueConfig como case class interna (refuerza HF-131).
- **Decisión:** ART-071 y ART-072 prevalidados; nombre de ART-071 corregido; HF-148, HF-149; el riesgo de deserialización se suma a RG-019; auditoría de la generación.
- **Bitácora:** —

## INT-068 · Auditor (edf-statecalc) · generación · `state_calculation`

- **Cuándo:** 2026-11-29T17:03:22-05:00
- **Pedido:** Auditar ART-071 y ART-072 generados desde ART-070 v1.1.0.
- **Respuesta:** ART-071 y ART-072 APROBADOS (§8): regeneración idéntica; verificador OK (HF-130); controles negativos con hallazgo; verificar-claves y cruce P6 OK; sin PII; groupBy omitido correcto. HF-131 no bloquea: [PM] como prueba de entrada antes de ART-073 (fallo probable ruidoso; silencioso posible), con plan B en RG-019. P2: AUD-SC-07 (caso mixto discriminante), AUD-SC-08 (lista del fork al expediente con los 11 puntos). Framework: AUD-SC-F7, F8.
- **Decisión:** lista-verificacion-fork.md y ART-073 actualizados; HF-150, HC-10; aprobación de ART-071 y ART-072 al PO simulado.
- **Bitácora:** —

## INT-069 · Aprobador simulado SIM-PO-01 (v2) · `state_calculation`

- **Cuándo:** 2026-11-29T17:07:26-05:00
- **Pedido:** Consulta 16: ART-071 y ART-072 (N4); estado final de state_calculation.
- **Respuesta:** Aprueba ART-071 y ART-072 (crítico, N4 simulado, con escalamiento). State Calculation termina en en_progreso, sin aprobación de la etapa (falta ART-073; §3b no aplica a N4); la aprobación es del PO real.
- **Decisión:** Registradas APR-036 y APR-037, el escalamiento N4 y el bloqueo final de state_calculation (BIT-0262..BIT-0267).
- **Bitácora:** —

## INT-070 · Corrector del framework (HF-136..HF-150) · `state_calculation`

- **Cuándo:** 2026-11-29T17:07:54-05:00
- **Pedido:** Lote de cierre 1.9.24: verificadores, Pinning, Orquestador, herramientas y generadores de Synthesis y State Calculation.
- **Respuesta:** HF-136..HF-150 corregidos con pruebas (tests 363, validation 238, acceptance 181, curation 150; auditar-skills OK). Con los insumos de la corrida: ART-061, ART-071 y ART-072 idénticos; ART-062 cambia cabecera, una línea y el pie; ART-053 parte 3 líneas (HF-141); el insumo ART-050 falla el control nuevo de HF-138 (una regla [C] sin cita en instruccion_generacion); ART-034 cita PinningIOUtils :23-30 (código :23-31).
- **Decisión:** Commit 8a8a12b (1.9.24). Las diferencias con lo aprobado quedan anotadas en el informe (§7) para la próxima revisión §3d/§3d-bis; la corrida no se reabre.
- **Bitácora:** —

## INT-071 · Analista (edf-analisis) · alineación con 1.9.24 · `pinning`

- **Cuándo:** 2026-11-29T18:44:11-05:00
- **Pedido:** ART-050 v1.2.0 (HF-138, AUD-P-11/14/15), ART-060 v1.2.0 (pendientes RG-010 y gdd-nombres-existentes, AUD-S-08/10), ART-034 v1.1.3 (HF-142, AUD-P-16).
- **Respuesta:** ART-050 v1.2.0 (d5bc1fe0…), ART-060 v1.2.0 (48fd8444…), ART-034 v1.1.3 (632bee83…); ningún desplegable cambia; verificar-insumo-pinning 0 errores; verificar-claves coherente; ART-053 y ART-062 cambian solo comentarios, ART-061 idéntico. §3d-bis con dos puntos a decidir: ART-060 (c) por el [P] nuevo de domain; ART-050 (c) por HF-83 sobre el pinnedDir [PM] de ART-060. Defecto: el generador de Synthesis no escribe los supuestos en la cabecera.
- **Decisión:** Propuestas registradas; HF-151; regenerar ART-053 y ART-062 en propuestas y re-auditar por diferencia.
- **Bitácora:** —

## INT-072 · Redactor · paquete de confirmación para el PO · `state_calculation`

- **Cuándo:** 2026-11-29T18:44:11-05:00
- **Pedido:** paquete-confirmacion-po.md desde el expediente, el informe y las auditorías.
- **Respuesta:** Paquete de 7 secciones (resumen, decisiones por dueño con casilla, cambios para la spec y la HU 1.0.4, preguntas abiertas, pedido al fork, riesgos y verificación cruzada). Verificación cruzada: 8 SUP-APR, 18 PA y 23 RG presentes; ningún ID inexistente. Actualizado tras la alineación con 1.9.24 (42 aprobaciones; APR-038..APR-042).
- **Decisión:** Se publica para comentarios del PO y del dueño de la spec. No agrega decisiones nuevas. Publicado como documento de Claude Docs, con una casilla desplegable por respuesta (25).
- **Bitácora:** —

## INT-073 · Generadores (edf-pinning, edf-synthesis) · regeneración con 1.9.24 · `pinning`

- **Cuándo:** 2026-11-29T18:47:41-05:00
- **Pedido:** Regenerar ART-053 y ART-061/062 en propuestas con los insumos alineados.
- **Respuesta:** ART-053 (e473d34e…): solo comentarios (cabecera v1.2.0, curatedDir compartido PA-017, tres líneas ajustadas); BLOQUE OK, 0 líneas activas, reproducible. ART-061 idéntico (65d9e32a…); ART-062 (5f2a9538…) solo comentarios (cabecera con script y hash, HF-147, pie con los pendientes); generacion.json (6175178a…); verificadores OK y control negativo de HF-132 detecta la clave ausente.
- **Decisión:** Re-auditoría por diferencia: Pinning (ART-050, ART-034, ART-053) y Synthesis (ART-060, ART-062).
- **Bitácora:** —

## INT-074 · Auditores (edf-pinning, edf-synthesis) · re-auditoría de la alineación con 1.9.24 · `pinning`

- **Cuándo:** 2026-11-29T18:49:02-05:00
- **Pedido:** Re-auditar por diferencia ART-050 v1.2.0, ART-034 v1.1.3, ART-053 (e473d34e…), ART-060 v1.2.0 y ART-062 (5f2a9538…).
- **Respuesta (Pinning, §8):** ART-050 v1.2.0 y ART-034 v1.1.3 por §3d-bis, (a)-(d) cumplen; ART-053 e473d34e… solo comentarios, re-aprobable. ART-050 (c): ruta_pinned [C]→[PM] cumple por HF-83, pero la justificación debe citar ART-060 :188 de la versión aprobada (APR-024) y apoyarse en APR-024, la condición 4 de APR-032 y la de APR-030 (PA-017 solo como analogía) (AUD-P-18). La regla «no se regenera ni se hereda» [C] es decisión con cita válida (AUD-P-17 P2: citar las filas de spec §11 y PA-001). Cerrados AUD-P-11, -14, -15, -16, -12, -13. Synthesis (§8): ART-060 v1.2.0 y ART-062 por §3d-bis (no §3c); ART-061 sin cambio (APR-033); verificadores OK; HF-144 corregido (detecta una clave ausente en el GDD generado). (c) cumple por HF-83: el [P] de domain copia la condición 2 de APR-033. HF-151 no bloquea (AUD-S-11: la cabecera de ART-062 queda pendiente). Nuevo AUD-S-12 (pie sin reglas-compartidas) y AUD-S-F6.
- **Decisión:** HF-152; consulta 17 al aprobador con ART-050, ART-034, ART-053, ART-060 y ART-062 por §3d-bis/§3d.
- **Bitácora:** —

## INT-075 · Aprobador simulado SIM-DEV-01 (v2) · `pinning`

- **Cuándo:** 2026-11-29T18:52:24-05:00
- **Pedido:** Consulta 17: re-aprobar ART-050, ART-034, ART-053, ART-060 y ART-062 (alineación con 1.9.24).
- **Respuesta:** Aprueba las cinco: ART-050 v1.2.0, ART-034 v1.1.3 y ART-060 v1.2.0 por §3d-bis (alto), ART-053 y ART-062 por §3d (alto). La condición 2 de APR-033 queda modificada (la cabecera de ART-062 espera HF-151). Pide aclarar HF-83 para supuestos ya aprobados (HF-152).
- **Decisión:** Registradas APR-038..APR-042 (BIT-0272..BIT-0282). La corrida queda alineada con 1.9.24.
- **Bitácora:** —

## INT-076 · Orquestador · entrega a los repos `Chief-Spark/oxygen-*-chief` · `state_calculation`

- **Cuándo:** 2026-12-01T18:03:19-05:00
- **Pedido:** El usuario pidió sumar a los 6 repos `oxygen-*-chief`, copias del motor, los artefactos de la corrida v2 de cada etapa.
- **Respuesta:** En cada repo se creó la rama `sisben-corrida-v2`, con un cambio aditivo y `main` sin tocar. Los commits son:

  | Repo | Commit |
  |---|---|
  | validation | 6a6e202 |
  | acceptance | 84d587b |
  | curation | 2a143e1 |
  | pinning | 0729eeb |
  | synthesis | 1cc77eb |
  | statecalculation | e752f1c |

  - **Código y pruebas:** van en la ruta del motor.
  - **Validation, Acceptance y Curation:** sus elementos se agregaron con `+=` al final de los conf locales.
  - **Pinning y Synthesis:** el bloque de consistency tiene 0 líneas activas, así que se dejó como documentación (job compartido, PA-002).
  - **GDD de Synthesis:** se fusionó al final del diccionario del motor, porque el motor lee solo el primero (`domainDictionaryFile.head`).
  - **State Calculation:** sus archivos se sumaron a las listas `foundationConfigurations` y `calculationConfigurations`.
  - **Carpeta `ingesta-sisben/` en cada repo:** `LEEME.md` con el estado, los pendientes y cómo probarlo, el insumo y la auditoría.
- **Verificación:**
  - El texto previo de los conf quedó idéntico.
  - Los elementos agregados son iguales a la propuesta.
  - Las copias son idénticas a la propuesta y coinciden con los hashes de los manifiestos (15 en validation, 9 en curation).
  - Los JSON parsean.
  - No se compiló nada: la compilación la hace el usuario en el ambiente de Experian.
- **Decisión:** Ninguna decisión nueva. Siguen pendientes las del paquete de confirmación del PO.
- **Bitácora:** —

## INT-077 · Usuario · traslado a los repos corporativos del motor · `state_calculation`

- **Cuándo:** 2026-12-01T18:29:57-05:00
- **Pedido:** Llevar a los 6 repos corporativos del motor (Bitbucket) los commits de la rama `sisben-corrida-v2` de los repos `oxygen-*-chief`.
- **Respuesta:** El usuario aplicó un `cherry-pick -x` desde `main` a la rama `feature/sisben_agentico` en los 6 repos y la subió, con un script de PowerShell que le preparó el Orquestador.
  - No hubo conflictos.
  - Archivos y líneas agregadas son idénticos a los commits de GitHub:

    | Repo | Archivos | Líneas agregadas |
    |---|---|---|
    | validation | 29 | 2789 |
    | acceptance | 16 | 1530 |
    | curation | 26 | 3501 |
    | pinning | 5 | 970 |
    | synthesis | 7 | 880 |
    | statecalculation | 7 | 617 |
- **Decisión:** Ninguna rama se fusiona a `main` hasta compilar y probar en el ambiente de Experian y tener las confirmaciones del paquete del PO.
- **Bitácora:** —

## INT-078 · Auditor independiente (edf-curation, edf-validation) · `curation_flow`

- **Cuándo:** 2026-12-02T11:58:53-05:00
- **Pedido:** Re-auditoría por diferencia de HF-153: plantillas CurationProcessor/ValidationProcessor con interpolación s"...", ART-011 y ART-031 regenerados, manifiestos y prueba tests/test_regresion_hf153.py
- **Respuesta:** APROBADO CON OBSERVACIONES, sin P0/P1. Solo cambian las llamadas al logger; la interpolación compila en Scala 2.12/2.13; sin PII; no quedan marcadores {} en el Scala de las 8 skills ni en las propuestas; §3d sin reabrir etapas (ART-010 541b1a70 intacto). AUD-HF153-01 (P2): re-aprobar ART-011/012/013/015 (APR-007, medio) y ART-031 y ART-040 (APR-018 y APR-021, alto). AUD-HF153-02 (P3): en Curation solo se reemplazó CUR-TPL-06 (deriva previa en ART-032 y MANIFEST.advertencias, no tocada). AUD-HF153-03 (P3): huecos opcionales del detector. AUD-HF153-04 (P3): cierre con compilación real en Experian.
- **Decisión:** Aplicar AUD-HF153-01 con APR-043..APR-045 por §3d; AUD-HF153-02 queda escrito en el evento correccion; AUD-HF153-03 y -04 quedan anotados en HF-153.
- **Bitácora:** —

## INT-079 · Usuario (compilación en Experian) · `curation_flow`

- **Cuándo:** 2026-12-02T11:59:18-05:00
- **Pedido:** BUILD FAILURE en oxygen-curation: SISBENCurationProcessor.scala:42 y :158, ambiguous reference to overloaded definition (Logger.warn/error, (String,Any,Any) vs (String,Object*))
- **Respuesta:** Causa: la plantilla CurationProcessor.scala.tpl llama a SLF4J con marcadores {} y dos argumentos, ambiguo en Scala. Se corrige la skill (HF-153, 1.9.25: interpolación s"..." en Curation y Validation, prueba tests/test_regresion_hf153.py) y los artefactos
- **Decisión:** Regenerar ART-011 y ART-031, re-auditar por diferencia y re-aprobar por §3d (APR-043..APR-045); subir a los repos -chief y dar al usuario el cherry-pick para Bitbucket
- **Bitácora:** —

## INT-080 · Aprobador simulado SIM-DEV-01 (v2) · `curation_flow`

- **Cuándo:** 2026-12-02T11:59:18-05:00
- **Pedido:** Re-aprobar ART-011/012/013/015, ART-031 y ART-040 tras HF-153 (AUD-HF153)
- **Respuesta:** Aprueba por §3d con el mismo riesgo: APR-043 (validation, medio), APR-044 (ART-031, alto) y APR-045 (ART-040, alto); compilación pendiente de confirmar en Experian
- **Decisión:** Registradas APR-043..APR-045 (BIT-0284..BIT-0289); expediente VÁLIDO
- **Bitácora:** —

## INT-081 · Usuario (Bitbucket) · `curation_flow`

- **Cuándo:** 2026-12-02T12:04:12-05:00
- **Pedido:** Traslado de HF-153 a feature/sisben_agentico en oxygen-curation y oxygen-validation (cherry-pick -x desde sisben-corrida-v2)
- **Respuesta:** Sin conflictos: oxygen-curation 5bbad62 y oxygen-validation 4c0b9be1, 2 archivos cada uno, subidos
- **Decisión:** Pendiente recompilar en Experian. Se crea traza-ajustes-experian.md para documentar cada ajuste (AJ-001, AJ-002)
- **Bitácora:** —

## INT-082 · Usuario (decisión humana real, AJ-003) · `synthesis`

- **Cuándo:** 2026-12-02T19:27:55-05:00
- **Pedido:** 2026-12-02: que el GDD de Synthesis (domaindictionary.json, ART-061) tenga la forma del diccionario del motor de su equipo (traza-ajustes-experian.md AJ-003).
- **Respuesta:** Decisión humana real, no simulada: cada entrada de fields[] es {name, fieldType, handler}; handler LFP explícito; sin description; "version": 1, que es la versión del diccionario real del ambiente.
- **Decisión:** HF-154 (framework 1.9.26, commit 000e3e5): plantilla, generador, verificadores y prueba de regresión. ART-060 pasa a v1.3.0 y luego a v1.4.0 (con isSISBEN Boolean por AJ-004); ART-061 y ART-062 se regeneran. Como cambia un valor desplegable del insumo, la re-aprobación va por §3c en cadena, junto con AJ-004.
- **Bitácora:** —

## INT-083 · Usuario (decisión humana real, AJ-004) · `state_calculation`

- **Cuándo:** 2026-12-02T19:27:56-05:00
- **Pedido:** 2026-12-02: el usuario entrega el aggregate MURIC de su ambiente (statecalc-aggregate-muric.json, consultado como referencia y no copiado al repositorio) como modelo del artefacto de State Calculation.
- **Respuesta:** Decisiones humanas reales: (1) el ambiente de State Calculation de Experian SÍ ejecuta where (MURIC corre con where): corrige la premisa técnica de PA-003 y de spec §13:347 «JDK 17 sin where» (PA-019); (2) aggregate sin domain; (3) where sobre la bandera isSISBEN, que ya existe en el foundation compartido y que emite Curation; (4) groupBy [tipoDocumento, numeroDocumento] y los dos en select; (5) foundation con la forma del compartido; (6) archivos statecalc-foundation-sisben.json y statecalc-aggregate-sisben.json.
- **Decisión:** HF-155 a HF-157 (1.9.27, e827f28) y HF-158 (552a48c). ART-030 v1.2.0 (bandera), ART-060 v1.4.0 (GDD con isSISBEN Boolean) y ART-070 v1.2.0 (where, groupBy, forma MURIC) con sus artefactos regenerados (552a48c). Revisión §3c en cadena desde Curation. PA-019 se registra como decisión humana real.
- **Bitácora:** —

## INT-084 · Usuario (decisión humana real, AJ-004 sobre AUD-SC3C-01) · `state_calculation`

- **Cuándo:** 2026-12-02T19:27:56-05:00
- **Pedido:** 2026-12-03: AUD-SC3C-01 (P1): plugin.recentBy sobre fechaActualizacionCns sin defaultValue lanza NPE (MostRecentValue.scala:22) con un registro que pasa el where sin el campo, y la deserialización de MostRecentValueConfig nunca se probó. Se le pregunta al usuario qué orden quiere.
- **Respuesta:** Decisión humana real: SIN plugin.recentBy. El orden es asOfPeriod, el defecto del motor (MostRecentValue.scala:17, :29), como el aggregate MURIC del ambiente.
- **Decisión:** HF-159 (1.9.28, 8fee022): campo_recent_by opcional con where. ART-070 sigue en v1.2.0 sin plugin y ART-072 se regenera sin plugin. Cierra AUD-SC3C-01. PA-006 queda superada en el mecanismo, no en la intención, y RG-019 queda sin objeto completo, también su parte HF-131 (AUD-SC3C-04, AUD-SC3C-08).
- **Bitácora:** —

## INT-085 · Auditor independiente (edf-curation, AUD-CUR3C) · `curation_flow`

- **Cuándo:** 2026-12-02T19:27:56-05:00
- **Pedido:** Auditoría §3c de Curation por AJ-004: ART-030 v1.2.0 (parametros.bandera_fuente isSISBEN, HF-157), ART-031..033 regenerados y ART-034 v1.1.3 → v1.1.4.
- **Respuesta:** APROBADO CON OBSERVACIONES. P1 AUD-CUR3C-01: isSISBEN no es clave del matcher; aplicado en ART-034 v1.1.4 (pendiente #5 [PM], ae2ef50). AUD-CUR3C-03: parte de framework aplicada en 1.9.28 (HF-159: la advertencia HF-119 incluye la bandera); queda [PM] buscar isSISBEN en el dictionary de Curation del fork y conservar la entrada existente. AUD-CUR3C-04: los hashes se registran con una sola receta (--hash-de del orquestador) y se declara en condiciones; ART-032 y ART-033 se habían registrado con find|sort|sha256sum (APR-018). AUD-CUR3C-05 aplicado (HF-159).
- **Decisión:** AUD-CUR3C-03 [PM] queda como condición de integración de ART-032 y AUD-CUR3C-04 como condición de la re-aprobación de ART-031..033 y ART-040. Se registra la revisión §3c en cadena.
- **Bitácora:** —

## INT-086 · Auditor independiente (edf-synthesis, AUD-SYN3C) · `synthesis`

- **Cuándo:** 2026-12-02T19:27:56-05:00
- **Pedido:** Auditoría §3c de Synthesis: ART-060 v1.4.0 (GDD de 35 campos, versión 1, {name, fieldType, handler}, isSISBEN Boolean), ART-061 y ART-062 regenerados.
- **Respuesta:** APROBADO CON OBSERVACIONES, siete P3: AUD-SYN3C-01 a -05 aplicados en 1.9.28 (HF-159; -05: verificar-claves cruza el fieldType del GDD generado con el tipo_salida de Curation). AUD-HF154-01, -03 y -04 cerrados.
- **Decisión:** Re-aprobar ART-060 por §3c, ART-061 y ART-062, y la etapa synthesis con evidencia diferida; los [PM] version-gdd-compartido, reglas-consistencia-tipos e isSISBEN Boolean van al criterio de cierre de RG-023. AUD-SYN3C-06 y -07 (P3) quedan anotados.
- **Bitácora:** —

## INT-087 · Auditor independiente (edf-statecalc, AUD-SC3C) · `state_calculation`

- **Cuándo:** 2026-12-02T19:27:56-05:00
- **Pedido:** Auditoría §3c de State Calculation: ART-070 v1.2.0 (where sobre isSISBEN, groupBy, forma MURIC), ART-071, ART-072 y lista del fork regenerados.
- **Respuesta:** APROBADO CON CONDICIONES. P1 AUD-SC3C-01 (plugin.recentBy sin defaultValue: NPE posible y deserialización sin probar) cerrado al quitar plugin por la decisión humana del 2026-12-03 (INT-084). AUD-SC3C-02 a -10 aplicados en ART-070 v1.2.0, la lista del fork y HF-159 (forma de lista, colisión de la llave del grupo, empate de asOfPeriod, domain del aggregate, mayúsculas).
- **Decisión:** El PO simulado re-aprueba ART-070, ART-071 y ART-072 (N4). Corrección de PA-006 (AUD-SC3C-08); RG-019 sin objeto (AUD-SC3C-04).
- **Bitácora:** —

## INT-088 · Auditor independiente (re-auditoría por diferencia, commit 8fee022, AUD-DELTA) · `state_calculation`

- **Cuándo:** 2026-12-02T19:27:56-05:00
- **Pedido:** Re-auditoría por diferencia de las tres etapas sobre 8fee022 (1.9.28).
- **Respuesta:** State Calculation APROBADO CON OBSERVACIONES; Synthesis APROBADO; Curation APROBADO. Condición AUD-DELTA-01 (P2): registrar la decisión del 2026-12-03 en la traza AJ-004 y la corrección de PA-006. P3: DELTA-02 (informe-ejecucion.md:35 y :43 describen plugin.recentBy); DELTA-03 ([PM] con STATECALC_OUTPUT_FOUNDATION activa, la escritura del foundation con Spark y caseSensitive = false podría fallar por columnas que solo difieren en mayúsculas, StateCalcIOUtils.scala:100-103, :144-157); DELTA-04 (confidencialidad: el texto sobre el foundation compartido en genérico); DELTA-05 (caso «nullnull» en ART-073, QueryFunctions.scala:38-39).
- **Decisión:** DELTA-02 a -05 aplicados antes de registrar: aviso de tools/verificar-artefactos-etapa.py y CHANGELOG 1.9.28 (sin cambiar VERSION; 500 pruebas OK); ART-070 sigue v1.2.0 con nota en su registro de cambios; lista del fork; propuestas/statecalc/ regenerado (ART-071 y ART-072 idénticos; generacion.json cambia por el hash del insumo); adenda en informe-ejecucion.md. DELTA-01 se cumple con PA-019, la corrección de PA-006 y la traza AJ-004.
- **Bitácora:** —

## INT-089 · Aprobador simulado SIM-DEV-01 / SIM-PO-01 (v2) · `state_calculation`

- **Cuándo:** 2026-12-02T19:32:56-05:00
- **Pedido:** Re-aprobar por §3c en cadena, en orden, lo que cambiaron AJ-003 y AJ-004 (INT-082..084), con las auditorías AUD-CUR3C, AUD-SYN3C, AUD-SC3C y AUD-DELTA (INT-085..088).
- **Respuesta:** SIM-DEV-01 (alto): ART-030 y ART-034 (APR-046, APR-047); acceptance → curation_flow (APR-048); ART-031..033 (APR-049); etapa curation_flow con evidencia diferida (APR-050); ART-040 (APR-051); acceptance → curation_stock (APR-052); etapa curation_stock (APR-053); curation_flow → pinning y curation_stock → pinning, una por arista (APR-054, APR-055); etapa pinning sin cambios en ART-050/053 (APR-056); ART-060 (APR-057); pinning → synthesis (APR-058); ART-061 y ART-062 (APR-059); etapa synthesis (APR-060). SIM-PO-01 (crítico, N4 simulada): ART-070 (APR-061), synthesis → state_calculation (APR-062), ART-071 (APR-063) y ART-072 (APR-064). Todas las N4 con la condición «N4 simulada: no habilita integrar, certificar ni producción; ratifica el PO real».
- **Decisión:** Registradas APR-046..APR-064 (BIT-0323..BIT-0344) después de la suspensión en cadena (BIT-0303..BIT-0308). state_calculation queda en_progreso: falta ART-073 en el fork. Expediente VÁLIDO.
- **Bitácora:** BIT-0291..BIT-0344

## INT-090 · Orquestador (entrega) · `state_calculation`

- **Cuándo:** 2026-12-02T19:40:44-05:00
- **Pedido:** Entregar AJ-003/AJ-004 a los repos oxygen-curation/synthesis/statecalculation-chief (rama sisben-corrida-v2)
- **Respuesta:** curation 0815517 (isSISBEN, contrato v1.1.4, expected), synthesis 68747af (GDD v1 de 35 campos; 30 entradas del motor intactas), statecalculation 5b7e364 (statecalc-foundation/aggregate-sisben.json, sin plugin; conf apunta al aggregate; se retiró statecalc-calculation-sisben.json). LEEME con sección de actualización
- **Decisión:** Falta el cherry-pick a feature/sisben_agentico en Bitbucket y la confirmación en Experian
- **Bitácora:** —

## INT-091 · Usuario (cabeceras reales de los catálogos, AJ-005) · `validation`

- **Cuándo:** 2026-12-03T00:14:30-05:00
- **Pedido:** Cruzar los catálogos de spec §9 contra los CSV reales del ambiente: el usuario entregó las cabeceras (102, 2_, 201, 202, 203, 234; copia de pruebas del innersource) para la etapa 0
- **Respuesta:** Spec §9 declara columnas que el ambiente no tiene (las reales son name, code/text, description, type id homologated…); la 202 trae la codificación del SISBEN anterior y la 203 no tiene los estados 40, 41, 69, 70 ni la marca 20. Se abren PA-020 y PA-021 (bloqueantes, validation); la cabecera de 2_ queda inferida [PM] (AUD-V5-06). Sin transcribir filas reales (AUD-C5-09)
- **Decisión:** Inventario de la rama con cabecera_real y codigos_comparados (HF-167, framework 1.10.1); PA-020 y PA-021 al usuario
- **Bitácora:** BIT-0346, BIT-0347

## INT-092 · Usuario (decisión humana real, PA-020 y PA-021) · `validation`

- **Cuándo:** 2026-12-03T00:14:31-05:00
- **Pedido:** Decidir cómo se resuelven PA-020 (tipo de documento contra la 202) y PA-021 (estado y marca contra la 203)
- **Respuesta:** PA-021: validar ID_ESTADO e ID_MARCA solo con el dominio de spec §3, sin la 203 (D-08). PA-020, primera elección: agregar filas SISBEN_IV a la 202
- **Decisión:** PA-021 cerrada (BIT-0351). La primera elección de PA-020 no se aplica (queda citada en BIT-0350): el orquestador revisa el efecto sobre el SISBEN anterior antes de aplicarla
- **Bitácora:** BIT-0351

## INT-093 · Usuario (decisión humana real tras la corrección de la recomendación, PA-020) · `validation`

- **Cuándo:** 2026-12-03T00:14:31-05:00
- **Pedido:** El orquestador corrige su recomendación: el SISBEN anterior consulta la 202 solo por code/text y toma la primera coincidencia (IdType.scala:22, SISBENValidator.scala:98; LookupUtil.getLookup devuelve todas las filas): agregar filas cambiaría su resultado según el orden del archivo y le haría aceptar códigos que hoy rechaza. ¿Tabla propia?
- **Respuesta:** Tabla PROPIA de SISBEN IV con la cabecera de la 202 y las 9 filas de spec §9.4; nombre provisional SISBEN_IV_PROCESS_ID_TYPE_HO [PM] (lo asigna el dueño de catálogos / Collibra); registrada en validation-lookup.conf y en el inner de Curation; el SISBEN anterior no cambia
- **Decisión:** PA-020 cerrada con la decisión humana (BIT-0350, D-09 / D-C02); regla nueva del framework: nunca agregar filas a un catálogo compartido consultado por llave parcial (HF-167). Riesgo RG-025 por la tabla sin dar de alta
- **Bitácora:** BIT-0350, BIT-0352

## INT-094 · Agente de framework (1.10.1) · `validation`

- **Cuándo:** 2026-12-03T00:14:31-05:00
- **Pedido:** Llevar al framework el cruce de catálogos contra el CSV real y la regla de RV-SIS-03 sin columna de departamento en la 2_
- **Respuesta:** 1.10.1 (df52a55): HF-167 (cabecera_real, cabecera_de, nombre_pm, codigos_comparados en el inventario y verificar-inventario-integracion) y HF-168 (regla prefijo_de_codigo en Validation). La corrida regeneró insumos y etapas con el perfil colombia-java17 (b1e22d0)
- **Decisión:** Insumos v1.3.0 / v1.3.0 / v1.5.0 / v1.3.0 y propuestas regeneradas; se piden las auditorías independientes AUD-V5, AUD-C5 y AUD-SS5
- **Bitácora:** —

## INT-095 · Agente de framework (1.10.2) · `acceptance`

- **Cuándo:** 2026-12-03T00:14:31-05:00
- **Pedido:** La configuración de Acceptance no llega al archivo que lee el Docker (configs-colombia/acceptance-application.conf, sin lista fileConditions)
- **Respuesta:** 1.10.2 (e018725): HF-169: motor en el insumo de Acceptance, entrega/ con crear_si_falta y reasonCode único en hocon_textual.py; re-entrega sin duplicar comentarios. La corrida generó ART-020 v1.2.0 (solo motor) y entrega/ (b3b849b); HOCON idéntico
- **Decisión:** ART-020 v1.2.0 se dictamina §3c, no §3d-bis (BIT-0356, APR-069); entrega/ registrada como ART-024
- **Bitácora:** BIT-0356, BIT-0403

## INT-096 · Auditor independiente (edf-validation, AUD-V5) · `validation`

- **Cuándo:** 2026-12-03T00:14:31-05:00
- **Pedido:** Auditar Validation tras AJ-005: ART-010 v1.3.0 (D-06..D-09, prefijo_de_codigo) y propuestas/validation/ regenerada con entrega/
- **Respuesta:** APROBADO CON CONDICIONES (auditorias/validation-aj005.md): P1 AUD-V5-01 (PA-020/021 con respuesta None); P2 AUD-V5-02 (§3c sin registrar), -03 (el validador no compara el hash aprobado), -04 (CSV de la tabla nueva fuera de la entrega); P3 AUD-V5-05..12
- **Decisión:** Corregidos AUD-V5-01 (HC-11, BIT-0350/0351), -02 (§3c BIT-0355), -03 (regla 7h, HF-175), -04 (HF-172), -05..08 en el insumo. Abiertos: AUD-V5-06 [PM] cabecera de 2_, -10, -11 y -12 (RG-027). Re-aprobados ART-010, ART-011..016 y la etapa (APR-065, APR-067, APR-068)
- **Bitácora:** BIT-0397, BIT-0400, BIT-0402

## INT-097 · Auditor independiente (edf-curation, AUD-C5) · `curation_flow`

- **Cuándo:** 2026-12-03T00:14:31-05:00
- **Pedido:** Auditar Curation tras AJ-005: ART-030 v1.3.0 (paquete sisbeniv, tabla propia, contrato V→C) y propuestas/curation/ con entrega/
- **Respuesta:** APROBADO CON CONDICIONES (auditorias/curation-aj005.md): 16 eventos esperados idénticos; homologación = spec §9.4. P1 AUD-C5-01 (decisión humana sin registrar); P2 -02 (registro), -03 (miembros abstractos), -04 (fragmentos con destinos genéricos), -09 (filas reales de la 202 en el expediente); P3 -05..08
- **Decisión:** Corregidos AUD-C5-01, -02 (§3c BIT-0357, BIT-0381), -03 (HF-170), -04 (HF-171), -06 (HF-172), -07 (insumo y contrato 1.1.5, §3d) y -09. Abiertos: -05 y -08 (P3). Re-aprobados ART-030, ART-034, ART-031..033, ART-035, ART-040 y las etapas curation_flow y curation_stock (APR-073..APR-080)
- **Bitácora:** BIT-0408, BIT-0411, BIT-0413

## INT-098 · Auditor independiente (edf-synthesis y edf-statecalc, AUD-SS5) · `synthesis`

- **Cuándo:** 2026-12-03T00:14:31-05:00
- **Pedido:** Auditar Synthesis y State Calculation tras AJ-005: ART-060 v1.5.0 (GDD contra el destino, 30 entradas), ART-070 v1.3.0 (solo motor) y las dos entrega.json
- **Respuesta:** Synthesis APROBADO CON CONDICIONES, State Calculation APROBADO CON OBSERVACIONES (auditorias/synthesis-statecalc-aj005.md): P2 AUD-SS5-01 (verificar-claves en falso rojo), -02 (omisiones decididas contra una copia), -03 (registro); P3 -04..07
- **Decisión:** Corregidos -01 (HF-173), -02 en el framework (HF-174) y como condición en RG-026, -03 con el §3c (BIT-0359, BIT-0360), -05 y -06 en insumo y lista del fork, -07 (HF-175). Pendiente: -04 (AJ-005 en la traza). Re-aprobados ART-060..063, synthesis, ART-070, synthesis → state_calculation y ART-071, ART-072, ART-074 (APR-084..APR-090)
- **Bitácora:** BIT-0421, BIT-0423, BIT-0425, BIT-0426..BIT-0428

## INT-099 · Agente de framework (1.10.3) · `validation`

- **Cuándo:** 2026-12-03T00:14:31-05:00
- **Pedido:** Llevar al framework los hallazgos de framework de AUD-V5, AUD-C5 y AUD-SS5
- **Respuesta:** 1.10.3 (d342f91): HF-170 (sobrescrituras de Curation), HF-171 (fragmentos como referencia), HF-172 (CSV de la tabla nueva en entrega/ y -Lookups), HF-173 (verificar-claves lee omitidos_por_existir), HF-174 (requiere_existentes y gdd_destino_sha256), HF-175 (alias y type en la entrega; regla 7h del validador). No hecho: AUD-C5-05. La corrida aplicó las correcciones (28bb9dd) y regeneró las etapas (dba817b); expected/ de Curation sin cambio
- **Decisión:** Regeneración comprobada por el orquestador (idéntica byte a byte en validation, acceptance y curation); la regla 7h exige al final todos los hashes al día
- **Bitácora:** —

## INT-100 · Aprobador simulado SIM-DEV-01 / SIM-PO-01 (v2) · `state_calculation`

- **Cuándo:** 2026-12-03T00:14:31-05:00
- **Pedido:** Re-aprobar por §3c en cadena desde Validation lo que cambió AJ-005, con AUD-V5, AUD-C5 y AUD-SS5 y las correcciones de 1.10.3
- **Respuesta:** SIM-DEV-01: ART-010 (APR-065, medio); analisis → validation (APR-066); ART-011..016 (APR-067); validation con evidencia diferida (APR-068); ART-020 por §3c, no §3d-bis (APR-069); validation → acceptance (APR-070); ART-021..024 (APR-071); acceptance (APR-072); ART-030 (APR-073); ART-034 por §3d (APR-074); acceptance → curation_flow (APR-075); ART-031..033 y ART-035 (APR-076); curation_flow (APR-077); ART-040 (APR-078); acceptance → curation_stock (APR-079); curation_stock (APR-080); curation_flow → pinning y curation_stock → pinning (APR-081, APR-082); pinning sin cambios en ART-050/053 (APR-083); ART-060 (APR-084); pinning → synthesis (APR-085); ART-061..063 (APR-086); synthesis (APR-087). SIM-PO-01 (crítico, N4 simulada): ART-070 (APR-088), synthesis → state_calculation (APR-089), ART-071, ART-072 y ART-074 (APR-090)
- **Decisión:** Registradas APR-065..APR-090 después de la suspensión en cadena (BIT-0361..BIT-0368); RG-025, RG-026 y RG-027 nuevos. state_calculation queda en_progreso: falta ART-073 en el fork. Expediente VÁLIDO, sin hallazgos 7h
- **Bitácora:** BIT-0352..BIT-0429
