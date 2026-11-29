# Paquete de confirmación: ingesta SISBEN IV, corrida autónoma v2

| Campo | Valor |
|---|---|
| Fecha | 2026-11-29 |
| Para | PO (o Aprobador designado), dueño de la spec, dueño del job de Pinning de Colombia, plataforma, dueño del reporting estándar y dueño de QP |
| Fuentes | `expedientes/sisben/estado-ingesta.json` (42 aprobaciones, 18 preguntas, 23 riesgos), `informe-ejecucion.md`, `auditorias/*.md`, `expedientes/sisben/insumos/*`, `fuentes/hu-sisben.md` y `fuentes/spec-sisben.md` 1.0.3, `decisiones-externas/` y `propuestas/statecalc/lista-verificacion-fork.md` |
| Datos | Solo sintéticos. Este documento no contiene datos personales ni datos reales |

> **Aviso importante.** Todas las aprobaciones de esta corrida son **simuladas**: las dio el aprobador simulado `SIM-DEV-01` (como Desarrollador) y `SIM-PO-01` (como PO, en las de nivel N4). No reemplazan una aprobación humana. Las únicas decisiones humanas reales son **PA-001, PA-002 y PA-003** (documentos de `decisiones-externas/`) y **PA-017** (respuesta de plataforma sobre Curation Stock). Esas cuatro no se vuelven a preguntar.

---

## 1. Resumen

**Qué se hizo.** Se corrió de punta a punta, desde cero, la ingesta mensual SISBEN IV con la HU y la spec 1.0.3 (sintéticas) y el framework EDF, que las auditorías llevaron de la 1.9.16 a la 1.9.24. Cada etapa tuvo un generador y un auditor independiente. No hubo pipeline ni fork: no se compiló Scala ni Java y nada se ejecutó en un ambiente. Por eso ninguna etapa tiene evidencia de ejecución real.

**Alineación con 1.9.24.** Al cierre se re-aprobaron por §3d-bis (revisión no sustantiva, mismo riesgo) los artefactos que habían quedado con el framework anterior: ART-050 v1.2.0 (APR-038), ART-034 v1.1.3 (APR-039), ART-053 (APR-040), ART-060 v1.2.0 (APR-041) y ART-062 (APR-042). Ningún valor desplegable cambió y no se reabrió ninguna etapa. Ver `informe-ejecucion.md`, adenda de §7.

**Estado por etapa.**

| Etapa | Estado | Aprobación de la etapa (simulada) | Evidencia de ejecución |
|---|---|---|---|
| 0 · Análisis | aprobada | APR-002 | No aplica (la etapa no corre en el pipeline) |
| 1 · Validation | aprobada | APR-008 | Diferida: RG-012 |
| 2 · Acceptance | aprobada | APR-012 | Diferida: RG-014 |
| 3a · Curation Flow | aprobada | APR-019 | Diferida: RG-016 |
| 3b · Curation Stock | aprobada (Stock compartido de Colombia, PA-017) | APR-026 | Diferida: RG-021 |
| 4 · Pinning | aprobada (job compartido, PA-002) | APR-031 | Diferida: RG-022 |
| 5 · Synthesis | aprobada | APR-034 | Diferida: RG-023 |
| 6 · State Calculation | **en curso** | Ninguna. ART-070, ART-071 y ART-072 aprobados por el PO simulado (APR-025, APR-036, APR-037) y transición APR-035 | Falta ART-073, que solo se puede hacer en el fork |

Siete etapas están aprobadas con aprobación **simulada**; seis de ellas con evidencia **diferida** (la etapa 0 no la necesita). State Calculation no se puede aprobar en esta corrida: es N4, la evidencia diferida no aplica a ella y su aprobación es del PO real o del Aprobador designado.

**Qué se pide a cada persona.**

