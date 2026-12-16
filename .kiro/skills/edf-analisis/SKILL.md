---
name: edf-analisis
description: |
  Análisis de una ingesta EDF/Oxygen dentro del framework edf-framework-IA. Dos modos.
  (1) Etapa 0: a partir de la HU y la spec de Confluence (y el layout, si existe) produce contexto-ingesta.md,
  mapeo-campos.md (todos los campos, nueve dimensiones), dependencias.md y plan-de-ruta.md.
  La HU y la spec de Confluence son obligatorias. Si falta alguna, el análisis no arranca: se dice cuál falta y se detiene.
  (2) Análisis técnico por etapa: produce el insumo que consume cada skill de etapa
  (source-spec-validation.yaml, source-spec-acceptance.yaml, source-spec-curation.yaml,
  contrato-curation-pinning.md, yaml-skill-pinning.yaml, yaml-skill-synthesis.yaml,
  yaml-skill-statecalc.yaml). Úsalo cuando haya que analizar una fuente nueva, mapear campos,
  preparar o corregir el source-spec o el YAML intermedio de una etapa, o cuando una skill de
  etapa diga que le falta su insumo. No genera código ni configuración del pipeline, no aprueba
  y no escribe el expediente.
metadata:
  framework: edf-framework-IA
  version: "1.1.0"
  tipos-de-analisis: "T1, T2, T3, T4 (steering 04 §2)"
---

# EDF · Análisis (etapa 0 y análisis técnico por etapa)

Skill del framework `edf-framework-IA`. Opera debajo de `edf-orquestador` (`.kiro/steering/00-framework-edf.md`). Idioma de trabajo: español.

## Qué soy y qué no soy

| Soy | No soy |
|---|---|
| Quien convierte las fuentes de negocio en documentos e insumos trazables | Un generador de código Scala, HOCON o JSON del pipeline (eso es de las skills de etapa) |
| Quien detecta ambigüedad y la registra como pregunta abierta | Quien cierra preguntas abiertas o elige entre fuentes contradictorias |
| Quien deja cada afirmación con marcador `[C]`/`[P]`/`[A:<ID>]`/`[PM]` y cita | Quien aprueba (lo hace el Desarrollador, lo registra el Orquestador) |

Reglas que aplico siempre: steering `01` (rector), `04-reglas-analisis.md` (metodología, completitud, supuestos), `05-convenciones.md` (marcadores y citas), `07-contratos-frontera.md`, `08-seguridad-y-pii.md`, `11-contrato-curation-pinning.md`.

Reglas duras:
1. **No genero código** en ninguna forma. Mi salida es `.md` y los `.yaml` de insumo (`04` §1, ampliación del 2026-11-04).
2. **No relleno huecos con el valor más probable.** Lo que no está confirmado por una fuente verificable queda `[A:<ID>]` o `[PM]`, con su pregunta abierta.
3. **No mapeo a XPM en la etapa 0.** El mapeo a XPM solo aparece en el análisis técnico de State Calculation (`yaml-skill-statecalc.yaml`).
4. **Solo datos sintéticos.** Nunca transcribo valores reales ni PII; registro nombres de campo y reglas.
5. **No escribo `estado-ingesta.json` ni `bitacora.md`.** Entrego mis artefactos al Desarrollador para que el Orquestador los registre.

## Paso 0 · Ubicar la ingesta

1. Pide o deduce `<ingesta-id>` y abre `expedientes/<ingesta-id>/estado-ingesta.json`. Si no existe → deriva a `edf-orquestador` para iniciar el expediente.
2. Lee `preguntas_abiertas[]` y el estado de las etapas: no prepares el insumo de una etapa que tenga preguntas bloqueantes abiertas con esa `etapa_afectada`, o cuya etapa previa las tenga, sin avisarlo. Una pregunta bloqueante solo detiene su `etapa_afectada` (`references/deteccion-ambiguedades.md` §4).
3. **Compuerta de entrada.** La HU y la spec de Confluence son obligatorias. Si falta alguna, el análisis no arranca: se dice cuál falta y se detiene. Búscalas en `expedientes/<ingesta-id>/fuentes/` (un archivo cuyo nombre empiece por `HU` y otro por `spec`). Si no están ahí, pide al Desarrollador la ruta y regístrala en `expedientes/<ingesta-id>/fuentes/rutas-fuentes.json` (`{"hu": "<ruta>", "spec": "<ruta>"}`). El hook `.kiro/hooks/compuerta-etapa0.json` bloquea la escritura en el expediente mientras falte alguna.
4. Escribe solo en `expedientes/<ingesta-id>/analisis/` (modo etapa 0) o `expedientes/<ingesta-id>/insumos/` (modo técnico). La única excepción es `expedientes/<ingesta-id>/fuentes/rutas-fuentes.json`, que registra la ruta de la HU y la spec que indique el Desarrollador.

