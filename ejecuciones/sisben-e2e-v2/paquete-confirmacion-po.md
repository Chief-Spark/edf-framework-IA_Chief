# Paquete de confirmación: ingesta SISBEN IV, corrida autónoma v2

| Campo | Valor |
|---|---|
| Fecha | 2026-11-29; actualizado el 2026-12-03 con AJ-003 y AJ-004 (`traza-ajustes-experian.md`) |
| Para | PO (o Aprobador designado), dueño de la spec, dueño del job de Pinning de Colombia, plataforma, dueño del reporting estándar y dueño de QP |
| Fuentes | `expedientes/sisben/estado-ingesta.json` (64 aprobaciones, 19 preguntas, 24 riesgos), `informe-ejecucion.md`, `traza-ajustes-experian.md`, `auditorias/*.md`, `expedientes/sisben/insumos/*`, `fuentes/hu-sisben.md` y `fuentes/spec-sisben.md` 1.0.3, `decisiones-externas/` y `propuestas/statecalc/lista-verificacion-fork.md` |
| Datos | Solo sintéticos. Este documento no contiene datos personales ni datos reales |

> **Aviso importante.** Todas las aprobaciones de esta corrida son **simuladas**: las dio el aprobador simulado `SIM-DEV-01` (como Desarrollador) y `SIM-PO-01` (como PO, en las de nivel N4). No reemplazan una aprobación humana. Las únicas decisiones humanas reales son **PA-001, PA-002 y PA-003** (documentos de `decisiones-externas/`), **PA-017** (respuesta de plataforma sobre Curation Stock) y las del usuario en los ajustes que trajo el ambiente de Experian: **AJ-003** (forma del GDD de Synthesis) y **AJ-004**, registrada como **PA-019** (el ambiente de State Calculation ejecuta `where`; forma MURIC de la sección; sin `plugin.recentBy`). Esas no se vuelven a preguntar.

---

## 1. Resumen

**Qué se hizo.** Se corrió de punta a punta, desde cero, la ingesta mensual SISBEN IV con la HU y la spec 1.0.3 (sintéticas) y el framework EDF, que las auditorías llevaron de la 1.9.16 a la 1.9.24. Cada etapa tuvo un generador y un auditor independiente. No hubo pipeline ni fork: no se compiló Scala ni Java y nada se ejecutó en un ambiente. Por eso ninguna etapa tiene evidencia de ejecución real.

**Alineación con 1.9.24.** Al cierre se re-aprobaron por §3d-bis (revisión no sustantiva, mismo riesgo) los artefactos que habían quedado con el framework anterior: ART-050 v1.2.0 (APR-038), ART-034 v1.1.3 (APR-039), ART-053 (APR-040), ART-060 v1.2.0 (APR-041) y ART-062 (APR-042). Ningún valor desplegable cambió y no se reabrió ninguna etapa. Ver `informe-ejecucion.md`, adenda de §7.

**Ajustes AJ-003 y AJ-004 (2026-12-02 y 2026-12-03).** Con los artefactos ya en los repos del motor, el usuario tomó tres decisiones humanas reales: el GDD de Synthesis con la forma del diccionario de su equipo (`{name, fieldType, handler}`, versión 1); el ambiente de State Calculation **sí ejecuta `where`** (PA-019), con la sección de SISBEN filtrada por la bandera `isSISBEN`, agrupada por documento y sin `domain`; y, el 2026-12-03, **sin `plugin.recentBy`** (orden por `asOfPeriod`). Cambiaron los insumos de Curation, Synthesis y State Calculation, así que se aplicó §3c en cadena: se suspendieron las transiciones desde Acceptance, las etapas siguientes volvieron a `no_iniciada` y todo se re-aprobó en orden (APR-046 a APR-064), con auditorías independientes (AUD-CUR3C, AUD-SYN3C, AUD-SC3C y AUD-DELTA). Por PA-019 quedan **sin objeto** PA-007 / SUP-APR-06, PA-018 / SUP-APR-08 y RG-019; PA-006 cambia de mecanismo. Ver `informe-ejecucion.md` §9.

**Estado por etapa.**

| Etapa | Estado | Aprobación de la etapa (simulada) | Evidencia de ejecución |
|---|---|---|---|
| 0 · Análisis | aprobada | APR-002 | No aplica (la etapa no corre en el pipeline) |
| 1 · Validation | aprobada | APR-008 | Diferida: RG-012 |
| 2 · Acceptance | aprobada | APR-012 | Diferida: RG-014 |
| 3a · Curation Flow | aprobada | APR-050 (re-aprobada por AJ-004; antes APR-019) | Diferida: RG-016 |
| 3b · Curation Stock | aprobada (Stock compartido de Colombia, PA-017) | APR-053 (antes APR-026) | Diferida: RG-021 |
| 4 · Pinning | aprobada (job compartido, PA-002) | APR-056 (antes APR-031; sus artefactos no cambiaron) | Diferida: RG-022 |
| 5 · Synthesis | aprobada | APR-060 (re-aprobada por AJ-003 y AJ-004; antes APR-034) | Diferida: RG-023 |
| 6 · State Calculation | **en curso** | Ninguna. ART-070, ART-071 y ART-072 aprobados por el PO simulado (APR-061, APR-063, APR-064) y transición APR-062 | Falta ART-073, que solo se puede hacer en el fork |

Siete etapas están aprobadas con aprobación **simulada**; seis de ellas con evidencia **diferida** (la etapa 0 no la necesita). State Calculation no se puede aprobar en esta corrida: es N4, la evidencia diferida no aplica a ella y su aprobación es del PO real o del Aprobador designado.

**Qué se pide a cada persona.**

| Persona | Qué se le pide | Detalle |
|---|---|---|
| PO real o Aprobador designado | Confirmar o rechazar 3 decisiones simuladas, ratificar las desviaciones D-S02 y D-S03 (RG-024) y las 4 aprobaciones N4 (APR-061, APR-062, APR-063, APR-064) y dar el cierre formal de la etapa 0; cofirmar 2 | §2.1 |
| Dueño de la spec | Confirmar 4 decisiones, cofirmar 2, aplicar los cambios de PA-019, AJ-003 y AJ-004 y redactar la versión 1.0.4 | §2.2 y §3 |
| Dueño del job de Pinning de Colombia | Confirmar 1 decisión (BDIIREGI) y cofirmar 1 (omisión de claves nulas) | §2.3 |
| Dueño del reporting estándar | Confirmar 1 decisión (contador de menores) | §2.4 y §4 |
| Dueño del framework | Ninguna decisión: SUP-APR-08 quedó sin objeto por PA-019 | §2.5 |
| Desarrollador real | Confirmar 1 decisión (SUP-T2-003) | §2.6 |
| Plataforma | Ninguna decisión simulada; apoyo a las pruebas del fork | §2.7 y §5 |
| Dueño de QP | Ninguna decisión simulada; responder PA-013 y RG-010 | §2.7, §4 y §6 |
| Dueños de Hydration y de Data Provisioning | Ninguna decisión simulada; confirmar que aceptan la sección `sisben` como lista y la lista vacía (RG-024) | §2.7 y §5 |

**Por qué no se puede certificar sin esas respuestas.** Las aprobaciones simuladas habilitan la propuesta y la auditoría, pero no la integración al fork, la certificación ni la producción:

- APR-031 exige que los dueños reales confirmen SUP-APR-02 a SUP-APR-05 antes de integrar al fork o certificar.
- RG-015 (omisión de claves nulas) y RG-017 (BDIIREGI) bloquean la integración y la certificación de Curation y Pinning hasta que confirmen sus dueños.
- APR-061, APR-062, APR-063 y APR-064 dicen de forma expresa: «N4 simulada: no habilita integrar, certificar ni producción; ratifica el PO real».
- RG-024 (desviaciones D-S02 y D-S03 de spec §13) bloquea la integración, la certificación y la producción de State Calculation hasta la spec 1.0.4, la ratificación del PO real y la confirmación de Hydration y Data Provisioning.
- Además falta toda la evidencia de ejecución (RG-012, RG-014, RG-016, RG-021, RG-022 y RG-023), que se toma en el fork en el orden de §5.

---

## 2. Decisiones simuladas a confirmar