| Persona | Qué se le pide | Detalle |
|---|---|---|
| PO real o Aprobador designado | Confirmar o rechazar 6 decisiones simuladas, ratificar las 4 aprobaciones N4 (APR-025, APR-035, APR-036, APR-037) y dar el cierre formal de la etapa 0; cofirmar 2 | §2.1 |
| Dueño de la spec | Confirmar 4 decisiones, cofirmar 2, aplicar 1 y redactar la versión 1.0.4 | §2.2 y §3 |
| Dueño del job de Pinning de Colombia | Confirmar 1 decisión (BDIIREGI) y cofirmar 1 (omisión de claves nulas) | §2.3 |
| Dueño del reporting estándar | Confirmar 1 decisión (contador de menores) | §2.4 y §4 |
| Dueño del framework y Desarrollador real | Cofirmar 1 (SUP-APR-08) y confirmar 1 (SUP-T2-003), respectivamente | §2.5 y §2.6 |
| Plataforma | Ninguna decisión simulada; apoyo a las pruebas del fork | §2.7 y §5 |
| Dueño de QP | Ninguna decisión simulada; responder PA-013 y RG-010 | §2.7, §4 y §6 |

**Por qué no se puede certificar sin esas respuestas.** Las aprobaciones simuladas habilitan la propuesta y la auditoría, pero no la integración al fork, la certificación ni la producción:

- APR-031 exige que los dueños reales confirmen SUP-APR-02 a SUP-APR-05 antes de integrar al fork o certificar.
- RG-015 (omisión de claves nulas) y RG-017 (BDIIREGI) bloquean la integración y la certificación de Curation y Pinning hasta que confirmen sus dueños.
- APR-025, APR-035, APR-036 y APR-037 dicen de forma expresa que no habilitan la integración al foundation compartido, la certificación ni la producción mientras el PO real no las ratifique.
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
| PA-005 | Un registro con `marca = 1` («excluido de publicación») llega a `#sisben` como cualquier otro; el XPM no lo refleja ni lo oculta. Riesgo asociado: RG-018 (lo decide también Cumplimiento) | HU R-11 (la marca no filtra), catálogo 203 (código 1 de tipo MARCA) y §13 sin la marca (respuesta de PA-005, BIT-0171) | Ocultarlo exige `where` o código, excluidos por JDK 17 y PA-003: es decisión de alcance ([A:CQ-006]) y §3c de ART-070. Mientras tanto RG-018 bloquea la producción | ☐ Confirmo ☐ Rechazo — Comentario: |
| PA-006 | El orden de la sección (`plugin.recentBy`) usa `fechaActualizacionCns` | Es la As-Of-Date (spec §3 pos. 22), obligatoria con sev. 1, el criterio de duplicados de §6 y un nombre propio de SISBEN (respuesta de PA-006, BIT-0173) | §3c de ART-070 (APR-025: este insumo no admite §3d-bis); se regeneran ART-071 y ART-072 | ☐ Confirmo ☐ Rechazo — Comentario: |
| PA-007 · SUP-APR-06 (desviación D-S01) | Un PIN sin eventos SISBEN recibe la sección `#sisben` con sus seis atributos nulos. Una sección toda nula significa «sin información SISBEN» | Sin `where` (JDK 17) no hay forma de evitarlo por configuración; se aparta de spec §13 y HU §5.6 (respuesta de PA-007, BIT-0174; cabecera D-S01 de `yaml-skill-statecalc.yaml`) | Exigir que esos PIN no reciban la sección es alcance: la etapa State Calculation se bloquea y el cambio va por §3c de ART-070 ([A:CQ-006]) | ☐ Confirmo ☐ Rechazo — Comentario: |
| PA-018 · SUP-APR-08 (cofirma: dueño del framework, §2.5) | Dos entradas DERIVED que leen `fechaActualizacionCns`: una con `defaultValue "0"` y sin alias, solo para ordenar; otra sin `defaultValue` con alias `fechaModificacion`, que es la que se publica. Resultado: seis nulos y ningún 0 para un PIN sin eventos SISBEN. Precondición crítica: `aliasEnabled = true` | El `defaultValue "0"` también se aplicaba al alias y daba `fechaModificacion = 0` (año 1970); esta opción no cambia Curation ni Synthesis (respuesta de PA-018, BIT-0184) | Se vuelve a decidir entre la alternativa (B) de la auditoría (ordenar por `fechaCorte`) y SUP-APR-07. Siempre §3c de ART-070. Si se elige SUP-APR-07, además §3c del insumo de Curation (ART-030), §3d de ART-002 y cambio del GDD de Synthesis | ☐ Confirmo ☐ Rechazo — Comentario: |
| SUP-APR-07 (superado, solo informativo) | Curation publicaba una clave técnica propia, `ordenSisben`, solo para ordenar la sección | Se decidió primero para resolver PA-018. La auditoría de State Calculation mostró que había una alternativa sin cambiar Curation, y SUP-APR-08 la reemplazó; SUP-APR-07 quedó marcado `[S]` (superado) (respuesta de PA-018; `auditorias/statecalc.md` §4) | No se pide confirmarlo. Solo vuelve a considerarse si se rechaza SUP-APR-08 | No requiere respuesta |
| PA-014 · SUP-APR-03 → SUP-T2-001 (cofirma: dueño de la spec) | Un delta sin novedades, o con todas sus filas filtradas, se **rechaza** en Acceptance (`aceptar_cuerpo_vacio: false`; `accept` sin cambios). En el insumo de Acceptance es el supuesto SUP-T2-001 | Las fuentes no definen el FQS 0/0; rechazar es el comportamiento del motor y conserva la alarma ante un error real de extracción; aceptar cambiaría el criterio de aceptación (respuesta de PA-014, BIT-0095) | Si se elige aceptar el cuerpo vacío (opción b): §3c del insumo de Acceptance (ART-020) con riesgo alto, porque cambia `accept`; se regeneran ART-021 a ART-023. Ver también RG-013 | ☐ Confirmo ☐ Rechazo — Comentario: |
| APR-025 (ratificación N4) | El PO simulado aprobó el insumo de State Calculation (ART-070 v1.1.0) con riesgo crítico | Re-auditoría `statecalc.md` §7.1 APROBADO; el verificador en modo Colombia dio OK y los controles negativos confirman la excepción HF-130 (APR-025) | ART-070 vuelve a `propuesto` por §3c (sin excepción: es crítico); se suspende APR-035 y se regeneran ART-071 y ART-072 | ☐ Ratifico ☐ No ratifico — Comentario: |
| APR-035 (ratificación N4) | Transición Synthesis → State Calculation, con riesgo crítico | Lista de verificación de la transición completa; PA-004 a PA-007 y PA-018 resueltas como decisiones simuladas; evidencia diferida aguas arriba (APR-035) | La transición queda sin habilitar y no se integra nada al foundation ni al calculation compartidos. Si la causa está en el insumo, §3c de ART-070. Las etapas anteriores no se reabren | ☐ Ratifico ☐ No ratifico — Comentario: |
| APR-036 (ratificación N4) | Aprobación de ART-071 (siete entradas DERIVED para el foundation compartido de Colombia) | `statecalc.md` §8.1 APROBADO; reproduce ART-070 y SUP-APR-08; verificador OK (APR-036) | ART-071 no se integra. Si la causa está en el insumo, §3c de ART-070; si solo está en la generación, se regenera ART-071 y se vuelve a auditar | ☐ Ratifico ☐ No ratifico — Comentario: |
| APR-037 (ratificación N4) | Aprobación de ART-072 (sección `sisben` con MOST_RECENT_VALUE, los seis atributos y `plugin.recentBy`, sin `where` ni `groupBy`) | §8.1 APROBADO; el riesgo HF-131 no bloquea porque ART-073 detecta el fallo silencioso (APR-037). Si la prueba de entrada falla, el plan B de RG-019 (`groupBy [dataSource]` o código) es decisión del PO real | ART-072 no se integra. Cualquier cambio de la sección, incluido el plan B de RG-019, va por §3c de ART-070 | ☐ Ratifico ☐ No ratifico — Comentario: |
| APR-002 (cierre formal pendiente) | Cierre formal de la etapa 0 (análisis), que el PO simulado no podía dar | APR-002, condición 1: «Cierre formal de la etapa 0 por el PO real pendiente [PM]» | Si objeta un mapeo o el alcance, se revisan ART-001 a ART-004 por §3d; si eso cambia un insumo de etapa, §3c de ese insumo | ☐ Cierro ☐ Objeto — Comentario: |
| SUP-APR-05 (cofirma; principal en §2.3) | BDIIREGI/RNEC es una dependencia externa a Pinning de SISBEN | Ver §2.3 | Si SISBEN tiene que hacerla, es una decisión de alcance del PO (ver §2.3) | ☐ Confirmo ☐ Rechazo — Comentario: |
| PA-012 (cofirma; principal en §2.4) | El contador «REGISTROS MENORES DE EDAD» no es salida de Validation | Ver §2.4 | Ver §2.4 | ☐ Confirmo ☐ Rechazo — Comentario: |

