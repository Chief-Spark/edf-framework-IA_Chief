# Auditoría de la etapa Pinning — SISBEN, corrida v2 (insumo ART-050)

| Campo | Valor |
|---|---|
| Versión | 1.0.0 |
| Fecha | 2026-11-29 |
| Estado | Dictamen del auditor independiente. No aprueba: la aprobación la registra el Orquestador |
| Auditor | Auditor independiente de Pinning (agente). No vio el trabajo del analista (INT-045): revisó desde cero |
| Framework | EDF/Oxygen 1.9.22 (`VERSION`) |
| Objeto | ART-050 `EXP/insumos/yaml-skill-pinning.yaml` v1.0.0, sha256 `bacac322ff629cfdab8ad925c4866afd843e33f8487b14b980aaeec416c8cb8a` (recalculado: coincide), modo Colombia |
| Contra qué | `EXP/fuentes/spec-sisben.md` 1.0.3 (§1, §10.1, §11, §14); `EXP/fuentes/hu-sisben.md` 1.0.3 (§3, R-24, §5.4); `decisiones-externas/` (`propuesta-correccion-spec-11.md` §6 = PA-001 opción A; `brief-herencia-pin.md` §6 = PA-002 opción 2); `EXP/estado-ingesta.json` (PA-008/SUP-APR-04, PA-009/SUP-APR-05, RG-002, RG-003, RG-004, RG-015, RG-017); `EXP/insumos/contrato-curation-pinning.md` v1.1.0 (sha256 `8ca943ac…`, igual al aprobado de ART-034); `.kiro/skills/edf-pinning/` (SKILL «Modo Colombia», `references/comportamiento-colombia-matcher.md`, plantilla y script); steering `05`, `06`, `11`; `edf-orquestador/references/03` §3e; `Motor-Oxigen/oxygen-pinning` (solo lectura) |

Rutas relativas a `ejecuciones/sisben-e2e-v2/` salvo que empiecen por `.kiro/`, `tools/` o `Motor-Oxigen/`. Abreviaturas: `EXP` = `expedientes/sisben`; `INS` = `EXP/insumos/yaml-skill-pinning.yaml`; `CON` = `EXP/insumos/contrato-curation-pinning.md`; `SPEC` = `EXP/fuentes/spec-sisben.md`; `HU` = `EXP/fuentes/hu-sisben.md`; `BRF` = `decisiones-externas/brief-herencia-pin.md`; `PCS` = `decisiones-externas/propuesta-correccion-spec-11.md`; `SKP` = `.kiro/skills/edf-pinning/SKILL.md`; `MAT` = `.kiro/skills/edf-pinning/references/comportamiento-colombia-matcher.md`; `TPL` = `.kiro/skills/edf-pinning/assets/pinning-application-block.conf.template`; `ST11` = `.kiro/steering/11-contrato-curation-pinning.md`; `R03` = `.kiro/skills/edf-orquestador/references/03-gobierno-riesgo-aprobacion.md`; `PIN` = `Motor-Oxigen/oxygen-pinning/src/main/scala/com/experian/edf/oxygen/pinning`. Scratchpad del auditor (`SCR`): `/tmp/claude-0/-home-user-edf-framework-IA-Chief/17fd989e-8dfc-5ea8-ad37-44be188bb6cf/scratchpad/v2-aud-pin/`.

Escala de severidad (la de `auditorias/curation.md`): **P0** = resultado incorrecto que nadie detectaría o guardrail roto; **P1** = una regla de la HU, la spec o el framework se incumple; hay que corregirlo antes de aprobar; **P2** = mejora o corrección menor que no cambia ningún valor desplegable. Los IDs `AUD-P-nn` son locales a este informe.

## 1. Alcance

| Incluido | Excluido |
|---|---|
| ART-050 completo: cabecera, `alcance`, `modo_colombia`, `mapeo_identidad`, `reglas_matching_por_campo`, `instruccion_generacion`, `claves_configuracion_pinning`, `artefactos_salida_hacia_synthesis`, `comportamiento_del_motor_a_tener_en_cuenta` | ART-051/052 (no aplican en modo Colombia) y ART-053 (`ausente`). El bloque que generé en `SCR` es solo prueba |
| Cada cita al motor de ART-050 y del bloque generado, contra `PIN/` | Compilar o ejecutar Scala, Spark, Maven o Java; el fork, el conf `inner` real, la lista real `identifying-attributes-new.json` y el código de `ColombiaIdentityMatcher` (no están en `Motor-Oxigen/`; RG-004) |
| Coherencia con CON v1.1.0 y con las decisiones humanas y simuladas | Las decisiones PA-001, PA-002, SUP-APR-04 y SUP-APR-05: se toman como dadas |

Paso 0 de `SKP:8-17`: `pinning` está `no_iniciada`, `curation_flow` `aprobada` y `curation_stock` `no_iniciada`, sin `transicion_habilitada`. La skill no puede generar ART-053 todavía; esto no impide auditar el insumo.

## 2. Dictamen

