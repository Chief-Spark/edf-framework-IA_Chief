# Contrato Curation → Pinning — SISBEN IV

| Campo | Valor |
|---|---|
| Ingesta | `sisben` |
| Versión / Fecha | 1.1.5 / 2026-12-03 |
| Cambios respecto a 1.0.0 | `auditorias/curation.md`: AUD-C-01 (la omisión de las claves nulas pasa a `[P]`), AUD-C-07 (no hay otras claves de la lista del matcher), AUD-C-08 (atributo ausente `[P]`, construcción en oxygen-core `[A:oxygen-core]`). Solo cambian marcadores y texto; ninguna clave, tipo ni normalización |
| Cambios respecto a 1.1.0 | Revisión §3d-bis por AUD-P-07 (`auditorias/pinning.md`): la cita del source-spec de Curation pasa a v1.1.0 (cabecera y pie) y el pendiente #3 (BDIIREGI) pasa de `[A:PA-009]` a `[PM]` (RG-017; SUP-APR-05 `[P]`), alineado con la resolución de PA-009 ya registrada en el expediente. Ninguna clave, tipo, normalización ni fila de §1 cambia |
| Cambios respecto a 1.1.1 | AUD-C-20 (`auditorias/curation.md` §9): la casilla de la ruta de entrada a Pinning (§5) pasa de `[C]` (spec §14) a `[PM]` (`curatedDir` compartido, PA-017, BIT-0187). Ninguna clave, tipo, normalización ni fila de §1 cambia |
| Cambios respecto a 1.1.2 | HF-142 (cita `PinningIOUtils.scala:23-31`, §2 y pie) y AUD-P-16 (`auditorias/pinning.md`): la casilla de la ruta de entrada (§5) cita RG-004 y el pendiente #1 (§6) dice «el `curatedDir` compartido (PA-017)». Ninguna clave, tipo, normalización ni fila de §1 cambia |
| Cambios respecto a 1.1.3 | AUD-CUR3C-01 (§3c de Curation por AJ-004, decisión humana del usuario, 2026-12-02): el evento curado publica la bandera BOOLEAN `isSISBEN` (`true` en todos los eventos; source-spec de Curation v1.2.0, `parametros.bandera_fuente`, HF-157). Es la bandera con la que State Calculation filtra la sección `sisben` (`where`); **no es una clave del matcher** y no debe leerse en la regla 1 (spec §11, «Bandera de fuente: Ninguna»; ART-050 `bandera_fuente_regla_1: "ninguna"`). §5 y el pendiente #5 lo recogen. Ninguna clave de identidad, tipo ni normalización de §1 cambia |
| Cambios respecto a 1.1.4 | §3d (AUD-C5-07, AJ-005): la homologación de `standardizedIdType` se describe con la tabla propia `SISBEN_IV_PROCESS_ID_TYPE_HO` (decisión humana PA-020) y sus columnas reales (`code/text` → `type id homologated`); la fuente pasa a `source-spec-curation.yaml` v1.3.0. Mismos valores homologados (spec §9.4): ninguna clave, tipo, normalización ni fila de §1 cambia |
| Contrato general | `.kiro/steering/11-contrato-curation-pinning.md` (formato del evento §1-§2, regla de normalización §3, tabla §4) |
| Fuentes de esta tabla | `insumos/source-spec-curation.yaml` v1.3.0 (`campos_curados[]`, `parametros.omitir_si_nulas`, `extension_subscriber_relation`); `fuentes/spec-sisben.md` 1.0.3 §10.1, §10.2, §11; `fuentes/hu-sisben.md` 1.0.3 R-24, §5.4; `analisis/mapeo-campos.md` §2 (D3-D5); `.kiro/skills/edf-pinning/references/comportamiento-colombia-matcher.md` (1.9.16) |
| Modo de Pinning | **Colombia**: job compartido `innersource/pinning-common-application-inner.conf`, `ColombiaIdentityMatcher`, lista `identifying-attributes-new.json`; SISBEN no lleva configuración de pinning propia `[C]` (spec §11; PA-001, PA-002) |