### 2.2 Dueño de la spec

| ID | Qué se decidió | Por qué (fuente) | Si se rechaza | Respuesta |
|---|---|---|---|---|
| SUP-APR-01 (desviaciones D-01 a D-04) | Si el cuerpo de la spec (§2 RA-02 a RA-04, §3 pos. 15, §4 RV-SIS-05) y la HU difieren de los literales del Anexo A, prevalecen el cuerpo y la HU. Por eso el insumo de Validation se aparta del Anexo A en D-01 a D-04 | El Anexo A no traía las reglas de fecha del nombre (RA-02 a RA-04) y su lista literal de ceros dejaba pasar números con espacios internos sin código (AUD-E0-01, AUD-E0-02; APR-003, condición 3) | D-01 y D-02 cambian valores desplegables: §3c del insumo de Validation (ART-010), con regeneración de ART-011 a ART-015 y nueva aprobación de la transición. D-03 (supuestos resueltos) y D-04 (fixture) no cambian desplegables: §3d-bis. Varios escenarios de HU §5.1 dejarían de cumplirse | ☐ Confirmo ☐ Rechazo — Comentario: |
| PA-011 · SUP-APR-02 (desviaciones D-05 y D-A01) | Opción (a): se amplía el `filePattern` (marca de tiempo opcional) para que el archivo sin marca llegue al processor y se rechace con SISBEN_ERR_024. Acceptance usa el mismo `filePattern` (D-A01). La regex del nombre (RA-01) no cambia | Con el patrón de spec §2 el archivo sin marca no se procesa ni recibe ERR_024 y vuelve a quedar en `prepared/`; HU R-01 y HU §5.1 se contradicen (respuesta de PA-011, BIT-0060; AUD-V-03) | Opción (b): se revierten D-05 y D-A01 por §3c en los dos insumos (ART-010 y ART-020), con regeneración de ART-011 a ART-015 y ART-021 a ART-023, y se reescribe el escenario «Archivo sin marca de tiempo se rechaza» de HU §5.1 | ☐ Confirmo ☐ Rechazo — Comentario: |
| PA-008 · SUP-APR-04 (desviación D-C01; cofirma: dueño del job de Pinning, §2.3) | Las claves `standardizedIdType`, `standardizedIdNumber` y `standardizedIdName` se **omiten** del evento curado cuando son nulas (nunca salen con `null`). Las demás claves de §10.1 siguen saliendo con `null` | Contrato Curation → Pinning (steering 11 §3: «nunca null») y riesgo `[P]` de que un `null` explícito detenga el job compartido de Pinning de todas las fuentes (respuesta de PA-008, BIT-0125; RG-015) | Si se elige publicar `null`: §3c del insumo de Curation (ART-030) y PA-008 se reabre como bloqueante de Curation Flow y de Pinning, con escalamiento N3/N4. Afecta a ART-031 a ART-034, ART-050 y ART-053 | ☐ Confirmo ☐ Rechazo — Comentario: |
| SUP-T2-002 | Acceptance usa la condición `FQS_BAJO_UMBRAL_SISBEN` y el código de rechazo `SISBEN_ACC_001` | Convención del analista, 14 caracteres como los códigos de spec §8; falta registrarlo en la spec (cabecera de `source-spec-acceptance.yaml`; PA-016) | Otro nombre o código cambia un valor desplegable, así que no cabe §3d-bis: §3c de ART-020 y regeneración de ART-021 a ART-023 | ☐ Confirmo ☐ Rechazo — Comentario: |
| PA-014 · SUP-APR-03 (cofirma; principal en §2.1) | Rechazo del delta con cuerpo vacío | Ver §2.1 | Ver §2.1 | ☐ Confirmo ☐ Rechazo — Comentario: |
| PA-012 (cofirma; principal en §2.4) | El contador de menores es del reporting estándar | Ver §2.4 | Ver §2.4 | ☐ Confirmo ☐ Rechazo — Comentario: |
| PA-007 · SUP-APR-06 (aplicación) | Si el PO confirma, el dueño de la spec corrige §13 y HU §5.6 | Respuesta de PA-007 | Ver §2.1 y §3.10 | ☐ Aplico ☐ No aplico — Comentario: |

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
| PA-018 · SUP-APR-08 (cofirma; principal en §2.1) | La regla del framework que prohíbe repetir un `name` admite una excepción estrecha (HF-130, ya aplicada en la 1.9.23) para las dos entradas `fechaActualizacionCns` | La respuesta de PA-018 nombra como dueños reales al PO y al dueño del framework | Ver §2.1 | ☐ Confirmo ☐ Rechazo — Comentario: |