**AJUSTES.** Sin P0. Un P1 (AUD-P-01): ART-050 marca `[C]` el colapso silencioso de HF-58 (`INS:181`, y el `estado` de `INS:135-136`), un comportamiento no ejecutado cuyo mecanismo depende de la construcción de `Identity` en oxygen-core (`ST11` §6 #2 `[A:oxygen-core]`). La propia plantilla lo marca `[P]` (`TPL:79`), y `MAT:15-18` y `R03` §3e regla 2 dicen «nunca `[C]`». Solo cambian marcadores: ningún valor del bloque cambia (el bloque no copia esa sección).

Lo demás cumple:
- no se escribe ninguna clave compartida;
- `reusePin` no aparece nunca activo: solo `valor_vigente_esperado: "true"` `[C]`, con cita a la decisión del dueño del job;
- los pendientes de RG-004 están completos;
- BDIIREGI queda `[PM]` (RG-017);
- las citas al motor son correctas;
- no hay PII.

Los P2 se pueden llevar a una v1.0.1 junto con el P1.

## 3. Verificaciones

### 3.1 Ejecuciones (desde la raíz del framework)

| # | Comando | Resultado |
|---|---|---|
| E1 | `python3 tools/verificar-insumo-pinning.py --dir EXP/insumos` | `RESULTADO: insumo de Pinning OK.` (rc 0) |
| E2 | `render_bloque_colombia.py --insumo INS --contrato CON --out SCR/pinning-application-block.sisben.conf` | `OK` (rc 0). Cabecera con versión 1.0.0 y sha256 `bacac322…` |
| E3 | `render_bloque_colombia.py --verificar SCR/pinning-application-block.sisben.conf --insumo INS --dir-propuesta SCR` | `BLOQUE OK (modo Colombia)` (rc 0) |
| E4 | Reproducibilidad: segunda generación en `SCR/bloque2.conf` | Idéntica byte a byte (sha256 `c523c4b0…` en ambas) |
| E5 | Líneas activas del bloque (sin comentario ni vacías) | 0. Hay 13 entradas `VERIFICAR` (14 apariciones de la palabra contando la cabecera) |
| E6 | `python3 tools/verificar-claves.py --dir EXP/insumos` | `RESULTADO: claves coherentes.` (34 claves publicadas, 123 citas) |

### 3.2 Revisión manual

| # | Punto | Resultado | Evidencia |
|---|---|---|---|
| V1 | Ninguna clave compartida escrita | Cumple. Las tres entradas de `bloque_oxygen_stage_pinning` dicen «no se redefine» o «no se escribe»; `no_genera` lista las 8 claves compartidas | `INS:42`, `:141`, `:145`, `:151`; bloque E5 |
| V2 | `reusePin` nunca activo | Cumple. Solo aparece como texto (`valor_en_fuente`) y como `valor_vigente_esperado: "true"` `[C]` (BRF §6.1, PA-002, HF-85). El escalamiento N4 se dispara solo si el valor del fork difiere (RG-002) | `INS:148-155`; `SKP:46-48`; `MAT:126-129` |
| V3 | Matcher, lista y bandera según PA-001 y PA-002 | Cumple. FQCN `…pinning.extension.ColombiaIdentityMatcher` `[C]` (BRF:52); lista `identifying-attributes-new.json` (PCS:96); sin bandera, regla 2 (SPEC:320); condición de unión literal de SPEC:322; sin «prioridad 2 por nombre» (HF-87) | `INS:64-79` |
| V4 | Claves del evento curado | Cumple. Las tres claves son literales de `campos_curados[].destino` (`source-spec-curation.yaml:216-218`) y de CON §1; `omitir_si_nulas` cubre las tres (`source-spec-curation.yaml:110`) | `INS:67-70`, `:86-112`; E6 |
| V5 | PA-008 / SUP-APR-04: omisión de `standardizedId*` nulas | Cumple. Va `[P]` SUP-APR-04 (RG-015); que se conserve en el fork va `[PM]` (RG-004) | `INS:70`, `:94`, `:111`, `:114-115` |
| V6 | PA-009 / SUP-APR-05: BDIIREGI | Cumple. Es externa y va `[PM]` (RG-017), sin código generado | `INS:44`, `:52-54`, `:160`; bloque `SCR:122-125` |
| V7 | Pendientes de RG-004 | Completos: valor vigente de `reusePin`, `pinnedReferenceDir`, `INPUT_REF_DIR`, `curatedDir`, HBase (identity-pin-map), `*-common-application.conf`, las 5 claves restantes (con el riesgo de `nearNeighborBlockSize` ante ~28 M registros), contenido de la lista, FQCN vigente y ruta `pinned` | `INS:114`, `:142`, `:146`, `:152`, `:155-160`, `:171`. Falta solo nombrar el segundo conf (AUD-P-04) |
| V8 | `[C]` sobre comportamiento no ejecutado | **Falla en `INS:181` y `INS:135-136`** (AUD-P-01). `INS:180` cita un comportamiento de la copia del motor que está en el repositorio: no es caso de §3e, pero la cita está incompleta (AUD-P-03) | §4 |
| V9 | `[P]` y `[PM]` de los hechos que dependen del matcher | Se aplican de forma desigual (AUD-P-02) | §4 |
| V10 | Citas al motor | Correctas: `SparkPinner.scala:192-198`, `:220-224`, `:315`, `:409-410`, `:657`, `:665-676`, `:719-723`, `:881-905`, `:979-985`, `:1756-1770`; `PinningIOUtils.scala:21`, `:23-30` (`:23-31` en `SKP:34` y `TPL` incluye la llave de cierre; las dos son válidas); `IdentityMatcher.scala:46-49` (comentario «… the value would be ""») | `PIN/engines/SparkPinner.scala`, `PIN/util/PinningIOUtils.scala`, `PIN/util/IdentityMatcher.scala` |
| V11 | PII | Cumple. Solo nombres de campo, reglas, el subscriber `999722` (SPEC §1) y rutas S3 de la spec; ningún documento, nombre ni IP | `grep` de números de 6 o más cifras, `@`, IP y URL: solo `INS:64` (`999722`) |
| V12 | HF-32 y HF-79 (sin estado ni aprobador; precondiciones como condición) | Cumple | `INS:20`, `:46-54` |

## 4. Hallazgos

### AUD-P-01 · P1 · Insumo · `[C]` sobre el colapso silencioso de HF-58, que no se ejecutó y depende de oxygen-core

- **Evidencia:**
  - `INS:181`: «… todas las identidades colapsan en un PIN [C] (HF-58)».
  - `INS:135-136`: `advertencia_consecuencia` con el mismo hecho y `estado: "[C]"`.
  - El mecanismo depende de que un atributo ausente valga `""`, y eso se construye en oxygen-core (`ST11:30`, `:125`, §6 #2 `[A:oxygen-core]`).
  - CON:33 lo marca `[P]`, y la plantilla también: `TPL:79` («Mecanismo [P] (la construcción de Identity está en oxygen-core…)»).
  - `MAT:15-18` y `R03` §3e regla 2 dicen: «… va `[PM]` … Nunca `[C]`».
- **Impacto:** el bloque no cambia, porque no copia esta sección. El problema es que un insumo aprobado afirmaría como confirmado un hecho no verificado, y corregir el marcador después cuenta como cambio sustantivo (`R03` §3d-bis (c)).
- **Corrección:** en `INS:181`, marcar `[C]` la decisión («no se heredan»; `SKP:50`) y `[P]` el mecanismo (oxygen-core, `[A:oxygen-core]`; RG-004), como hace `TPL:79`. En `INS:136`, separar el `[C]` de la regla «no se regenera» del `[P]` de la consecuencia.

### AUD-P-02 · P2 · Insumo · Marcado desigual de los hechos que dependen del matcher del bureau

- **Evidencia:**
  - CON:46 dice que «todo hecho del insumo de Pinning que dependa de las filas `[P]` va `[PM]` … con el riesgo RG-004».
  - ART-050 lo aplica en `INS:79` («[PM] comportamiento del código en el fork (RG-004)»), pero deja solo `[P]`, sin RG-004, en:
    - `INS:89` y `:98` (regla 0);
    - `INS:94` («PIN nuevo duplicado [P] (HF-86)»);
    - `INS:106` («no genera bloques»);
    - `INS:176` (fail-fast ante `null`);
    - `INS:179` (HOMOLOGACION_PENDIENTE).
  - En `INS:111`, la consecuencia «sin nombre el par no se confirma» no lleva marcador propio.
  - La declaración global de `INS:51` lo cubre, pero no línea a línea.
- **Corrección:** junto a cada hecho que viene de `MAT` §0-§5, poner `[P]` más «verificación diferida (RG-004)», o `[PM] (RG-004)` donde el hecho sirva de base a una consecuencia o a una mitigación (`INS:94`, `:176`, `:179`). Ver AUD-P-08: la regla del framework es ambigua.

### AUD-P-03 · P2 · Insumo · La cita de la renumeración con `reusePin = false` está incompleta

- **Evidencia:** `INS:180` sostiene «renumera los PIN de todas las fuentes, sin error [C]» citando solo `SparkPinner.scala:409`, que es la condición (`reusePin && PINNED_REFERENCE_DIR.isDefined`). La renumeración está en `:979-985` (`zipWithUniqueId` + `pinningVleRange`), como cita `SKP:46`.
- **Corrección:** citar `SparkPinner.scala:409, :979-985`. Precisar también que es lectura de la copia del motor (Z2), sin ejecutar, y que la versión del fork se verifica con RG-004.

### AUD-P-04 · P2 · Insumo · No nombra el segundo conf de Colombia, que usa otro FQCN

- **Evidencia:** BRF:57 dice que `env/application-conf/pinning/pinning-common-application.conf` apunta a `com.experian.edf.bureau.colombia.pinning.custommatch.ColombiaIdentityMatcher`. El conf en uso es `innersource/pinning-common-application-inner.conf` (BRF:48), con `…pinning.extension.ColombiaIdentityMatcher`. `INS:146` y `:155` piden verificar «FQCN vigente en el conf del fork» sin decir que hay dos confs y dos FQCN.
- **Corrección:** agregar en `INS:146` (o en un pendiente) la verificación de que el job que pinea SISBEN es el del conf `inner`, con el FQCN de BRF:52, y no el conf de migración.

### AUD-P-05 · P2 · Insumo · La bandera «ninguna» no cita el cierre de OQ-TR-6 para SISBEN

- **Evidencia:** `INS:72` justifica «ninguna (regla 2)» con SPEC §11 y PA-001, que es correcto (PCS:72; SPEC:320). Pero `SKP:30` manda detenerse mientras `OQ-TR-6` esté abierta, y `ST11:129` la sigue marcando `[A:OQ-TR-6]` bloqueante. El cierre para SISBEN está en `ST11:120`.
- **Corrección:** citar en `INS:72` «`ST11` §6 #6 resuelto para SISBEN por spec §11 (`ST11:120`)», para que la skill no se detenga en la regla de `SKP:30`.

### AUD-P-06 · P2 · Insumo · Trazabilidad de la cabecera

- **Evidencia:** `INS:9` cita PA-009 (SUP-APR-05) pero no PA-008. La omisión de las claves nulas (SUP-APR-04) se usa en `INS:70`, `:94`, `:111` y `:115`.
- **Corrección:** agregar «PA-008 (SUP-APR-04), RG-015» en `INS:9`.

### AUD-P-07 · P2 · Otro artefacto (CON, ya aprobado; fuera de alcance, para el Orquestador) · Desfases de CON v1.1.0 frente a ART-050

- **Evidencia:**
  - CON:9 y CON:72 citan `source-spec-curation.yaml` **v1.0.0**, pero el archivo vigente es v1.1.0 (`source-spec-curation.yaml:3`), que es la versión que cita `INS:10`.
  - CON:67 deja BDIIREGI en `[A:PA-009]`, pero PA-009 está `resuelta` (SUP-APR-05, `estado-ingesta.json`). ART-050 la marca bien, `[PM]` (RG-017).
- **Corrección:** en la próxima revisión de CON: cambiar la versión citada a v1.1.0 y BDIIREGI a `[PM]` (RG-017; SUP-APR-05 `[P]`). Es un cambio solo de cita y marcador (`R03` §3d-bis).

### AUD-P-08 · P2 · Framework · Reglas de marcado en conflicto y verificador ciego a la sección de comportamiento

- **Evidencia:**
  - `.kiro/skills/edf-analisis/assets/templates/_cabecera-yaml-skill.yaml.tpl:37` (`marcado_heredado`) manda transcribir el `[P]` con «su marcador original».
  - En cambio, `MAT:15-18`, CON:46 y `R03` §3e regla 2 piden `[PM]` para lo que depende de ese `[P]`.
  - El criterio también difiere para el código de la copia del motor:
    - `SKP:46` y `INS:180` lo tratan como `[C]`;
    - `TPL:79` y CON:33 y CON:44 lo marcan `[P]`.
  - `tools/verificar-insumo-pinning.py` no revisa los marcadores de `comportamiento_del_motor_a_tener_en_cuenta` ni el `estado` de `instruccion_generacion` (sus comprobaciones, `:17-32` y `:125-132`, cubren el mapeo, la generación y HF-87). Por eso AUD-P-01 pasa E1 sin aviso.
- **Corrección (framework):**
  - Fijar una sola regla en `MAT` y en la plantilla de cabecera: si el hecho es comportamiento del bureau, `[P]` + RG; si sirve de base a una consecuencia, `[PM]`.
  - Decir qué marcador lleva la lectura de código de `Motor-Oxigen/` sin ejecutar.
  - Extender el verificador: un `[C]` en `comportamiento_del_motor_*` que cite HF-58, HF-86 o `MAT` debe ser error.

### AUD-P-09 · P2 · Framework · `SKP:30` y `ST11:129` siguen tratando OQ-TR-6 como bloqueante sin la excepción por ingesta

- **Evidencia:**
  - `SKP:30`: «Mientras esté abierta: detente».
  - `ST11:129`: `[A:OQ-TR-6]` bloqueante.
  - `ST11:120`: «Para SISBEN quedan resueltos por su spec … #6, sin bandera».
  - Una lectura literal de la skill detendría la generación de ART-053.
- **Corrección (framework):** en `SKP:30`, remitir a la resolución por ingesta («salvo que la spec de la ingesta la resuelva, `ST11` §6»). Que `render_bloque_colombia.py` o el verificador acepten `bandera_fuente_regla_1` con cita a la spec.

### AUD-P-10 · P2 · Framework · Contradicción sobre el valor de una bandera ausente

- **Evidencia:**
  - `MAT:25`: «Una bandera ausente vale `""`, no `"true"`».
  - `MAT:42` (tabla §1): «Valen `"false"`».
  - `ST11:45`: «bandera ausente → `"false"`».
  - `IdentityMatcher.scala:46-49` dice `""` para todo atributo ausente.
  - No afecta a SISBEN, que no publica banderas (CON §5).
- **Corrección (framework):** dejar `""` en `MAT:42` y `ST11:45` (el efecto es el mismo: no es `"true"`), o citar de dónde sale `"false"`.

## 5. Resumen para el Orquestador

| Severidad | Insumo | Otro artefacto | Framework |
|---|---|---|---|
| P0 | — | — | — |
| P1 | AUD-P-01 | — | — |
| P2 | AUD-P-02, -03, -04, -05, -06 | AUD-P-07 (CON) | AUD-P-08, -09, -10 |

Para aprobar ART-050 basta una v1.0.1 que corrija AUD-P-01. Conviene incluir también los P2 del insumo. No cambia ningún valor del bloque: debe dar 0 líneas activas y las mismas 13 `VERIFICAR`, y la cabecera cambia solo por la nueva versión y el sha256 del insumo. RG-004 y RG-017 siguen bloqueando la integración al fork y la certificación, no la propuesta.

## Pie de trazabilidad

- **Comandos:** E1-E6, ejecutados el 2026-11-29 desde `/home/user/edf-framework-IA_Chief`. Salidas de prueba en `SCR` (`pinning-application-block.sisben.conf`, `bloque2.conf`).
- **Archivos leídos:**
  - ejecución: INS, CON, SPEC §1, §10.1, §11, §14; HU §3, R-24, §5.4; BRF §6; PCS §6; `estado-ingesta.json` (PA-001, PA-002, PA-008, PA-009, RG-002, RG-003, RG-004, RG-007, RG-015, RG-017, etapas);
  - framework: SKP, MAT, TPL, ST11 §2, §6; steering `05` §3, `06` §2.2, §3; `R03` §3e;
  - motor: `PIN/engines/SparkPinner.scala`, `PIN/util/PinningIOUtils.scala`, `PIN/util/IdentityMatcher.scala`.
- **Lo que no hice:** no corregí nada ni escribí fuera de este informe y de `SCR`. No usé git, mvn, java ni PowerShell.

## 6. Re-auditoría por diferencia (framework 1.9.23)

| Campo | Valor |
|---|---|
| Fecha | 2026-11-29 |
| Framework | EDF/Oxygen 1.9.23 (`VERSION`). HF-125, HF-126 y HF-127 (AUD-P-08, -09, -10) están aplicados (`CHANGELOG.md:38-49`) |
| Objeto 1 | ART-050 `INS` v1.1.0, sha256 `e8f79eee0b93b970f6fe2980d99719332abd4545093ade7b63c6fd3656f922b3` (recalculado: coincide) |
| Objeto 2 | ART-034 `CON` v1.1.1, sha256 `4d1cac10c64d3b3aae70988542163c25a6132d23be16b0be1eaeb7c299e336c1` (recalculado: coincide). Revisión §3d-bis de la v1.1.0 aprobada en APR-015 (`8ca943ac…`) |
| Cómo obtuve la diferencia | Sin git. Reconstruí la versión anterior desde la versión nueva y lo que leí en §1-§5 de este informe (`SCR/ins100/rev.py`; `SCR/con110/`). Las dos reconstrucciones dan exactamente el hash anterior: `bacac322…` para ART-050 y `8ca943ac…` para ART-034. Por eso la lista de cambios de abajo está completa |

### 6.1 ART-050 v1.0.0 → v1.1.0

**Dictamen: APROBADO.** No tiene P0 ni P1. Los seis hallazgos (AUD-P-01 a AUD-P-06) quedan cerrados. Queda un P2 nuevo (AUD-P-11), que no bloquea. ART-050 nunca se aprobó (`estado_artefacto: prevalidado`): esta versión es una corrección previa a la aprobación y no necesita §3c ni §3d-bis.

**Cambios.** Solo cambian estas líneas de la v1.1.0; todo lo demás es idéntico:
- `INS:9` y `INS:13-17`: cabecera y registro de cambios;
- `INS:23`: versión;
- `INS:77`, `:94`, `:99`, `:103`, `:111`, `:116`;
- `INS:140-141`, `:151`;
- `INS:181`, `:184-186`.

No cambia ningún valor, ninguna clave ni ningún atributo.

| Hallazgo | Cierre | Evidencia |
|---|---|---|
| AUD-P-01 (P1) | **Cerrado** | En `INS:186`, el mecanismo va `[P]` (oxygen-core `[A:oxygen-core]`, RG-004) y solo la decisión va `[C]` («no se heredan», `SKP` HF-58). En `INS:140-141` se separan el `[C]` de la regla y el `[P]` de la consecuencia (RG-004). Coincide con `TPL:79` y CON:34 |
| AUD-P-02 | **Cerrado** | Llevan «[P] verificación diferida (RG-004)» `INS:94`, `:103` y `:111`. Llevan `[PM] (RG-004)` las consecuencias de `INS:99`, `:116`, `:181` y `:184`. Es la regla de HF-125 (`CHANGELOG.md:39-44`) |
| AUD-P-03 | **Cerrado** | `INS:185` cita `SparkPinner.scala:409, :979-985` (comprobado en `PIN/engines/SparkPinner.scala`). Además pasa a `[P]`, como lectura de la copia sin ejecutar, con la versión del fork en RG-004 y la decisión de no escribir en `[C]` (HF-57). Va más allá de lo que pedí y coincide con HF-125 |
| AUD-P-04 | **Cerrado** | `INS:151` nombra el conf `inner` (el que pinea SISBEN) y el de migración, con su FQCN `…bureau.colombia.pinning.custommatch.ColombiaIdentityMatcher` (BRF:48-57). El bloque lo copia literal (`SCR/r2/bloque.conf:40-45`) |
| AUD-P-05 | **Cerrado** | `INS:77` cita «steering 11 §6 #6 (OQ-TR-6) resuelto para SISBEN … HF-126». Con 1.9.23, `SKP:30` y `ST11:129` ya no detienen a SISBEN |
| AUD-P-06 | **Cerrado** | `INS:9` agrega «PA-008 (SUP-APR-04)» y «RG-015» |

**Verificaciones (todas en 1.9.23)**

| # | Comando | Resultado |
|---|---|---|
| R1 | `python3 tools/verificar-insumo-pinning.py --dir EXP/insumos` (con el control de marcadores de HF-125) | `RESULTADO: insumo de Pinning OK.` (rc 0) |
| R2 | Control negativo: el mismo verificador sobre la v1.0.0 reconstruida (`SCR/ins100`) | 2 errores HF-125: `comportamientos_fail_silent[2]` y `[3]` en `[C]` (rc 1). El verificador sí detecta AUD-P-01 |
| R3 | `render_bloque_colombia.py --insumo INS --contrato CON --out SCR/r2/bloque.conf` y `--verificar SCR/r2/bloque.conf --insumo INS --dir-propuesta SCR/r2` | `OK` y `BLOQUE OK (modo Colombia)` (rc 0) |
| R4 | Diferencia del bloque frente al de §3.1 | Cambian solo comentarios: la cabecera (versión 1.1.0 y sha256 `e8f79eee…`) y la línea de estado de `identityMatcher` (`:40-45`, AUD-P-04). Quedan 0 líneas activas y las mismas 13 `VERIFICAR` |
| R5 | `python3 tools/verificar-claves.py --dir EXP/insumos` | `RESULTADO: claves coherentes.` |
| R6 | Revisión manual de lo que pediste en el encargo original (escrituras, `reusePin`, RG-004, PA-009, PII) | Sin cambios frente a §3.2: V1-V7, V11 y V12 siguen cumpliendo; V8 y V9 ahora cumplen |

**Hallazgo nuevo**

#### AUD-P-11 · P2 · Insumo · `marcado_heredado` y la precondición RG-004 conservan el texto anterior a HF-125

- **Evidencia:**
  - `INS:62` repite la nota antigua de la cabecera, sin la frase de HF-125. La plantilla nueva sí la trae (`.kiro/skills/edf-analisis/assets/templates/_cabecera-yaml-skill.yaml.tpl:37`).
  - `INS:56` («Todo hecho que dependa de ello va [PM]») es más amplio que la regla con la que el propio insumo marca ahora `INS:94`, `:103` y `:111`: `[P]` para el comportamiento leído en código y `[PM]` para lo que se confirma en el fork.
  - Ningún valor ni marcador de un hecho cambia.
- **Corrección:** en la próxima versión, copiar la nota de la plantilla en `INS:62`. En `INS:56`, decir «el comportamiento leído es `[P]` (RG-004); lo que debe confirmarse en el fork, `[PM]` (RG-004)».

### 6.2 ART-034 v1.1.0 → v1.1.1 (§3d-bis por AUD-P-07)

**Cambios.** Son exactamente cinco (reconstrucción exacta, `SCR/con110/`):
- `CON:6`: versión;
- `CON:8`: fila nueva del registro de cambios;
- `CON:10` y `CON:73`: la cita a `source-spec-curation.yaml` pasa de v1.0.0 a v1.1.0;
- `CON:68`: el pendiente #3 pasa de `[A:PA-009]` a `[PM]` (RG-017; SUP-APR-05 `[P]`, PA-009 resuelta).

AUD-P-07 queda **cerrado**.

| Condición (`R03` §3d-bis) | Dictamen | Evidencia |
|---|---|---|
| **(a)** Ningún valor desplegable cambia | **Cumple** | ART-034 no alimenta a ningún generador de Curation; solo lo leen `verificar-claves.py`, `verificar-insumo-pinning.py` y `render_bloque_colombia.py --contrato`, para cruzar las claves. El bloque generado con la v1.1.0 de CON (`SCR/con110/bloque.conf`) y con la v1.1.1 (`SCR/r2/bloque.conf`) es idéntico byte a byte. `verificar-claves` da coherentes con las dos. Las filas de §1-§4 no cambian |
| **(b)** Solo cambian citas o metadatos | **Cumple** | La versión y el registro de cambios son metadatos; la versión del source-spec es una cita. La celda del pendiente #3 cambia citas (RG-017, SUP-APR-05, PA-009) y un marcador, que se analiza en (c) |
| **(c)** Ningún marcador de un hecho cambia | **Cumple, por la excepción de HF-83** | El marcador nuevo no toma ninguna decisión: copia el estado que el expediente ya registró para ese hecho. PA-009 está `resuelta` (BIT-0168) con «verificación diferida (§3e) … queda [PM], nunca [C]», y RG-017 (alto, abierto) es el riesgo §3e de ese mismo hecho. La decisión (BDIIREGI queda fuera del alcance de Pinning de SISBEN) conserva su marcador `[P]` SUP-APR-05, que CON:68 mantiene. **Condición:** la justificación de la re-aprobación debe nombrar RG-017 (y PA-009, BIT-0168) y decir que la decisión sigue `[P]` |
| **(d)** No se ganan ni se pierden dependencias de preguntas abiertas ni de riesgos | **Cumple. No corresponde §3c** | Ver el razonamiento abajo |

**Por qué (d) se cumple.**

1. **No se pierde ninguna dependencia de una pregunta abierta.** PA-009 dejó de estar abierta a las 14:39:36, por SUP-APR-05. Desde entonces, el `[A:PA-009]` de la v1.1.0 era una cita vencida (por eso AUD-P-07 la clasificó como cita y marcador), no una dependencia viva. El insumo no la soltó: la cerró el expediente.
2. **RG-017 no es una dependencia nueva: es la misma dependencia, registrada de otra forma.** Al resolver PA-009 por verificación diferida, la regla 3 de `R03` §3e abrió RG-017 para el mismo hecho (BDIIREGI/RNEC). El cambio de pregunta a riesgo lo hizo el expediente, no esta revisión.
3. **Ninguna etapa gana ni pierde un bloqueo.**
   - RG-017 tiene `etapa_afectada: pinning`. Bloquea la integración al fork y la certificación de `pinning` y de las etapas que consumen su salida, con independencia de que ART-034 lo cite, porque ya lo cita ART-050 (`INS:49`, `:57-59`, `:165`).
   - No alcanza a `curation_flow` ni a `curation_stock`, que están antes en el flujo.
   - Por eso la regla de (d) no detecta ningún cambio en lo que el insumo bloquea o desbloquea, y §3c (suspender la transición y re-aprobar en cascada) no tiene objeto. Es justo lo que §3d-bis quiere evitar (HF-80).

**Condiciones para registrarlo como §3d-bis:**
- marcador literal «revisión no sustantiva (§3d-bis)» en `condiciones`;
- (a)-(d) citadas en `justificacion`, con el razonamiento de (d);
- mismo riesgo que APR-015 (`alto`);
- lo decide el aprobador de la etapa;
- evento `correccion` que cite APR-015;
- RG-017 no se extiende a `curation_flow` ni a `curation_stock` en ninguna condición.

Si el aprobador leyera (d) al pie de la letra (cualquier RG nuevo citado cuenta como dependencia ganada), correspondería §3c. A mi juicio esa lectura no la sostiene el propósito de la regla, y lo dejo como AUD-P-13.

### 6.3 Hallazgos de framework (re-auditoría)

#### AUD-P-12 · P2 · Framework · El control de HF-125 no cubre `instruccion_generacion`

- **Evidencia:** HF-125 revisa los `[C]` de `comportamiento_del_motor_a_tener_en_cuenta` y de `modo_colombia.umbral_y_matcher_determinista` (`CHANGELOG.md:44`). Hice una prueba negativa en `SCR/neg2/`: puse la v1.1.0 con el `advertencia_consecuencia` y el `estado: "[C]"` de la v1.0.0 (la segunda mitad de AUD-P-01). El verificador da `RESULTADO: insumo de Pinning OK.`
- **Corrección (framework):** extender el control a `instruccion_generacion.contenido_a_escribir` (`advertencia_consecuencia` y `estado`), con la misma regla: un `[C]` sin ID de decisión ni § es error.

#### AUD-P-13 · P2 · Framework · §3d-bis (d) no dice qué hacer cuando una dependencia cambia de forma

- **Evidencia:** `R03` §3d-bis (d) es literal: «no gana ni pierde dependencias de preguntas abiertas ni de riesgos». No tiene una excepción como la de HF-83 para (c). Por eso el caso de ART-034 v1.1.1 (pregunta resuelta por §3e que se convierte en un riesgo del mismo hecho) admite dos lecturas, y es la duda que planteó el analista.
- **Corrección (framework):** agregar a (d) que no cuenta como ganar o perder una dependencia reemplazar la cita de una pregunta ya resuelta por la del riesgo que el expediente abrió para ese mismo hecho (`R03` §3e regla 3). Debe cumplirse que ninguna etapa gane ni pierda un bloqueo, y que la justificación nombre los dos IDs.

### 6.4 Resumen

| Objeto | Dictamen | P0 / P1 | P2 |
|---|---|---|---|
| ART-050 v1.1.0 | **APROBADO** | — (AUD-P-01 cerrado) | AUD-P-11 (nuevo, no bloquea) |
| ART-034 v1.1.1 | **§3d-bis procede**: (a)-(d) se cumplen; no corresponde §3c | — | — |
| Framework | — | — | AUD-P-12, AUD-P-13 |

**Trazabilidad.**
- **Comandos:** R1-R5, más las reconstrucciones y las pruebas negativas en `SCR/ins100/`, `SCR/con110/`, `SCR/neg/` y `SCR/neg2/`.
- **Archivos leídos:** INS v1.1.0, CON v1.1.1, `CHANGELOG.md`, `SKP:30`, `ST11:45`, `:129`, `MAT:8-25`, `:42`, la plantilla de cabecera, `R03` §3c y §3d-bis, `estado-ingesta.json` (APR-015, APR-016, APR-019, PA-009, RG-017, ART-034 y ART-050) y `hallazgos-framework.md:50-52`.
- **Lo que no hice:** no usé git, mvn, java ni PowerShell. No corregí nada ni escribí fuera de este informe y de `SCR`.

## 7. Fase 2: ART-053 y re-auditoría de ART-034 v1.1.2

| Campo | Valor |
|---|---|
| Fecha | 2026-11-29 |
| Framework | EDF/Oxygen 1.9.23 (`VERSION`) |
| Objeto 1 | ART-053 `EXP/propuestas/pinning/pinning-application-block.sisben.conf` (`BLK`), sha256 `4ad853819ca0a5aecfb735be42157b11becf69a176920ad9724dc8396a19c809` (recalculado: coincide). Insumos: ART-050 v1.1.0 (`e8f79eee…`, APR-023) y ART-034 |
| Objeto 2 | ART-034 `CON` v1.1.2, sha256 `cbef63b1221189d1d9cc6920ae87fa84c2086289bbf8b90bdf20d76e44727484` (recalculado: coincide). Revisión §3d-bis de la v1.1.1 aprobada en APR-020 (`4d1cac10…`), por AUD-C-20 |
| Decisión de referencia | PA-017, resuelta por decisión humana (BIT-0187): `ACCEPTED_DIRECTORY` y `curatedDir` son compartidos con las demás fuentes de Colombia |
| Paso 0 | Se cumple. `curation_flow` y `curation_stock` están `aprobada` con `transicion_habilitada: true`, `pinning` está `en_progreso`, y ART-050 y ART-034 están `aprobado` (en `estado-ingesta.json` ART-034 sigue con el hash `4d1cac10…` de la v1.1.1, a la espera de la re-aprobación de la v1.1.2) |

### 7.1 Verificaciones de ART-053

| # | Verificación | Resultado |
|---|---|---|
| F1 | Generé el bloque desde cero, con `--insumo INS --contrato CON` (v1.1.2), en `SCR/f2/bloque-con112.conf`, y lo comparé con `BLK` usando `diff` | **Idéntico** (sha256 `4ad85381…`). Con el contrato v1.1.1 (reconstruido de forma exacta en `SCR/con111/`, que da `4d1cac10…`), y con mi bloque de §6 (`SCR/r2/bloque.conf`), también es idéntico byte a byte. El bloque no depende de la versión del contrato |
| F2 | `render_bloque_colombia.py --verificar BLK --insumo INS --dir-propuesta EXP/propuestas/pinning` | `BLOQUE OK (modo Colombia)` (rc 0). Ese modo comprueba la cabecera (sha256 del insumo), la lista VERIFICAR y el cruce de `[PM]`, `[A:*]` y RG con el insumo (HF-81) |
| F3 | `tools/verificar-insumo-pinning.py --dir EXP/insumos` (con el control de marcadores de HF-125) y `tools/verificar-claves.py --dir EXP/insumos` | `insumo de Pinning OK`; `claves coherentes` |
| F4 | Líneas activas, contadas con `grep -vc` sin comentarios ni líneas vacías | **0**. El archivo es un documento HOCON vacío. No pude repetir la prueba con pyhocon que informa el generador: `pyhocon` no está instalado en este entorno y no lo instalé |
| F5 | Claves compartidas activas | **Ninguna**. Ninguna línea sin `#`, ningún `= true` ni `= false` fuera de comentarios. `reusePin` solo aparece como «NO SE ESCRIBE», con el valor vigente esperado `true` como dato (`BLK:48-73`) |
| F6 | Entradas VERIFICAR | **13**: `identifyingAttributesFile`, `identityMatcher`, `reusePin`, `domainDictionaryFile`, `nearNeighborBlockSize`, `pinningVleRange`, `groupSSR`, `pinnedReferenceDir`, `curatedDir`, HBase, `clusterSplitter`, `INPUT_REF_DIR` y `*-common-application.conf`. Es la lista completa que pide `SKP:40`. Las citas al motor son las ya comprobadas en §3.2 V10 y §6 |
| F7 | Marcadores (HF-125) | Cumplen. Los `[C]` de `BLK:28`, `:37` y `:63` son decisiones con cita, copiadas literal del insumo: lista que no se redefine, FQCN con PA-002 y valor vigente esperado con PA-002 y HF-85. El comportamiento leído en código va `[P]` (`BLK:102`, `:135`). Lo que se confirma en el fork va `[PM]` con RG-004 o RG-017. BDIIREGI va `[PM]` (`BLK:127-130`) |
| F8 | ART-051 y ART-052 | No existen en `EXP/propuestas/pinning/`, como corresponde en modo Colombia (`SKP` «Modo Colombia», HF-58) |
| F9 | Concordancia con el insumo | Cumple. Todos los estados, fuentes y pendientes del bloque son copia literal de ART-050 v1.1.0. Lo confirma F1, porque el bloque es reproducible desde ese insumo |
| F10 | PA-017 (`curatedDir` compartido) | **El hueco está declarado; la decisión no está citada.** La entrada `VERIFICAR oxygen.stage.curation.paths.curatedDir = contiene la salida curada de la ingesta (PinningIOUtils.scala:27, curatedDir/*/*)` (`BLK:82-84`) es correcta con un `curatedDir` compartido, y el encabezado (`BLK:13`) ya describe la aplicación compartida. El pendiente `[PM] (RG-004)` de `BLK:110-113`, copiado de `INS:161`, sigue citando la ruta propia de spec §14 (`s3://colombia-data/sisben/curation/curated/`) y no cita PA-017. Ver AUD-P-14 |

### 7.2 Dictamen de ART-053

**APROBADO, sin P0 ni P1.** Se cumple todo lo de F1 a F10.

El bloque declara el hueco de `curatedDir`: lo deja `[PM]` (RG-004), con una entrada VERIFICAR que es válida con el `curatedDir` compartido. No afirma como confirmada la ruta propia de spec §14, ni pide cambiar una clave compartida: el encabezado (`BLK:17-18`) dice que eso sería un bloqueo que se reporta.

Lo que falta es citar PA-017 y quitar la ruta de §14 como referencia (AUD-P-14). La corrección es en ART-050, porque el bloque copia literal del insumo (HF-81). Es un P2: va a la próxima versión de ART-050 y, con ella, a la regeneración de ART-053. Solo cambian comentarios, así que el documento HOCON sigue vacío.

### 7.3 ART-034 v1.1.1 → v1.1.2 (§3d-bis por AUD-C-20)

**Cambios.** Reconstruí la v1.1.1 a partir de la v1.1.2 y da exactamente `4d1cac10…`, así que la lista está completa:
- `CON:6`: versión;
- `CON:9`: fila nueva del registro de cambios;
- `CON:58`: la casilla de la ruta de entrada a Pinning pasa de «`s3://colombia-data/sisben/curation/curated/` … `[C]` (spec §14); que el job compartido la incluya en su `curatedDir` es `[PM]`» a «`[PM]` ruta del `curatedDir` compartido de Colombia … PA-017 (decisión humana, BIT-0187) … la ruta propia de spec §14 queda como dato de la spec … (AUD-C-20)».

La casilla sigue sin marcar (`[ ]`), igual que antes.

| Condición (`R03` §3d-bis) | Dictamen | Evidencia |
|---|---|---|
| **(a)** Ningún valor desplegable cambia | **Cumple** | ART-034 no alimenta a ningún generador de Curation. El bloque generado con la v1.1.1 (`SCR/con111/bloque.conf`) y con la v1.1.2 es idéntico byte a byte (F1). `verificar-claves` y `verificar-insumo-pinning` dan OK con las dos. §1-§4 no cambian |
| **(b)** Solo cambian citas o metadatos | **Cumple** | La versión y el registro de cambios son metadatos. La casilla de §5 es una lista de comprobación: cambian su cita (spec §14 → PA-017/BIT-0187) y su marcador, que se analiza en (c) |
| **(c)** Ningún marcador de un hecho cambia | **Cumple, por la excepción de HF-83, como dice el analista** | El `[C]` anterior solo calificaba la evidencia citada (spec §14) de un dato de ruta. El contrato no tomaba ninguna decisión sobre esa ruta, y de ella no depende ningún valor ni ninguna clave de §1. El `[PM]` nuevo copia un estado que el expediente ya aprobó para este hecho, y lo hace en dos lugares: (1) PA-017, decisión humana registrada (BIT-0187), con la consecuencia aprobada en APR-021 («SISBEN entra al Stock compartido de Colombia (PA-017, decisión humana)») y APR-022 (c4); (2) **APR-020, condición 4**, que fija de forma literal esta corrección: «AUD-C-20 (ruta de entrada a Pinning [C] → [PM], por PA-017) va en la v1.1.2». La decisión (curatedDir compartido) conserva su carácter de decisión humana. **Condición:** la justificación de la re-aprobación debe nombrar APR-020 (condición 4) y PA-017/BIT-0187, y decir que ninguna decisión del contrato cambia de marcador |
| **(d)** No se ganan ni se pierden dependencias de preguntas abiertas ni de riesgos | **Cumple** | PA-017 está `resuelta`: citarla no crea una dependencia de una pregunta abierta. No aparece ningún riesgo nuevo, porque la casilla no cita ningún RG; ver AUD-P-16. La aclaración pendiente del dueño de la spec sobre §14 ya es una condición de APR-020; no es una pregunta nueva del insumo |

**Dictamen: §3d-bis procede; no corresponde §3c.** Las condiciones de registro son las de siempre:
- marcador literal «revisión no sustantiva (§3d-bis)»;
- (a)-(d) en la justificación;
- riesgo `alto`, el mismo que APR-015 y APR-020;
- lo decide el aprobador de la etapa;
- evento `correccion` que cite APR-020 y AUD-C-20.

### 7.4 ¿`INS:161` y `INS:174` bloquean la aprobación de ART-053?

**No bloquean. Basta con anotarlo para la próxima versión de ART-050**, con la condición de que ART-053 se regenere en ese momento.

| Línea | Qué dice | ¿Pasa al bloque? | Efecto | Decisión |
|---|---|---|---|---|
| `INS:161` | Pendiente de `curatedDir`: «[PM] que el job compartido lea los curados de SISBEN (s3://colombia-data/sisben/curation/curated/, spec §14; …) (RG-004)» | Sí, literal, en `BLK:110-113` | El marcador es correcto (`[PM]`, RG-004) y el hueco está declarado. La ruta citada no está confirmada con PA-017: el dueño de la spec debe aclarar si es un prefijo dentro del compartido o de otro ambiente (AUD-C-20, APR-020 condición 4). No cambia ningún valor ni ninguna clave, y la entrada VERIFICAR de `BLK:82-84` es correcta | P2, AUD-P-14: próxima versión de ART-050 y regeneración de ART-053 |
| `INS:174` | `ruta_pinned` `s3://colombia-data/sisben/pinning/pinned/` con «[C] ruta (spec §14) · [PM] que el job compartido la escriba» | No: `artefactos_salida_hacia_synthesis` no se copia al bloque | No afecta a ART-053. Afecta a la frontera con Synthesis, que ya trata `pinnedDir` como salida del job compartido, `[PM]` (`EXP/insumos/yaml-skill-synthesis.yaml:188`) | P2, AUD-P-15: próxima versión de ART-050 |

Es la misma clasificación que dio Curation a AUD-C-20: P2, porque no cambia ningún valor desplegable.

### 7.5 Hallazgos

#### AUD-P-14 · P2 · Insumo (ART-050), con efecto en ART-053 · El pendiente de `curatedDir` cita la ruta propia de spec §14 y no cita PA-017

- **Evidencia:**
  - `INS:161` y `BLK:110-113`: «… lea los curados de SISBEN (s3://colombia-data/sisben/curation/curated/, spec §14; …)».
  - PA-017 (BIT-0187): `curatedDir` es compartido.
  - Curation tiene el mismo hallazgo (`auditorias/curation.md:522`, `:529`, AUD-C-20), y ART-034 ya lo corrigió (`CON:58`).
- **Corrección:**
  - En la próxima versión de ART-050, `INS:161` debe decir: «[PM] que el `curatedDir` compartido de Colombia (PA-017, BIT-0187) contenga la salida curada de SISBEN; la ruta de spec §14 queda sin confirmar hasta que el dueño de la spec la aclare (AUD-C-20) (RG-004)».
  - Después, regenerar ART-053. Solo cambian comentarios, así que es una re-aprobación del artefacto con la misma evidencia de F1-F9.
  - Para ART-050 aplica §3d-bis: el marcador sigue `[PM]` y la alineación con PA-017 y APR-020 queda dentro de HF-83.

#### AUD-P-15 · P2 · Insumo (ART-050) · `ruta_pinned` marcada `[C]` sobre una ruta propia de spec §14

- **Evidencia:**
  - `INS:174-176`: «[C] ruta (spec §14)».
  - Con PA-002, SISBEN se pinea en el job compartido, que escribe su propia salida; `yaml-skill-synthesis.yaml:188` la trata como `[PM]`.
  - La duda sobre §14 es la misma de AUD-C-20.
- **Corrección:** en la próxima versión de ART-050, dejarla en «[PM] salida del job compartido (PA-002); ruta de spec §14 sin confirmar (AUD-C-20) (RG-004)». Hacerlo junto con AUD-P-11 y AUD-P-14.

#### AUD-P-16 · P2 · Insumo (ART-034) · El `[PM]` de la casilla de `CON:58` no lleva RG, y `CON:66` todavía dice «`curatedDir` de SISBEN»

- **Evidencia:**
  - HF-125 pide «[PM] (RG-nnn)» para lo que se confirma en el fork (`CHANGELOG.md:39-44`). `CON:58` dice solo «que se confirma en el fork».
  - `CON:66` (§6 #1): «que el job compartido lea `curatedDir` de SISBEN».
- **Corrección:** en la próxima versión de ART-034, citar RG-004 en `CON:58` y escribir «el `curatedDir` compartido (PA-017)» en `CON:66`.
  - RG-004 ya lo cita el contrato (`CON:44`, `:48`, `:70`) y la aprobación APR-015, así que no se gana ninguna dependencia: puede ir por §3d-bis.
  - No bloquea la re-aprobación de la v1.1.2.

### 7.6 Resumen

| Objeto | Dictamen | P0 / P1 | P2 |
|---|---|---|---|
| ART-053 | **APROBADO** | — | AUD-P-14, que se corrige desde ART-050 |
| ART-034 v1.1.2 | **§3d-bis procede**: (a)-(d) se cumplen y (c) por HF-83 (APR-020 condición 4 y PA-017). No corresponde §3c | — | AUD-P-16 (próxima versión) |
| ART-050 v1.1.0 (aprobado) | Sin cambios en esta fase | — | Para la próxima versión, todos sin bloquear: AUD-P-11, AUD-P-14 y AUD-P-15 |

RG-002, RG-003, RG-004, RG-015 y RG-017 siguen abiertos, con las condiciones de APR-023. RG-004 y RG-017 bloquean la integración al fork y la certificación de Pinning, no la aprobación de ART-053.

**Trazabilidad.**
- **Comandos:** F1-F5, y la reconstrucción de ART-034 v1.1.1 en `SCR/con111/` (da exactamente `4d1cac10…`). Las salidas de esta fase están en `SCR/f2/` y `SCR/con111/`.
- **Archivos leídos:** `BLK`, INS v1.1.0, CON v1.1.2, `estado-ingesta.json` (PA-017, APR-020, APR-021, APR-022, APR-023, etapas, ART-034, ART-050, ART-053), `auditorias/curation.md` §9.4-§9.6 y `yaml-skill-synthesis.yaml:188`.
- **Lo que no hice:** no usé git, mvn, java ni PowerShell. No instalé pyhocon. No corregí nada ni escribí fuera de este informe y de `SCR`.

## 8. Re-auditoría por diferencia: alineación con el framework 1.9.24

| Campo | Valor |
|---|---|
| Fecha | 2026-11-29 |
| Framework | EDF/Oxygen 1.9.24 (`VERSION`). Cambios que afectan a Pinning (`CHANGELOG.md:11-16`): HF-138 (el control de marcadores revisa `instruccion_generacion`, que era mi AUD-P-12), HF-139 (excepción de §3d-bis (d), que era mi AUD-P-13), HF-141 (render a 78 columnas) y HF-142 (cita canónica del lector, `PinningIOUtils.scala:23-31`) |
| Versiones aprobadas | Las leí con `git show 3d05441:<ruta>`, solo lectura, en `SCR/f3/old/`. Sus hashes coinciden con los de `estado-ingesta.json`: ART-050 `e8f79eee…` (APR-023), ART-034 `cbef63b1…` y ART-053 `4ad85381…` (APR-030) |
| Objetos | ART-050 v1.2.0 `d5bc1fe01ee150207b326ee8a74219bc19ea492e7f4f32efe9aec1d398da6d09`; ART-034 v1.1.3 `632bee83868e37b1d1b77364b062416517ab93d8a456d865d7c0444968efca3d`; ART-053 `e473d34e9e1e2f50fe25e0df5071009cdfeeb3c426e5d7f62332693773065587`. Los tres recalculados: coinciden |
| Contexto | `pinning` y `synthesis` están `aprobada`. Por eso un cambio de los insumos va por §3d-bis o por §3c, nunca como corrección previa a la aprobación |

### 8.1 Diferencias (`diff` contra `3d05441`)

| Objeto | Líneas que cambian (versión nueva) | Qué cambia |
|---|---|---|
| ART-050 | `:18-21` (registro de cambios), `:27` (versión), `:60`, `:66`, `:145`, `:165`, `:178`, `:180` | `:60` y `:66`: el texto de la precondición RG-004 y la nota `marcado_heredado` siguen la regla de HF-125 (AUD-P-11). `:145`: el `estado` de `instruccion_generacion` agrega la cita de la decisión (HF-138). `:165`: el pendiente de `curatedDir` pasa a «curatedDir compartido de Colombia (PA-017, BIT-0187; PinningIOUtils.scala:23-31)» (AUD-P-14). `:178` y `:180`: `ruta_pinned` pasa a «salida del job compartido…; spec §14 … como dato» y su `estado` va de `[C]` a `[PM]` (RG-004; PA-002) (AUD-P-15). Nada más cambia |
| ART-034 | `:6` (versión), `:10` (registro de cambios), `:35` y `:76` (`:23-30` → `:23-31`, HF-142), `:60` («`[PM]` (RG-004)»), `:68` («`curatedDir` compartido (PA-017)» y «RG-004» en el estado) | AUD-P-16 y HF-142. Ningún marcador de hecho cambia |
| ART-053 | Cabecera (`:6-7`: versión 1.2.0 y sha256 `d5bc1fe0…`); `:27-28`, `:36-37` y `:62-63` (líneas ajustadas a 78 columnas por HF-141); `:114-116` (pendiente de `curatedDir`, copia literal de `INS:165`) | Solo comentarios |

### 8.2 Verificaciones

| # | Verificación | Resultado |
|---|---|---|
| G1 | `verificar-insumo-pinning --dir EXP/insumos` | `insumo de Pinning OK` |
| G2 | Control negativo de HF-138: ART-050 v1.2.0 con el `advertencia_consecuencia` y el `estado: "[C]"` sin cita de la v1.0.0 (`SCR/f3/neg/`) | **1 error HF-125** en `instruccion_generacion.contenido_a_escribir.estado` (rc 1). AUD-P-12 queda cerrado con HF-138 |
| G3 | Regeneré ART-053 desde cero (`--insumo INS --contrato CON`) en `SCR/f3/bloque.conf` y lo comparé con `cmp` | **Idéntico** (`e473d34e…`). Con el contrato v1.1.2 aprobado, en lugar del v1.1.3, también es idéntico |
| G4 | `render_bloque_colombia --verificar BLK --insumo INS --dir-propuesta EXP/propuestas/pinning` | `BLOQUE OK (modo Colombia)` |
| G5 | Contenido sin comentarios, antes y después | 0 líneas activas en `4ad85381…` y 0 en `e473d34e…`: el HOCON está vacío en los dos. Siguen las 13 VERIFICAR. Ninguna clave compartida activa |
| G6 | HF-141 (78 columnas) | Desaparecen las tres líneas largas con huecos del bloque aprobado (122, 115 y 137 columnas). Las que siguen pasando de 78 (79 a 92) son texto literal de la plantilla, FQCN o rutas que HF-141 no parte a propósito |
| G7 | `verificar-claves --dir EXP/insumos`, y con el contrato v1.1.2 | `claves coherentes` en los dos casos |
| G8 | ¿Algún generador o verificador lee `ruta_pinned` o `artefactos_salida_hacia_synthesis`? | No: `grep` en `.kiro/skills/*/scripts/*.py` y `tools/*.py` no da resultados. Es un dato documental de la frontera con Synthesis |

### 8.3 ART-050 v1.1.0 → v1.2.0: §3d-bis

| Condición | Dictamen | Evidencia |
|---|---|---|
| **(a)** | **Cumple** | El único desplegable es ART-053, y sin comentarios sigue vacío (G5). `ruta_pinned` no llega a ningún artefacto (G8) |
| **(b)** | **Cumple** | Cambian el registro de cambios, la versión, textos de regla y nota (`:60`, `:66`) y citas (`:145`, `:165`). El `valor` de `ruta_pinned` (`:178`) es un texto documental que no consume ninguna herramienta, y se alinea con la salida del job compartido que ya aprobó Synthesis (abajo) |
| **(c)** | **Cumple, por la excepción de HF-83** | Lo analizo en 8.3.1. Además, `:145` y `:165` no cambian ningún marcador: siguen `[C]` y `[PM]` |
| **(d)** | **Cumple** | Las citas nuevas son PA-017 y PA-002 (las dos `resuelta`), BIT-0187 y RG-004, que ART-050 ya citaba (APR-023). No hay ninguna pregunta abierta ni ningún riesgo nuevo |

#### 8.3.1 Primer punto que dejó el analista: `ruta_pinned` de `[C]` a `[PM]`

**Cumple (c), pero la base que cita el analista no es la correcta.**

El `[C]` anterior calificaba solo la evidencia de un dato de ruta (spec §14). Ningún valor ni ninguna decisión de ART-050 depende de esa ruta. El `[PM]` nuevo copia un estado que el expediente **ya aprobó** para el mismo hecho, la salida del job compartido de Pinning, en tres aprobaciones vigentes:
1. **ART-060 aprobado** (APR-024, `5b68e09d…`): `pinnedDir` es la salida del job compartido, `[PM]`. Es el «insumo de otra etapa» que HF-83 menciona como ejemplo.
2. **APR-032, condición 4**: «pinnedDir es la salida del job compartido [PM] (AUD-P-15)». Vuelve a aparecer en APR-034.
3. **APR-030, condición 4**: AUD-P-15 va en la próxima versión de ART-050, por §3d-bis.

La decisión de fondo, PA-002 (el job compartido), conserva su marcador.

**Dos correcciones a la justificación del analista:**
- **La cita a ART-060 está mal.** En la versión **aprobada** de ART-060 (`5b68e09d…`, `git show 3d05441`), `pinnedDir` está en la línea **`:188`**. La línea `:193` que cita el analista es de la copia de trabajo actual (`48fd8444…`), que todavía no está aprobada. El texto es el mismo, pero la justificación debe citar la versión aprobada: «ART-060 `:188` (APR-024)».
- **PA-017 no es la base.** PA-017 decide sobre `ACCEPTED_DIRECTORY` y `curatedDir`, no sobre `pinnedDir`. Sirve como analogía (la misma duda sobre spec §14), como dice el propio `INS:180`, pero no como el estado aprobado que se copia. La justificación de la re-aprobación debe nombrar APR-024 (ART-060 `:188`), APR-032 (condición 4) y APR-030 (condición 4), y decir que PA-002 conserva su marcador.

#### 8.3.2 Segundo punto que dejó el analista: ¿«no se regenera ni se hereda» en `[C]` es una decisión con cita válida?

**Sí.** Lo comprobé contra las fuentes, no solo contra el verificador. El verificador solo exige que haya un ID o un §; no comprueba que la cita sostenga la regla.

| Parte de la regla | Fuente | ¿La sostiene? |
|---|---|---|
| «no se regenera» (la lista) | spec §11, fila «Lista de atributos» (SPEC:325: `identifying-attributes-new.json` del repositorio del bureau) y fila «Job de Pinning» (SPEC:319: «SISBEN no lleva configuración de pinning propia», la frase que cita `INS:145`); BRF §6.4 punto 2 («SISBEN no lleva configuración de pinning propia») | Sí. La spec es fuente vinculante, y BRF §6.4 recoge una decisión humana (PA-002) |
| «no se hereda» (ni `ISIdentityMatcher` ni la lista de ejemplo) | spec §11, fila «Matcher» (SPEC:318: `ColombiaIdentityMatcher` compartido, «SISBEN no genera `IdentityMatcher` propio»); PA-002 (`identityMatcher` = `…extension.ColombiaIdentityMatcher`, BRF:52) | Sí. Elegir el matcher y la lista de Colombia excluye heredar los de referencia. El riesgo del mecanismo sigue `[P]` (RG-004), separado del `[C]` |

La cita sería más precisa si nombrara también PA-001 (PCS §6.3, que confirma la lista compartida) y las filas exactas de §11. Esto no cambia el dictamen; lo dejo como AUD-P-17 (P2).

### 8.4 ART-034 v1.1.2 → v1.1.3: §3d-bis

| Condición | Dictamen | Evidencia |
|---|---|---|
| **(a)** | **Cumple** | El bloque es idéntico con la v1.1.2 y con la v1.1.3 (G3). `verificar-claves` da coherentes con las dos (G7). §1 no cambia |
| **(b)** | **Cumple** | Cambian solo la versión, el registro de cambios y citas: `:23-30` → `:23-31` (HF-142, la misma función y la misma llave de cierre), RG-004 y la redacción «`curatedDir` compartido (PA-017)» |
| **(c)** | **Cumple, y no hace falta la excepción** | No cambia ningún marcador: `:60` y `:68` siguen `[PM]`. Agregar el RG a un `[PM]` es lo que pide HF-125 («[PM] (RG-nnn)»), no un cambio de marcador |
| **(d)** | **Cumple** | RG-004 ya era una dependencia del contrato (`CON:44`, `:48`, `:70`) y de su aprobación (APR-015: «RG-004 … se cita aquí»). PA-017 está resuelta. No se gana ni se pierde ninguna dependencia |

### 8.5 ART-053 regenerado (`e473d34e…`)

**Procede su re-aprobación como revisión de artefacto con la misma evidencia**, en el sentido de APR-030, condición 4:
- se regenera de forma reproducible (G3);
- `--verificar --insumo` da OK (G4);
- el HOCON sigue vacío y mantiene las 13 VERIFICAR, sin claves compartidas (G5);
- solo cambian comentarios (8.1).

El pendiente de `curatedDir` ya cita PA-017 (`BLK:114-116`), así que AUD-P-14 queda cerrado.

### 8.6 Estado de los hallazgos

| Hallazgo | Estado |
|---|---|
| AUD-P-11, AUD-P-14, AUD-P-15 | **Cerrados** (ART-050 v1.2.0 y ART-053 `e473d34e…`) |
| AUD-P-16 | **Cerrado** (ART-034 v1.1.3) |
| AUD-P-12, AUD-P-13 (framework) | **Cerrados** por HF-138 (con el control negativo G2) y HF-139 |
| **AUD-P-17 · P2 · Insumo (ART-050)** | **Nuevo.** La cita de `INS:145` es válida, pero sería más precisa con las filas de spec §11 (SPEC:318, :319, :325) y PA-001 (PCS §6.3). Va en la próxima versión, si la hay; no bloquea |
| **AUD-P-18 · P2 · Proceso** | **Nuevo.** La justificación de la re-aprobación de ART-050 debe citar ART-060 `:188` de la versión aprobada (APR-024), no `:193` de la copia de trabajo, y debe citar APR-024, APR-032 y APR-030 como el estado aprobado que se copia; PA-017 solo como analogía (8.3.1) |

### 8.7 Resumen

| Objeto | Dictamen | P0 / P1 | P2 |
|---|---|---|---|
| ART-050 v1.2.0 | **§3d-bis procede**: (a)-(d) se cumplen; (c) por HF-83, con la base de 8.3.1 | — | AUD-P-17, AUD-P-18 |
| ART-034 v1.1.3 | **§3d-bis procede**: (a)-(d) se cumplen; (c) sin necesidad de la excepción | — | — |
| ART-053 `e473d34e…` | **Re-aprobación con la misma evidencia** (solo comentarios) | — | — |

Las condiciones de registro son las de siempre:
- marcador literal «revisión no sustantiva (§3d-bis)»;
- (a)-(d) en la justificación;
- mismo riesgo `alto`;
- lo decide el aprobador de la etapa;
- evento `correccion` que cite APR-023 (ART-050), APR-029 (ART-034 v1.1.2) y APR-030 (ART-053).

RG-002, RG-003, RG-004, RG-015, RG-017 y RG-022 siguen abiertos, con las condiciones de APR-031.

**Trazabilidad.**
- **Comandos:** `git show 3d05441:…` (solo lectura; lo autorizó el coordinador para esta fase), `diff`, `cmp`, G1-G8. Las salidas están en `SCR/f3/`.
- **Archivos leídos:** INS v1.2.0 y v1.1.0, CON v1.1.3 y v1.1.2, BLK `e473d34e…` y `4ad85381…`, `yaml-skill-synthesis.yaml` (copia de trabajo y aprobado), `CHANGELOG.md:11-16`, `estado-ingesta.json` (APR-024, APR-030, APR-031, APR-032, APR-034, etapas), SPEC §11 y BRF §6.
- **Lo que no hice:** no usé git para nada más que leer. No usé mvn, java ni PowerShell. No corregí nada ni escribí fuera de este informe y de `SCR`.