Marcadores (steering `05` §3): `[C]` confirmado por la fuente o por decisión humana registrada · `[P]` propuesto por un agente, sin aprobación (incluye el comportamiento del matcher leído en código, sin ejecutar) · `[A:<ID>]` abierto · `[PM]` pendiente-manual: el equipo debe completarlo a mano · `[S]` superado. El estado de este contrato vive solo en `estado-ingesta.json` (HF-32).

**Objetivo y alcance.** Fija qué claves del evento curado de SISBEN lee Pinning, con qué tipo y normalización, y cuándo pueden faltar. No configura Pinning: en modo Colombia no hay bloque propio.

## 1. Claves que Pinning consume

Una fila por clave de `curatedRecordJson` que entra a `identifying-attributes-new.json`. La primera columna es **literal** de `campos_curados[].destino`.

| Clave publicada en `curatedRecordJson` | Tipo publicado | ¿Puede faltar? (nunca `null`, steering `11` §3) | Normalización aplicada en Curation | PII | Slot del motor (`atributo_motor`) | Estado | Fuente |
|---|---|---|---|---|---|---|---|
| `standardizedIdType` | entero | Puede faltar, nunca `null`: se omite si `tipoDocumento` no homologa (`HOMOLOGACION_PENDIENTE`, solo el tipo `7`, que Validation rechaza con `SISBEN_ERR_023`) | `copia_de tipoDocumento`: homologación `code/text` → `type id homologated` con la tabla propia `SISBEN_IV_PROCESS_ID_TYPE_HO` completa (PA-020; contenido de spec §9.4) (1→10, 2→7, 3→1, 4→4, 5→8, 6→5, 7 pendiente, 8→9, PPT→11) | PII | La misma clave en `identifying-attributes-new.json`: el matcher la lee por su nombre (modo Colombia, sin slot propio) | `[C]` clave, tipo y normalización · `[P]` omisión (SUP-APR-04, simulado; D-C01; RG-015; `comportamiento-colombia-matcher.md` §5 `[P]`) | spec §9.4, §10.1, §11; `source-spec-curation.yaml` `omitir_si_nulas`; `propuesta-correccion-spec-11.md` §6.3 |
| `standardizedIdNumber` | texto | Puede faltar, nunca `null`; en la práctica no falta: Validation exige el número (sev. 1) y rechaza el formado solo por ceros (`SISBEN_ERR_029`) | `copia_de numeroDocumento`: mayúsculas, sin espacios, sin ceros a la izquierda, igual para todos los tipos | PII | La misma clave; única llave de bloqueo (`nearNeighborKeys`) | `[C]` | spec §3 pos. 15, §4 RV-SIS-05, §10.1, §11; HU R-18 |
| `standardizedIdName` | texto | Puede faltar, nunca `null`: se omite si las cuatro partes del nombre quedan vacías al estandarizar (fixture `evt-0006`) | `concatenacion` de `primerNombre segundoNombre primerApellido segundoApellido` ya curados (mayúsculas, sin tildes ni diéresis, conserva `Ñ`, signos a espacio, espacios colapsados), omitiendo los vacíos, con un espacio | PII | La misma clave; confirma un par que ya comparte tipo y número | `[C]` clave, tipo y normalización · `[P]` omisión (SUP-APR-04, simulado; D-C01; RG-015; `comportamiento-colombia-matcher.md` §5 `[P]`) | spec §10.1, §10.2, §11; HU R-23, R-24 |

## 2. Otros datos del evento que usa Pinning

