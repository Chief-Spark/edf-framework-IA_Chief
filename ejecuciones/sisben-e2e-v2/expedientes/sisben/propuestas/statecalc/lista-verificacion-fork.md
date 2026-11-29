# Lista de verificación del fork — State Calculation de SISBEN

Precondición de ART-073 (CA1 en el XPM compartido de Colombia). Copia literal de `insumos/yaml-skill-statecalc.yaml` v1.1.0 (`lista_verificacion_fork`, ART-070, APR-025), más las precisiones de la auditoría de la generación (`auditorias/statecalc.md` §8). No es un artefacto desplegable.

## Puntos del insumo

1. [PM] PRECONDICIÓN CRÍTICA (condición 4 de SUP-APR-08): aliasEnabled = true (computeAliasInFoundation; SparkStateCalculator.scala:166-171) para fechaEncuesta y fechaModificacion; sin ella las dos salen null para todos los PIN
2. [PM] deserialización de plugin.recentBy a MostRecentValueConfig (clase interna, MostRecentValue.scala:29; ScalaJacksonUtil.fromJsonNode, CalculationStateCalculator.scala:66-72; HF-131): probar en el fork una sección MOST_RECENT_VALUE con plugin.recentBy antes de ART-073; ningún fixture ni prueba del motor usa plugin
3. [PM] nombres existentes del foundation compartido (los seis name, incluido fechaActualizacionCns, que la excepción HF-130 exige que no exista, y los dos aliases) y del calculation compartido (sección sisben) (RG-008, RG-019)
4. [PM] modo delta: deltaMode, deltaModeAccountLevel, doesComputeXpm (SparkStateCalculator.scala:187-188)
5. [PM] que ninguna otra fuente de Colombia emita fechaActualizacionCns (PA-006)
6. [PM] si el XPM o Hydration descartan las secciones todo nulas (PA-007, SUP-APR-06)
7. [PM] el enricher del fork (StateCalcApp.scala:15) no cambia la sección
8. [C] JDK 17 del runtime (spec §13; Pregunta-R26.md §2) · [PM] confirmar en el fork
9. [PM] que la corrida lea el sintetizado de Colombia que incluye a SISBEN y escriba el XPM compartido (s3://colombia-data/sisben/statecalc/calculated/, spec §14)
10. [PM] ART-073 (RG-019): PIN de otra fuente: la sección con seis nulos y ningún 0; PIN mixto: el evento SISBEN más reciente; y que el resultado no dependa del orden de las dos entradas fechaActualizacionCns
11. [PM] certificación de cuatro dimensiones antes de producción (steering 07 §5.7), incluida la unicidad 0 % (RG-003)

## Precisiones de la auditoría (AUD-SC-07, AUD-SC-08, HF-131)

- **Prueba de entrada antes de ART-073 (HF-131):** una sección MOST_RECENT_VALUE con `plugin.recentBy` en el fork. Fallo ruidoso esperado si Jackson no instancia `MostRecentValueConfig` (la etapa no arranca, `CalculationStateCalculator.scala:47, :70`); fallo silencioso posible: el orden cae a `asOfPeriod`.
- **Caso mixto discriminante de ART-073 (AUD-SC-07):** el PIN mixto debe tener un evento de otra fuente **más reciente** (por `asOfPeriod`) que el último de SISBEN; la sección debe mostrar los valores del evento SISBEN más reciente por `fechaActualizacionCns`. Sin esa condición, la caída silenciosa a `asOfPeriod` no se detecta.
- **Plan B si `plugin.recentBy` no funciona (RG-019):** `groupBy [dataSource]` (la sección pasa a lista: decisión del PO real) o código propio (alcance, N4).