## Modo 1 · Etapa 0 (tipo T1)

**Entrada:** La HU y la spec de Confluence son obligatorias. Si falta alguna, el análisis no arranca: se dice cuál falta y se detiene. Opcionales: layout del archivo y archivo de muestra **sintético**.

| Salida | Plantilla | Regla de cierre |
|---|---|---|
| `analisis/contexto-ingesta.md` | `assets/templates/contexto-ingesta.md.tpl` | Seis dimensiones del contrato del archivo completas (`04` §4.2) |
| `analisis/mapeo-campos.md` | `assets/templates/mapeo-campos.md.tpl` | **Todos** los campos, nueve dimensiones (`07` §3) |
| `analisis/dependencias.md` | `assets/templates/dependencias.md.tpl` | Con dueño donde se conozca |
| `analisis/plan-de-ruta.md` | `assets/templates/plan-de-ruta.md.tpl` | Una fila por etapa con su insumo y su riesgo esperado |

Flujo:
0. **La HU y la spec de Confluence son obligatorias. Si falta alguna, el análisis no arranca: se dice cuál falta y se detiene.** (`04` §3, paso 1). El layout y la muestra son opcionales.
1. Lee todas las fuentes y extrae identidad, contrato del archivo, campos y reglas. Cita cada afirmación.
2. Haz las preguntas de apertura que falten **en un solo bloque** (contrato del archivo, ingesta nueva / `reusePIN` y, **siempre**, el tipo de carga: ¿el archivo es carga completa o delta?, y ¿cómo llegan las salidas: por ausencia, por cambio de estado o por QP?; HF-89, `references/deteccion-ambiguedades.md` §6 paso 7a). El tipo de carga se registra en `contexto-ingesta.md` §1 y pasa como `tipo_carga` a los insumos de Acceptance y Synthesis. El contrato del archivo, incluido el delimitador, sale de la spec de la ingesta; el framework no tiene valores por defecto. Fuente oficial y Business Light Code son datos opcionales: si las fuentes no los dicen, no se preguntan ni abren pregunta.
3. Llena las cuatro plantillas. Lo que no se sabe va como pregunta abierta con ID `PA-nnn` y `bloqueante` sí/no.
   Para detectar las ambigüedades y decidir si una pregunta es bloqueante, sigue `references/deteccion-ambiguedades.md` (en la duda, bloqueante).