**Cómo leer las tablas.** Cada fila es una decisión que tomó el aprobador simulado. La columna «Si se rechaza» dice qué procedimiento del gobierno del framework aplica (`.kiro/skills/edf-orquestador/references/03-gobierno-riesgo-aprobacion.md`) y qué se reabre:

- **§3c** (revisión sustantiva): el insumo vuelve a `propuesto` con versión nueva, se suspende la transición hacia su etapa, se regeneran y se vuelven a auditar sus artefactos, y se aprueban de nuevo el insumo y la transición. Aplica siempre que cambie un valor que llega a un artefacto desplegable, y **siempre** en el insumo de State Calculation (riesgo crítico).
- **§3d-bis** (revisión no sustantiva): solo cambian pruebas, fixtures, comentarios, citas o metadatos. No se suspende ninguna transición ni se reaprueba ninguna etapa.

Marque una casilla por fila. Si rechaza, escriba en «Comentario» qué opción prefiere.

### 2.1 PO real o Aprobador designado

| ID | Qué se decidió | Por qué (fuente) | Si se rechaza | Respuesta |
|---|---|---|---|---|
| PA-004 | La sección `#sisben` no publica `idEstado`. Lleva solo los seis atributos de spec §13 y R-26 se cumple con ellos. Consecuencia aceptada: una persona con Estado 10 o 40 a 91 sigue mostrando grupo y nivel | Spec §13 y HU §5.6 solo listan seis atributos; retirar o anular la sección lo excluye PA-003 (respuesta de PA-004, BIT-0170) | Publicar `idEstado` es un cambio de spec §13: §3c del insumo de State Calculation (ART-070), con nivel N4; se regeneran ART-071 y ART-072 | ☐ Confirmo ☐ Rechazo — Comentario: |
| PA-005 | Un registro con `marca = 1` («excluido de publicación») llega a `#sisben` como cualquier otro; el XPM no lo refleja ni lo oculta. Riesgo asociado: RG-018 (lo decide también Cumplimiento) | HU R-11 (la marca no filtra), catálogo 203 (código 1 de tipo MARCA) y §13 sin la marca (respuesta de PA-005, BIT-0171) | Con PA-019 el ambiente admite un `where`, pero ocultarlo sigue siendo decisión de alcance (PA-003, [A:CQ-006]) y §3c de ART-070. Mientras tanto RG-018 bloquea la producción | ☐ Confirmo ☐ Rechazo — Comentario: |
| PA-006 (superada por decisión humana; solo informativo) | El mecanismo simulado (`plugin.recentBy` = `fechaActualizacionCns`) lo reemplazó la decisión humana del usuario del 2026-12-03 (AJ-004, sobre AUD-SC3C-01): sin `plugin`, la sección ordena por `asOfPeriod`, el defecto del motor. La intención sigue: el registro más reciente, porque `asOfPeriod` sale del `asOfDate` = `FECHA_ACTUALIZACION_CNS` | Corrección de PA-006 (BIT-0294); `insumos/source-spec-validation.yaml:92` | No se pide confirmarla: es decisión humana | No requiere respuesta |
| PA-007 · SUP-APR-06 (sin objeto por PA-019; solo informativo) | Ya no aplica: con `where` y `groupBy` un PIN sin eventos SISBEN recibe la sección como lista vacía, no con seis nulos (D-S01 queda `[S]`). La forma de lista se ratifica en la fila D-S02 y D-S03 | Corrección BIT-0295 | — | No requiere respuesta |
| PA-018 · SUP-APR-08 (sin objeto por PA-019; solo informativo) | Ya no hay dos entradas `fechaActualizacionCns` ni `defaultValue "0"`: queda una sola entrada sin `defaultValue`, publicada como `fechaModificacion` | Corrección BIT-0296 | — | No requiere respuesta |
| SUP-APR-07 (superado, sin objeto; solo informativo) | Curation publicaba una clave técnica propia, `ordenSisben`, solo para ordenar la sección | SUP-APR-08 lo reemplazó y PA-019 dejó sin objeto a los dos | — | No requiere respuesta |
| D-S02 y D-S03 (RG-024; diseño decidido por el usuario en AJ-004, que ratifica el PO) | D-S02: la sección `sisben` filtra con `where` por la bandera `isSISBEN` (spec §13:347 dice que no se usan filtros `where`). D-S03: `groupBy [tipoDocumento, numeroDocumento]`, esos dos campos en `select` y la sección pasa a ser una **lista** con un elemento por documento del PIN; un PIN sin eventos SISBEN recibe la lista vacía (spec §13 describe un objeto con seis atributos) | PA-019 (BIT-0292; INT-083); cabecera de `yaml-skill-statecalc.yaml` v1.2.0 (D-S02, D-S03); AUD-SC3C-02 | Si el PO pide la forma de objeto de spec §13 u otra separación por fuente: §3c de ART-070 con nivel N4 y regeneración de ART-071 y ART-072. Si además se quita la bandera, §3c de ART-030 | ☐ Ratifico ☐ No ratifico — Comentario: |
| PA-014 · SUP-APR-03 → SUP-T2-001 (cofirma: dueño de la spec) | Un delta sin novedades, o con todas sus filas filtradas, se **rechaza** en Acceptance (`aceptar_cuerpo_vacio: false`; `accept` sin cambios). En el insumo de Acceptance es el supuesto SUP-T2-001 | Las fuentes no definen el FQS 0/0; rechazar es el comportamiento del motor y conserva la alarma ante un error real de extracción; aceptar cambiaría el criterio de aceptación (respuesta de PA-014, BIT-0095) | Si se elige aceptar el cuerpo vacío (opción b): §3c del insumo de Acceptance (ART-020) con riesgo alto, porque cambia `accept`; se regeneran ART-021 a ART-023. Ver también RG-013 | ☐ Confirmo ☐ Rechazo — Comentario: |
| APR-061 (ratificación N4) | El PO simulado re-aprobó el insumo de State Calculation (ART-070 v1.2.0: `where` sobre `isSISBEN`, `groupBy`, sin `domain` ni `plugin`) con riesgo crítico | AUD-SC3C APROBADO CON CONDICIONES (su P1 se cerró al quitar `plugin`) y AUD-DELTA APROBADO CON OBSERVACIONES; verificador en modo Colombia OK con el foundation compartido (APR-061) | ART-070 vuelve a `propuesto` por §3c (sin excepción: es crítico); se suspende APR-062 y se regeneran ART-071 y ART-072 | ☐ Ratifico ☐ No ratifico — Comentario: |
| APR-062 (ratificación N4) | Transición Synthesis → State Calculation, con riesgo crítico | Lista de verificación de la transición completa; PA-019 resuelta por decisión humana; evidencia diferida aguas arriba (APR-062) | La transición queda sin habilitar y no se integra nada al foundation ni al aggregate compartidos. Si la causa está en el insumo, §3c de ART-070. Las etapas anteriores no se reabren | ☐ Ratifico ☐ No ratifico — Comentario: |
| APR-063 (ratificación N4) | Aprobación de ART-071, `statecalc-foundation-sisben.json`: ocho entradas DERIVED para el foundation compartido de Colombia, sin `defaultValue`; la bandera `isSISBEN` ya existe en el compartido | AUD-SC3C y AUD-DELTA; reproduce ART-070; verificador OK (APR-063) | ART-071 no se integra. Si la causa está en el insumo, §3c de ART-070; si solo está en la generación, se regenera ART-071 y se vuelve a auditar | ☐ Ratifico ☐ No ratifico — Comentario: |
| APR-064 (ratificación N4) | Aprobación de ART-072, `statecalc-aggregate-sisben.json`: sección `sisben` MOST_RECENT_VALUE con `where` sobre `isSISBEN`, `groupBy [tipoDocumento, numeroDocumento]` y sin `plugin` | AUD-SC3C y AUD-DELTA; verificador OK; la forma de lista queda en RG-024 (APR-064) | ART-072 no se integra. Cualquier cambio de la sección va por §3c de ART-070 | ☐ Ratifico ☐ No ratifico — Comentario: |
| APR-002 (cierre formal pendiente) | Cierre formal de la etapa 0 (análisis), que el PO simulado no podía dar | APR-002, condición 1: «Cierre formal de la etapa 0 por el PO real pendiente [PM]» | Si objeta un mapeo o el alcance, se revisan ART-001 a ART-004 por §3d; si eso cambia un insumo de etapa, §3c de ese insumo | ☐ Cierro ☐ Objeto — Comentario: |
| SUP-APR-05 (cofirma; principal en §2.3) | BDIIREGI/RNEC es una dependencia externa a Pinning de SISBEN | Ver §2.3 | Si SISBEN tiene que hacerla, es una decisión de alcance del PO (ver §2.3) | ☐ Confirmo ☐ Rechazo — Comentario: |
| PA-012 (cofirma; principal en §2.4) | El contador «REGISTROS MENORES DE EDAD» no es salida de Validation | Ver §2.4 | Ver §2.4 | ☐ Confirmo ☐ Rechazo — Comentario: |

