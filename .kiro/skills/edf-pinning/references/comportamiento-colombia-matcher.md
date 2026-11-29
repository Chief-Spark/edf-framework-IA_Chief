# Comportamiento de `ColombiaIdentityMatcher` (modo Colombia) — HF-84

Fuente: código del workspace del bureau, según decisiones-externas (`propuesta-correccion-spec-11.md` §2 y §6;
`brief-herencia-pin.md` §6). Clases leídas allí: `ColombiaIdentityMatcher`, `ColombiaMatching`, la clase base
`IdentityMatcher`, `TaggedIdentity`, `Identity` y la lista `identifying-attributes-new.json`. Adaptado de la rama
paralela del usuario (1.9.16).

**Marcadores (steering `05` §3).**

- `[C]` solo lo que decidieron personas, con su cita (§6).
- `[P]` todo el comportamiento leído en ese código. Ese código **no está en `Motor-Oxigen/`**, no se compiló contra los
  JAR de producción y no se ejecutó. El comportamiento de Gson ante un `null` explícito (§5) es conocimiento de la
  librería y tampoco se probó.

**Verificación diferida (`edf-orquestador/references/03` §3e).** Ningún artefacto de `edf-pinning` depende de este
comportamiento: en modo Colombia el bloque solo trae comentarios `VERIFICAR` (SKILL.md «Modo Colombia»). Si un insumo
usa algo de esta página como base de una regla o un valor, ese hecho va `[PM]` en el insumo y en el artefacto, con un
riesgo `alto` «verificación diferida del matcher de Colombia» (regla 2 y 3 de §3e). Nunca `[C]`.

## 0. Cómo se construye la identidad `[P]`

- Por cada clave de `identifying-attributes-new.json`: si el evento curado la trae, toma su valor como texto; si no la
  trae, guarda `""`. La identidad siempre tiene todas las claves de la lista, más `subscriber` y `subscriberRelation`.
- Por eso un atributo **ausente** nunca llega como `null` al matcher: llega como `""` y cuenta como vacío. Una bandera
  ausente vale `""`, no `"true"` (HF-127: el mismo valor que en la tabla de §1). Coincide con lo que ya asume este framework (`IdentityMatcher.scala:46-49` de la copia
  del motor; `edf-curation` AUD-C4).
- `identityId` es un hash de todos los valores, incluidos `subscriber` y `subscriberRelation`: dos eventos con los
  mismos atributos pero distinta relación son identidades distintas.
- Un atributo **presente con valor nulo** es otro caso: ver §5.

## 1. Claves que lee el matcher `[P]`

Deben existir con el mismo nombre en `identifying-attributes-new.json`. Que la lista exista y traiga
`standardizedIdType`, `standardizedIdNumber` y `standardizedIdName` es `[C]` (§6).

| Clave | Uso | Si falta |
|---|---|---|
| `standardizedIdType` | Regla 0 y toda regla de match | Vacía → regla 0, no hay match |
| `standardizedIdNumber` | Regla 0, todas las reglas y `nearNeighborKeys` | Vacía → no hay match y no entra a ningún bloque |
| `standardizedIdName` | Confirmación por nombre (regla 2) | Vacía → el nombre no confirma el par. Presente con `null` → §5 |
| Teléfonos y direcciones estandarizados | Confirmación alternativa (regla 2) | Sin efecto |
| Banderas de fuente (`isOfficialSource` y las demás) | Regla 1 | Valen `""` `[P]` (HF-127): es lo que deja la construcción de la identidad para todo atributo ausente (`Motor-Oxigen/oxygen-pinning/.../util/IdentityMatcher.scala:46-49`, el único código del workspace; el matcher del bureau lo confirma, §0). `pinning-muric.md` dice `"false"` (nivel 3): en los dos casos la bandera no vale `"true"` y la regla 1 no aplica |
| `pinningKeySSR` | Regla 3 | Vale `""` |

## 2. Reglas de `doesMatch`, en orden `[P]`

1. Clase base: si los dos eventos tienen el mismo `subscriber` **y** la misma `subscriberRelation`, hay match sin mirar
   ningún atributo.
2. **Regla 0.** Si el tipo o el número de documento es nulo, no hay match. Tipo nulo: vacío, `null` o `"0"`. Número
   nulo: vacío o `null`.
3. **Regla 1.** Si alguna bandera de fuente es `"true"` en cualquiera de los dos eventos y tipo y número coinciden, hay
   match sin mirar el nombre.
4. **Regla 2.** Si tipo y número coinciden **y** coincide el nombre (igual o parecido), la dirección o el teléfono, hay
   match.
5. **Regla 3.** Si tipo y número coinciden y `pinningKeySSR` es igual y no vacío, hay match.
6. En cualquier otro caso, no hay match.

El resultado es binario (match o no match). No hay pesos ni `similarityThreshold`.

- **Tipo de documento:** igual, o el par `1` y `2` en cualquier orden (equivalentes).
- **Nombre:** igual si tiene los mismos segmentos (separados por espacios, en minúsculas) sin importar el orden; parecido
  si el promedio de la similitud Jaro-Winkler máxima por palabra es **≥ 0,75**. El umbral es fijo: `doesMatch` no pasa
  el valor por tipo de persona. Si uno de los dos nombres es vacío, el nombre no confirma.

