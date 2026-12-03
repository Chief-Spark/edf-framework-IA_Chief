# Traza de ajustes desde el ambiente de Experian

Registro de cada cambio a los artefactos de SISBEN después de entregarlos a los repos del motor. El origen de cada cambio es la compilación, las pruebas o la ejecución en el ambiente de Experian. Aquí no se compila: los resultados los trae el usuario.

Aquí va solo el resumen. El detalle de cada paso está en `registro-interacciones.md` (INT), `expedientes/sisben/bitacora.md` (BIT), `expedientes/sisben/estado-ingesta.json` (APR) y `hallazgos-framework.md` (HF).

## Cómo fluye un ajuste

1. **Reporte.** El usuario trae el resultado de Experian (error, prueba fallida o conteo distinto) tal cual. Se registra como INT.
2. **Causa.** Se busca el origen: plantilla o script de la skill, insumo o configuración del ambiente.
3. **Corrección en la skill.** Si el defecto es del framework, se registra un HF y se corrige la skill con una prueba de regresión. Suben la versión y el CHANGELOG. Así no se repite en la próxima ingesta.
4. **Artefactos.**
    - Se regeneran con la skill corregida.
    - Un auditor independiente los revisa por diferencia.
    - Se re-aprueban según el gobierno: §3d si solo cambia el artefacto, §3c si cambia un insumo.
    - Se valida el expediente.
5. **GitHub.** Se hace un commit en la rama `sisben-corrida-v2` de cada repo `Chief-Spark/oxygen-*-chief` afectado.
6. **Bitbucket.** El usuario hace `cherry-pick -x` sobre `feature/sisben_agentico` en el repo `oxygen-*` correspondiente y lo sube.
7. **Cierre.** El ajuste queda cerrado cuando el usuario confirma en Experian que el problema desapareció.

**Ramas:**
- Framework: `claude/busy-hawking-imdf99`.
- GitHub: `sisben-corrida-v2`.
- Bitbucket: `feature/sisben_agentico`, creada desde `main`.

## Estado de las ramas por repo

| Repo del motor | GitHub `-chief` (último commit) | Bitbucket (último commit) | Compilación en Experian |
|---|---|---|---|
| validation | e66e4db | 4c0b9be1 | pendiente: recompilar con AJ-002 |
| acceptance | 84d587b | c1da2e4 | pendiente |
| curation | 0815517 | 5bbad62 (falta cherry-pick de AJ-004) | pendiente: recompilar con AJ-002 y AJ-004 (bandera `isSISBEN`) |
| pinning | 0729eeb | 8bcd2aa | no aplica: solo documentación. ART-050 y ART-053 no cambian con AJ-003/AJ-004 |
| synthesis | 68747af | e86f2e0 (falta cherry-pick de AJ-003/AJ-004) | pendiente: carga del GDD versión 1 con `isSISBEN` |
| statecalculation | 5b7e364 | 6cb68f7 (falta cherry-pick de AJ-004) | pendiente: carga de `statecalc-foundation-sisben.json` y `statecalc-aggregate-sisben.json` |

Los commits de AJ-003 y AJ-004 en los repos `-chief` y en Bitbucket se hacen después de esta re-aprobación: hasta entonces la tabla conserva los últimos commits entregados.

## Ajustes

### AJ-001 · Entrega inicial de los artefactos a los repos del motor

| Campo | Valor |
|---|---|
| Fecha | 2026-12-01 |
| Origen | Pedido del usuario: llevar los artefactos de la corrida v2 a los repos del motor |
| Qué se hizo | Se sumaron, de forma aditiva, el código, las pruebas, la configuración local y la carpeta `ingesta-sisben/` de cada etapa. Ningún elemento de otras fuentes cambió |
| Framework | 1.9.24 |
| Trazabilidad | INT-076 (GitHub), INT-077 (Bitbucket) |

Commits por repo:

| Repo | GitHub `-chief` | Bitbucket |
|---|---|---|
| validation | 6a6e202 | 995f11f4 |
| acceptance | 84d587b | c1da2e4 |
| curation | 2a143e1 | 8fe0f38 |
| pinning | 0729eeb | 8bcd2aa |
| synthesis | 1cc77eb | e86f2e0 |
| statecalculation | e752f1c | 6cb68f7 |

- **Estado:** entregado.

### AJ-002 · BUILD FAILURE en oxygen-curation: llamadas al logger ambiguas en Scala