### 2.6 Desarrollador real

| ID | Qué se decidió | Por qué (fuente) | Si se rechaza | Respuesta |
|---|---|---|---|---|
| SUP-T2-003 | `customReasonForAutomaticRejectionEnabled: false`, el valor por defecto del motor: un marcador de archivo se rechaza con su nombre como motivo, sin código propio | Spec RQ-05 no pide código para los marcadores (cabecera de `source-spec-acceptance.yaml`; `acceptance.md`, tabla de supuestos) | Pasar a `true` cambia un valor desplegable: §3c de ART-020 y regeneración de ART-021 a ART-023 | ☐ Confirmo ☐ Rechazo — Comentario: |

El JSON no nombra un dueño individual para SUP-T2-003; `informe-ejecucion.md` §5 asigna SUP-T2-001 a SUP-T2-003 a «PO / dueño de la spec / Desarrollador», en ese orden.

### 2.7 Plataforma y dueño de QP

- **Plataforma.** No tiene decisiones simuladas que confirmar. Su decisión sobre Curation Stock (PA-017) es humana y no se vuelve a preguntar. Se le pide apoyo en el fork (§5): ambiente de prueba con datos sintéticos, Stock compartido y despliegue conjunto del JAR y el bloque.
- **Dueño de QP.** No tiene decisiones simuladas que confirmar. Se le pide responder PA-013 (§4) y RG-010 (§6).

---

## 3. Propuesta de cambios para la spec y la HU 1.0.4

Cada cambio se aplica **solo si se confirma** la decisión que lo origina (§2). Si la decisión se rechaza, el cambio no se aplica y rige lo que diga la columna «Si se rechaza». Después de aplicar 3.1 a 3.6 hay que volver a verificar el Anexo A (cambio 3.15).

### 3.0 Spec y HU, cabecera, «Versión / fecha» y nueva fila «Cambios en 1.0.4»

- **Texto actual:** «1.0.3 / 2026-11-29».
- **Texto propuesto:** «1.0.4 / <fecha>» y una fila nueva: «Cambios en 1.0.4 | Confirmaciones de la corrida v2 de SISBEN: Anexo A con D-01 a D-05; `filePattern` con marca de tiempo opcional en Validation y Acceptance; omisión de las claves `standardizedId*` nulas (§10.1, §10.4); §13 con el orden, los nulos y sin `idEstado`; §14 frente a los directorios compartidos; HU §5.1, §5.4 y §5.6 alineadas».
- **Origen:** todas las decisiones de este apartado.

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
- **Nota:** las rutas de §14 son de solo lectura y no cambian ningún valor desplegable; las casillas afectadas del contrato (ART-034) ya se corrigieron por §3d-bis (APR-029) y se re-aprobaron al alinear con 1.9.24 (ART-034 v1.1.3, APR-039).

### 3.10 Spec, §13, y HU §5.6 (PA-004, PA-006, PA-007 / SUP-APR-06, PA-018 / SUP-APR-08)

- **Texto actual (§13, primera viñeta):** «La sección se genera para todo PIN con eventos SISBEN y toma el valor más reciente de cada campo (§12)».
- **Texto propuesto:** «La sección toma los valores del evento SISBEN más reciente del PIN según `fechaActualizacionCns` (la As-Of-Date, §3 pos. 22). Como State Calculation corre sin `where`, un PIN sin eventos SISBEN también recibe la sección, con sus seis atributos nulos y sin ningún valor por defecto (ningún 0). Una sección toda nula significa "sin información SISBEN"; en un PIN con eventos SISBEN, `grupoSisben` y `nivelSisben` nunca son nulos (sev. 1). Un PIN que no viene en un corte conserva su sección; las salidas llegan como cambio de `Estado` (§10.3)».
- **Texto propuesto (viñeta nueva):** «La sección no publica `idEstado`: una salida del DNP (Estado 10 o 40 a 91) actualiza los seis atributos con los del último evento, y la persona sigue mostrando grupo y nivel».
- **Texto actual (HU §5.6):** solo el escenario «Sección generada» para «un PIN con al menos un evento SISBEN».
- **Texto propuesto (HU §5.6, dos escenarios nuevos):**

  ```gherkin
    Scenario: PIN sin eventos SISBEN
      Given un PIN sin ningún evento SISBEN
      Then el XPM tiene la sección "#sisben" con sus seis atributos nulos y ningún valor 0

    Scenario: Orden por fecha de actualización CNS
      Given un PIN con eventos SISBEN y un evento más reciente de otra fuente
      Then la sección "#sisben" muestra los valores del evento SISBEN con mayor fechaActualizacionCns
  ```

