# Lista de verificación del fork — State Calculation de SISBEN

Precondición de ART-073 (CA1 en el XPM compartido de Colombia). Sale de `insumos/yaml-skill-statecalc.yaml` v1.2.0 (`lista_verificacion_fork`, ART-070), con el diseño de la decisión humana del usuario, AJ-004, 2026-12-02: el ambiente ejecuta `where` (PA-019), la sección se separa por fuente con la bandera `isSISBEN`, se agrupa por documento y se ordena por `fechaActualizacionCns`. No es un artefacto desplegable.

Archivos que se integran: `statecalc-foundation-sisben.json` (ART-071, ocho entradas DERIVED, domain `creaditbureau`) y `statecalc-aggregate-sisben.json` (ART-072, sección `sisben`, raíz solo `calculations`).

Con `where` ya no aplican, en su forma anterior, los puntos de la versión 1.1.0 sobre la entrada de orden con `defaultValue "0"` (SUP-APR-08, HF-130), el caso mixto discriminante de `recentBy` y las dos entradas `fechaActualizacionCns` (RG-019): quedan sin objeto (PA-019).

## 1. El ambiente y la bandera

1. **[PM] El `where` corre en el runtime del fork.** State Calculation registra el `where` como función JavaScript (`CalculationStateCalculator.scala:30` pide el motor `nashorn`; `:50-52` registra la función; `QueryFunctions.scala:75-82` la arma como `aggregated_where_sisben(field)`). La evidencia de que el ambiente lo ejecuta es MURIC (PA-019). Confirmar el JDK y el motor de script del runtime donde corre Colombia y probar la sección `sisben` con un PIN sintético antes de ART-073. Si el motor no está, la etapa no arranca (fallo ruidoso al registrar la función).
2. **[PM] Curation emite la bandera.** El processor generado con `source-spec-curation.yaml` v1.2.0 publica `isSISBEN = true` en cada evento curado de SISBEN, también en el registro vacío de último recurso (ART-031, HF-157), y Synthesis la conserva (ART-061: `{"name": "isSISBEN", "fieldType": "Boolean", "handler": "LFP"}`). Sin la bandera en el sintetizado, el `where` descarta todos los registros de SISBEN.
3. **[PM] La `isSISBEN` del foundation compartido es el mismo campo.** El compartido ya la declara como DERIVED `BOOLEAN`; ART-071 no la re-declara (HF-156). Confirmar en la versión del fork: mismo nombre y mayúsculas que emite Curation, `dataType` `BOOLEAN` escrito con esa clave, sin `defaultValue` `true`. Confirmar también que ninguna otra fuente publica `isSISBEN = true`. El motor convierte `"true"` o `"1"` a `true` (`CalculationUtils.scala:26`); un evento sin la clave no la tiene en el registro y `field.containsKey('isSISBEN')` da `false` (`FoundationStateCalculator.scala:54-57`).

## 2. Nombres y fusión

4. **[PM] Nombres que no existan en el calculation compartido:** la sección `sisben` (RG-008). En el foundation compartido de referencia no existe ninguno de los ocho `name` (`tipoDocumento`, `numeroDocumento`, `grupoSisben`, `nivelSisben`, `fechaDigitacion`, `fechaActualizacionCns`, `codDepartamentoSisben`, `codMunicipioSisben`) ni los dos alias (`fechaEncuesta`, `fechaModificacion`); repetir el cruce con la versión del fork (`verificar-artefactos-etapa.py statecalc --modo colombia --foundation-compartido <fork> --secciones-existentes <calculation del fork>`). Un nombre repetido se procesa dos veces y gana el último para todas las fuentes (`ContextUtils.scala:15-19`).
5. **[PM] `domain` del aggregate al fusionar.** ART-072 no trae `domain` (convención del equipo, AJ-004). El merge crea la configuración con el `domain` del **primer** archivo de la lista (`ContextUtils.scala:26`) y `CalculationConfiguration` lo declara requerido (`CalculationConfiguration.java:15-16`). Comprobar que el aggregate compartido (con `domain`) carga primero, o que el ambiente acepta el archivo sin `domain` (MURIC ya corre así).
6. **[PM] PRECONDICIÓN CRÍTICA: `aliasEnabled = true`** (`computeAliasInFoundation`, `SparkStateCalculator.scala:166-171`). Sin ella `fechaEncuesta` y `fechaModificacion` no existen en el registro y la sección los publica `null` para todos los PIN, sin error (`FoundationStateCalculator.scala:103-105`). Con ella el registro guarda el `name` y el alias con el mismo valor (`:56-57`): `plugin.recentBy` lee `fechaActualizacionCns` y `select` publica `fechaModificacion`.