| Campo | Valor |
|---|---|
| Fecha | 2026-12-02 |
| Reporte | `mvn` en `oxygen-curation` falla en `SISBENCurationProcessor.scala:42` y `:158` con «ambiguous reference to overloaded definition» en `Logger.warn` y `Logger.error`: las sobrecargas `(String, Any, Any)` y `(String, Object*)` aceptan la misma llamada |
| Causa | La plantilla `CurationProcessor.scala.tpl` llamaba a SLF4J con marcadores `{}` y dos argumentos. Desde Scala esa llamada es ambigua. Ninguna auditoría lo vio porque aquí no se compila |
| Hallazgo | HF-153 (P1) |
| Corrección en la skill | Las plantillas de Curation y de Validation (esta por consistencia) pasan a interpolación `s"..."`. Prueba de regresión: `tests/test_regresion_hf153.py` |
| Framework | 1.9.25, commit d4af531 |
| Re-auditoría | AUD-HF153: APROBADO CON OBSERVACIONES, sin P0 ni P1 |
| Artefactos re-aprobados (§3d, mismo riesgo) | ART-011, 012, 013 y 015 con APR-043; ART-031 con APR-044; ART-040 con APR-045 |
| Trazabilidad | INT-078 a INT-080, BIT-0284 a BIT-0289, INT-081 (traslado a Bitbucket) |

Commits por repo:

| Repo | GitHub `-chief` | Bitbucket |
|---|---|---|
| curation | 152fc47 | 5bbad62 |
| validation | e66e4db | 4c0b9be1 |

- **Estado:** pendiente de confirmar. Falta recompilar `oxygen-curation` y `oxygen-validation` en Experian.

### AJ-003 · Formato del GDD de Synthesis igual al diccionario del motor

| Campo | Valor |
|---|---|
| Fecha | 2026-12-02 |
| Reporte | El usuario pide que `domaindictionary.json` tenga la forma del diccionario del motor de su equipo: `{name, fieldType, handler}`. Decisiones humanas reales del usuario: handler `"LFP"` explícito, sin `description`, y `"version": 1`, que es la versión del diccionario real del ambiente (INT-082) |
| Causa | Convención del framework: «LFP = ausencia de la clave», `name` + `description` y `"version": 2` |
| Hallazgo | HF-154 (P2) |
| Corrección en la skill | 1.9.26: plantilla, generador, verificadores y prueba `tests/test_regresion_hf154.py`. 1.9.28 (HF-159): `verificar-claves.py` cruza el `fieldType` del GDD generado (AUD-SYN3C-05) |
| Framework | 1.9.26 (000e3e5) y 1.9.28 (8fee022) |
| Re-auditoría | AUD-HF154: APROBADO CON OBSERVACIONES. AUD-SYN3C: APROBADO CON OBSERVACIONES, siete P3 (01 a 05 aplicados en 1.9.28; AUD-HF154-01, -03 y -04 cerrados). AUD-DELTA (8fee022): Synthesis APROBADO |
| Artefactos re-aprobados (§3c, simulado) | ART-060 v1.4.0 con APR-057; ART-061 y ART-062 con APR-059; etapa synthesis con APR-060 (evidencia diferida, RG-023 con los `[PM]` version-gdd-compartido, reglas-consistencia-tipos e `isSISBEN` Boolean); transición pinning → synthesis con APR-058 |
| Trazabilidad | INT-082, INT-086, INT-088, INT-089; BIT-0301 (corrección de ART-060, cita APR-024 y APR-041), BIT-0307 (suspensión), BIT-0318, BIT-0336 a BIT-0340. Commits de la corrida: 552a48c (regeneración), 8fee022 |

Commits por repo:

| Repo | GitHub `-chief` | Bitbucket |
|---|---|---|
| synthesis | 68747af | pendiente del cherry-pick |

- **Estado:** re-aprobado en la corrida y entregado a GitHub. Pendiente: cherry-pick a Bitbucket y confirmación en Experian (carga del GDD versión 1).

### AJ-004 · State Calculation con la forma de MURIC: where, groupBy, sin domain y sin plugin