- **Origen:** PA-004 (sin `idEstado`), PA-006 (orden), PA-007 / SUP-APR-06 y D-S01 (sección con nulos), PA-018 / SUP-APR-08 (ningún 0), RG-019 y el caso mixto de ART-073 (AUD-SC-07).
- **Nota para el dueño de la spec:** el insumo usa `sisben` como nombre de la sección y la spec dice `#sisben`; esa forma está marcada `[P]` (APR-037, AUD-SC-05). Conviene que la 1.0.4 diga cuál es el nombre visible.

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
- **Al fusionar, el ingeniero verifica:** el orden de los bloques del inner y que no se capture ningún bloque de QP (PA-013); una sola entrada de la tabla 202 en el inner de lookups (HF-54); que `standardizedId*`, `currentParty*` y `subscriberBlock*` no existan ya en el dictionary del fork (HF-119); los 34 nombres del GDD frente al GDD del fork (HF-134); los nombres y aliases del foundation y la sección `sisben` del calculation compartidos (RG-008).

| Paso | Qué se hace | Criterio de cierre |
|---|---|---|
| 1 | **Compilar y correr las pruebas.** Hoy la compilación consta como no ejecutada (APR-007, APR-011, APR-018) | Compilación y `mvn test` del fork en verde, incluidas `SISBENValidationProcessorSpec`, `SISBENAcceptanceExpressionsSpec`, `SISBENCurationProcessorSpec`, `TransformacionesSpec` y una prueba con un `TaggedValidatedEvent` real. Cubre el criterio (d) de RG-012, RG-014 y RG-016 y el criterio (3) de RG-021 |
| 2 | **Prueba de entrada de `plugin.recentBy` (HF-131).** Una sección MOST_RECENT_VALUE con `plugin.recentBy`, antes de ART-073 | La etapa arranca y el orden sigue `fechaActualizacionCns`. Si falla de forma ruidosa (la etapa no arranca) o silenciosa (el orden cae a `asOfPeriod`), se activa el plan B de RG-019, que decide el PO real (§2.1, APR-037) |
| 3 | **`aliasEnabled = true`** en la configuración de Colombia (`computeAliasInFoundation`). En el mismo paso: modo delta (`deltaMode`, `deltaModeAccountLevel`, `doesComputeXpm`) y JDK 17 del runtime (lista del fork, puntos 1, 4 y 8) | Valor confirmado. Sin él, `fechaEncuesta` y `fechaModificacion` salen nulas para todos los PIN |
| 4a | **DAG de Validation** sobre la muestra sintética (RG-012) | (a) `daily-validation` con salida observada en `validation/validated/`, joblog, identificadores de clúster y de paso, y quién lo reporta; (b) conteos de spec §15: 21 / 1 / 20 / 1 con ERR_016 / 0 duplicados / RQS 0,95; (c) el archivo sin marca genera `errorInFileName` con SISBEN_ERR_024; (d) paso 1; (e) Zephyr de HU §5.1, salvo «el log incrementa» |
| 4b | **DAG de Acceptance** sobre la salida validada (RG-014, después de RG-012) | (a) `acceptance-curation-flow` con salida observada en `acceptance/accepted/`; (b) 20 / 19 aceptados / 1 rechazado / 0,95, con el menor fuera del FQS; (c) el archivo sin marca llega a `rejected/files/` (HU §5.1 de punta a punta); (d) paso 1; (e) Zephyr de HU §5.2 |
| 4c | **DAG de Curation Flow** sobre los aceptados (RG-016, después de RG-014) | (a) salida en `curation/curated/flow` con el marcador `ready-curate`; (b) 19 eventos curados, 0 `registro:ERROR_INTERNO` y las advertencias esperadas; (c) el evento en S3 conserva la omisión de D-C01; (d) paso 1; (e) HF-54, HF-119 y el CSV de la tabla 202 en su ruta; (f) Zephyr de HU §5.3 |
| 4d | **DAG de Curation Stock** (RG-021) | Se hace en el paso 5 |
| 4e | **Job compartido de Pinning** con los curados sintéticos (RG-022, después de RG-016 y RG-021, y **después del paso 6**) | (1) RG-004 cerrado; (2) RG-017 cerrado; (3) un evento sin `standardizedIdName` o sin `standardizedIdType` no falla y recibe PIN nuevo (RG-015); (4) medición de RG-003; (5) Zephyr de HU §5.4 |
| 4f | **Synthesis compartida** con los pineados sintéticos (RG-023, después de RG-022) | (1) al menos dos deltas de SISBEN y otra fuente; (2) gana el evento más reciente por campo y la salida de la otra fuente no cambia; (3) ningún evento de SISBEN llega con `inferredAsDeleted` y se confirma el valor vigente de `shouldFilterDeletedEvents` (AUD-S-09); (4) GDD sin nombres duplicados (HF-134); (5) claves nulas omitidas según el insumo (RG-015); (6) Zephyr de HU §5.5 |
| 5 | **Stock compartido con otra fuente y reversión** (RG-020 y RG-021, después de RG-016). Requiere el ambiente de prueba de plataforma | `collection-stock` sobre un `ACCEPTED_DIRECTORY` de prueba con al menos dos deltas sintéticos de SISBEN y otra fuente: sin «Full curation FAILED»; conteo de SISBEN en `curatedDir/stock` igual a la suma de aceptados; salida de la otra fuente igual a la de una corrida sin SISBEN; `flow/` archivado. Un evento ilegible de SISBEN no tumba el job. JAR con `SISBENCurationProcessor` en la misma entrega que el bloque. Reversión probada: retirar el bloque y la entrada de lookup sin tocar las demás fuentes |
| 6 | **Verificación del matcher (RG-004) y de BDIIREGI (RG-017)** | RG-004: en el fork, `ColombiaIdentityMatcher`, `identifying-attributes-new.json`, `reusePin = true`, `curatedDir` compartido con la salida de SISBEN (PA-017), HBase y ningún `*-common-application.conf` tocado; el ingeniero resuelve los 13 VERIFICAR de ART-053 (APR-030). RG-017: el dueño del job de Pinning confirma qué proceso hace la validación, o el PO decide que no aplica y se aplica §3.11 |
| 7 | **ART-073** en el XPM compartido (RG-019) | PIN de otra fuente: sección con seis nulos y ningún 0. PIN mixto **discriminante**: un evento de otra fuente más reciente (por `asOfPeriod`) que el último de SISBEN, y la sección muestra el evento SISBEN más reciente por `fechaActualizacionCns` (AUD-SC-07). Resultado independiente del orden de las dos entradas `fechaActualizacionCns`. Además, puntos 5, 6, 7 y 9 de la lista del fork: ninguna otra fuente emite `fechaActualizacionCns`; si el XPM o Hydration descartan las secciones todo nulas; el enricher no cambia la sección; la corrida lee el sintetizado de Colombia y escribe el XPM compartido |
| 8 | **Certificación de 4 dimensiones** antes de producción (steering 07 §5.7) | Incluye la unicidad del 0 % (RG-003): se miden los PIN nuevos creados con un documento que ya existía; si es mayor que 0 %, decide el PO antes de producción. Con ART-073 y la certificación, el PO real o el Aprobador designado aprueban la etapa State Calculation |