APR-025, APR-035, APR-036 y APR-037 ya no se ratifican: la revisión §3c de AJ-004 las reemplazó por APR-061 a APR-064. Sus hashes quedan registrados en ellas.

### 2.2 Dueño de la spec

| ID | Qué se decidió | Por qué (fuente) | Si se rechaza | Respuesta |
|---|---|---|---|---|
| SUP-APR-01 (desviaciones D-01 a D-04) | Si el cuerpo de la spec (§2 RA-02 a RA-04, §3 pos. 15, §4 RV-SIS-05) y la HU difieren de los literales del Anexo A, prevalecen el cuerpo y la HU. Por eso el insumo de Validation se aparta del Anexo A en D-01 a D-04 | El Anexo A no traía las reglas de fecha del nombre (RA-02 a RA-04) y su lista literal de ceros dejaba pasar números con espacios internos sin código (AUD-E0-01, AUD-E0-02; APR-003, condición 3) | D-01 y D-02 cambian valores desplegables: §3c del insumo de Validation (ART-010), con regeneración de ART-011 a ART-015 y nueva aprobación de la transición. D-03 (supuestos resueltos) y D-04 (fixture) no cambian desplegables: §3d-bis. Varios escenarios de HU §5.1 dejarían de cumplirse | ☐ Confirmo ☐ Rechazo — Comentario: |
| PA-011 · SUP-APR-02 (desviaciones D-05 y D-A01) | Opción (a): se amplía el `filePattern` (marca de tiempo opcional) para que el archivo sin marca llegue al processor y se rechace con SISBEN_ERR_024. Acceptance usa el mismo `filePattern` (D-A01). La regex del nombre (RA-01) no cambia | Con el patrón de spec §2 el archivo sin marca no se procesa ni recibe ERR_024 y vuelve a quedar en `prepared/`; HU R-01 y HU §5.1 se contradicen (respuesta de PA-011, BIT-0060; AUD-V-03) | Opción (b): se revierten D-05 y D-A01 por §3c en los dos insumos (ART-010 y ART-020), con regeneración de ART-011 a ART-015 y ART-021 a ART-023, y se reescribe el escenario «Archivo sin marca de tiempo se rechaza» de HU §5.1 | ☐ Confirmo ☐ Rechazo — Comentario: |
| PA-008 · SUP-APR-04 (desviación D-C01; cofirma: dueño del job de Pinning, §2.3) | Las claves `standardizedIdType`, `standardizedIdNumber` y `standardizedIdName` se **omiten** del evento curado cuando son nulas (nunca salen con `null`). Las demás claves de §10.1 siguen saliendo con `null` | Contrato Curation → Pinning (steering 11 §3: «nunca null») y riesgo `[P]` de que un `null` explícito detenga el job compartido de Pinning de todas las fuentes (respuesta de PA-008, BIT-0125; RG-015) | Si se elige publicar `null`: §3c del insumo de Curation (ART-030) y PA-008 se reabre como bloqueante de Curation Flow y de Pinning, con escalamiento N3/N4. Afecta a ART-031 a ART-034, ART-050 y ART-053 | ☐ Confirmo ☐ Rechazo — Comentario: |
| SUP-T2-002 | Acceptance usa la condición `FQS_BAJO_UMBRAL_SISBEN` y el código de rechazo `SISBEN_ACC_001` | Convención del analista, 14 caracteres como los códigos de spec §8; falta registrarlo en la spec (cabecera de `source-spec-acceptance.yaml`; PA-016) | Otro nombre o código cambia un valor desplegable, así que no cabe §3d-bis: §3c de ART-020 y regeneración de ART-021 a ART-023 | ☐ Confirmo ☐ Rechazo — Comentario: |
| PA-014 · SUP-APR-03 (cofirma; principal en §2.1) | Rechazo del delta con cuerpo vacío | Ver §2.1 | Ver §2.1 | ☐ Confirmo ☐ Rechazo — Comentario: |
| PA-012 (cofirma; principal en §2.4) | El contador de menores es del reporting estándar | Ver §2.4 | Ver §2.4 | ☐ Confirmo ☐ Rechazo — Comentario: |
| PA-019, AJ-003 y AJ-004 (aplicación) | Llevar a la spec 1.0.4 los cambios de §3.10 y §3.14 a §3.16: decisiones humanas reales (PA-019, GDD versión 1) y, si el PO las ratifica, D-S02 y D-S03 | PA-019 (BIT-0292); INT-082 a INT-084 | Si no se aplican, la spec 1.0.3 y los artefactos aprobados se contradicen y RG-024 sigue abierto | ☐ Aplico ☐ No aplico — Comentario: |

### 2.3 Dueño del job de Pinning de Colombia

| ID | Qué se decidió | Por qué (fuente) | Si se rechaza | Respuesta |
|---|---|---|---|---|
| PA-009 · SUP-APR-05 (cofirma: PO) | La validación BDIIREGI → `PENDIENTE_VALIDACION_REGIS` y la compra nocturna RNEC no son parte de Pinning de SISBEN: la hace el job compartido de Colombia o un proceso fuera de EDF. Queda como verificación diferida `[PM]`; no se generó código | SISBEN entra al job compartido sin configuración ni matcher propios (PA-002), y la validación no está en la condición de unión ni en el matcher (respuesta de PA-009, BIT-0168; RG-017) | Si SISBEN tiene que hacerla: pregunta bloqueante nueva y decisión de alcance del PO; el insumo de Pinning (ART-050) y el bloque (ART-053) se revisan por §3c (§3e, punto 4). El escenario «Cédula no encontrada en Registraduría» no se certifica hasta cerrarlo | ☐ Confirmo ☐ Rechazo — Comentario: |
| PA-008 · SUP-APR-04 (cofirma; principal en §2.2) | Omisión de las claves `standardizedId*` nulas | Su confirmación cubre el §5 del comportamiento del matcher: un evento sin `standardizedIdName` o sin `standardizedIdType` no detiene el job y recibe PIN nuevo (RG-015, RG-022 punto 3) | Ver §2.2 | ☐ Confirmo ☐ Rechazo — Comentario: |

### 2.4 Dueño del reporting estándar

| ID | Qué se decidió | Por qué (fuente) | Si se rechaza | Respuesta |
|---|---|---|---|---|
| PA-012 (respuesta parcial; cofirman PO y dueño de la spec) | El contador «REGISTROS MENORES DE EDAD» no es salida de Validation: `Log_Sisben` es del reporting estándar. El paso «el log incrementa» de HU §5.1 no se verifica en Validation y su evidencia pasa a la certificación de `Log_Sisben`. Sin cambios al motor. Lo que queda abierto está en §4 | Spec §14 y HU R-27 ponen los reportes en el reporting estándar; el motor descarta las filas filtradas sin contarlas (respuesta parcial de PA-012, BIT-0054; `validation.md` §10.4, C1 a C3) | Si alguien exige el contador en Validation, AUD-V-04 vuelve a P1 y PA-012 pasa a `bloquea: aprobacion`. Si separar menores de líneas vacías obliga a cambiar el filtro o el processor, Validation se reabre por §3c (ART-010 y ART-011). Dejar de filtrar las líneas vacías no es opción (RF-01) | ☐ Confirmo ☐ Rechazo — Comentario: |

Además, RG-013 le pide un pendiente manual: que `RPT_SISBEN_ACCEPTANCE_PROCESADOS` y el aviso al DNP muestren la causa «cuerpo vacío / sin novedades» con totales en 0, no una falla de calidad (consecuencia de SUP-APR-03).

### 2.5 Dueño del framework (cofirma)