## 3. Comportamiento de la sección

7. **[PM] PIN sin eventos SISBEN.** [P] Lectura del motor, sin ejecutar: con `groupBy`, el `where` se aplica a cada grupo y un grupo sin registros queda `null` (`QueryFunctions.scala:61`); `withGrouping` deja fuera los grupos `null` (`CalculationStateCalculator.scala:130-132`, `:139`) y el valor de la sección es la lista de los grupos que quedan (`:142`). Un PIN sin eventos SISBEN recibe `"sisben": []`: sin elementos y sin nulos (ya no la sección con seis nulos de D-S01). Verificar cómo escriben el XPM y Hydration una sección con lista vacía y cómo la presenta Data Provisioning (spec §13: «se genera para todo PIN con eventos SISBEN»).
8. **[PM] Un elemento por documento (D-S03).** Con `groupBy [tipoDocumento, numeroDocumento]` la sección es una lista con un elemento por documento del PIN (`CalculationStateCalculator.scala:123-143`), cada uno con su valor más reciente por `fechaActualizacionCns`. La llave del grupo concatena los valores sin separador (`QueryFunctions.scala:39`): en un mismo PIN, tipo `1` + número `110000` y tipo `11` + número `10000` caerían en el mismo grupo [P] (improbable).
9. **[PM] `fechaActualizacionCns` nunca nula en SISBEN.** Sin `defaultValue` (HF-155), un registro de SISBEN con `fechaActualizacionCns` nula haría fallar la sección con NPE (`MostRecentValue.scala:22`). SISBEN_ERR_022 (sev. 1, spec §3 pos. 22) la exige en Validation [P].
10. **[PM] Deserialización de `plugin.recentBy`** a `MostRecentValueConfig` (`MostRecentValue.scala:29`; `CalculationStateCalculator.scala:66-72`; HF-131). MURIC no usa `plugin`, así que no hay evidencia del ambiente. Si Jackson no la instancia, la etapa no arranca (`:47`, `:70`). Si el orden cayera a `asOfPeriod` (`MostRecentValue.scala:17`), el efecto es bajo: el `where` deja solo registros de SISBEN y en SISBEN `asOfPeriod` coincide con `fechaActualizacionCns` [P].

## 4. Corrida y certificación

11. **[PM] Modo delta:** `deltaMode`, `deltaModeAccountLevel`, `doesComputeXpm` (`SparkStateCalculator.scala:187-188`). En modo delta un PIN sin eventos nuevos conserva su XPM anterior (`getAndSaveUnchangedV2`, `:246-271`), lo que cumple HU R-26.
12. **[PM]** El enricher del fork (`StateCalcApp.scala:15`) no cambia la sección.
13. **[PM]** La corrida lee el sintetizado de Colombia que incluye a SISBEN y escribe el XPM compartido (`s3://colombia-data/sisben/statecalc/calculated/`, spec §14).
14. **[PM] Casos de ART-073:**
    - PIN solo SISBEN: un elemento con los ocho campos (`tipoDocumento`, `numeroDocumento` y los seis de spec §13), del evento con la `fechaActualizacionCns` mayor.
    - PIN mixto, con un evento de otra fuente más reciente que el último de SISBEN: la sección muestra solo valores de SISBEN.
    - PIN con eventos SISBEN bajo dos documentos: dos elementos.
    - PIN sin eventos SISBEN: lista vacía (punto 7).
    - Evento SISBEN sin `fechaDigitacion`: `fechaEncuesta` nula en el elemento (HU §5.6).
15. **[PM]** Certificación de cuatro dimensiones antes de producción (steering 07 §5.7), incluida la unicidad 0 % (RG-003).

## Observación sobre el foundation compartido (no es de la ingesta)

- El generador avisa que tres entradas del compartido usan la clave `datatype` en minúscula; Jackson distingue mayúsculas y el motor las lee como `STRING` (`FoundationField.java:35`). Avisar al dueño del foundation compartido (HF-156).
- El compartido trae entradas anteriores relacionadas con SISBEN, con otros nombres y sin choque con los de esta ingesta. Confirmar con el equipo que ninguna sección vigente del calculation compartido publica ya datos de SISBEN con esas entradas (evitaría dos secciones de SISBEN en el XPM).