4. Recorre el checklist de cierre de `04` §4.3 y muéstralo marcado. Si queda una casilla vacía, la etapa 0 **no** está lista para aprobar: dilo.
5. **Inventario de la rama de integración (HF-165, obligatorio si el código va a una rama existente, p. ej. Alpha de Colombia `feature/colombia_java17`).** Antes de emitir insumos, llena `analisis/inventario-rama-integracion.yaml` (`assets/templates/inventario-rama-integracion.yaml.tpl`): implementación existente de la fuente (archivos, FQCN en conflicto, si está cableada, decisión convivir/reemplazar, `paquete_propio` y `prefijo_clases`), clases base e imports reales de Validation y Curation, catálogos ya registrados con sus índices reales (los insumos los declaran `tabla_existente`, HF-161), archivos de configuración que lee el ambiente por etapa (`pipeline.yaml`), runtime por etapa (en el Docker de Colombia: acceptance y curation J11 · Spark 3.3.1; el resto J17 · Spark 3.5.3; Scala 2.12) y nombres compartidos revisados contra `assets/nombres-comunes-colombia.yaml` (HF-164: `counterparty*`, `blockReason`...; nunca inventar `currentParty*` ni `subscriberBlockReason`). Solo identificadores con su cita, nunca código. Verifica con `python3 tools/verificar-inventario-integracion.py --expediente expedientes/<id>` (es obligatorio y se cruza con todo insumo que declare `motor.perfil: colombia-java17`).
   **Catálogos contra el CSV real (HF-167, 1.10.1).** El nombre de una tabla registrada no basta: por cada catálogo que la spec usa, consigue la **cabecera literal** del CSV real (`cabecera_real`, con `evidencia_cabecera`) y cruza los **códigos** de la spec contra su contenido (`codigos_comparados: igual | difiere | no_verificado`). Nunca copies filas del catálogo real al expediente: solo la cabecera y el resultado. Reglas:
   - Si la spec declara columnas que el CSV real no tiene (p. ej. `cod_dpto` donde el real dice `code/text`), el insumo usa las **reales** (`tabla_existente.cabecera_real`) y declara la desviación. Si falta una columna que una regla necesita (p. ej. el departamento en la tabla de municipios), busca cómo la resuelve la rama (p. ej. prefijo del código DIVIPOLA: regla `prefijo_de_codigo`, HF-168).
   - Si los códigos **difieren** (mismo código, otro significado, o códigos de la spec que el catálogo no tiene), es una pregunta abierta obligatoria (`pregunta`) y una decisión humana (`decision`): `tabla_propia` (tabla nueva con la forma de la existente: `cabecera_de` y `nombre_pm`), `solo_dominio` (validar con el dominio de la spec, sin el catálogo), `reutilizar` (la spec se ajusta) o `agregar_filas`.
   - **Nunca** propongas agregar filas a un catálogo compartido que otra fuente consulta por una **llave parcial** (`otras_fuentes_llave_parcial: true`, p. ej. solo `code/text` en una tabla con `file type`): el lookup devuelve todas las filas que coinciden y su código toma la primera, así que cambia lo que lee la otra fuente y empieza a aceptar códigos que no son suyos. Propón una tabla propia. El verificador lo marca como hallazgo.
6. Entrega: lista de archivos, preguntas abiertas nuevas (para que el Orquestador las registre), supuestos y riesgos. Termina con: *"Pide a `edf-orquestador` que proponga la transición `analisis` → `validation`."*

## Modo 2 · Análisis técnico por etapa (tipos T2, T3, T4)

Produce el insumo de **una** etapa por vez. Requisito: la etapa 0 aprobada (o, para preparar borradores, avisar que no lo está).

| Etapa | Salida en `insumos/` | Formato / esquema (fuente única, no copiar) | Ejemplo SISBEN (solo forma, no es fuente) | Fuentes de análisis |
|---|---|---|---|---|
| Validation | `source-spec-validation.yaml` | `.kiro/skills/edf-validation/assets/schema/source-spec.schema.yaml` | `.kiro/skills/edf-validation/assets/examples/sisben/source-spec.sisben.yaml` | `mapeo-campos.md`; `edf-validation/references/` |
| Acceptance | `source-spec-acceptance.yaml` | `.kiro/skills/edf-acceptance/assets/schema/source-spec.schema.yaml` | `.kiro/skills/edf-acceptance/assets/examples/sisben/source-spec.sisben.yaml` | `source-spec-validation.yaml` (sección `diagnostico_validation` sale de aquí); `edf-acceptance/references/` |
| Curation | `source-spec-curation.yaml` | `.kiro/skills/edf-curation/assets/schema/source-spec.schema.yaml` | `.kiro/skills/edf-curation/assets/examples/sisben/source-spec.sisben.yaml` | `mapeo-campos.md` (nombres curados); `edf-curation/references/` |
| Frontera 3→4 | `contrato-curation-pinning.md` | `assets/templates/contrato-curation-pinning.md.tpl` | steering `11` §5 | `source-spec-curation.yaml`; `references/logica-pinning.md` |
| Pinning | `yaml-skill-pinning.yaml` | `assets/templates/_cabecera-yaml-skill.yaml.tpl` + `yaml-skill-pinning.yaml.tpl` | `assets/examples/sisben/yaml-skill-pinning.yaml` | `references/logica-pinning.md`; `contrato-curation-pinning.md` |
| Synthesis | `yaml-skill-synthesis.yaml` | `_cabecera` + `yaml-skill-synthesis.yaml.tpl` | `assets/examples/sisben/yaml-skill-synthesis.yaml` | `references/logica-synthesis.md` |
| State Calculation | `yaml-skill-statecalc.yaml` | `_cabecera` + `yaml-skill-statecalc.yaml.tpl` | `assets/examples/sisben/yaml-skill-statecalc.yaml` | `references/logica-statecalc.md` |

