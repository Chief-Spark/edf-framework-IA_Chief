# Propuesta de corrección: spec §11 y R-24 (NO aplicada)

Estado: **propuesta para decisión del Product Owner y del dueño de la spec**. No se modificó `expedientes/sisben/fuentes/spec-sisben.md` ni `hu-sisben.md`. Cualquier cambio a esas fuentes lo registra el Orquestador en la bitácora.

## 1. Qué dice hoy

`spec-sisben.md` §11:

| Atributo | Texto actual |
|---|---|
| Bandera de fuente | "Ninguna: SISBEN no usa `isOfficialSource` ni una bandera propia; se identifica por la regla 2 del matcher, con `standardizedIdName`" |
| Prioridad 1 | "`standardizedIdType` + `standardizedIdNumber` (coincidencia exacta)" |
| Prioridad 2 | "`standardizedIdName` (NearNeighborKeys con el umbral vigente del matcher de Colombia)" |

`hu-sisben.md` R-24: "…prioridad 1 `standardizedIdType` + `standardizedIdNumber`; prioridad 2 `standardizedIdName` (`Nom1 Nom2 Ape1 Ape2`). `reusePIN = false`".

## 2. Qué hace el matcher

Fuente: `Repos-Oxygen/oxygen-pinning/ColombiaIdentityMatcher.scala` y `ColombiaMatching.scala` (detalle en `edf-pinning/references/comportamiento-colombia-matcher.md`).

| Punto de la spec | Comportamiento verificado en el código | Coincide |
|---|---|---|
| Sin bandera, regla 2 | Sin bandera, el par se une por la regla 2: tipo y número iguales **y** (nombre igual o parecido, o dirección, o teléfono) | Sí |
| Prioridad 1: tipo + número exacto | Es condición necesaria de todas las reglas. Tipos `1` y `2` son equivalentes; tipo `0` o vacío cuenta como nulo y descarta el par | Parcial: falta mencionar la equivalencia 1/2 y el tipo nulo |
| Prioridad 2: nombre con `NearNeighborKeys` | `nearNeighborKeys` devuelve solo `standardizedIdNumber`. El nombre no genera claves de bloqueo: solo confirma un par que ya comparte número | **No** |
| "Umbral vigente del matcher" | Nombre igual (mismos segmentos, sin importar el orden) o Jaro-Winkler ≥ **0.75** fijo. No se usan los umbrales por tipo | Parcial: el umbral es 0.75 fijo |

Consecuencias que la spec no recoge:

1. Dos personas con tipo y número distintos pero el mismo nombre **no** se unen (el nombre no sirve de llave). Si la intención de negocio de "prioridad 2" era unir por nombre cuando el documento difiere, hoy no ocurre.
2. Dos eventos con el mismo documento y nombres muy distintos (Jaro-Winkler < 0.75) **no** se unen, aunque sean la misma ficha.
3. Un evento sin tipo homologado (`HOMOLOGACION_PENDIENTE`, `standardizedIdType` nulo) no hace match con nadie y recibe PIN nuevo.

## 3. Redacción propuesta para §11

> | Atributo | Valor |
> |---|---|
> | Claves que entrega Curation | `standardizedIdType`, `standardizedIdNumber`, `standardizedIdName` (§10.1). El nombre es `Nom1 Nom2 Ape1 Ape2` con las partes vacías omitidas |
> | Matcher | `ColombiaIdentityMatcher`, compartido de Colombia. SISBEN no genera `IdentityMatcher` propio |
> | Bandera de fuente | Ninguna. SISBEN no usa `isOfficialSource` ni otra bandera. Por eso el par se confirma con la regla 2 (documento y nombre) |
> | Llave de bloqueo | `standardizedIdNumber` (único componente de `nearNeighborKeys`) |
> | Condición de unión | Mismo `standardizedIdType` (o par 1/2) **y** mismo `standardizedIdNumber` **y** nombre igual (mismos segmentos, sin importar el orden) o con similitud Jaro-Winkler ≥ 0,75 |
> | Evento sin tipo homologado | No se une con ningún otro. Recibe PIN nuevo y queda con la advertencia `HOMOLOGACION_PENDIENTE` |
> | `reusePIN` | `false` en el job propio de SISBEN |
> | Persona inexistente | PIN nuevo |