| ID | Qué se decidió | Por qué (fuente) | Si se rechaza | Respuesta |
|---|---|---|---|---|
| PA-018 · SUP-APR-08 (sin objeto por PA-019; solo informativo) | La excepción HF-130 para dos entradas `fechaActualizacionCns` ya no se usa en SISBEN: con `where` queda una sola entrada. HF-130 sigue en el framework para ingestas sin `where` | Corrección BIT-0296 | — | No requiere respuesta |

### 2.6 Desarrollador real

| ID | Qué se decidió | Por qué (fuente) | Si se rechaza | Respuesta |
|---|---|---|---|---|
| SUP-T2-003 | `customReasonForAutomaticRejectionEnabled: false`, el valor por defecto del motor: un marcador de archivo se rechaza con su nombre como motivo, sin código propio | Spec RQ-05 no pide código para los marcadores (cabecera de `source-spec-acceptance.yaml`; `acceptance.md`, tabla de supuestos) | Pasar a `true` cambia un valor desplegable: §3c de ART-020 y regeneración de ART-021 a ART-023 | ☐ Confirmo ☐ Rechazo — Comentario: |

El JSON no nombra un dueño individual para SUP-T2-003; `informe-ejecucion.md` §5 asigna SUP-T2-001 a SUP-T2-003 a «PO / dueño de la spec / Desarrollador», en ese orden.

### 2.7 Plataforma y dueño de QP

- **Plataforma.** No tiene decisiones simuladas que confirmar. Su decisión sobre Curation Stock (PA-017) es humana y no se vuelve a preguntar. Se le pide apoyo en el fork (§5): ambiente de prueba con datos sintéticos, Stock compartido y despliegue conjunto del JAR y el bloque.
- **Dueño de QP.** No tiene decisiones simuladas que confirmar. Se le pide responder PA-013 (§4) y RG-010 (§6).
- **Dueños de Hydration y de Data Provisioning.** No tienen decisiones simuladas. Se les pide confirmar que aceptan la sección `sisben` como lista con un elemento por documento y la lista vacía de un PIN sin eventos SISBEN (RG-024; lista del fork, puntos 9 y 10), y, con el dueño de QP, RG-010.

---

## 3. Propuesta de cambios para la spec y la HU 1.0.4

Cada cambio se aplica **solo si se confirma** la decisión que lo origina (§2). Si la decisión se rechaza, el cambio no se aplica y rige lo que diga la columna «Si se rechaza». Después de aplicar 3.1 a 3.6 hay que volver a verificar el Anexo A (cambio 3.13).

### 3.0 Spec y HU, cabecera, «Versión / fecha» y nueva fila «Cambios en 1.0.4»

- **Texto actual:** «1.0.3 / 2026-11-29».
- **Texto propuesto:** «1.0.4 / <fecha>» y una fila nueva: «Cambios en 1.0.4 | Confirmaciones de la corrida v2 de SISBEN: Anexo A con D-01 a D-05; `filePattern` con marca de tiempo opcional en Validation y Acceptance; omisión de las claves `standardizedId*` nulas (§10.1, §10.4); §10.1 con la bandera `isSISBEN`; §11: `isSISBEN` no es bandera del matcher; §12: GDD versión 1 con `fieldType`; §13 con `where`, `groupBy`, `select` y la sección como lista, y sin la premisa de JDK 17 sin `where`; sin `idEstado`; §14 frente a los directorios compartidos; HU §5.1, §5.4 y §5.6 alineadas».
- **Origen:** todas las decisiones de este apartado, incluidas las decisiones humanas PA-019, AJ-003 y AJ-004.

### 3.1 Spec, Anexo A, `archivo.nombre` (D-01)

- **Texto actual:** el bloque termina en `file_as_of_date: ultimo_dia_periodo`; no trae las reglas RA-02 a RA-04.
- **Texto propuesto:** agregar al final del bloque `nombre`:

  ```yaml
      periodo_no_futuro: true                 # RA-02
      recepcion_no_futura: true               # RA-03
      recepcion_desde_inicio_periodo: true    # RA-04
  ```

- **Origen:** D-01 (AUD-E0-01), SUP-APR-01, APR-003.

### 3.2 Spec, Anexo A, `reglas_entre_campos`, RV-SIS-05, y §4 (D-02)

- **Texto actual (Anexo A):** `- {id: RV-SIS-05, tipo: valor_con_codigo_propio, campo: NUM_DOCUMENTO, valores: ["0", "00", …, "000000000000000"], codigo: SISBEN_ERR_029, …}`.
- **Texto propuesto (Anexo A):**

  ```yaml
    - {id: RV-SIS-05, tipo: solo_ceros, campo: NUM_DOCUMENTO, codigo: SISBEN_ERR_029, severidad: "1", causa: DOCUMENTO_CERO}
  ```

- **Texto actual (§4):** «`num_documento` formado solo por ceros (`0` a `000000000000000`) → causa `DOCUMENTO_CERO`».
- **Texto propuesto (§4):** «`num_documento` formado solo por ceros, después de quitar los espacios (§3 pos. 15), con cualquier cantidad de ceros → causa `DOCUMENTO_CERO`».
- **Origen:** D-02 (AUD-E0-02), SUP-APR-01, HU R-18.

### 3.3 Spec, Anexo A, bloque nuevo `supuestos_resueltos` (D-03)

- **Texto actual:** no existe.
- **Texto propuesto:** después de `spec_version`:

  ```yaml
  supuestos_resueltos:
    - {id: F-07, fuente: "spec-sisben.md §2 (tipo de archivo siempre REGULAR; RT y EP fuera de alcance)"}
    - {id: F-09, fuente: "spec-sisben.md §8 (SISBEN_ERR_026, fila con distinto de 22 columnas)"}
    - {id: F-11, fuente: "spec-sisben.md §2 RA-01 y RA-05, §7 RQ-05 y §8 (SISBEN_ERR_024 y SISBEN_ERR_025)"}
    - {id: F-12, fuente: "spec-sisben.md §9 (seis catálogos con nombre, columnas, llave, delimitador ; y header)"}
    - {id: F-14, fuente: "spec-sisben.md §6 (mayor fec_actualizacion_cns; empate, mayor eventId)"}
    - {id: VAL-SP03, fuente: "spec-sisben.md §6 (un registro sin tipo o sin número no se agrupa)"}
    - {id: VAL-SP07, fuente: "spec-sisben.md §2 (fileAsOfDate = último día del periodo AAAAMM)"}
  ```

- **Origen:** D-03 (AUD-E0-03), SUP-APR-01.

### 3.4 Spec, Anexo A, `fixture` (D-04; datos sintéticos)

- **Texto actual:** sin `nombres_invalidos`; sin casos de 23 columnas ni de Estado 10; `DUP_RECIENTE` repite el número ya normalizado.
- **Texto propuesto:** copiar literal de `insumos/source-spec-validation.yaml` v1.2.0:
  - el bloque `nombres_invalidos` (cinco nombres sintéticos que prueban RA-01 a RA-04);
  - el caso `TRUNCADA_23` con `columnas_extra: ["X"]` (no `columnas: 23`, que solo recorta; AUD-V-01);
  - el caso `ESTADO_10` (registro válido con Estado 10, RG-005);
  - `DUP_RECIENTE` con el número con ceros a la izquierda que usa HU §5.1 y la descripción «duplicado más reciente con ceros a la izquierda: se conserva».
- **Origen:** D-04 (AUD-E0-04), SUP-APR-01.

### 3.5 Spec, Anexo A `archivo.file_pattern`, §2 fila «`filePattern`», y HU R-01 (D-05)

- **Texto actual (Anexo A y §2):** `.*SISBEN_EXPERIAN_\d{6}\.\d{14}[+-]\d{4}\.(txt|TXT)`.
- **Texto propuesto (Anexo A y §2):** `.*SISBEN_EXPERIAN_\d{6}(\.\d{14}[+-]\d{4})?\.(txt|TXT)`. En §2, agregar a la fila: «La marca de tiempo es opcional en el `filePattern` para que un archivo sin marca llegue a Validation y se rechace con `SISBEN_ERR_024` (RA-01). La regex del nombre no cambia».
- **Texto actual (HU R-01):** «Validation solo procesa archivos con la marca».
- **Texto propuesto (HU R-01):** «Un archivo sin la marca se rechaza con `SISBEN_ERR_024` y no se lee ningún registro (§5.1)».
- **Origen:** D-05, PA-011 opción (a), SUP-APR-02, AUD-V-03.

