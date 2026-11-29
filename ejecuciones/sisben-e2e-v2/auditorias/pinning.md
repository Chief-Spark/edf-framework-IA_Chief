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