## 3. Bloqueo (`nearNeighborKeys`) `[P]`

Devuelve solo `standardizedIdNumber` (lista vacía si es nulo). **El nombre no genera bloques**: solo confirma un par que
ya comparte número. `matchingKeysForCelebrity` devuelve tipo y número.

## 4. Relación con la spec de una ingesta (opción A)

Decisión `[C]` (`propuesta-correccion-spec-11.md` §6, opción A, PO): se corrige el **texto** de la spec para que
describa el comportamiento real del matcher; no se cambia código, matcher ni configuración. La opción B (cambiar el
matcher compartido) queda descartada: toca piezas compartidas de Colombia (N3 fijo, steering `06` §2.2).

Por eso, en modo Colombia:

- la redacción «prioridad 1 / prioridad 2» de una spec se reemplaza por **condición de unión**: mismo tipo homologado
  (1 y 2 equivalentes), mismo número **y** nombre igual o parecido (≥ 0,75), sin bandera de fuente;
- una «prioridad 2 por nombre» (buscar candidatos por nombre cuando el documento difiere, o un umbral configurable) **no
  existe** en el matcher. Si una spec la pide, `edf-analisis` la detecta como ambigüedad (HF-87,
  `edf-analisis/references/deteccion-ambiguedades.md` §6) y no se convierte en `[C]`.

Consecuencias `[P]` que la spec debe recoger:

1. Dos personas con documento distinto y el mismo nombre no se unen.
2. Dos eventos con el mismo documento y nombres muy distintos (< 0,75) no se unen: PIN nuevo con el mismo documento
   (`brief-herencia-pin.md` §6.3: medirlo en demo).
3. Un evento sin tipo homologado (`HOMOLOGACION_PENDIENTE`, tipo nulo) no se une con nadie, salvo con eventos de su
   misma `subscriber` y `subscriberRelation` (paso 1): recibe un **PIN nuevo duplicado** (HF-86,
   `edf-curation/references/interpretar-salida.md`).

## 5. Clave presente con `null` explícito

Riesgo `[P]` leído en el código del bureau: si la clave existe en el evento con `null` explícito, la construcción de
la identidad hace `getAsString` (Gson, `UnsupportedOperationException`) o `toString` sobre `null`
(`NullPointerException`). Detendría el job de Pinning entero, no solo ese evento.

**En este framework está mitigado por el contrato de Curation:**

- `edf-curation` omite las claves de identidad nulas: `parametros.omitir_si_nulas`, por defecto todo destino
  `standardizedId*` (AUD-C4; `edf-curation/SKILL.md`, «Claves de identidad»;
  `edf-curation/references/decisiones-y-abiertos.md`, C-CUR-05 y AUD-C4). La clave falta y Pinning la ve como `""`.
- Steering `11` §3 y la tabla §1 de `contrato-curation-pinning.md`: «¿Puede faltar? (nunca `null`)».
- En la corrida E2E SISBEN la omisión quedó registrada como desviación aceptada RG-019 (la letra de la spec pedía el
  nombre nulo), dentro de las correcciones de Curation HF-34..41.

Residuo:

- `[P]` una clave de `identifying-attributes-new.json` que la ingesta publique y que **no** esté en `omitir_si_nulas`
  (si la spec lo redefine sin todas las `standardizedId*`) volvería a exponer el riesgo. Al preparar el insumo, verifica
  que `omitir_si_nulas` cubre cada clave de identidad que publica la ingesta.
- `[PM]` que el evento curado que llega a Pinning conserve la omisión (serialización del motor): se confirma en el fork.

## 6. Decisiones de personas `[C]`

| Hecho | Estado | Cita |
|---|---|---|
| SISBEN se pinea en el **job compartido** de Colombia; no lleva configuración de pinning propia. Opciones 1 (job propio, `reusePin = false`) y 3 descartadas | `[C]` | `brief-herencia-pin.md` §6 (opción 2) y §6.4 |
| El job compartido usa `reusePin = true`, heredado: una persona que ya existe en EDF conserva su PIN; una nueva recibe PIN nuevo | `[C]` | `brief-herencia-pin.md` §6.1; `propuesta-correccion-spec-11.md` §6.2 |
| `identityMatcher = "com.experian.edf.oxygen.pinning.extension.ColombiaIdentityMatcher"` | `[C]` | `brief-herencia-pin.md` §6.1 |
| Configuración en uso: `innersource/pinning-common-application-inner.conf` | `[C]` | `brief-herencia-pin.md` §6.1 |
| `identifying-attributes-new.json` existe en el repositorio del bureau y lista `standardizedIdType`, `standardizedIdNumber` y `standardizedIdName` | `[C]` | `propuesta-correccion-spec-11.md` §6.3 |
| La spec describe el comportamiento real del matcher (opción A) | `[C]` | `propuesta-correccion-spec-11.md` §6 |

**`reusePin` sigue sin escribirse en modo Colombia (HF-57).** La decisión anterior fija el **valor vigente esperado**
del conf compartido. El insumo puede declararlo como dato (`valor_vigente_esperado: "true"`, `[C]` con la cita del
dueño del job; HF-85). El escalamiento N4 aplica solo si el valor vigente verificado en el fork difiere del declarado.
Estas decisiones son de una ingesta (SISBEN): no convierten `reusePin = true` en una regla general del framework.