Y para R-24:

> R-24 Pinning usa el matcher compartido `ColombiaIdentityMatcher`, sin bandera de fuente. Dos eventos son la misma persona si tienen el mismo tipo de documento (los tipos 1 y 2 son equivalentes) y el mismo número, y además el nombre estandarizado (`Nom1 Nom2 Ape1 Ape2`) es igual o suficientemente parecido (similitud ≥ 0,75). `reusePIN = false`.

## 4. Decisión que necesita el PO

| Opción | Efecto |
|---|---|
| A. Aceptar el comportamiento real y corregir el texto de la spec (redacción de §3) | No cambia código ni matcher. La spec describe lo que ocurre |
| B. Mantener la spec y pedir un cambio al matcher compartido | Toca piezas compartidas de Colombia (riesgo N3 fijo, steering `06` §2.2): `doesMatch`, `nearNeighborKeys` y posiblemente `identifying-attributes-new.json`. Fuera del alcance de este trabajo |

Recomendación: A. El comportamiento actual es el que ya usan otras ingestas de Colombia y B afecta a todas.

## 5. Lo que no se pudo verificar

- `identifying-attributes-new.json` no está en el workspace. No se confirmó que liste las claves que el matcher lee.
- La clase base `IdentityMatcher` (`super.doesMatch`) y `TaggedIdentity` no se aportaron.
- No se compiló ni ejecutó el matcher. El análisis es por lectura del código fuente.

## 6. Respuesta

**Opción adoptada: A.** Se corrige el texto de la spec §11 y de R-24 para que describan el comportamiento real del matcher. No se cambia código, matcher ni configuración.

### 6.1 Cómo funciona

Para SISBEN, que no es fuente oficial, dos registros quedan en el mismo PIN solo si cumplen las tres condiciones:

1. Mismo tipo de documento homologado (1 y 2 son equivalentes).
2. Mismo número de documento.
3. Nombre igual (mismas palabras, en cualquier orden) o parecido (Jaro-Winkler ≥ 0,75).

El documento es obligatorio siempre. El nombre solo confirma registros que ya comparten documento y no sirve para buscar candidatos. Por eso la redacción "prioridad 1 / prioridad 2" de la spec se reemplaza por "condición de unión".

### 6.2 Ajuste a la redacción propuesta en §3

La redacción de §3 se acepta con este cambio en `reusePIN`:

| Atributo | Dice §3 | Debe decir |
|---|---|---|
| `reusePIN` | `false` en el job propio de SISBEN | `true`, heredado del job compartido de Colombia (`innersource/pinning-common-application-inner.conf`). SISBEN no tiene job propio |

R-24 queda así:

> R-24 SISBEN se pinea en el job compartido de Colombia con `ColombiaIdentityMatcher`, sin bandera de fuente. Dos registros son la misma persona si tienen el mismo tipo de documento (1 y 2 son equivalentes), el mismo número y un nombre estandarizado (`Nom1 Nom2 Ape1 Ape2`) igual o parecido (similitud ≥ 0,75). El job usa `reusePin = true`: si la persona ya existe en EDF, conserva su PIN.

Ver `brief-herencia-pin.md` §6.

### 6.3 Actualización de §5

`identifying-attributes-new.json` sí existe en el repo del bureau y lista las claves que lee el matcher, incluidas `standardizedIdType`, `standardizedIdNumber` y `standardizedIdName`.

Ruta: `bureau.colombia_innersource/env/application-conf/pinning/identifying-attributes-new.json` (repositorio `bureau.colombia_innersource`; enlace interno omitido)

### 6.4 Acciones

1. El dueño de la spec aplica en `spec-sisben.md` §11 la redacción de §3 con el ajuste de 6.2.
2. Se actualiza R-24 en `hu-sisben.md` con el texto de 6.2.
3. El Orquestador registra la decisión en la bitácora.