**Cabecera del insumo: sin estado (HF-32).** La cabecera de todo insumo (el comentario inicial de un `source-spec-*.yaml`,
el bloque `documento:` de un `yaml-skill-*.yaml` y la tabla de identidad de `contrato-curation-pinning.md`) **no lleva
estado** (ni `PROPUESTO` ni `APROBADO`) **ni aprobador**. El estado y la aprobación viven solo en `estado-ingesta.json`,
que registra `edf-orquestador` con el hash del archivo (steering `09`): un estado en la cabecera queda desactualizado al
aprobar, y corregirlo cambia el hash y obliga a re-aprobar. La cabecera puede llevar:

- etapa, ingesta y skill que lo consume;
- versión y fecha;
- las fuentes citadas (HU, spec y sus secciones) y el esquema o la plantilla usados;
- las desviaciones: líneas que se apartan de un anexo de la spec y cambios respecto a la versión anterior, con su causa.
- la leyenda de marcadores, con el significado literal del steering `05` §3: `[C]` confirmado · `[P]` propuesto (por un agente, sin aprobación) · `[A:<ID>]` abierto · `[PM]` **pendiente-manual** (el equipo lo completa a mano) · `[S]` superado. `[PM]` **no** es «propuesta del modelo»: lo que propone el modelo es `[P]` (HF-47).

Flujo:
1. Parte del esquema o plantilla de la etapa. El ejemplo SISBEN es solo referencia de **forma** (estructura, nivel de detalle, citas y marcadores): **nunca** copies sus valores, tampoco para SISBEN, porque puede diferir de la HU y la spec vigentes. Los valores salen siempre de la HU y la spec (`00-framework-edf.md` §6) a través de `mapeo-campos.md`.
2. Llena cada valor desde `mapeo-campos.md` y las referencias de la etapa, con su marcador y su cita. Lo no confirmado queda marcado y **no** se convierte en instrucción de generación (`[C]` solo).
   Para decidir si ese valor abre una pregunta bloqueante, sigue `references/deteccion-ambiguedades.md`.
