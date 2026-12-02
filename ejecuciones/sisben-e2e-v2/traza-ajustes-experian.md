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
| curation | 152fc47 | 5bbad62 | pendiente: recompilar con AJ-002 |
| pinning | 0729eeb | 8bcd2aa | no aplica: solo documentación |
| synthesis | 1cc77eb | e86f2e0 | pendiente: carga de configuración |
| statecalculation | e752f1c | 6cb68f7 | pendiente: carga de configuración |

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

### AJ-003 · Formato del GDD de Synthesis igual al diccionario del motor (en curso)

| Campo | Valor |
|---|---|
| Fecha | 2026-12-02 |
| Reporte | El usuario pide que `domaindictionary.json` tenga la forma del diccionario del motor de su equipo: `{name, fieldType, handler}`. Decisiones del usuario: handler `"LFP"` explícito, sin `description`, y `"version": 1`, que es la versión del diccionario real del ambiente |
| Causa | Convención del framework: «LFP = ausencia de la clave», `name` + `description` y `"version": 2` |
| Hallazgo | HF-154 (P2) |
| Corrección en la skill | 1.9.26 (sin cerrar): plantilla, generador, verificadores y prueba `tests/test_regresion_hf154.py` |
| Re-auditoría | AUD-HF154: APROBADO CON OBSERVACIONES. Gobierno por §3c, no §3d-bis: suspende pinning→synthesis y, en cadena, synthesis→state_calculation |
| Artefactos | ART-060 v1.3.0, ART-061 y ART-062 regenerados, **pendientes de re-aprobación** (siguen aprobados con el hash anterior, regla 7e) |

- **Estado:** en curso. Se cierra junto con AJ-004 en una sola revisión §3c en cadena, desde Curation.

### AJ-004 · State Calculation con la forma de MURIC: where, groupBy y sin domain (en definición)

| Campo | Valor |
|---|---|
| Fecha | 2026-12-02 |
| Reporte | El usuario entrega `statecalc-aggregate-muric.json` como modelo del artefacto que genera State Calculation |
| Decisiones del usuario | La raíz lleva solo `calculations`, sin `domain`. El `where` filtra con la bandera `isSisben`, que emite Curation. `groupBy` por `tipoDocumento` y `numeroDocumento`, y esos dos campos van también en el `select`. El orden es por `fechaActualizacionCns` (`plugin.recentBy`). El ambiente de Experian **sí ejecuta `where`**: MURIC corre con `where`. Eso contradice la premisa de JDK 17 sin Nashorn de PA-003 y de spec §13 (`:347`) |
| Vista previa | `statecalc-aggregate-sisben.json` (preliminar, entregado al usuario) |
| Impacto | Exige §3c en Curation (bandera `isSisben`), en Synthesis (GDD con `isSisben` Boolean) y en State Calculation (foundation y calculation). Además, cambiar la regla HF-88 («nunca where») por un hecho del ambiente confirmado por una persona |

- **Estado:** en definición. Falta el plan de la revisión §3c en cadena.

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