| Campo | Valor |
|---|---|
| Fecha | 2026-12-02 y 2026-12-03 |
| Reporte | El usuario entrega `statecalc-aggregate-muric.json` como modelo del artefacto que genera State Calculation (consultado como referencia; no se copia al repositorio) |
| Decisiones del usuario, 2026-12-02 (INT-083) | El ambiente de Experian **sí ejecuta `where`**: MURIC corre con `where`. Eso corrige la premisa de JDK 17 sin Nashorn de PA-003 y de spec §13 (`:347`): **PA-019**, registrada como decisión humana (BIT-0291, BIT-0292). La raíz del aggregate lleva solo `calculations`, sin `domain`. El `where` filtra con la bandera `isSISBEN`, que ya existe en el foundation compartido y que emite Curation. `groupBy` por `tipoDocumento` y `numeroDocumento`, y esos dos campos van también en el `select`. El foundation tiene la forma del compartido. Archivos `statecalc-foundation-sisben.json` y `statecalc-aggregate-sisben.json` |
| Decisión del usuario, 2026-12-03 (INT-084, sobre AUD-SC3C-01) | **Sin `plugin.recentBy`.** El orden es `asOfPeriod`, el defecto del motor (`MostRecentValue.scala:17`, `:29`), como MURIC. Motivo: con `recentBy` sin `defaultValue`, un registro que pasa el `where` sin el campo lanza NPE (`MostRecentValue.scala:22`). La intención de PA-006 (el registro más reciente) sigue, porque `asOfPeriod` sale del `asOfDate` = `FECHA_ACTUALIZACION_CNS` |
| Hallazgos | HF-155 (P1), HF-156 (P2), HF-157 (P2), HF-158 y HF-159 (P3) |
| Corrección en la skill | 1.9.27: `where` según el ambiente, archivos del equipo y bandera de fuente (HF-155 a HF-157). HF-158: `generacion.json` sin nombres internos. 1.9.28: `plugin.recentBy` opcional con `where`, aviso por mayúsculas y cruces nuevos (HF-159). Pruebas `tests/test_regresion_hf155_hf157.py` y `tests/test_regresion_hf159.py` |
| Framework | 1.9.27 (e827f28), 552a48c (HF-158 y regeneración), ae2ef50 (ART-034 v1.1.4), 1.9.28 (8fee022). Los textos de AUD-DELTA-02 a -05 todavía no tienen commit |
| Re-auditoría | AUD-CUR3C: APROBADO CON OBSERVACIONES (P1 AUD-CUR3C-01 aplicado). AUD-SC3C: APROBADO CON CONDICIONES (P1 AUD-SC3C-01 cerrado al quitar `plugin`; 02 a 10 aplicados). AUD-DELTA (8fee022): State Calculation APROBADO CON OBSERVACIONES, Curation APROBADO. AUD-DELTA-01 (P2): esta traza y la corrección de PA-006 (BIT-0294); DELTA-02 a -05 (P3) aplicados |
| Gobierno | §3c en cadena desde Curation: insumos a `propuesto` (BIT-0299 a BIT-0302); suspensión de las transiciones y etapas a `no_iniciada` (BIT-0303 a BIT-0308); correcciones sobre PA-003, PA-006, PA-007/SUP-APR-06 y PA-018/SUP-APR-08 (BIT-0293 a BIT-0296); RG-019 cerrado sin objeto (BIT-0297); RG-024 nuevo: desviaciones D-S02 y D-S03 pendientes de la spec 1.0.4, del PO real y de Hydration y Data Provisioning (BIT-0298) |
| Artefactos re-aprobados (§3c, simulado) | Curation: ART-030 v1.2.0 (APR-046), ART-034 v1.1.4 (APR-047), ART-031 a ART-033 (APR-049), ART-040 (APR-051); etapas curation_flow (APR-050) y curation_stock (APR-053). Pinning sin cambios en sus artefactos; etapa re-aprobada (APR-056). State Calculation, N4 con el PO simulado: ART-070 v1.2.0 (APR-061), ART-071 (APR-063), ART-072 (APR-064). Transiciones: APR-048, APR-052, APR-054, APR-055, APR-058 y APR-062. ART-073 sigue ausente: es la prueba en el fork |
| Trazabilidad | INT-083 a INT-089; BIT-0291 a BIT-0345 |

Commits por repo:

| Repo | GitHub `-chief` | Bitbucket |
|---|---|---|
| curation | 0815517 | pendiente del cherry-pick |
| synthesis | 68747af | pendiente del cherry-pick |
| statecalculation | 5b7e364 | pendiente del cherry-pick |

- **Estado:** re-aprobado en la corrida (aprobaciones simuladas; las N4 las ratifica el PO real), entregado a GitHub; pendiente: cherry-pick a Bitbucket y confirmación en Experian. State Calculation sigue `en_progreso`: falta ART-073 en el fork.

<!-- Plantilla para el próximo ajuste:

### AJ-00N · <título corto>

| Campo | Valor |
|---|---|
| Fecha | |
| Reporte | resultado de Experian, tal cual: archivo:línea y mensaje |
| Causa | |
| Hallazgo | HF-nnn, o «no es del framework» (ambiente o insumo) |
| Corrección en la skill | plantilla o script y prueba de regresión |
| Framework | versión y commit |
| Re-auditoría | AUD-... y su dictamen |
| Artefactos re-aprobados | ART-... con APR-..., por §3d o §3c |
| Trazabilidad | INT-..., BIT-... |

Commits por repo:

| Repo | GitHub `-chief` | Bitbucket |
|---|---|---|
| | | |

- **Estado:** pendiente de confirmar, o cerrado (con la evidencia de Experian).
-->