**Orden real de cierre.** Por las dependencias de los criterios, el orden es: 1, 2, 3, 4a, 4b, 4c, 5, 6, 4e, 4f, 7 y 8.

---

## 6. Riesgos abiertos

RG-009 está cerrado por la decisión humana PA-017 y no aparece en la tabla.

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
| RG-019 | alto | Dos entradas DERIVED con el mismo `name` para separar orden y publicación (SUP-APR-08), comportamiento no ejecutado | PO real y prueba en el fork (§5, pasos 2, 3 y 7) |
| RG-020 | alto | Un fallo del processor de SISBEN tumbaría el Curation Stock de todas las fuentes de Colombia | Ingeniero del fork, con el ambiente de prueba de plataforma (§5, paso 5) |
| RG-021 | alto | Evidencia diferida de Curation Stock compartido | Ingeniero del fork (§5, paso 5) |
| RG-022 | alto | Evidencia diferida de Pinning en el job compartido | Ingeniero del fork (§5, paso 4e) |
| RG-023 | alto | Evidencia diferida de Synthesis compartida | Ingeniero del fork (§5, paso 4f) |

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
| SUP-APR-06 | §2.1, §2.2; §3.10 |
| SUP-APR-07 | §2.1, como superado por SUP-APR-08 (solo informativo) |
| SUP-APR-08 | §2.1 (principal), §2.5 (cofirma); §3.10 |

