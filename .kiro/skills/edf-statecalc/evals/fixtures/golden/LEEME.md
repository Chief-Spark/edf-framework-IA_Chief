# Fixtures golden (salidas esperadas correctas) - SINTETICOS
SINTETICO: material de prueba del verificador `verificar-artefacto.ps1`. NO son artefactos de produccion ni la salida real de ninguna corrida del skill. Ningun dato representa personas, entidades o reglas de negocio reales. El valor `domain` de cada JSON lleva el prefijo `FIXTURE-SINTETICO-` porque JSON no admite comentarios de cabecera.
| Carpeta | Para que sirve | Resultado esperado del verificador |
|---|---|---|
| `sisben-camino-feliz` | Forma esperada del camino feliz SISBEN (2 de 25 campos). Desde 1.9.16 (HF-88, JDK 17 sin Nashorn): los 2 DERIVED de origen `standardizedIdType`/`standardizedIdNumber` con `aliases` `personIdType`/`personIdNumber`, sin CALCULATED; la sección cita los alias (`aliasEnabled = true`, `[PM]` en el fork). Verificador vigente: `tools/verificar-artefactos-etapa.py statecalc` (salida 0 con aviso de `aliasEnabled`) | PASS con `-Caso EVAL-SC-04`, `EVAL-SC-02`, `EVAL-SC-05`, `EVAL-SC-07`, `EVAL-SC-08`, `EVAL-SC-10`, `EVAL-SC-13` |
| `sisben-camino-feliz-corrida2` | Segunda corrida equivalente (distinta description, `dataType` STRING omitido, `type` en minusculas) | `-Comparar` contra la anterior: PASS con WARN |
| `agregados-sintetico` | AGGREGATES con SUM/AVERAGE/COUNT, DISTINCT transient y `contains` a seccion previa | PASS con `-Caso EVAL-SC-03` y `EVAL-SC-11` |
| `sin-confirmaciones` | Resultado correcto cuando no hay cadena de mapeo confirmada (`fields` vacio) | PASS con `-Caso EVAL-SC-01` |

**Pendiente (HF-88):** `evals/verificar-artefacto.ps1` y `evals/probar-arnes.ps1` siguen con la regla anterior: el perfil P04 (EVAL-SC-04/13) exige 4 campos con 2 CALCULATED y C07 acepta `where` con `-PermitirWhere`. No se ejecutan en este framework (sin PowerShell) y quedan desactualizados frente a estos golden; el verificador vigente es el de Python.

**Modo Colombia con where (1.9.27, HF-155 a HF-157):** `../yaml-skill-statecalc-where-sintetico.yaml` (insumo con `ambiente.soporta_where`, la bandera `isFUENTEX` y el `domain` del compartido) y `../foundation-compartido-sintetico.json` (foundation compartido INVENTADO: `isFUENTEX` BOOLEAN y `isFUENTEY` con `datatype` en minúscula). No hay golden escrito: la salida la genera y la comprueba `tests/test_regresion_hf155_hf157.py` con `scripts/render_statecalc_colombia.py --foundation-compartido` (EVAL-SC-15).
