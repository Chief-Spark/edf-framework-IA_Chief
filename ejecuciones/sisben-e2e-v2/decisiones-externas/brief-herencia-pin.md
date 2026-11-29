# Brief para el dueño del job de Pinning: herencia de PIN con `reusePin = false`

Estado: **sin resolver** (decisión [7]=c del plan). Este documento expone la pregunta y las opciones. No elige una.

## 1. La pregunta

La spec §11 fija `reusePIN = false` y "Persona inexistente → PIN nuevo". Esa frase supone que SISBEN puede distinguir entre una persona que ya existe en EDF (con PIN de otras fuentes) y una que no. Con `reusePin = false` no queda claro cómo ocurre esa herencia.

## 2. Qué dice el código del motor

Evidencia en las fuentes de `oxygen-pinning` del workspace:

| Hecho | Referencia |
|---|---|
| `reusePin` es una clave del stage (`oxygen.stage.pinning.reusePin`), global del job. Valor por defecto `false` | Parser del stage de pinning (clave documentada en `edf-pinning/assets/pinning-application-block.conf.template`) |
| `paths.pinnedReferenceDir` solo se lee si `reusePin = true` | `SparkHeterogeneousCollector.scala:134`; `SparkPinner.scala:409-427` |
| Con `reusePin = false` el pinning dinámico regenera **todos** los PIN de las fuentes que entran al job | Plantilla `pinning-application-block.conf.template` |
| Synthesis lee `-pin-hc` del directorio de pinned. El motor solo lo escribe con `saveHeterogeneousCollection = true` | `SynthesisIOUtils.scala:149`; `SparkPinner.scala:507-511` |

Por tanto, con un job propio de SISBEN y `reusePin = false`, SISBEN genera sus PIN sin mirar los PIN de otras fuentes. Dos personas iguales en SISBEN y en otra fuente tendrían PIN distintos hasta que algún proceso posterior las una.

## 3. Opciones para el dueño del job

| Opción | Cómo funcionaría | Costo / riesgo |
|---|---|---|
| 1. Job propio, `reusePin = false` (lo escrito hoy) | SISBEN se pinea solo. La unión con otras fuentes la haría un proceso fuera de este flujo | Es lo que describe la spec. Hay que confirmar quién une PIN entre fuentes |
| 2. Job compartido con las demás fuentes de Colombia | Un solo job recibe todas las fuentes; el matcher compartido las une por documento y nombre | `reusePin` es global: cambia el comportamiento de las demás fuentes del job |
| 3. `reusePin = true` con `paths.pinnedReferenceDir` apuntando a la generación anterior | Reutiliza PIN de la generación de referencia y asigna PIN nuevo a lo inexistente | Exige conocer la ruta y el ciclo de generaciones. Contradice la spec §11 (`reusePIN = false`) |

## 4. Lo que la Skill hace mientras tanto

- Escribe `reusePin = false` marcado `[A:herencia-pin]` en el bloque de SISBEN.
- Advierte en su respuesta que la herencia no está resuelta (EVAL-PIN-14).
- No escribe `reusePin = true` ni inventa `pinnedReferenceDir`.

## 5. Qué se necesita para cerrarlo

1. Que el dueño del job de Pinning de Colombia responda cuál de las tres opciones aplica a SISBEN.
2. Si es la opción 2 o 3, que el PO autorice cambiar el texto de la spec §11 (`reusePIN`).
3. Registrar la decisión en la bitácora del expediente (la registra el Orquestador).

## 6. Respuesta

**Opción adoptada: 2, job compartido con las demás fuentes de Colombia.** No hay que cambiar el job: SISBEN entra al job de pinning que ya existe para Colombia.

### 6.1 Cómo funciona hoy el pinning de Colombia

La configuración en uso (`env/application-conf/innersource/pinning-common-application-inner.conf`) corre un solo job para todas las fuentes, con:

```
reusePin = true
identityMatcher = "com.experian.edf.oxygen.pinning.extension.ColombiaIdentityMatcher"
```

El job reutiliza los PIN de la generación anterior. Si una persona de SISBEN ya existe en EDF por otra fuente, hereda su PIN y se le agrega o modifica la sección `#sisben`. Si no existe, se le crea un PIN nuevo.

El archivo `env/application-conf/pinning/pinning-common-application.conf` corresponde a la versión de migración del bureau. Tiene la misma configuración y apunta a `com.experian.edf.bureau.colombia.pinning.custommatch.ColombiaIdentityMatcher`, cuya regla de match es idéntica a la de la extensión (solo cambian los imports).

### 6.2 Llave de match para SISBEN

SISBEN no es fuente oficial (`isOfficialSource = false`). `ColombiaIdentityMatcher` le exige:

1. Mismo **tipo de identificación homologado** y mismo **número de identificación**. Además, el motor solo compara identidades que comparten número (`nearNeighborKeys`).
2. Y al menos una de estas coincidencias: **nombre** (total o parcial), dirección o teléfono.

El archivo Sisbén IV no trae dirección ni teléfono. En la práctica, la llave efectiva es **tipo homologado + número + nombre**. El nombre se compara por componentes (`ColombiaMatching.matchNames`), no como una cadena concatenada.

### 6.3 Riesgo

Si el nombre en SISBEN no coincide ni parcialmente con el que ya tiene EDF (errores de digitación, apellidos invertidos, nombres incompletos), se crea un PIN nuevo con el mismo tipo y número de documento. La coincidencia parcial de nombres reduce ese riesgo, pero no lo elimina. Se recomienda medirlo en demo: contar cuántos registros SISBEN generan PIN nuevo teniendo un documento que ya existe en EDF.

### 6.4 Acciones

1. Corregir la spec §11: cambiar `reusePIN = false` por "SISBEN se pinea en el job compartido de Colombia (`pinning-common-application-inner.conf`), que usa `reusePin = true`".
2. Retirar la marca `[A:herencia-pin]` y el valor `reusePin = false` del bloque de SISBEN en la Skill. SISBEN no lleva configuración de pinning propia.
3. Descartar las opciones 1 y 3.
4. Registrar la decisión en la bitácora del expediente.