3. **Coherencia de nombres entre etapas** (obligatoria): toda clave de campo curado que cites en `contrato-curation-pinning.md` y en los `yaml-skill-*.yaml` debe existir **literal** en `campos_curados[].destino` de `source-spec-curation.yaml`. Si no coincide, márcalo `[A:mapeo-claves-curation-pinning]` (steering `11` §6 #5) y no lo pongas como `[C]`.
4. **Verificación mecánica** antes de entregar:
   - source-spec: que valide contra el esquema de su skill. Para Validation: `python3 .kiro/skills/edf-validation/scripts/render_templates.py --spec <spec> --solo-verificar` (solo Python, sin compilar). Para Curation: `python3 .kiro/skills/edf-curation/scripts/render_templates.py --spec <spec> --solo-verificar` (debe terminar en `source-spec OK`). Para otra skill, su equivalente si existe; nunca compiles un generador. Si no se pudo correr, dilo: "verificación de esquema no ejecutada".
   - Insumo de Validation (HF-100): `--solo-verificar` no basta. Aplica al insumo `edf-validation/assets/checklist-entrega.md` §1-§2 y márcalo en la entrega: `supuestos_resueltos` con los supuestos que la spec ya fija; las reglas de fecha del nombre que pida la spec activas en `archivo.nombre` (`periodo_no_futuro`, `recepcion_no_futura`, `recepcion_desde_inicio_periodo`); las reglas «solo ceros» como `tipo: solo_ceros`, no como lista literal. Si copias un anexo de la spec que no trae esas claves, agrégalas con las claves vigentes que la spec exija y decláralo como **desviación** en la cabecera (línea, causa y cita de la regla de la spec); nunca «Desviaciones: ninguna». Cada aviso de `--solo-verificar` se resuelve o se silencia con la cita de la spec (`archivo.nombre.reglas_fecha_no_aplican`, `lista_literal_intencional`).
   - YAML: que tenga todas las secciones de su plantilla y que ningún valor de `instruccion_generacion*` dependa de un `[A:*]`.
   - `tipo_carga` (HF-89): el insumo de Acceptance (`tipo_carga` de primer nivel) y el de Synthesis (`carga.tipo_carga`) lo llevan con el valor de `contexto-ingesta.md` §1. Con `delta`, `contextual_override.inferDelete.enabled` y `shouldFilterDeletedEvents` no se activan (los generadores y verificadores dan error); con `completa`, solo con decisión humana registrada.
   - Insumo de Synthesis (HF-154, decisión del usuario AJ-003): cada entrada de `instruccion_generacion_gdd.contenido_a_escribir.campos_a_generar` es `name`, `fieldType` y `handler`, en ese orden y sin `description`. `handler` siempre escrito (`LFP`, `EUC` o `LAP`; nunca `null`). `fieldType` sale del `tipo_salida` de `source-spec-curation.yaml` (`texto` → `String`, `entero` → `Int`, `largo` → `Long`, `booleano` → `Boolean` (la bandera de fuente, HF-157); el campo de advertencias → `String` `[P]`), con la cita en `fuente_fieldType`; otro `tipo_salida` es pregunta abierta (`references/logica-synthesis.md` §5.1). `python3 tools/verificar-claves.py --dir <insumos>` lo cruza (`X FIELDTYPE`, `X HANDLER`).
   - Modo Colombia (HF-87): si la spec habla de «prioridad 2 por nombre», `modo_colombia.umbral_y_matcher_determinista` lleva la diferencia y `[A:PA-nnn]` (`references/deteccion-ambiguedades.md` §6 paso 7b).
   - Insumo de Acceptance (HF-107): su `archivo.filePattern` acepta todo nombre que selecciona el `file_pattern` de `source-spec-validation.yaml`, también la salida de un marcador (Acceptance quita una extensión, o dos con `errorIn`: `SparkAcceptor.scala:152-157`). Si Validation selecciona un nombre para rechazarlo (p. ej. sin marca de tiempo o con `TXT`), Acceptance también lo acepta; si no, el marcador nunca llega a `rejected/files/`. Con los dos insumos en la carpeta, `python3 tools/verificar-claves.py --dir <insumos>` lo comprueba (`X FILEPATTERN` es error). Incluye en `archivo.claves_de_prueba` un caso con la ruta de ese marcador.
   - Insumo de Pinning (HF-60): `python3 tools/verificar-insumo-pinning.py <ingesta-id>` o, en una corrida fuera de la raíz del framework (p. ej. `ejecuciones/<corrida>/expedientes/<id>/insumos`), `python3 tools/verificar-insumo-pinning.py --dir <carpeta-de-insumos>` (HF-99; con `<ingesta-id>` solo se mira `expedientes/` de la raíz y sale con 2). Requiere PyYAML. Comprueba las secciones de la plantilla, que la cabecera no lleve estado ni aprobador, que `valor_resultante` solo tenga atributos `[C]`, que en modo Colombia ninguna clave compartida (tampoco `reusePin`) lleve un valor listo para escribir ni se herede el matcher o la lista de referencia, y que las claves de identidad estén en la tabla §1 de `contrato-curation-pinning.md`. Debe terminar en "insumo de Pinning OK".
   - Coherencia de claves entre insumos: `python3 tools/verificar-claves.py <ingesta-id>` o, fuera de la raíz, `python3 tools/verificar-claves.py --dir <carpeta-de-insumos>` (HF-99). Requiere PyYAML. Debe terminar en "claves coherentes".
   - `source-spec-curation.yaml` de una ingesta de Colombia: debe incluir las claves `standardizedId*` del requisito de `edf-curation` ("Claves de identidad para Pinning").
   - Rama de integración (1.10.0): con inventario (HF-165), los insumos declaran el bloque `motor` (`perfil: colombia-java17`, `evidencia`, y en Validation y Curation `paquete`, `prefijo_clases`, `event_type_constante`; en Curation `utilidades_compartidas`), `catalogos[].tabla_existente` con los índices reales (HF-161), `contrato_entrada` en Curation (HF-162), `motor.gdd_destino` en Synthesis, `motor` en State Calculation (HF-163) y `motor` (`perfil`, `evidencia`, `destino` opcional) en Acceptance (HF-169: el Docker lee `configs-colombia/acceptance-application.conf`). Ver la sección «Perfil» de cada skill. Con el expediente generado, `python3 tools/entrega_docker_colombia.py` prepara la entrega a los repos (HF-166).
5. Clasifica el riesgo del insumo con `06` §2 (State Calculation es siempre N4) y entrégalo: ruta, secciones con `[A:*]`/`[PM]`, preguntas abiertas nuevas, resultado de verificaciones. Termina con: *"Pide a `edf-orquestador` que registre y someta a aprobación el insumo de <etapa>."*

## Códigos de error de la ingesta (1.11.0, HF-179)

Al armar el insumo de Validation de una ingesta de Colombia, el análisis toma el `AAAA` (prefijo de 4 caracteres) de
la spec o de la HU, con la tabla oficial de la convención como referencia (steering 05 §4.4), lo verifica contra el 199
real y lo registra en `estandar_colombia.prefijo` con su evidencia. Si la spec, la HU y la tabla no lo dan, es pregunta
abierta para Experian y el insumo lo marca `prefijo_estado: pendiente`: no se inventa. Los códigos del spec que no
sigan `AAAABBNNNXX` (p. ej. `SISBEN_ERR_0xx`) se reportan como desviación de la convención.

## Referencias

| Archivo | Contenido |
|---|---|
| `references/logica-pinning.md` | Lógica operable de Pinning: claves, `identifying-attributes.json`, matching, generaciones |
| `references/logica-synthesis.md` | Lógica de Synthesis/Consistency: diccionarios, handlers LFP/LAP/EUC, DSL de consistencia |
| `references/logica-statecalc.md` | Lógica de State Calculation: Foundation, Calculation, puntos de extensión |
| `references/deteccion-ambiguedades.md` | Los seis patrones de ambigüedad, criterio bloqueante / no bloqueante (en la duda, bloqueante), formato de la pregunta `PA-nnn` y qué no es una ambigüedad |
| `references/fuentes/curation-pinning-sisben.md` | Resumen de Confluence sobre Curation y Pinning de SISBEN (nivel 3, generado por un agente; tiene contradicciones registradas en steering `03` §9 y `11` §6) |
| `references/fuentes/curation-muric.md`, `pinning-muric.md` | Ingesta certificada MURIC: nombres de campos curados y lógica real de `ColombiaIdentityMatcher`. Es el mejor patrón de referencia para fuentes de Colombia |
| `assets/examples/sisben/` | Los tres `yaml-skill-*.yaml` reales del piloto (escritos a mano en sesión). Su `estado`/`aprobador` de cabecera es histórico: un insumo nuevo no los lleva (HF-32, `LEEME.md`) |
| `assets/templates/` | Plantillas de etapa 0, contrato Curation → Pinning y YAML de transformación |
| `assets/templates/inventario-rama-integracion.yaml.tpl` | HF-165: inventario obligatorio de la rama de integración (etapa 0) |
| `assets/nombres-comunes-colombia.yaml` | HF-164: nombres compartidos de Colombia y nombres que no existen allí (con su equivalente) |

Las referencias `logica-*.md` citan rutas del workspace de origen (`Diseño/`, `Docs-General/`, repos Oxygen) que no vienen en este paquete. Trátalas como citas de evidencia, no como archivos a abrir.