### 3.6 Spec, §2 fila «`filePattern`» (D-A01, Acceptance)

- **Texto actual:** «`filePattern` (HOCON, compara la ruta completa)».
- **Texto propuesto:** «`filePattern` (HOCON de Validation y de Acceptance, compara la ruta completa)» y agregar: «Acceptance usa el mismo patrón que Validation: así el marcador `errorInFileName` del archivo sin marca encuentra su configuración y llega a `rejected/files/`».
- **Origen:** D-A01, APR-006 condición 2 (AUD-V-12), SUP-APR-02. La spec no tiene anexo de Acceptance; por eso el cambio va en §2.

### 3.7 Spec, §10.1, filas de `standardizedId*` (D-C01)

- **Texto actual:** `standardizedIdType` «= `tipoDocumento`»; `standardizedIdNumber` «= `numeroDocumento`»; `standardizedIdName` «…con un espacio entre partes; nulo si todos faltan».
- **Texto propuesto:**
  - `standardizedIdType`: «= `tipoDocumento`. Si es nulo (`HOMOLOGACION_PENDIENTE`), la clave se omite del evento; nunca sale `null`».
  - `standardizedIdNumber`: «= `numeroDocumento`. Si es nulo, la clave se omite del evento».
  - `standardizedIdName`: «…con un espacio entre partes; si todos faltan, la clave se omite del evento; nunca sale `null`».
  - Después de «Esta tabla es la lista completa de campos…», agregar: «Las tres claves `standardizedId*` se omiten cuando son nulas (contrato con Pinning, §11). Las demás claves salen siempre, con `null` si no tienen valor (§10.4)».
- **Origen:** D-C01, PA-008, SUP-APR-04, RG-015, AUD-C-02.

### 3.8 Spec, §10.4 punto 3 y configuración (D-C01); HU §5.4

- **Texto actual (§10.4.3):** «Ninguna clave de §10.1 se omite del evento curado por tener severidad 3».
- **Texto propuesto:** mantener la frase y agregar: «La única omisión es por valor nulo, no por severidad: `standardizedIdType`, `standardizedIdNumber` y `standardizedIdName` se omiten cuando son nulas (§10.1)».
- **Texto actual (configuración):** «`parametros.niveles_no_almacenar: []` y `parametros.niveles_anular: []`».
- **Texto propuesto:** «`parametros.niveles_no_almacenar: []`, `parametros.niveles_anular: []` y `parametros.omitir_si_nulas: [standardizedIdType, standardizedIdNumber, standardizedIdName]`».
- **Texto actual (HU §5.4, escenario «Tipo de documento sin homologar»):** «Given un registro con standardizedIdType nulo (HOMOLOGACION_PENDIENTE)».
- **Texto propuesto:** «Given un registro sin standardizedIdType (tipo sin homologar, HOMOLOGACION_PENDIENTE)».
- **Origen:** D-C01, SUP-APR-04.

### 3.9 Spec, §14, rutas de Aceptados y Curados frente a PA-017

- **Texto actual:** «Aceptados | `s3://colombia-data/sisben/acceptance/accepted/`» y «Curados | `s3://colombia-data/sisben/curation/curated/` (`flow/`, `stock/`)».
- **Texto propuesto:** agregar una nota debajo de la tabla: «Por decisión de plataforma (PA-017), `ACCEPTED_DIRECTORY` y `curatedDir` son compartidos con las demás fuentes de Colombia, y `acceptance/accepted/` retiene todos los deltas, sin expiración. SISBEN entra al Curation Stock compartido de Colombia, sin Stock propio. Las rutas de Aceptados y Curados de esta tabla son **[el dueño de la spec elige una: (a) prefijos o subcarpetas dentro de los directorios compartidos de Colombia; (b) rutas de otro ambiente]**». Aclarar en la misma nota que Pinned y Sintetizados son la salida de los jobs compartidos de Colombia.
- **Origen:** PA-017 (decisión humana), AUD-C-20, APR-020 condición 4, APR-029 condición 4; para Pinned, AUD-P-15 y APR-032.
- **Nota:** las rutas de §14 son de solo lectura y no cambian ningún valor desplegable; las casillas afectadas del contrato (ART-034) ya se corrigieron por §3d-bis (APR-029) y se re-aprobaron al alinear con 1.9.24 (ART-034 v1.1.3, APR-039) y por AJ-004 (v1.1.4, APR-047).

### 3.10 Spec, §13, y HU §5.6 (PA-019, D-S02, D-S03, PA-004)

- **Texto actual (§13, tabla):** seis atributos (`grupoSisben`, `nivelSisben`, `fechaEncuesta`, `fechaModificacion`, `codDepartamentoSisben`, `codMunicipioSisben`).
- **Texto propuesto (§13, tabla):** agregar al principio `tipoDocumento` (campo curado `tipoDocumento`, entero) y `numeroDocumento` (campo curado `numeroDocumento`, texto).
- **Texto actual (§13, primera viñeta):** «La sección se genera para todo PIN con eventos SISBEN y toma el valor más reciente de cada campo (§12). Un PIN que no viene en un corte conserva su sección; las salidas llegan como cambio de `Estado` (§10.3)».
- **Texto propuesto:** «La sección `sisben` es una **lista** con un elemento por documento del PIN (`tipoDocumento`, `numeroDocumento`). State Calculation agrupa los eventos SISBEN por esos dos campos y cada elemento toma los valores del evento SISBEN más reciente del documento según `asOfPeriod`, que sale del `asOfDate` = `FECHA_ACTUALIZACION_CNS` (§3). Solo cuentan los eventos de SISBEN: la sección filtra con `where` por la bandera `isSISBEN` (§10.1). Un PIN sin eventos SISBEN recibe la lista vacía. Un PIN que no viene en un corte conserva su sección; las salidas llegan como cambio de `Estado` (§10.3)».
- **Texto actual (§13, segunda viñeta, línea 347):** «State Calculation corre en JDK 17: no se usan campos `CALCULATED` ni filtros `where` (dependen de Nashorn)».
- **Texto propuesto:** «El ambiente de State Calculation de Colombia ejecuta `where` (PA-019). La sección usa un solo `where`, el de la bandera `isSISBEN`: `return (field.containsKey('isSISBEN') && field.isSISBEN)`. No se usan campos `CALCULATED`».
- **Texto propuesto (viñeta nueva):** «La sección no publica `idEstado`: una salida del DNP (Estado 10 o 40 a 91) actualiza los atributos con los del último evento, y la persona sigue mostrando grupo y nivel».
- **Texto actual (HU §5.6):** el escenario «Sección generada» para «un PIN con al menos un evento SISBEN», con seis atributos.
- **Texto propuesto (HU §5.6):** cambiar el escenario «Sección generada» y agregar tres:

  ```gherkin
    Scenario: Sección generada
      Given un PIN con al menos un evento SISBEN
      Then el XPM tiene la sección "sisben" con un elemento por documento, cada uno con tipoDocumento, numeroDocumento, grupoSisben, nivelSisben, fechaEncuesta, fechaModificacion, codDepartamentoSisben y codMunicipioSisben (spec §13)

    Scenario: PIN sin eventos SISBEN
      Given un PIN sin ningún evento SISBEN
      Then el XPM tiene la sección "sisben" como lista vacía

    Scenario: Dos documentos en el mismo PIN
      Given un PIN con eventos SISBEN bajo dos documentos distintos
      Then la sección "sisben" tiene dos elementos, uno por documento

    Scenario: Evento más reciente de otra fuente
      Given un PIN con eventos SISBEN y un evento más reciente de otra fuente
      Then la sección "sisben" muestra solo los valores del evento SISBEN más reciente
  ```

- **Origen:** PA-019 (decisión humana), D-S02 y D-S03 (diseño del usuario, AJ-004, que ratifica el PO, §2.1), PA-004 (sin `idEstado`), AUD-SC3C-02, RG-024.
- **Nota para el dueño de la spec:** el insumo usa `sisben` como nombre de la sección y la spec dice `#sisben`; esa forma está marcada `[P]` (APR-064, AUD-SC-05). Conviene que la 1.0.4 diga cuál es el nombre visible.

### 3.11 HU §5.4 y spec §11, BDIIREGI (SUP-APR-05)