### 7.2 Preguntas (PA-*) que aparecen en el JSON

| ID | Dónde está | Nota |
|---|---|---|
| PA-001, PA-002, PA-003 | Aviso inicial; citadas en §2 y §3 | Decisiones humanas: no se vuelven a preguntar |
| PA-004, PA-005, PA-006 | §2.1; §3.10 | |
| PA-007 | §2.1, §2.2; §3.10 | Igual a SUP-APR-06 |
| PA-008 | §2.2, §2.3; §3.7 | Igual a SUP-APR-04 |
| PA-009 | §2.3; §3.11 | Igual a SUP-APR-05 |
| PA-010 | §4 | |
| PA-011 | §2.2; §3.5 | Igual a SUP-APR-02 |
| PA-012 | §2.4 (parte decidida), §4 (parte abierta); §3.12 | |
| PA-013 | §4; §5 | |
| PA-014 | §2.1; §2.2 | Igual a SUP-APR-03 y SUP-T2-001 |
| PA-015, PA-016 | §4 | |
| PA-017 | Aviso inicial; §2.7; §3.9; §5 | Decisión humana: no se vuelve a preguntar |
| PA-018 | §2.1, §2.5; §3.10 | Igual a SUP-APR-08 |

### 7.3 Riesgos (RG-*) que aparecen en el JSON

RG-001 a RG-023, todos en §6, salvo **RG-009**, que está cerrado por PA-017 y se explica al inicio de §6. Los de evidencia diferida (RG-012, RG-014, RG-016, RG-021, RG-022 y RG-023) tienen además su criterio de cierre en §5.

### 7.4 IDs citados que no son del JSON

Los supuestos SUP-T2-001 a SUP-T2-003 y las desviaciones D-01 a D-05, D-A01, D-C01 y D-S01 están en `expedientes/sisben/insumos/`. Los hallazgos AUD-* y HF-* están en `auditorias/*.md` y en `hallazgos-framework.md`. Los eventos BIT-* están en `expedientes/sisben/bitacora.md`. Las aprobaciones APR-* y los artefactos ART-* están en el JSON.

### 7.5 Resultado

Se comprobó con un script (expresiones regulares sobre este documento, el JSON y las fuentes listadas en la cabecera):

- **SUP-APR-*:** el JSON tiene 8 (SUP-APR-01 a SUP-APR-08); los 8 están en el documento.
- **PA-*:** el JSON tiene 18 (PA-001 a PA-018); las 18 están en el documento.
- **RG-*:** el JSON tiene 23 (RG-001 a RG-023); los 23 están en el documento. RG-009 está cerrado y se menciona, pero no figura en la tabla de riesgos abiertos.
- **IDs inexistentes:** ninguno. De los 139 IDs distintos que cita el documento, todos existen en las fuentes. Todos los SUP-APR-*, PA-*, RG-*, APR-* y ART-* citados existen en el JSON.

**Decisiones por dueño** (principal + cofirma):

| Dueño | Principales | Cofirmas | Total |
|---|:-:|:-:|:-:|
| PO real o Aprobador designado | 11 (6 decisiones, 4 ratificaciones N4 y el cierre de la etapa 0) | 2 | 13 |
| Dueño de la spec | 4 | 2 (y 1 aplicación: PA-007) | 6 |
| Dueño del job de Pinning de Colombia | 1 | 1 | 2 |
| Dueño del reporting estándar | 1 | 0 | 1 |
| Dueño del framework | 0 | 1 | 1 |
| Desarrollador real | 1 | 0 | 1 |
| Plataforma y dueño de QP | 0 | 0 | 0 |

Hay además una fila solo informativa, SUP-APR-07, que no requiere respuesta.