| Dato | Valor en SISBEN | Uso en Pinning | Estado | Fuente |
|---|---|---|---|---|
| `subscriberRelation` | `<standardizedIdType>_<standardizedIdNumber>`; si falta un componente, se conserva el del evento aceptado (`NUM_DOCUMENTO`) y se advierte `subscriberRelation:COMPONENTE_FALTANTE` | Clase base: dos eventos con el mismo `subscriber` y la misma `subscriberRelation` hacen match sin mirar atributos (`Motor-Oxigen/oxygen-pinning/.../util/IdentityMatcher.scala:53-55`) | `[C]` formato (spec §10.1) · `[P]` uso en el matcher del bureau (`comportamiento-colombia-matcher.md` §2, regla de la clase base) | spec §10.1; `source-spec-curation.yaml` `extension_subscriber_relation` |
| `subscriber` | `999722` | Clase base, junto con `subscriberRelation` | `[C]` | spec §1 |
| Lectura | `curatedDir/*/*` (flow y stock), salvo `INPUT_REF_DIR` | Lector del evento curado | `[C]` | `Motor-Oxigen/oxygen-pinning/src/main/scala/com/experian/edf/oxygen/pinning/util/PinningIOUtils.scala:23-31`; steering `11` §1 |
| Atributo ausente | El motor lo entrega como `""` | Un `""` no es coincidencia | `[P]` (comentario de `IdentityMatcher.scala:46-49`; la construcción de `TaggedIdentity`/`Identity` está en oxygen-core: `[A:oxygen-core]`, steering `11` §6 #2) | `IdentityMatcher.scala:46-49`; `comportamiento-colombia-matcher.md` §0 |

## 3. Comportamiento del matcher de Colombia

| Hecho | Estado | Fuente |
|---|---|---|
| SISBEN se pinea en el job compartido con `reusePin = true`; quien ya existe en EDF conserva su PIN; una persona nueva recibe PIN nuevo | `[C]` | `brief-herencia-pin.md` §6.1; spec §11 |
| Condición de unión: mismo tipo (1 y 2 equivalentes), mismo número **y** nombre igual o parecido (Jaro-Winkler ≥ 0,75); bloqueo solo por `standardizedIdNumber`; sin bandera de fuente | `[C]` como texto de la spec (opción A) | `propuesta-correccion-spec-11.md` §6; spec §11; HU R-24 |
| `identifying-attributes-new.json` existe y lista `standardizedIdType`, `standardizedIdNumber` y `standardizedIdName` | `[C]` | `propuesta-correccion-spec-11.md` §6.3 |
| Reglas de `doesMatch` en el código (regla 0: tipo o número nulo, vacío o `"0"` ⇒ no match; regla 2: tipo + número + nombre, dirección o teléfono) | `[P]` (leído en el código del bureau, no está en `Motor-Oxigen/`, sin ejecutar; RG-004) | `comportamiento-colombia-matcher.md` §2 |
| Una clave presente con `null` explícito haría fallar la construcción de la identidad (Gson `getAsString` o `toString` sobre `null`) y detendría el job | `[P]` | `comportamiento-colombia-matcher.md` §5 |
| En el matcher de referencia del motor, un atributo leído con `.get.toString` falla con un valor nulo | `[P]`, válido solo para ese matcher | `Motor-Oxigen/oxygen-pinning/src/main/scala/com/experian/edf/oxygen/pinning/extension/ISIdentityMatcher.scala:46-54`; steering `11` §3 |

Por la verificación diferida (`comportamiento-colombia-matcher.md`, «Verificación diferida»), todo hecho del insumo de Pinning que dependa de las filas `[P]` va `[PM]` en ese insumo, con el riesgo RG-004.

## 4. HOMOLOGACION_PENDIENTE (HF-86)

Un evento con `tipoDocumento:HOMOLOGACION_PENDIENTE` sale sin `standardizedIdType` (§1). El matcher lo descarta por la regla 0 y, salvo un evento con su misma `subscriber` y `subscriberRelation`, recibe un **PIN nuevo duplicado** `[P]` (`comportamiento-colombia-matcher.md` §4, punto 3; `edf-curation/references/interpretar-salida.md`). Con el catálogo completo de spec §9.4 solo el tipo `7` está pendiente, y Validation lo rechaza (HU R-17): no debería llegar. Si llega (p. ej. un cambio de catálogo), Curation lo advierte y el registro debe revisarse antes de certificar la unicidad (RG-003) `[P]`. Fixture: `evt-0007`.

## 5. Verificaciones antes de aprobar

- [x] Cada clave existe literal en `campos_curados[].destino` del source-spec de Curation (`tools/verificar-claves.py --dir insumos`).
- [x] Cada clave de identidad sale normalizada (steering `11` §3): mayúsculas, sin tildes, sin caracteres especiales, ceros a la izquierda quitados (spec §10.1, §10.2).
- [x] Paso de la clave publicada al atributo del motor: en modo Colombia el matcher lee la clave con su nombre de `identifying-attributes-new.json` `[C]` (§1). Que la lista del fork tenga los tres nombres exactos queda `[PM]` en la lista de verificación del job compartido.
- [ ] Ruta S3 de entrada a Pinning: `[PM]` (RG-004) ruta del `curatedDir` compartido de Colombia (`flow/`, `stock/`), que se confirma en el fork. PA-017 (decisión humana, BIT-0187) dice que `ACCEPTED_DIRECTORY` y `curatedDir` son compartidos con las demás fuentes de Colombia; la ruta propia de spec §14 (`s3://colombia-data/sisben/curation/curated/`) queda como dato de la spec hasta que su dueño aclare si es un prefijo dentro del compartido o de otro ambiente (AUD-C-20).
- [x] `parametros.omitir_si_nulas` cubre las tres claves de identidad (`comportamiento-colombia-matcher.md` §5, residuo). SISBEN no publica ninguna otra clave de la lista del matcher: ni teléfonos ni direcciones estandarizados, ni `pinningKeySSR`, ni banderas de fuente del matcher (`isOfficialSource` y las demás) (spec §10.1, lista completa; steering `11` §2.1; `brief-herencia-pin.md` §6.2). Desde la v1.2.0 del source-spec publica `isSISBEN` (BOOLEAN, siempre `true`), que es la bandera de enrutamiento de State Calculation (`where`, AJ-004) y no participa en el matcher; que la lista del fork no la lea es `[PM]` (§6 #5). El contenido real de la lista del fork es `[PM]` (§6 #1).
- [x] Ningún valor real: solo nombres de campo y reglas.

## 6. Pendientes de este contrato

| # | Pendiente | Estado |
|---|---|---|
| 1 | Que la lista `identifying-attributes-new.json` del fork tenga los tres nombres exactos y que el job compartido lea los curados de SISBEN en el `curatedDir` compartido (PA-017) | `[PM]` (dueño del job de Pinning; RG-004) |
| 2 | Que el evento curado conserve la omisión de las claves nulas hasta Pinning (serialización del motor) | `[PM]` (`comportamiento-colombia-matcher.md` §5) |
| 3 | Validación contra Registraduría (BDIIREGI) | `[PM]` (RG-017; SUP-APR-05 `[P]`, PA-009 resuelta) |
| 4 | Comportamiento del código del matcher | `[P]`, verificación diferida (RG-004) |
| 5 | Que `identifying-attributes-new.json`, `IdentityAttributesKey` y `doesMatch` del job compartido no lean `isSISBEN` (steering 11 §6 #6 la menciona como opción (b) de la regla 1; si la leyeran, la regla 1 uniría por tipo + número sin el nombre, contra spec §11 y ART-050) | `[PM]` (dueño del job de Pinning; RG-004; AUD-CUR3C-01) |

## Pie de trazabilidad

- Fuentes: `spec-sisben.md` 1.0.3 §1, §3, §4, §9.4, §10.1, §10.2, §11, §14; `hu-sisben.md` 1.0.3 R-17, R-18, R-23, R-24, §5.4; `decisiones-externas/` (`brief-herencia-pin.md` §6, `propuesta-correccion-spec-11.md` §6); `source-spec-curation.yaml` v1.2.0; steering `11` §1, §3, §4; `comportamiento-colombia-matcher.md` §0, §2, §4, §5.
- Citas al motor verificadas en `Motor-Oxigen/` el 2026-11-29: `oxygen-pinning/.../util/PinningIOUtils.scala:23-31`, `.../util/IdentityMatcher.scala:46-55`, `.../extension/ISIdentityMatcher.scala:46-54`. No se cita `EventPinner.scala` (no se usa en batch; AUD-P-25 de la corrida 1).