- **Texto actual (HU §5.4):** «Scenario: Cédula no encontrada en Registraduría … Then el registro queda en "PENDIENTE_VALIDACION_REGIS" y entra al proceso nocturno de compra RNEC».
- **Texto actual (spec §11):** «CC sin coincidencia en BDIIREGI | Estado `PENDIENTE_VALIDACION_REGIS`; entra al proceso nocturno de compra RNEC (2 a. m.)».
- **Texto propuesto:** depende de cómo cierre RG-017:
  - **Si el dueño del job de Pinning confirma el proceso:** mantener el escenario y la fila, y agregar en los dos: «Lo hace **[proceso que confirme el dueño del job de Pinning de Colombia]**; SISBEN no lleva configuración para esto (PA-002)».
  - **Si el PO decide que no aplica:** quitar el escenario de HU §5.4 y la fila de spec §11.
- **Origen:** PA-009, SUP-APR-05, RG-017.

### 3.12 HU §5.1, paso «el log incrementa» (PA-012 parcial)

- **Texto actual (Scenario Outline «Menores de edad se filtran en silencio»):** «And el log incrementa "REGISTROS MENORES DE EDAD"».
- **Texto propuesto:** quitar ese paso del escenario de Validation y agregar una sección nueva, «§5.7 Reportes (reporting estándar)»:

  ```gherkin
  Feature: Reportes de la ingesta (reporting estándar, R-27)

    Scenario: Conteo de menores en el log
      Given un archivo con registros de tip_documento "1" o "2"
      Then Log_Sisben.AAAAMMDD informa "REGISTROS MENORES DE EDAD" con el número de esos registros
  ```

- **Origen:** PA-012 (respuesta parcial), APR-008 condición C1, RG-011. Cómo separa el reporting los menores de las líneas vacías sigue abierto (§4); si un dueño exige que el contador salga de Validation, este cambio no se aplica.

### 3.13 Spec, cabecera, fila «Verificación»

- **Texto actual:** «El Anexo A se verificó el 2026-11-17 con el generador de `edf-validation` (`render-templates.jar --solo-verificar` → `source-spec OK (22 campos, 29 códigos)`; …)».
- **Texto propuesto:** «El Anexo A se verificó el <fecha de la 1.0.4> con el generador vigente de `edf-validation` (`scripts/render_templates.py --solo-verificar` → `source-spec OK (…)`) y con `prevalidar_archivo.py` sobre la muestra sintética (§15)». El resultado se copia de la nueva verificación, hecha después de aplicar 3.1 a 3.6.
- **Origen:** AUD-E0-04 (`render-templates.jar` está obsoleto desde la 1.4.0 de la skill); la etapa 0 verificó el Anexo A con `render_templates.py --solo-verificar` (`analisis/contexto-ingesta.md`, pie de trazabilidad).

### 3.14 Spec, §10.1, clave nueva `isSISBEN` (AJ-004)

- **Texto actual:** la tabla no tiene la clave y termina con «Esta tabla es la **lista completa** de campos del evento curado de SISBEN: no hay campos internos adicionales».
- **Texto propuesto:** agregar la fila «— | `isSISBEN` | booleano | Constante `true` en todo evento curado de SISBEN, también en el registro ilegible. Bandera de fuente: la usa State Calculation para filtrar la sección (§13); no es clave del matcher (§11) | Público». La frase final queda igual.
- **Origen:** AJ-004 (decisión humana del usuario: el `where` filtra por la bandera `isSISBEN`, que ya existe en el foundation compartido), ART-030 v1.2.0, HF-157.

### 3.15 Spec, §11, fila «Bandera de fuente» (AJ-004)

- **Texto actual:** «Ninguna. SISBEN no usa `isOfficialSource` ni otra bandera. Por eso el par se confirma con la regla 2 (documento y nombre)».
- **Texto propuesto:** «Ninguna para el matcher. El evento curado publica `isSISBEN` (§10.1) solo para State Calculation; el matcher compartido no la lee. Por eso el par se confirma con la regla 2 (documento y nombre)».
- **Origen:** AUD-CUR3C-01; ART-034 v1.1.4, pendiente #5 `[PM]` (que el matcher no lea `isSISBEN`, §5 paso 6).

### 3.16 Spec, §12, segunda viñeta (AJ-003)

- **Texto actual:** «El `domaindictionary.json` no declara handlers para los campos de SISBEN: todos usan el comportamiento por defecto del motor (LFP, valor del evento más reciente)».
- **Texto propuesto:** «El `domaindictionary.json` es versión 1 y declara cada campo de SISBEN con `{name, fieldType, handler}`, sin `description`: `handler` `LFP` explícito (valor del evento más reciente) y `fieldType` según el tipo de §10.1 (texto → `String`, entero → `Int`, largo → `Long`, booleano → `Boolean`; la lista de advertencias va como `String`). `isSISBEN` va como `Boolean`».
- **Origen:** AJ-003 (decisión humana del usuario: forma del diccionario del motor del equipo, versión 1), HF-154; AJ-004 (`isSISBEN`).

---

## 4. Preguntas abiertas no bloqueantes

| ID | Pregunta | Dueño | Qué se necesita |
|---|---|---|---|
| PA-010 | Si Acceptance rechaza un delta (FQS < 0,90) o un registro, ¿el DNP reenvía esas novedades? Los archivos RT están fuera de alcance | PO, con el DNP | Un procedimiento operativo de reenvío con el DNP. Mientras no exista, sigue abierto RG-006 |
| PA-012 (lo que queda abierto) | Cómo separa el reporting estándar los menores de las líneas vacías, si el motor no los distingue | PO, dueño del reporting estándar y dueño de la spec | Definir la fuente exacta del contador. Un indicador «filtrados» (menores más líneas vacías) no cumple RF-02 y cambiaría spec §5 y §14. Bloquea la certificación de `Log_Sisben` (RG-011), no la de Validation |
| PA-013 | Con el `filePattern` ampliado (D-05), un archivo de QP cuyo nombre terminara en `SISBEN_EXPERIAN_AAAAMM.txt` se tomaría como SISBEN y se rechazaría con ERR_024 | Dueño de la spec, con el dueño de QP; el ingeniero del fork revisa el orden de los bloques | El nombre real de los archivos de QP y si llegan a `sisben/preparation/prepared/`. Si llegan, anclar el patrón a la ruta de entrada de §14 (cambia el `filePattern`: §3c) (AUD-V-13) |
| PA-015 | ¿De dónde sale `RPT_SISBEN_ACCEPTANCE_RECHAZADOS` («registros con RQS 0»), si el motor reparte esos registros entre `rejected/files/` y `rejected/records/` y en esta última también van los duplicados con RQS 1? | Dueño del reporting estándar y dueño de la spec | Decidir si el reporte lee las dos rutas y filtra por nivel de error 1, o si la spec ajusta su definición (AUD-A-06). Es obligatorio por contrato con el DNP |
| PA-016 | ¿Se registran en spec §8 el código `SISBEN_ACC_001` y la condición `FQS_BAJO_UMBRAL_SISBEN` (SUP-T2-002)? | Dueño de la spec | Registrarlos en §8 o fijar otros (AUD-A-07). Puede ir en la misma versión 1.0.4. Si se fijan otros valores, ver la fila de SUP-T2-002 en §2.2 |

---

## 5. Qué se pide en el fork y en qué orden

**Reglas para todo este apartado.**

- Solo datos sintéticos. Usar datos reales exige una decisión escrita de Experian ([A:OQ-07(a)], N4).
- Nada se integra al inner compartido de producción antes de cerrar RG-020 y RG-021, ni al fork antes de que los dueños confirmen SUP-APR-02 a SUP-APR-05 (APR-031).
- **Al fusionar, el ingeniero verifica:** el orden de los bloques del inner y que no se capture ningún bloque de QP (PA-013); una sola entrada de la tabla 202 en el inner de lookups (HF-54); que `standardizedId*`, `currentParty*` y `subscriberBlock*` no existan ya en el dictionary del fork (HF-119); `isSISBEN` en el dictionary de Curation del fork, conservando la entrada existente (AUD-CUR3C-03); los 35 nombres del GDD frente al GDD del fork, incluida `isSISBEN` (HF-134), y que el GDD compartido declare `"version": 1`; los nombres y aliases del foundation y la sección `sisben` del aggregate compartidos, también sin distinguir mayúsculas (RG-008, HF-159).

| Paso | Qué se hace | Criterio de cierre |
|---|---|---|
| 1 | **Compilar y correr las pruebas.** Hoy la compilación consta como no ejecutada (APR-007, APR-011, APR-018) | Compilación y `mvn test` del fork en verde, incluidas `SISBENValidationProcessorSpec`, `SISBENAcceptanceExpressionsSpec`, `SISBENCurationProcessorSpec`, `TransformacionesSpec` y una prueba con un `TaggedValidatedEvent` real. Cubre el criterio (d) de RG-012, RG-014 y RG-016 y el criterio (3) de RG-021 |
| 2 | **Prueba de entrada del `where` en el runtime del fork** (lista del fork, punto 1). La sección `sisben` con un PIN sintético, antes de ART-073 | La etapa arranca y registra la función `aggregated_where_sisben`; el PIN recibe un elemento. Si el motor de script no está, la etapa no arranca (fallo ruidoso): se escala al PO real, porque PA-019 dice que el ambiente ejecuta `where` |
| 3 | **`aliasEnabled = true`** en la configuración de Colombia (`computeAliasInFoundation`). En el mismo paso: modo delta (`deltaMode`, `deltaModeAccountLevel`, `doesComputeXpm`), la `isSISBEN` del foundation compartido (misma clave que emite Curation) y el aggregate sin `domain` al fusionar (lista del fork, puntos 3, 7, 8 y 13) | Valor confirmado. Sin él, `fechaEncuesta` y `fechaModificacion` salen nulas para todos los PIN |
| 4a | **DAG de Validation** sobre la muestra sintética (RG-012) | (a) `daily-validation` con salida observada en `validation/validated/`, joblog, identificadores de clúster y de paso, y quién lo reporta; (b) conteos de spec §15: 21 / 1 / 20 / 1 con ERR_016 / 0 duplicados / RQS 0,95; (c) el archivo sin marca genera `errorInFileName` con SISBEN_ERR_024; (d) paso 1; (e) Zephyr de HU §5.1, salvo «el log incrementa» |
| 4b | **DAG de Acceptance** sobre la salida validada (RG-014, después de RG-012) | (a) `acceptance-curation-flow` con salida observada en `acceptance/accepted/`; (b) 20 / 19 aceptados / 1 rechazado / 0,95, con el menor fuera del FQS; (c) el archivo sin marca llega a `rejected/files/` (HU §5.1 de punta a punta); (d) paso 1; (e) Zephyr de HU §5.2 |
| 4c | **DAG de Curation Flow** sobre los aceptados (RG-016, después de RG-014) | (a) salida en `curation/curated/flow` con el marcador `ready-curate`; (b) 19 eventos curados, 0 `registro:ERROR_INTERNO` y las advertencias esperadas; (c) el evento en S3 conserva la omisión de D-C01 y lleva `isSISBEN = true`; (d) paso 1; (e) HF-54, HF-119 y el CSV de la tabla 202 en su ruta; (f) Zephyr de HU §5.3 |
| 4d | **DAG de Curation Stock** (RG-021) | Se hace en el paso 5 |
| 4e | **Job compartido de Pinning** con los curados sintéticos (RG-022, después de RG-016 y RG-021, y **después del paso 6**) | (1) RG-004 cerrado; (2) RG-017 cerrado; (3) un evento sin `standardizedIdName` o sin `standardizedIdType` no falla y recibe PIN nuevo (RG-015); (4) medición de RG-003; (5) Zephyr de HU §5.4 |
| 4f | **Synthesis compartida** con los pineados sintéticos (RG-023, después de RG-022) | (1) al menos dos deltas de SISBEN y otra fuente; (2) gana el evento más reciente por campo y la salida de la otra fuente no cambia; (3) ningún evento de SISBEN llega con `inferredAsDeleted` y se confirma el valor vigente de `shouldFilterDeletedEvents` (AUD-S-09); (4) GDD sin nombres duplicados (HF-134), versión 1 y sin reglas de consistencia compartidas que usen un nombre de SISBEN con otro tipo; (5) claves nulas omitidas según el insumo (RG-015); (6) Zephyr de HU §5.5 |
| 5 | **Stock compartido con otra fuente y reversión** (RG-020 y RG-021, después de RG-016). Requiere el ambiente de prueba de plataforma | `collection-stock` sobre un `ACCEPTED_DIRECTORY` de prueba con al menos dos deltas sintéticos de SISBEN y otra fuente: sin «Full curation FAILED»; conteo de SISBEN en `curatedDir/stock` igual a la suma de aceptados; salida de la otra fuente igual a la de una corrida sin SISBEN; `flow/` archivado. Un evento ilegible de SISBEN no tumba el job. JAR con `SISBENCurationProcessor` en la misma entrega que el bloque. Reversión probada: retirar el bloque y la entrada de lookup sin tocar las demás fuentes |
| 6 | **Verificación del matcher (RG-004) y de BDIIREGI (RG-017)** | RG-004: en el fork, `ColombiaIdentityMatcher`, `identifying-attributes-new.json`, `reusePin = true`, `curatedDir` compartido con la salida de SISBEN (PA-017), HBase y ningún `*-common-application.conf` tocado; el ingeniero resuelve los 13 VERIFICAR de ART-053 (APR-030). RG-017: el dueño del job de Pinning confirma qué proceso hace la validación, o el PO decide que no aplica y se aplica §3.11 |
| 7 | **ART-073** en el XPM compartido (RG-024; lista del fork, punto 17) | PIN solo SISBEN: un elemento con los ocho campos, del evento con el `asOfPeriod` mayor. PIN mixto, con un evento de otra fuente más reciente: la sección muestra solo valores de SISBEN. PIN con eventos SISBEN bajo dos documentos: dos elementos. PIN sin eventos SISBEN: lista vacía. Empate de `asOfPeriod` en un documento: qué elemento gana. Registro con `isSISBEN` y sin documento: un elemento con `tipoDocumento` y `numeroDocumento` nulos (llave `nullnull`; improbable, porque Pinning exige `standardizedId*`). Evento sin `fechaDigitacion`: `fechaEncuesta` nula. Además, puntos 9 a 11 y 14 a 16 de la lista del fork: Hydration y Data Provisioning aceptan la lista y la lista vacía; la colisión de la llave del grupo; el enricher no cambia la sección; la corrida lee el sintetizado de Colombia y escribe el XPM compartido |
| 8 | **Certificación de 4 dimensiones** antes de producción (steering 07 §5.7) | Incluye la unicidad del 0 % (RG-003): se miden los PIN nuevos creados con un documento que ya existía; si es mayor que 0 %, decide el PO antes de producción. Con ART-073 y la certificación, el PO real o el Aprobador designado aprueban la etapa State Calculation |

**Orden real de cierre.** Por las dependencias de los criterios, el orden es: 1, 2, 3, 4a, 4b, 4c, 5, 6, 4e, 4f, 7 y 8.

---

## 6. Riesgos abiertos

RG-009 (cerrado por la decisión humana PA-017) y RG-019 (cerrado sin objeto por PA-019 y por la decisión del 2026-12-03, BIT-0297) no aparecen en la tabla.

| ID | Nivel | Qué es | Quién lo cierra |
|---|---|---|---|
| RG-001 | alto | Mapeo incompleto por specs ambiguas que se arrastra a las etapas siguientes | Orquestador; APR-002 lo deja abierto hasta la auditoría de la generación de Validation |
| RG-002 | alto | `reusePin` mal declarado corrompe la asignación de PIN (heredado `true`, sin escribirlo) | Ingeniero del fork, con el dueño del job de Pinning (§5, paso 6) |
| RG-003 | alto | Mismo documento con un nombre que no coincide: el job compartido crea un PIN duplicado | Medición en la demo; si es mayor que 0 %, decide el PO antes de producción (§5, paso 8) |
| RG-004 | alto | Verificación diferida del matcher de Colombia (leído, nunca ejecutado) | Ingeniero del fork (§5, paso 6) |
| RG-005 | medio | Una salida sin Grupo/Nivel se rechazaría; no hay caso de prueba con Estado válido distinto de 0 en la muestra | Ingeniero del fork o dueño de la spec (caso en la muestra o en el fork) |
| RG-006 | alto | En un delta, una novedad rechazada no la repone el archivo siguiente (PA-010) | PO, con el DNP |
| RG-007 | medio | El volumen de ~28 M registros parece de toda la población, no de un delta | PO, con el DNP, antes de certificar |
| RG-008 | alto | Choques de nombres en el foundation y el calculation compartidos | Ingeniero del fork (lista del fork) |
| RG-010 | alto | `subscriberBlockStatus = NO_BLOQUEADO` constante podría revertir un bloqueo de QP | Dueño de QP y dueño de Data Provisioning |
| RG-011 | medio | El contador de menores no tiene fuente exacta en el reporting estándar (PA-012) | PO, dueño del reporting estándar y dueño de la spec |
| RG-012 | alto | Evidencia diferida de Validation | Ingeniero del fork (§5, paso 4a) |
| RG-013 | medio | Un mes sin novedades daría un rechazo en falso que se reportaría al DNP | Dueño del reporting estándar |
| RG-014 | alto | Evidencia diferida de Acceptance | Ingeniero del fork (§5, paso 4b) |
| RG-015 | alto | Desviación de spec §10.1: las claves `standardizedId*` nulas se omiten | Dueño de la spec y dueño del job de Pinning (§2.2, §2.3); comprobación en el fork (pasos 4c y 4e) |
| RG-016 | alto | Evidencia diferida de Curation Flow | Ingeniero del fork (§5, paso 4c) |
| RG-017 | alto | Verificación diferida de BDIIREGI/RNEC: no se sabe qué proceso la hace | Dueño del job de Pinning, o el PO si decide que no aplica (§2.3, §3.11) |
| RG-018 | alto | Un registro con `marca = 1` es visible en el XPM (PA-005) | PO real y Cumplimiento; bloquea la producción |
| RG-020 | alto | Un fallo del processor de SISBEN tumbaría el Curation Stock de todas las fuentes de Colombia | Ingeniero del fork, con el ambiente de prueba de plataforma (§5, paso 5) |
| RG-021 | alto | Evidencia diferida de Curation Stock compartido | Ingeniero del fork (§5, paso 5) |
| RG-022 | alto | Evidencia diferida de Pinning en el job compartido | Ingeniero del fork (§5, paso 4e) |
| RG-023 | alto | Evidencia diferida de Synthesis compartida | Ingeniero del fork (§5, paso 4f) |
| RG-024 | alto | Desviaciones D-S02 y D-S03 de spec §13 (`where`, `groupBy`, `select` y la sección como lista) sin la spec 1.0.4 ni la ratificación del PO real; Hydration y Data Provisioning sin confirmar la lista y la lista vacía | PO real (§2.1), dueño de la spec (§3.10) y dueños de Hydration y Data Provisioning (§2.7; §5, paso 7) |

---

## 7. Comprobación cruzada

### 7.1 Supuestos del aprobador (SUP-APR-*) que aparecen en el JSON

| ID | Dónde está en este documento |
|---|---|
| SUP-APR-01 | §2.2; §3.1 a §3.4 |
| SUP-APR-02 | §2.2; §3.5, §3.6 |
| SUP-APR-03 | §2.1 (principal), §2.2 (cofirma), §2.4 |
| SUP-APR-04 | §2.2 (principal), §2.3 (cofirma); §3.7, §3.8 |
| SUP-APR-05 | §2.3 (principal), §2.1 (cofirma); §3.11 |
| SUP-APR-06 | §2.1, como sin objeto por PA-019 (solo informativo) |
| SUP-APR-07 | §2.1, como superado y sin objeto (solo informativo) |
| SUP-APR-08 | §2.1 y §2.5, como sin objeto por PA-019 (solo informativo) |

### 7.2 Preguntas (PA-*) que aparecen en el JSON

| ID | Dónde está | Nota |
|---|---|---|
| PA-001, PA-002, PA-003 | Aviso inicial; citadas en §2 y §3 | Decisiones humanas: no se vuelven a preguntar |
| PA-004, PA-005 | §2.1; §3.10 | |
| PA-006 | §2.1 | Superada en el mecanismo por la decisión humana AJ-004 del 2026-12-03 (BIT-0294) |
| PA-007 | §2.1 | Igual a SUP-APR-06; sin objeto por PA-019 (BIT-0295) |
| PA-008 | §2.2, §2.3; §3.7 | Igual a SUP-APR-04 |
| PA-009 | §2.3; §3.11 | Igual a SUP-APR-05 |
| PA-010 | §4 | |
| PA-011 | §2.2; §3.5 | Igual a SUP-APR-02 |
| PA-012 | §2.4 (parte decidida), §4 (parte abierta); §3.12 | |
| PA-013 | §4; §5 | |
| PA-014 | §2.1; §2.2 | Igual a SUP-APR-03 y SUP-T2-001 |
| PA-015, PA-016 | §4 | |
| PA-017 | Aviso inicial; §2.7; §3.9; §5 | Decisión humana: no se vuelve a preguntar |
| PA-018 | §2.1, §2.5 | Igual a SUP-APR-08; sin objeto por PA-019 (BIT-0296) |
| PA-019 | Aviso inicial; §1; §2.1, §2.2; §3.10; §5 | Decisión humana (AJ-004): no se vuelve a preguntar |

### 7.3 Riesgos (RG-*) que aparecen en el JSON

RG-001 a RG-024, todos en §6, salvo **RG-009** (cerrado por PA-017) y **RG-019** (cerrado sin objeto por PA-019), que se explican al inicio de §6. Los de evidencia diferida (RG-012, RG-014, RG-016, RG-021, RG-022 y RG-023) tienen además su criterio de cierre en §5.

### 7.4 IDs citados que no son del JSON

Los supuestos SUP-T2-001 a SUP-T2-003 y las desviaciones D-01 a D-05, D-A01, D-C01, D-S01 (`[S]`), D-S02 y D-S03 están en `expedientes/sisben/insumos/`. Los ajustes AJ-* están en `traza-ajustes-experian.md`; las interacciones INT-* en `registro-interacciones.md`. Los hallazgos AUD-* y HF-* están en `auditorias/*.md` y en `hallazgos-framework.md`. Los eventos BIT-* están en `expedientes/sisben/bitacora.md`. Las aprobaciones APR-* y los artefactos ART-* están en el JSON.

### 7.5 Resultado

Se comprobó con un script (expresiones regulares sobre este documento, el JSON, la bitácora, `registro-interacciones.md` y las fuentes listadas en la cabecera), después de la revisión de AJ-003 y AJ-004:

- **SUP-APR-*:** el JSON tiene 8 (SUP-APR-01 a SUP-APR-08); los 8 están en el documento. SUP-APR-06, SUP-APR-07 y SUP-APR-08 quedan solo informativos (sin objeto por PA-019).
- **PA-*:** el JSON tiene 19 (PA-001 a PA-019); las 19 están en el documento. PA-019 es decisión humana real.
- **RG-*:** el JSON tiene 24 (RG-001 a RG-024); los 24 están en el documento. RG-009 y RG-019 están cerrados y se mencionan, pero no figuran en la tabla de riesgos abiertos.
- **IDs inexistentes:** ninguno. De los 166 IDs distintos que cita el documento, todos existen en las fuentes. Todos los SUP-APR-*, PA-*, RG-*, APR-* y ART-* citados existen en el JSON; los BIT-* en la bitácora y los INT-* en `registro-interacciones.md`.

**Decisiones por dueño** (principal + cofirma):

| Dueño | Principales | Cofirmas | Total |
|---|:-:|:-:|:-:|
| PO real o Aprobador designado | 9 (3 decisiones, la ratificación de D-S02 y D-S03, 4 ratificaciones N4 y el cierre de la etapa 0) | 2 | 11 |
| Dueño de la spec | 4 | 2 (y 1 aplicación: PA-019, AJ-003 y AJ-004) | 7 |
| Dueño del job de Pinning de Colombia | 1 | 1 | 2 |
| Dueño del reporting estándar | 1 | 0 | 1 |
| Dueño del framework | 0 | 0 | 0 |
| Desarrollador real | 1 | 0 | 1 |
| Plataforma, dueño de QP y dueños de Hydration y Data Provisioning | 0 | 0 | 0 (confirmaciones de §2.7, sin decisión simulada) |

Hay además filas solo informativas, que no requieren respuesta: PA-006 (superada por decisión humana), PA-007 / SUP-APR-06, PA-018 / SUP-APR-08 (en §2.1 y §2.5) y SUP-APR-07.
