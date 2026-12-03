#!/usr/bin/env python3
"""Verifica los artefactos de Synthesis y State Calculation contra reglas del motor (desde 1.9.0; la versión vigente
la imprime --help desde VERSION, HF-145).

Complementa los verificadores PowerShell de cada skill (`evals/verificar-artefacto.ps1`) con las reglas que
encontró la auditoría y que el motor no reporta como error claro:

  synthesis   GDD (domaindictionary.json) y bloque HOCON oxygen.stage.consistencyCheck
              - GDD: JSON sin comentarios, `version` presente, nombres únicos, sin campos que inyecta el motor
                (inferredAsDeleted, shouldDelete, fileTag y los EUC subscriberRelationStartDate,
                subscriberRelationEndDate, firstEventDate). HF-154 (AJ-003): cada entrada empieza por `name`,
                `fieldType` y `handler`, en ese orden y sin `description`; `handler` siempre explícito y en
                {EUC, LAP, LFP} (nunca null, HF-78), `fieldType` en los tipos del motor (String, Int, Integer, Long,
                Double, Boolean, Complex, Period). Con `fieldType` el GDD va con `"version": 1`: esa forma es la de
                DictionaryFieldV1 (DomainDictionaryV1.java:44-51), el lector se elige por version
                (DomainDictionaryInternal.scala:90-96) y DictionaryFieldV2 no tiene fieldType; version 2 con
                fieldType es hallazgo. Sin claves que la versión del GDD ignora (p. ej. `type`, `nullable`).
              - HOCON, modo propio (`--modo propio`, por defecto): raíz oxygen.stage.consistencyCheck, nunca
                oxygen.stage.synthesis, `customRulesFile` presente y no null (el motor hace `.head`, AUD-S1), sin
                {{huecos}}.
              - HOCON, borrado (HF-91): `shouldFilterDeletedEvents = true` activo es hallazgo con tipo de carga
                `delta` (--tipo-carga o carga.tipo_carga de --insumo yaml-skill-synthesis.yaml), sin tipo de carga, o
                con `completa` sin carga.shouldFilterDeletedEvents.decision_ref (decisión humana registrada).
              - HOCON, modo Colombia (`--modo colombia`, HF-68): la configuración de Synthesis es compartida (una
                corrida lee un solo GDD, un solo diccionario y un solo customRulesFile y procesa todo el HC de
                Colombia, SparkConsistencyChecker.scala:241-245), así que el bloque de la ingesta es SOLO
                comentarios: ninguna línea activa, sin {{huecos}} y una línea `VERIFICAR <ruta HOCON completa>` por
                cada clave de CLAVES_VERIFICAR_COLOMBIA. No se exigen la raíz ni customRulesFile.
  statecalc   statecalc-calculation-local.json (y opcionalmente statecalc-foundation-local.json)
              - `type` en {AGGREGATES, MOST_RECENT_VALUE, DISTINCT, ALL}; AGGREGATES en mayúsculas exactas
                (el validador del motor compara literal, AUD-SC2); sin `grouping` anidado.
              - AGGREGATES: `aggregates[]` no vacío, `function` en MAYÚSCULAS de {SUM, MIN, MAX, COUNT, AVERAGE},
                y `select` solo con `groupBy` y contenido en él (OXY-SC-2 y OXY-SC-3 del motor).
              - JDK 17 (HF-88): toda sección con `where` y todo campo `CALCULATED` es hallazgo. Los dos son
                JavaScript (Nashorn), que no existe en JDK 17: el motor pide getEngineByName("nashorn")
                (StateCalculator.scala:11-12) y solo lo usa si hay un `where` (CalculationStateCalculator.scala:50-52)
                o un CALCULATED (FoundationStateCalculator.scala:30). Los renombres van con DERIVED + aliases[].
              - HF-155 (decisión humana AJ-004): si --insumo declara `ambiente.soporta_where: true` con `evidencia`
                (cita de la decisión), el ambiente ejecuta `where` y se admite uno solo, con la forma exacta
                `return (field.containsKey('<bandera>') && field.<bandera>)`, donde <bandera> es BOOLEAN y existe en
                el foundation de la ingesta o en el compartido (--foundation-compartido) e iguala
                modo_colombia.separacion_por_fuente.bandera_fuente si el insumo la declara. Otra forma, una bandera
                inexistente o no BOOLEAN, o un name de sección que no sirve de sufijo JavaScript, es hallazgo. Con ese
                where, en modo Colombia no se exige recentBy + defaultValue ni la excepción HF-130; un groupBy plano
                vale si sus campos también están en select; plugin.recentBy es OPCIONAL (HF-159): sin él el orden es
                asOfPeriod, el defecto del motor (MostRecentValue.scala:17, :29), que está en todo registro; con él,
                ordena por un campo LONG o INTEGER sin defaultValue (aviso: NPE si un registro que pasa el where no
                trae el campo, MostRecentValue.scala:22). Con --insumo, si separacion_por_fuente.campo_recent_by trae
                un campo, plugin.recentBy de la sección debe ser ese (HF-159). CALCULATED sigue siendo hallazgo también
                con soporta_where.
              - HF-156: con --foundation-compartido (JSON del foundation compartido) sus nombres y alias cuentan como
                existentes (un name o alias de la ingesta que ya está ahí es hallazgo) y como campos del registro para
                select, groupBy y la bandera; las entradas con `datatype` en minúscula salen como aviso. HF-159
                (AUD-SC3C-09): un name o alias de la ingesta que coincide con uno existente SOLO en mayúsculas es aviso
                N4 (no hallazgo): el motor distingue mayúsculas (CalculationUtils.scala:44; el registro es un mapa por
                nombre exacto) y no se pisan en State Calculation, pero un consumidor que no las distinga (Spark SQL
                con caseSensitive = false, Hydration, Data Provisioning) puede confundirlos: se escala. [PM] Con
                STATECALC_OUTPUT_FOUNDATION activa, la escritura del foundation con Spark (StateCalcIOUtils.scala:100-103,
                :144-157) con caseSensitive = false podría fallar por esas columnas (AUD-DELTA-03).
              - Con --foundation (HF-73): cada campo de select/groupBy/aggregates[].field es un campo del registro
                Foundation: el nombre final de un campo (un `name` con punto `a.b` queda como `b`,
                FoundationFunctions.scala:68-71) o un campo que inyecta el motor. Un `aliases[]` vale con aviso:
                solo existe en el registro con aliasEnabled = true en el conf (FoundationStateCalculator.scala:103-105).
                Cada `field.X` de un CALCULATED es un campo Foundation declarado (DERIVED, o no DERIVED declarado
                antes) o inyectado (pin, dataSource…): `field` es el registro Foundation, no el evento curado
                (FoundationStateCalculator.scala:52-63); sin él el valor sale null en silencio (HF-74, HF-75).
              - Con --source-spec <source-spec-curation.yaml> (HF-73): el `name` de cada DERIVED es una clave curada
                publicada (campos_curados[].destino o parametros.campo_advertencias). El motor lee el DERIVED por
                `name` (FoundationFunctions.scala:24-35); con otro nombre vale null siempre. Un `value` en un
                DERIVED no se usa: aviso.
              - Modo Colombia (`--modo colombia`, HF-77, HF-88): la configuración de State Calculation de Colombia
                es compartida (un foundation y un calculation para todas las fuentes). Sin `where`, a cada sección
                entran todos los registros del PIN (FoundationStateCalculator.scala:37-42; QueryFunctions.scala:63) y
                MOST_RECENT_VALUE toma el más reciente de CUALQUIER fuente (MostRecentValue.scala:20-24): los campos de
                la ingesta salen null sin error. Toda sección habilitada necesita un mecanismo de separación por
                fuente; si no, hallazgo. Admitido [P]: `plugin.recentBy` (MOST_RECENT_VALUE) sobre un campo DERIVED de
                la ingesta con `defaultValue` entero y dataType LONG o INTEGER (MostRecentValue.scala:17, :22, :29):
                sin defaultValue, `null.toString` lanza NPE y la etapa falla (hallazgo). Otro mecanismo (p. ej.
                `groupBy [dataSource]`) solo si --insumo yaml-skill-statecalc.yaml lo declara en
                modo_colombia.separacion_por_fuente.decisiones_po con estado [C] y su cita.
                Con --campos-existentes / --secciones-existentes (el foundation / calculation compartido en JSON, o
                un nombre por línea): ningún campo ni sección de la ingesta repite un nombre existente; un nombre
                duplicado se procesa dos veces y el último gana para todas las fuentes (ContextUtils.scala:15-19).

Uso:
    python tools/verificar-artefactos-etapa.py synthesis --gdd domaindictionary.json --hocon bloque.conf
    python tools/verificar-artefactos-etapa.py synthesis --modo colombia --gdd domaindictionary.json --hocon bloque.conf
    python tools/verificar-artefactos-etapa.py statecalc --calculation calc.json [--foundation foundation.json]
        [--source-spec source-spec-curation.yaml]
    python tools/verificar-artefactos-etapa.py statecalc --modo colombia --calculation calc.json
        --foundation foundation.json [--source-spec source-spec-curation.yaml]
        [--campos-existentes foundation-colombia.json] [--secciones-existentes calculation-colombia.json]
        [--foundation-compartido foundation-compartido.json] [--insumo yaml-skill-statecalc.yaml]
    python tools/verificar-artefactos-etapa.py synthesis --hocon bloque.conf [--tipo-carga delta|completa]
        [--insumo yaml-skill-synthesis.yaml]
Salida: 0 sin hallazgos (los avisos `!` no cambian la salida), 1 con hallazgos, 2 error de uso o archivo ilegible.
"""
from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

INYECTADOS_GDD = {"inferredAsDeleted", "shouldDelete", "fileTag",
                  "subscriberRelationStartDate", "subscriberRelationEndDate", "firstEventDate"}
CLAVES_V2 = {"name", "handler", "periodicity", "complexTypeDefinition", "dataType", "synthesizer", "description",
             "section", "enabled"}
# HF-154 (AJ-003): vocabulario del motor para la entrada del GDD. handler: assert de DictionaryFieldInternal
# (DomainDictionaryInternal.scala:36-38) y enum DomainDictionaryFieldHandler (LFP, LAP, EUC). fieldType: constantes de
# DomainDictionaryInternal.scala:56-63 (lo lee DomainDictionaryV1.java:49; lo usa ASTUtil.scala:561).
HANDLERS_MOTOR = ("EUC", "LAP", "LFP")
FIELD_TYPES_MOTOR = ("String", "Int", "Integer", "Long", "Double", "Boolean", "Complex", "Period")
# HF-154: {name, fieldType, handler} es la forma de DictionaryFieldV1 (DomainDictionaryV1.java:44-51). El lector se
# elige por `version` (DomainDictionaryInternal.scala:90-96) y DictionaryFieldV2 no tiene fieldType (DomainDictionaryV2
# .java:46-56): un GDD con fieldType va con version 1; con version 2 es hallazgo.
CLAVES_V1 = {"name", "handler", "periodicity", "complexTypeDefinition", "fieldType", "synthesizer", "description"}
TIPOS_SECCION = {"AGGREGATES", "MOST_RECENT_VALUE", "DISTINCT", "ALL"}
FUNCIONES = {"SUM", "MIN", "MAX", "COUNT", "AVERAGE"}
# HF-68 (AUD-S-03): claves compartidas que el motor lee y que en modo Colombia la ingesta solo verifica.
# Las de `.get` sin valor por defecto (dateType, fieldHandlerHashFunction, orchestration, datasetFormat y, con
# checkFileTagEnabled = true, historicAttributeArgs) hacen fallar la etapa si faltan en el conf compartido.
CLAVES_VERIFICAR_COLOMBIA = (
    "oxygen.stage.consistencyCheck.paths.dictionaryFile",          # dictionaryFile(0), :242
    "oxygen.stage.consistencyCheck.paths.domainDictionaryFile",    # domainDictionaryFile.head, :241
    "oxygen.stage.consistencyCheck.paths.customRulesFile",         # customRulesFile.head, :245 (nunca null)
    "oxygen.stage.consistencyCheck.dateType",                      # dateType.get, :47
    "oxygen.stage.consistencyCheck.checkFileTagEnabled",           # :48
    "oxygen.stage.consistencyCheck.eventTypeList",                 # listFileTypes, :46 (tipos de archivo)
    "oxygen.stage.consistencyCheck.historicAttributeArgs",         # .get con checkFileTagEnabled = true, :122
    "oxygen.stage.consistencyCheck.fieldHandlerHashFunction",      # .get, :202
    "oxygen.stage.consistencyCheck.orchestration",                 # orchestration.get, :68-69
    "oxygen.stage.consistencyCheck.datasetFormat",                 # readWriteFormat.get, SynthesisIOUtils.scala:129
    "oxygen.stage.consistencyCheck.relationshipMigrationProcessorClassName",  # :197, :250-253
    # HF-133 (auditoría de Synthesis, corrida SISBEN v2): borrado y modo delta, compartidos en Colombia.
    "oxygen.stage.consistencyCheck.shouldFilterDeletedEvents",     # :51; ConsistencyCheckOps.scala:113 (ruta [PM])
    "oxygen.stage.consistencyCheck.deltaMode",                     # :201, :227, :343
    "oxygen.stage.consistencyCheck.deltaModeAccountLevel",         # :200, :224, :341
    "oxygen.stage.consistencyCheck.paths.consistencyReferenceDir", # :356-362 (con delta)
)
BASE_STATECALC = {"dataSource", "subscriber", "subscriberRelation", "asOfPeriod", "pin", "parentEventIds"}
# HF-77: el nombre de una sección con `where` y el de un CALCULATED son el sufijo de una función JavaScript.
SUFIJO_JS = re.compile(r"^[A-Za-z0-9_$]+$")
# HF-155: `field.containsKey(...)` es un método del Map, no un campo: se excluyen las llamadas.
REF_FIELD = re.compile(r"\bfield\.([A-Za-z_$][A-Za-z0-9_$]*)(?![A-Za-z0-9_$]|\s*\()|\bfield\[\s*[\"']([^\"']+)[\"']\s*\]")
CAMPOS_FUENTE = ("dataSource", "subscriber")   # campos base que identifican la fuente (FoundationStateCalculator.scala:47-48)
# HF-155 (decisión humana AJ-004): si el insumo declara `ambiente.soporta_where: true` con su evidencia, el ambiente
# ejecuta `where` (Nashorn disponible). El único `where` admitido es el filtro por la bandera BOOLEAN de la fuente que
# emite Curation (HF-157), con esta forma exacta. El motor la envuelve en `function aggregated_where_<name>(field){...}`
# (QueryFunctions.scala:75-82) y `field` es el registro Foundation (un java.util.Map, QueryFunctions.scala:55).
WHERE_BANDERA = re.compile(r"return \(field\.containsKey\('([A-Za-z_$][A-Za-z0-9_$]*)'\) && field\.([A-Za-z_$][A-Za-z0-9_$]*)\)")
TIPOS_BANDERA = {"BOOLEAN"}


def forma_where(bandera: str) -> str:
    """HF-155: el único `where` admitido, sobre la bandera BOOLEAN de la fuente."""
    return f"return (field.containsKey('{bandera}') && field.{bandera})"


def bandera_de_where(where) -> str | None:
    """Bandera del `where` si tiene la forma exacta de HF-155; None si no."""
    m = WHERE_BANDERA.fullmatch(str(where or ""))
    return m.group(1) if m and m.group(1) == m.group(2) else None


def ambiente_where(insumo: dict | None) -> str | None:
    """HF-155: evidencia de `ambiente.soporta_where: true` en el insumo de State Calculation, o None.

    Hace falta `soporta_where` literal true y `evidencia` no vacía (la cita de la decisión humana). Una evidencia que
    empieza por un marcador que no es [C] (p. ej. [P], [PM], [A:...]) no vale."""
    amb = (insumo or {}).get("ambiente") if isinstance(insumo, dict) else None
    if not isinstance(amb, dict) or amb.get("soporta_where") is not True:
        return None
    ev = str(amb.get("evidencia") or "").strip()
    if not ev or (ev.startswith("[") and not ev.startswith("[C]")):
        return None
    return ev


def bandera_insumo(insumo: dict | None) -> str | None:
    """HF-155/HF-157: modo_colombia.separacion_por_fuente.bandera_fuente del insumo, o None."""
    mc = (insumo or {}).get("modo_colombia") if isinstance(insumo, dict) else None
    sep = (mc or {}).get("separacion_por_fuente") if isinstance(mc, dict) else None
    b = (sep or {}).get("bandera_fuente") if isinstance(sep, dict) else None
    return b.strip() if isinstance(b, str) and b.strip() else None


def modelo_compartido(datos) -> dict:
    """HF-156: foundation compartido (JSON con `domain` y `fields`): nombres del registro, alias, dataType efectivo y
    las entradas con la clave `datatype` en minúscula.

    `dataType` por defecto es STRING (FoundationField.java:35). Jackson distingue mayúsculas: una entrada con `datatype`
    queda STRING en el motor [PM: configuración del ObjectMapper de ScalaJacksonUtil, fuera del repo]."""
    campos = [f for f in ((datos or {}).get("fields") or []) if isinstance(f, dict) and f.get("name")] \
        if isinstance(datos, dict) else []
    tipos: dict[str, str] = {}
    alias: dict[str, str] = {}
    minuscula = []
    for f in campos:
        final = nombre_registro(f["name"]) if es_derived(f) else f["name"]
        tipos[final] = str(f.get("dataType") or "STRING").upper()
        if "datatype" in f and "dataType" not in f:
            minuscula.append(f["name"])
        for a in f.get("aliases") or []:
            alias[str(a)] = f["name"]
    return {"domain": (datos or {}).get("domain") if isinstance(datos, dict) else None, "tipos": tipos,
            "alias": alias, "nombres": set(tipos) | set(alias), "datatype_minuscula": minuscula}


def aviso_datatype_minuscula(comp: dict, con_nombres: bool = True) -> list[str]:
    """HF-156: entradas del foundation compartido con `datatype` (en minúscula): el motor las lee como STRING.

    Con con_nombres=False (lo que se escribe en generacion.json, que va al repositorio) solo da el número: los nombres
    son configuración interna del ambiente y se ven en la consola (HF-158)."""
    nombres = comp.get("datatype_minuscula") or []
    if not nombres:
        return []
    muestra = ", ".join(nombres[:10]) + (f" y {len(nombres) - 10} más" if len(nombres) > 10 else "")
    detalle = f" ({muestra})" if con_nombres else " (los nombres se muestran en la consola)"
    return [f"foundation compartido: {len(nombres)} entrada(s) con la clave `datatype` en minúscula{detalle}: Jackson "
            "distingue mayúsculas, así que el motor las lee con el dataType por defecto STRING (FoundationField.java:35) "
            "[PM]. No es un hallazgo de la ingesta: avisar al dueño del foundation compartido (HF-156)"]


def version() -> str:
    """HF-145: versión del framework, de VERSION en la raíz (no un literal en el código)."""
    ruta = Path(__file__).resolve().parent.parent / "VERSION"
    return ruta.read_text(encoding="utf-8").strip() if ruta.is_file() else "desconocida"


class ErrorArchivo(Exception):
    pass


def leer_json(ruta: Path):
    try:
        return json.loads(ruta.read_text(encoding="utf-8"))
    except FileNotFoundError:
        raise ErrorArchivo(f"no existe {ruta}") from None
    except json.JSONDecodeError as e:
        raise ErrorArchivo(f"{ruta.name} no es JSON válido (¿quedaron comentarios //?): {e.msg} en la línea {e.lineno}") from None


def leer_yaml(ruta: Path) -> dict:
    try:
        import yaml
    except ImportError:
        raise ErrorArchivo("--source-spec necesita PyYAML: pip install pyyaml") from None
    if not ruta.is_file():
        raise ErrorArchivo(f"no existe {ruta}")
    try:
        return yaml.safe_load(ruta.read_text(encoding="utf-8")) or {}
    except yaml.YAMLError as e:
        raise ErrorArchivo(f"{ruta.name} no es YAML válido: {e}") from None


def verificar_gdd(gdd: dict) -> list[str]:
    out = []
    if not isinstance(gdd, dict) or "version" not in gdd:
        return ["GDD sin `version`: el motor lanza OxygenException"]
    if gdd.get("version") not in (1, 2):
        out.append(f"GDD con version {gdd.get('version')!r}: el motor solo conoce 1 y 2")
    campos = gdd.get("fields")
    if not isinstance(campos, list):
        return out + ["GDD sin lista `fields`"]
    vistos = set()
    for i, c in enumerate(campos):
        nombre = c.get("name") if isinstance(c, dict) else None
        if not nombre:
            out.append(f"fields[{i}] sin `name`")
            continue
        if nombre in vistos:
            out.append(f"`{nombre}` repetido en fields[]")
        vistos.add(nombre)
        if nombre in INYECTADOS_GDD:
            out.append(f"`{nombre}` lo inyecta el motor: no se declara (AUD-S3)")
        out += verificar_entrada_gdd(nombre, c)
        if gdd.get("version") == 2:
            sobran = sorted(set(c) - CLAVES_V2 - {"fieldType"})   # fieldType: un solo hallazgo de versión, abajo
            if sobran:
                out.append(f"`{nombre}`: claves que la versión 2 ignora: {', '.join(sobran)}")
        elif gdd.get("version") == 1:
            sobran = sorted(set(c) - CLAVES_V1)
            if sobran:
                out.append(f"`{nombre}`: claves que la versión 1 ignora: {', '.join(sobran)}")
    if gdd.get("version") == 2 and any(isinstance(c, dict) and "fieldType" in c for c in campos):
        out.append("GDD con version 2 y entradas con `fieldType`: DictionaryFieldV2 no tiene fieldType "
                   "(DomainDictionaryV2.java:46-56) y el lector se elige por version (DomainDictionaryInternal.scala:"
                   "90-96); la forma name, fieldType, handler es de DictionaryFieldV1 (DomainDictionaryV1.java:44-51): "
                   "usa \"version\": 1 (HF-154)")
    return out


def verificar_entrada_gdd(nombre: str, c: dict) -> list[str]:
    """HF-154 (AJ-003): forma de la entrada del diccionario del motor del equipo: name, fieldType, handler."""
    out = []
    if "handler" not in c:
        out.append(f"`{nombre}`: sin `handler`; va siempre explícito, también LFP (HF-154)")
    elif c["handler"] is None:
        out.append(f"`{nombre}`: \"handler\": null; nunca null (HF-78): EUC, LAP o LFP explícito (HF-154)")
    elif c["handler"] not in HANDLERS_MOTOR:
        out.append(f"`{nombre}`: handler {c['handler']!r}; el motor solo acepta EUC, LAP o LFP "
                   "(DomainDictionaryInternal.scala:36-38)")
    if "fieldType" not in c:
        out.append(f"`{nombre}`: sin `fieldType`; se deriva del tipo_salida de Curation (HF-154)")
    elif c["fieldType"] not in FIELD_TYPES_MOTOR:
        out.append(f"`{nombre}`: fieldType {c['fieldType']!r}; el motor solo conoce {', '.join(FIELD_TYPES_MOTOR)} "
                   "(DomainDictionaryInternal.scala:56-63)")
    if "description" in c:
        out.append(f"`{nombre}`: lleva `description`; la entrada es name, fieldType y handler (HF-154)")
    if all(k in c for k in ("name", "fieldType", "handler")) and list(c)[:3] != ["name", "fieldType", "handler"]:
        out.append(f"`{nombre}`: orden de claves {list(c)[:3]}; va name, fieldType, handler (HF-154)")
    return out


def es_comentario(linea: str) -> bool:
    return linea.strip().startswith(("#", "//"))


def verificar_hocon_synthesis(texto: str, modo: str = "propio") -> list[str]:
    if modo == "colombia":
        return verificar_hocon_synthesis_colombia(texto)
    sin_coment = "\n".join(l for l in texto.splitlines() if not es_comentario(l))
    out = []
    if not re.search(r"oxygen\.stage\.consistencyCheck\s*\{", sin_coment):
        pista = (" (el bloque es solo comentarios: si la ingesta está en modo Colombia, verifícalo con --modo colombia)"
                 if not sin_coment.strip() else "")
        out.append("falta la raíz oxygen.stage.consistencyCheck" + pista)
    if re.search(r"oxygen\.stage\.synthesis\b", sin_coment):
        out.append("usa oxygen.stage.synthesis: el motor no la lee (la clave real es consistencyCheck)")
    m = re.search(r"customRulesFile\s*[=:]\s*(\S+)", sin_coment)
    if not m:
        out.append("falta paths.customRulesFile: el motor hace customRulesFile.head (AUD-S1)")
    elif m.group(1).startswith("null"):
        out.append("customRulesFile = null: el motor hace customRulesFile.head y la etapa falla (AUD-S1)")
    if "{{" in sin_coment:
        out.append("quedan {{huecos}} sin resolver")
    return out


def cruce_gdd_compartido(gdd: dict, existentes: set[str]) -> list[str]:
    """HF-134 / HF-119: un `name` del GDD de la ingesta que ya existe en el domain dictionary compartido de Colombia
    pisaría sin error la entrada de otra fuente (Synthesis indexa por name, DomainDictionaryInternal.scala:47)."""
    nombres = [c.get("name") for c in (gdd.get("fields") or []) if isinstance(c, dict) and c.get("name")]
    return [f"`{n}` ya existe en el domain dictionary compartido: se conserva la entrada existente y no se agrega la "
            "de la ingesta (HF-119, HF-134; DomainDictionaryInternal.scala:47)" for n in nombres if n in existentes]


FILTRO_BORRADOS = re.compile(r"\bshouldFilterDeletedEvents\s*[=:]\s*true\b")


def verificar_borrado_synthesis(texto: str, tipo_carga: str | None, decision_ref: str | None = None) -> list[str]:
    """HF-91: shouldFilterDeletedEvents se deriva del tipo de carga; con delta, true está prohibido."""
    activa = any(FILTRO_BORRADOS.search(l) for l in texto.splitlines() if l.strip() and not es_comentario(l))
    if not activa:
        return []
    if tipo_carga == "delta":
        return ["shouldFilterDeletedEvents = true con tipo de carga delta: en una carga delta la ausencia de un registro "
                "no es un borrado; está prohibido (HF-91; Pregunta-R26.md §7 para SISBEN)"]
    if tipo_carga not in ("completa",):
        return ["shouldFilterDeletedEvents = true sin tipo de carga declarado (--tipo-carga o carga.tipo_carga del "
                "insumo): solo se activa con carga completa y decisión humana registrada (HF-91)"]
    if not str(decision_ref or "").strip():
        return ["shouldFilterDeletedEvents = true con carga completa sin decisión humana registrada "
                "(carga.shouldFilterDeletedEvents.decision_ref): nunca se activa por deducción (HF-91)"]
    return []


def verificar_hocon_synthesis_colombia(texto: str) -> list[str]:
    """HF-68: en modo Colombia el bloque de la ingesta no escribe claves compartidas; solo la lista VERIFICAR."""
    out = []
    lineas = texto.splitlines()
    for n, linea in enumerate(lineas, 1):
        if linea.strip() and not es_comentario(linea):
            out.append(f"línea {n} activa en modo Colombia ({linea.strip()[:60]!r}): el bloque de la ingesta no "
                       "escribe claves de oxygen.stage.consistencyCheck; valen para todas las fuentes de Colombia")
    verificar = "\n".join(l for l in lineas if es_comentario(l) and "VERIFICAR" in l)
    for clave in CLAVES_VERIFICAR_COLOMBIA:
        if not re.search(re.escape(clave) + r"(?![A-Za-z0-9_])", verificar):
            out.append(f"falta `VERIFICAR {clave}` en la lista de verificación del modo Colombia")
    if "{{" in texto:
        out.append("quedan {{huecos}} sin resolver")
    return out


def refs_field(script) -> list[str]:
    """Nombres leídos como field.X o field["X"] en un script Nashorn."""
    return [a or b for a, b in REF_FIELD.findall(str(script or ""))]


def nombre_registro(nombre: str) -> str:
    """Nombre del campo en el registro Foundation: `a.b` lee el anidado y se guarda como `b` (FoundationFunctions.scala:63-71)."""
    partes = str(nombre).split(".")
    return partes[1] if len(partes) == 2 else str(nombre)


def es_derived(campo: dict) -> bool:
    return str(campo.get("type") or "DERIVED").upper() == "DERIVED"


def claves_publicadas(spec: dict) -> set[str]:
    """Claves de curatedRecordJson que publica Curation: campos_curados[].destino y parametros.campo_advertencias."""
    out = {c.get("destino") for c in (spec.get("campos_curados") or []) if isinstance(c, dict) and c.get("destino")}
    for clave in ("campo_advertencias", "bandera_fuente"):   # HF-157: la bandera de fuente también se publica
        v = (spec.get("parametros") or {}).get(clave)
        if isinstance(v, str) and v.strip():
            out.add(v.strip())
    return out


def modelo_foundation(foundation: dict):
    """(campos del registro, alias, nombres no DERIVED en orden) de un statecalc-foundation."""
    campos = [f for f in (foundation.get("fields") or []) if isinstance(f, dict) and f.get("name")]
    registro = set(BASE_STATECALC)
    alias: dict[str, str] = {}
    for f in campos:
        registro.add(nombre_registro(f["name"]) if es_derived(f) else f["name"])
        for a in f.get("aliases") or []:
            alias[a] = f["name"]
    return campos, registro, alias


CAMPOS_QUE_PUEDEN_DIFERIR = {"defaultValue", "aliases"}


def _sin_variables(f: dict) -> dict:
    """Entrada DERIVED sin lo que puede diferir en un `name` repetido admitido (HF-130), con dataType normalizado."""
    base = {k: v for k, v in f.items() if k not in CAMPOS_QUE_PUEDEN_DIFERIR and k != "type"}
    base["dataType"] = str(f.get("dataType") or "STRING").upper()
    return base


def repetido_admitido(entradas: list[dict], selects: set[str] | None, campos_existentes: set[str] | None,
                      modo: str) -> tuple[str | None, str | None]:
    """HF-130 (PA-018 / SUP-APR-08 de la corrida SISBEN v2): excepción ESTRECHA a la regla de `name` repetido.

    Se admite solo si: (1) todas las entradas son DERIVED (del foundation de la ingesta); (2) leen la misma clave curada
    (`name` literal igual) con el mismo dataType; (3) difieren solo en defaultValue o aliases; (4) el `name` no está en
    el `select` de ninguna sección (sí puede ser plugin.recentBy); (5) el `name` no existe en el foundation compartido
    (en modo Colombia sin --campos-existentes queda [PM]). Devuelve (motivo del rechazo | None, aviso | None)."""
    final = nombre_registro(entradas[0]["name"])
    if not all(es_derived(e) for e in entradas):
        return "no todas las entradas son DERIVED", None
    if len({e["name"] for e in entradas}) != 1:
        return "no leen la misma clave curada (`name` distinto)", None
    if len({str(e.get("dataType") or "STRING").upper() for e in entradas}) != 1:
        return "tienen distinto dataType", None
    if sum(1 for e in entradas if e.get("defaultValue") not in (None, "")) > 1:
        # HF-136: con dos defaultValue, el valor de orden dependería del orden de las entradas (gana la última escritura).
        return "más de una entrada lleva defaultValue (a lo sumo una, HF-136)", None
    bases = [_sin_variables(e) for e in entradas]
    if any(b != bases[0] for b in bases[1:]):
        return "difieren en algo más que defaultValue o aliases", None
    if selects is None:
        return "no se pudo comprobar el select de las secciones (sin calculation)", None
    if final in selects:
        return f"`{final}` está en el select de una sección (llevaría el defaultValue a la salida)", None
    if campos_existentes is not None and final in campos_existentes:
        return f"`{final}` ya existe en el foundation compartido", None
    aviso = (f"Foundation: `{final}` repetido admitido (HF-130, PA-018): mismas entradas DERIVED salvo defaultValue/"
             "aliases y fuera de todo select. [P] el motor procesa las dos en orden (ContextUtils.scala:15-19; "
             "FoundationStateCalculator.scala:52-58): queda el ÚLTIMO valor no nulo escrito (put, :56) y una entrada sin "
             "valor no escribe (:55); los alias solo se escriben con valor (:103-105) (HF-137)")
    if modo == "colombia" and campos_existentes is None:
        aviso += ". [PM] comprobar que el name no existe en el foundation compartido (--campos-existentes)"
    return None, aviso


def verificar_foundation(foundation: dict, publicadas: set[str] | None = None, *, selects: set[str] | None = None,
                         campos_existentes: set[str] | None = None, modo: str = "propio") -> tuple[list[str], list[str]]:
    """HF-73/HF-74/HF-75: DERIVED por `name`, `field.X` de un CALCULATED contra el registro Foundation. HF-130: un
    `name` repetido es hallazgo salvo la excepción estrecha de repetido_admitido."""
    out, avisos = [], []
    campos, _, alias = modelo_foundation(foundation)
    derivados = {nombre_registro(f["name"]) for f in campos if es_derived(f)}
    previos = []
    grupos: dict[str, list[dict]] = {}
    for f in campos:
        grupos.setdefault(nombre_registro(f["name"]) if es_derived(f) else f["name"], []).append(f)
    for final, entradas in grupos.items():
        if len(entradas) < 2:
            continue
        motivo, aviso = repetido_admitido(entradas, selects, campos_existentes, modo)
        if motivo:
            out.append(f"Foundation: `{final}` repetido en fields[]: se procesa dos veces y el último valor gana; la "
                       f"excepción HF-130 no aplica: {motivo}")
        else:
            avisos.append(aviso)
    for f in campos:
        n = f["name"]
        if es_derived(f):
            if f.get("value") not in (None, ""):
                avisos.append(f"Foundation: el DERIVED `{n}` trae `value` ({f['value']!r}), que el motor no usa: "
                              "lee la clave curada `name` (FoundationFunctions.scala:24-35)")
            if publicadas is not None:
                raiz = n.split(".")[0] if len(n.split(".")) == 2 else n
                if n not in publicadas and raiz not in publicadas and n not in INYECTADOS_GDD:
                    out.append(f"Foundation: el DERIVED `{n}` lee la clave curada `{n}` (FoundationFunctions.scala:24-35), "
                               "que Curation no publica: vale null (o su defaultValue) siempre. El `name` de un DERIVED "
                               "es la clave curada; para otro nombre en el registro usa aliases[] (HF-88)")
        elif str(f.get("type") or "").upper() == "CALCULATED":
            out.append(f"Foundation: `{n}` es CALCULATED: su `value` es JavaScript (Nashorn), que no existe en JDK 17 "
                       "(StateCalculator.scala:11-12; FoundationStateCalculator.scala:30). Nunca se genera: para otro "
                       "nombre usa un DERIVED con aliases[]; una transformación real es una decisión pendiente (HF-88)")
            if not SUFIJO_JS.match(n):
                out.append(f"Foundation: el CALCULATED `{n}` no sirve como sufijo de la función JavaScript "
                           f"foundation_calculated_<name> (FoundationFunctions.scala:52-56): la etapa falla al arrancar")
            disponibles = set(BASE_STATECALC) | derivados | set(previos)
            for x in refs_field(f.get("value")):
                if x in disponibles:
                    continue
                if x in alias:
                    avisos.append(f"Foundation: el CALCULATED `{n}` lee field.{x}, alias de `{alias[x]}`: solo existe con "
                                  "aliasEnabled = true en el conf (FoundationStateCalculator.scala:103-105) [PM]")
                    continue
                despues = any(g["name"] == x for g in campos if not es_derived(g))
                out.append(f"Foundation: el CALCULATED `{n}` lee field.{x}, que no es un campo del registro Foundation "
                           + ("en ese punto (se calcula después: los no DERIVED van en orden)" if despues else
                              "(`field` es el registro Foundation, no el evento curado, FoundationStateCalculator.scala:52-63): "
                              f"declara el DERIVED `{x}` o usa un campo inyectado") + "; sin él el valor sale null en silencio")
        if not es_derived(f):
            previos.append(n)
    return out, avisos


def nombres_de(ruta: Path, clave: str) -> set[str]:
    """Nombres de un foundation (`fields`) o calculation (`calculations`) compartido en JSON, o uno por línea."""
    if not ruta.is_file():
        raise ErrorArchivo(f"no existe {ruta}")
    texto = ruta.read_text(encoding="utf-8")
    if ruta.suffix.lower() == ".json":
        datos = leer_json(ruta)
        lista = datos.get(clave) if isinstance(datos, dict) else datos
        out = set()
        for e in lista or []:
            if isinstance(e, dict) and e.get("name"):
                out.add(nombre_registro(e["name"]) if clave == "fields" and es_derived(e) else e["name"])
                if clave == "fields":
                    out.update(e.get("aliases") or [])
            elif isinstance(e, str):
                out.add(e)
        return out
    return {l.strip() for l in texto.splitlines() if l.strip() and not l.lstrip().startswith("#")}


TIPOS_ORDEN = {"LONG", "INTEGER"}


def separacion_por_fuente(s: dict, foundation: dict | None, decisiones: dict[str, str]) -> tuple[list[str], list[str]]:
    """HF-88: en modo Colombia, mecanismo de separación por fuente de una sección sin `where`.

    Admitido [P]: plugin.recentBy de MOST_RECENT_VALUE sobre un DERIVED de la ingesta con defaultValue entero y dataType
    LONG o INTEGER (MostRecentValue.scala:17-24, :29). Otro mecanismo, solo declarado como decisión del PO en el insumo."""
    out, avisos = [], []
    sn = s.get("name") or "?"
    tipo = str(s.get("type") or "").upper()
    recent = ((s.get("plugin") or {}) if isinstance(s.get("plugin"), dict) else {}).get("recentBy")
    if sn in decisiones:
        avisos.append(f"sección `{sn}`: separación por fuente declarada como decisión del PO en el insumo "
                      f"({decisiones[sn]}); se acepta sin recentBy (HF-88)")
        return out, avisos
    if s.get("groupBy"):
        # HF-150: un groupBy convierte la sección en una lista con un elemento por grupo (CalculationStateCalculator.scala
        # :116-143): cambia la forma del XPM. Solo con decisión del PO registrada en el insumo.
        out.append(f"sección `{sn}`: groupBy {list(s['groupBy'])} en modo Colombia sin decisión del PO registrada en el "
                   "insumo: convierte la sección en una lista con un elemento por grupo (CalculationStateCalculator.scala"
                   ":116-143). Quítalo (MOST_RECENT_VALUE con plugin.recentBy) o declara la decisión en "
                   "modo_colombia.separacion_por_fuente.decisiones_po (HF-150)")
    if tipo != "MOST_RECENT_VALUE" or not recent:
        motivo = ("sin plugin.recentBy" if tipo == "MOST_RECENT_VALUE" else
                  f"de tipo {tipo or '?'} (plugin.recentBy solo existe en MOST_RECENT_VALUE)")
        out.append(f"sección `{sn}`: {motivo} ni decisión del PO declarada en el insumo; en modo Colombia, sin `where`, "
                   "entran los registros de todas las fuentes del PIN (FoundationStateCalculator.scala:37-42; "
                   "QueryFunctions.scala:63) y MOST_RECENT_VALUE toma el más reciente de cualquier fuente "
                   "(MostRecentValue.scala:20-24): los campos de la ingesta salen null sin error. Usa plugin.recentBy "
                   "sobre un campo que solo emite la fuente, con defaultValue, o declara la decisión del PO en "
                   "modo_colombia.separacion_por_fuente.decisiones_po (--insumo) (HF-88)")
        return out, avisos
    if recent in BASE_STATECALC:
        out.append(f"sección `{sn}`: plugin.recentBy = `{recent}` es un campo que inyecta el motor para todas las fuentes: "
                   "no separa por fuente (HF-88)")
        return out, avisos
    if foundation is None:
        avisos.append(f"sección `{sn}`: plugin.recentBy = `{recent}` sin --foundation: no se comprobó su defaultValue "
                      "(sin él la etapa falla con NPE, MostRecentValue.scala:22)")
        return out, avisos
    candidatos = [f for f in (foundation.get("fields") or []) if isinstance(f, dict) and es_derived(f)
                  and recent in [nombre_registro(f.get("name") or "")] + list(f.get("aliases") or [])]
    # HF-130: con un name repetido admitido, el campo de orden es la entrada que lleva defaultValue.
    campo = next((f for f in candidatos if f.get("defaultValue") not in (None, "")), candidatos[0] if candidatos else None)
    if campo is not None and campo.get("defaultValue") not in (None, ""):
        # HF-128: el defaultValue del campo de orden sale en la sección si ese campo (su name) o un alias de una entrada
        # con defaultValue está en select: los registros de otras fuentes traen el defecto (FoundationStateCalculator.scala:54-57,
        # :103-105). Publicar el valor con un alias de una entrada SIN defaultValue (HF-130).
        final = nombre_registro(campo["name"])
        con_defecto = [f for f in (foundation.get("fields") or []) if isinstance(f, dict) and es_derived(f)
                       and nombre_registro(f.get("name") or "") == final and f.get("defaultValue") not in (None, "")]
        llevan_defecto = {final} | {a for f in con_defecto for a in (f.get("aliases") or [])}
        en_select = sorted(llevan_defecto & set(s.get("select") or []))
        if en_select:
            out.append(f"sección `{sn}`: {', '.join(en_select)} en select lleva el defaultValue "
                       f"{campo.get('defaultValue')!r} del campo de orden `{recent}`: los registros sin el campo publican el "
                       "defecto en lugar de null (FoundationStateCalculator.scala:54-57, :103-105). Publica el valor con un "
                       "alias de una entrada SIN defaultValue (HF-128, HF-130)")
    if campo is None:
        out.append(f"sección `{sn}`: plugin.recentBy = `{recent}` no es un DERIVED de fields[] de la ingesta (HF-88)")
        return out, avisos
    defecto = campo.get("defaultValue")
    if defecto in (None, ""):
        out.append(f"sección `{sn}`: plugin.recentBy = `{recent}` sin defaultValue: en los registros de otras fuentes el "
                   "campo no existe (FoundationStateCalculator.scala:54-58) y `event(recentBy).toString` lanza "
                   "NullPointerException: la etapa falla (MostRecentValue.scala:22) (HF-88)")
    elif not re.fullmatch(r"-?\d+", str(defecto).strip()):
        out.append(f"sección `{sn}`: plugin.recentBy = `{recent}` con defaultValue {defecto!r}: el motor ordena con "
                   "toString.toLong (MostRecentValue.scala:22); usa un entero (p. ej. \"0\") (HF-88)")
    if str(campo.get("dataType") or "STRING").upper() not in TIPOS_ORDEN:
        out.append(f"sección `{sn}`: plugin.recentBy = `{recent}` con dataType {campo.get('dataType') or 'STRING'}: el "
                   "motor ordena con toString.toLong (MostRecentValue.scala:22); declara LONG o INTEGER (HF-88)")
    avisos.append(f"sección `{sn}`: separación por plugin.recentBy = `{recent}` [P] (MostRecentValue.scala:17-24, :29; "
                  "CalculationStateCalculator.scala:66-72). Lista del fork [PM]: que solo la fuente emite `"
                  f"{recent}` y si el XPM o Hydration descarta secciones con todos sus valores nulos (PIN sin eventos "
                  "de la fuente)")
    return out, avisos


def _tipo_campo(nombre: str, foundation: dict | None, comp: dict | None, *, con_alias: bool = True):
    """(dataType efectivo, entrada de la ingesta | None, dónde) de un campo del registro: primero el foundation de la
    ingesta (DERIVED por nombre final o alias), luego el compartido. (None, None, None) si no está."""
    if foundation is not None:
        for f in foundation.get("fields") or []:
            if not isinstance(f, dict) or not f.get("name") or not es_derived(f):
                continue
            if nombre == nombre_registro(f["name"]) or (con_alias and nombre in (f.get("aliases") or [])):
                return str(f.get("dataType") or "STRING").upper(), f, "foundation de la ingesta"
    if comp is not None:
        if nombre in comp["tipos"]:
            return comp["tipos"][nombre], None, "foundation compartido"
        if con_alias and nombre in comp["alias"]:
            return comp["tipos"].get(nombre_registro(comp["alias"][nombre]), "STRING"), None, "foundation compartido"
    return None, None, None


def _parecido_mayusculas(nombre: str, foundation: dict | None, comp: dict | None) -> str | None:
    """HF-159 (AUD-SC3C-09): un nombre del foundation de la ingesta o del compartido que coincide con `nombre` solo sin
    distinguir mayúsculas (el motor sí las distingue), o None."""
    candidatos: list[str] = []
    if foundation is not None:
        for f in foundation.get("fields") or []:
            if isinstance(f, dict) and f.get("name"):
                candidatos += [nombre_registro(f["name"]) if es_derived(f) else f["name"]] + list(f.get("aliases") or [])
    if comp is not None:
        candidatos += sorted(comp["nombres"])
    return next((c for c in candidatos if c != nombre and str(c).casefold() == str(nombre).casefold()), None)


def choques_mayusculas(nombres: list[str], existentes) -> list[tuple[str, str]]:
    """HF-159 (AUD-SC3C-09): (nombre de la ingesta, existente) que coinciden solo sin distinguir mayúsculas. Un nombre
    que ya existe exacto no entra (ese choque es hallazgo aparte)."""
    por_clave: dict[str, list[str]] = {}
    for e in sorted(existentes or ()):
        por_clave.setdefault(str(e).casefold(), []).append(str(e))
    out = []
    for n in nombres:
        if n in (existentes or ()):
            continue
        for e in por_clave.get(str(n).casefold(), []):
            out.append((n, e))
    return out


AVISO_MAYUSCULAS = ("coincide solo en mayúsculas con {existente} (foundation compartido): el motor distingue mayúsculas "
                    "(CalculationUtils.scala:44; el registro es un mapa por nombre exacto) y en State Calculation no se "
                    "pisan, pero un consumidor que no las distinga (Spark SQL con caseSensitive = false, Hydration, Data "
                    "Provisioning) puede confundirlos. [PM] Con la funcionalidad STATECALC_OUTPUT_FOUNDATION activa, la "
                    "escritura del foundation con Spark (StateCalcIOUtils.scala:100-103, :144-157) con caseSensitive = "
                    "false podría fallar por columnas que solo difieren en mayúsculas (AUD-DELTA-03). Aviso N4: se "
                    "escala; renombrar o confirmar con el dueño del compartido (HF-159)")


def verificar_where(s: dict, foundation: dict | None, comp: dict | None, bandera_fuente: str | None,
                    evidencia: str) -> tuple[list[str], list[str]]:
    """HF-155: `where` en un ambiente que lo ejecuta (insumo con ambiente.soporta_where: true y evidencia).

    Solo la forma `return (field.containsKey('<bandera>') && field.<bandera>)`, con <bandera> BOOLEAN declarada en el
    foundation de la ingesta o en el compartido (--foundation-compartido), igual a la bandera_fuente del insumo si la
    declara, y con un `name` de sección que sirva de sufijo de la función aggregated_where_<name>
    (QueryFunctions.scala:54, :76)."""
    out, avisos = [], []
    sn = s.get("name") or "?"
    where = s.get("where")
    b = bandera_de_where(where)
    if b is None:
        out.append(f"sección `{sn}`: where {where!r} fuera de la forma admitida: con ambiente.soporta_where solo se "
                   "genera el filtro por la bandera de la fuente, exactamente "
                   f"{forma_where('<bandera>')!r} (HF-155)")
        return out, avisos
    if not SUFIJO_JS.match(str(sn)):
        out.append(f"sección `{sn}`: con where, el name es el sufijo de la función JavaScript aggregated_where_<name> "
                   "(QueryFunctions.scala:54, :76): solo letras, dígitos, _ y $ (HF-77, HF-155)")
    if bandera_fuente and b != bandera_fuente:
        out.append(f"sección `{sn}`: el where filtra por `{b}`, pero el insumo declara bandera_fuente `{bandera_fuente}` "
                   "(modo_colombia.separacion_por_fuente.bandera_fuente) (HF-155)")
    tipo, _, donde = _tipo_campo(b, foundation, comp, con_alias=False)
    if tipo is None:
        if foundation is None and comp is None:
            avisos.append(f"sección `{sn}`: la bandera `{b}` del where no se comprobó (sin --foundation ni "
                          "--foundation-compartido) (HF-155)")
        else:
            donde_no = "en el foundation de la ingesta" + (" ni en el compartido" if comp is not None else
                                                           " (si está en el compartido, pásalo con --foundation-compartido)")
            parecido = _parecido_mayusculas(b, foundation, comp)
            pista = (f" (existe `{parecido}`, que solo difiere en mayúsculas: el motor distingue mayúsculas, "
                     "CalculationUtils.scala:44)" if parecido else "")
            resultado = ("la sección sale como lista vacía `[]` para todos los PIN (QueryFunctions.scala:61; "
                         "CalculationStateCalculator.scala:130-142)" if s.get("groupBy") else
                         "la sección sale null siempre (QueryFunctions.scala:61)")
            out.append(f"sección `{sn}`: el where lee la bandera `{b}`, que no existe {donde_no}{pista}: `field` es el "
                       "registro Foundation (FoundationStateCalculator.scala:52-63) y sin el campo `containsKey` da false "
                       f"para todos los registros: {resultado} (HF-155, HF-159)")
    elif tipo not in TIPOS_BANDERA:
        extra = (" (la entrada del compartido trae `datatype` en minúscula, que el motor no lee)"
                 if comp is not None and b in comp["tipos"] and any(nombre_registro(n) == b for n in
                                                                    comp.get("datatype_minuscula") or []) else "")
        out.append(f"sección `{sn}`: la bandera `{b}` del where tiene dataType {tipo} en el {donde}{extra}: debe ser "
                   "BOOLEAN; con texto, «false» también es verdadero en JavaScript (HF-155)")
    if not out:
        avisos.append(f"sección `{sn}`: where por la bandera `{b}` admitido por ambiente.soporta_where ({evidencia}) "
                      "(HF-155). [PM] que Curation emita `" + b + "` = true en cada evento de la fuente (HF-157), que "
                      "ninguna otra fuente la emita y que el GDD de Synthesis la incluya")
    return out, avisos


NO_DECLARADO = object()   # HF-159: el insumo no se pasó (no se cruza campo_recent_by)


def recent_by_insumo(insumo: dict | None):
    """HF-159: modo_colombia.separacion_por_fuente.campo_recent_by del insumo: el nombre, None si falta o está vacío
    (opcional con where: orden por asOfPeriod), o NO_DECLARADO si no hay insumo."""
    if not isinstance(insumo, dict):
        return NO_DECLARADO
    sep = ((insumo.get("modo_colombia") or {}).get("separacion_por_fuente") or {})
    v = sep.get("campo_recent_by") if isinstance(sep, dict) else None
    return v.strip() if isinstance(v, str) and v.strip() else None


def separacion_con_where(s: dict, foundation: dict | None, comp: dict | None,
                         campo_recent_by=NO_DECLARADO) -> tuple[list[str], list[str]]:
    """HF-155: separación por fuente con el `where` de la bandera. No exige recentBy con defaultValue (HF-88) ni la
    excepción HF-130: el where ya deja solo los registros de la fuente (QueryFunctions.scala:49-63). Un groupBy plano
    es admitido si sus campos también están en select (decisión AJ-004). HF-159: plugin.recentBy es opcional; sin él
    el orden es asOfPeriod (MostRecentValue.scala:17, :29), que el motor pone en todo registro; con él, ordena por un
    campo LONG o INTEGER de la fuente, sin defaultValue. Con el insumo (campo_recent_by), los dos coinciden."""
    out, avisos = [], []
    sn = s.get("name") or "?"
    select, group_by = list(s.get("select") or []), list(s.get("groupBy") or [])
    fuera = [g for g in group_by if g not in select]
    if fuera:
        out.append(f"sección `{sn}`: groupBy {fuera} no está en select: con where los campos de agrupación del insumo "
                   "también van en select (HF-155)")
    if group_by:
        avisos.append(f"sección `{sn}`: groupBy {group_by}: la sección es una LISTA con un elemento por grupo "
                      "(CalculationStateCalculator.scala:123-143) (HF-155)")
    if str(s.get("type") or "").upper() != "MOST_RECENT_VALUE":
        return out, avisos
    recent = ((s.get("plugin") or {}) if isinstance(s.get("plugin"), dict) else {}).get("recentBy")
    if campo_recent_by is not NO_DECLARADO and campo_recent_by and recent != campo_recent_by:
        out.append(f"sección `{sn}`: plugin.recentBy = {recent!r}, pero el insumo declara "
                   f"modo_colombia.separacion_por_fuente.campo_recent_by = {campo_recent_by!r} (HF-159)")
    elif campo_recent_by is None and recent:
        avisos.append(f"sección `{sn}`: plugin.recentBy = `{recent}` y el insumo no declara "
                      "modo_colombia.separacion_por_fuente.campo_recent_by (HF-159)")
    if not recent:
        avisos.append(f"sección `{sn}`: sin plugin.recentBy, MOST_RECENT_VALUE ordena por asOfPeriod, el defecto del "
                      "motor (MostRecentValue.scala:17, :29), que el motor pone en todo registro "
                      "(FoundationStateCalculator.scala:50): sin riesgo de NPE. En un empate de asOfPeriod gana el primero "
                      "de la lista (FoundationStateCalculator.scala:42; MostRecentValue.scala:22-23) [P] (HF-155, HF-159)")
        return out, avisos
    if recent in BASE_STATECALC:
        return out, avisos
    tipo, entrada, donde = _tipo_campo(recent, foundation, comp)
    if tipo is None:
        if foundation is not None or comp is not None:
            out.append(f"sección `{sn}`: plugin.recentBy = `{recent}` no es un campo del foundation de la ingesta"
                       + (" ni del compartido" if comp is not None else "") + " (HF-155)")
        return out, avisos
    if tipo not in TIPOS_ORDEN:
        out.append(f"sección `{sn}`: plugin.recentBy = `{recent}` con dataType {tipo} en el {donde}: el motor ordena "
                   "con toString.toLong (MostRecentValue.scala:22); declara LONG o INTEGER (HF-155)")
    if entrada is not None and entrada.get("defaultValue") not in (None, ""):
        avisos.append(f"sección `{sn}`: plugin.recentBy = `{recent}` con defaultValue: con where no hace falta (el where "
                      "ya deja solo los registros de la fuente) y en el foundation compartido el defecto se escribe en "
                      "los registros de todas las fuentes (FoundationStateCalculator.scala:54) (HF-155)")
    avisos.append(f"sección `{sn}`: orden por plugin.recentBy = `{recent}` [P] (MostRecentValue.scala:17-24, :29). [PM] "
                  "que todo registro que pasa el where trae el campo (también un registro vacío de último recurso de "
                  "Curation o uno de otra fuente con la bandera): sin defaultValue, uno sin él lanza NullPointerException "
                  "(MostRecentValue.scala:22) y tumba la etapa compartida; y que plugin se deserializa a "
                  "MostRecentValueConfig (CalculationStateCalculator.scala:66-72, :70 lanza si no). Sin plugin el orden es "
                  "asOfPeriod, sin esos riesgos (HF-159)")
    return out, avisos


def decisiones_separacion(insumo: dict) -> dict[str, str]:
    """HF-88: secciones cuya separación por fuente el insumo declara como decisión del PO ([C] y cita)."""
    mc = (insumo or {}).get("modo_colombia") or {}
    sep = mc.get("separacion_por_fuente") or {}
    out = {}
    for d in (sep.get("decisiones_po") or []) if isinstance(sep, dict) else []:
        if not isinstance(d, dict):
            continue
        estado, fuente = str(d.get("estado") or "").strip(), str(d.get("fuente") or "").strip()
        if d.get("seccion") and str(d.get("mecanismo") or "").strip() and estado.startswith("[C]") and fuente:
            out[str(d["seccion"])] = f"{d['mecanismo']}; {estado}; {fuente}"
    return out


def verificar_statecalc(calc: dict, foundation: dict | None = None, *, publicadas: set[str] | None = None,
                        modo: str = "propio", campos_existentes: set[str] | None = None,
                        secciones_existentes: set[str] | None = None,
                        campos_fuente: tuple[str, ...] = (),
                        decisiones: dict[str, str] | None = None,
                        soporta_where: str | None = None,
                        compartido: dict | None = None,
                        bandera_fuente: str | None = None,
                        campo_recent_by=NO_DECLARADO) -> tuple[list[str], list[str]]:
    """Hallazgos y avisos de State Calculation. HF-155: `soporta_where` es la evidencia de ambiente.soporta_where del
    insumo (ambiente_where); sin ella todo `where` es hallazgo (HF-88). HF-156: `compartido` es el foundation compartido
    (JSON): sus nombres y alias cuentan como existentes y como campos del registro."""
    out, avisos = [], []
    secciones = calc.get("calculations") if isinstance(calc, dict) else None
    if not isinstance(secciones, list):
        return ["Calculation sin lista `calculations`"], []
    comp = modelo_compartido(compartido) if compartido is not None else None
    if comp is not None:
        campos_existentes = set(campos_existentes or set()) | comp["nombres"]
        avisos += aviso_datatype_minuscula(comp)
    registro = alias = None
    if foundation is not None:
        _, registro, alias = modelo_foundation(foundation)
        if comp is not None:
            registro = registro | set(comp["tipos"])
            alias = {**comp["alias"], **alias}
        selects = {x for s in secciones if isinstance(s, dict) for x in (s.get("select") or [])}
        h, a = verificar_foundation(foundation, publicadas, selects=selects, campos_existentes=campos_existentes,
                                    modo=modo)
        out += h
        avisos += a
    del campos_fuente  # HF-88: sin `where` ya no hay predicado que lea un campo de fuente (se acepta por compatibilidad)
    for s in secciones:
        sn = s.get("name") or "?"
        tipo = str(s.get("type") or "")
        if "grouping" in s:
            out.append(f"sección `{sn}`: `grouping` anidado; el DTO solo tiene `groupBy` plano")
        if tipo.upper() not in TIPOS_SECCION:
            out.append(f"sección `{sn}`: type {tipo!r} fuera de {sorted(TIPOS_SECCION)}")
        if tipo.upper() == "AGGREGATES" and tipo != "AGGREGATES":
            out.append(f"sección `{sn}`: type {tipo!r} debe ir en MAYÚSCULAS: el validador del motor compara "
                       "'AGGREGATES' literal y se salta la sección (AUD-SC2)")
        select, group_by = list(s.get("select") or []), list(s.get("groupBy") or [])
        aggs = list(s.get("aggregates") or [])
        if tipo.upper() == "AGGREGATES":
            if not aggs:
                out.append(f"sección `{sn}`: AGGREGATES sin aggregates[] (OXY-SC-1)")
            if select and not group_by:
                out.append(f"sección `{sn}`: AGGREGATES con select y sin groupBy (OXY-SC-2)")
            for x in select:
                if group_by and x not in group_by:
                    out.append(f"sección `{sn}`: `{x}` está en select pero no en groupBy (OXY-SC-3)")
            for a in aggs:
                fn = a.get("function")
                if fn not in FUNCIONES:
                    out.append(f"sección `{sn}`: function {fn!r}; debe ser una de {sorted(FUNCIONES)} en MAYÚSCULAS")
        where = s.get("where")
        where_ok = False
        if where is not None and not soporta_where:
            out.append(f"sección `{sn}`: trae `where`, que es JavaScript (Nashorn): no existe en JDK 17 y la etapa no "
                       "puede compilarlo (QueryFunctions.scala:49-82; CalculationStateCalculator.scala:30, :50-52). "
                       "Nunca se genera un `where` (HF-88) salvo que el insumo declare ambiente.soporta_where: true con "
                       "su evidencia (--insumo; HF-155)")
        elif where is not None:
            h, a = verificar_where(s, foundation, comp, bandera_fuente, soporta_where)
            out += h
            avisos += a
            where_ok = not h
        if registro is not None:
            refs = select + group_by + [a.get("field") for a in aggs if a.get("field")]
            for r in refs:
                if r in registro:
                    continue
                if r in alias:
                    avisos.append(f"sección `{sn}`: `{r}` es alias de `{alias[r]}`: solo existe en el registro con "
                                  "aliasEnabled = true en el conf (FoundationStateCalculator.scala:103-105) [PM]")
                else:
                    out.append(f"sección `{sn}`: `{r}` no existe en fields[] de Foundation"
                               + (" ni en el foundation compartido" if comp is not None else
                                  " (si es un campo del foundation compartido, pásalo con --foundation-compartido, "
                                  "HF-156)" if modo == "colombia" else ""))
            for x in refs_field(where):
                if x not in registro and x not in alias:
                    avisos.append(f"sección `{sn}`: el where lee field.{x}, que no está en Foundation: solo vale si lo "
                                  "agrega el enricher del fork (FoundationStateCalculator.scala:75)")
        if modo == "colombia" and s.get("enabled", True) is not False:
            if where_ok:
                h, a = separacion_con_where(s, foundation, comp, campo_recent_by)   # HF-155, HF-159
            elif where is not None and soporta_where:
                h, a = [], []                                               # el where mal formado ya es hallazgo
            else:
                h, a = separacion_por_fuente(s, foundation, decisiones or {})
            out += h
            avisos += a
            if secciones_existentes is not None and sn in secciones_existentes:
                out.append(f"sección `{sn}`: ese nombre ya existe en el calculation compartido de Colombia; dos secciones "
                           "con el mismo nombre comparten función where y clave de salida (ContextUtils.scala:25-30)")
    if modo == "colombia":
        if foundation is None:
            avisos.append("modo Colombia sin --foundation: no se comprobaron los nombres de los campos de la ingesta")
        elif campos_existentes is None:
            avisos.append("modo Colombia sin --campos-existentes: no se comprobó el choque de nombres con el foundation "
                          "compartido de Colombia (queda en la lista de verificación del fork)")
        else:
            ya = set()   # HF-137: un hallazgo por name, no uno por entrada repetida
            propios = []
            for f in modelo_foundation(foundation)[0]:
                final = nombre_registro(f["name"]) if es_derived(f) else f["name"]
                for n in [final] + list(f.get("aliases") or []):
                    if n not in propios:
                        propios.append(n)
                    if n in campos_existentes and n not in ya:
                        ya.add(n)
                        out.append(f"Foundation: `{n}` ya existe en el foundation compartido de Colombia; un nombre "
                                   "duplicado se procesa dos veces y el último gana para todas las fuentes "
                                   "(ContextUtils.scala:15-19; FoundationStateCalculator.scala:52-59). Reutiliza el "
                                   "existente o escala (N4)")
            for n, e in choques_mayusculas(propios, campos_existentes):    # HF-159 (AUD-SC3C-09)
                avisos.append(f"Foundation: `{n}` " + AVISO_MAYUSCULAS.format(existente=f"`{e}`"))
        if secciones_existentes is None:
            avisos.append("modo Colombia sin --secciones-existentes: no se comprobó el choque de nombres de sección")
    return out, avisos


def verificar_calculation(calc: dict, foundation: dict | None = None, **kw) -> list[str]:
    """Hallazgos de State Calculation (sin avisos); ver verificar_statecalc."""
    return verificar_statecalc(calc, foundation, **kw)[0]


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=f"Verifica artefactos de Synthesis y State Calculation (framework {version()}).")
    sub = ap.add_subparsers(dest="etapa", required=True)
    syn = sub.add_parser("synthesis")
    syn.add_argument("--gdd", type=Path)
    syn.add_argument("--hocon", type=Path)
    syn.add_argument("--dictionary-compartido", type=Path,
                     help="HF-134: domain dictionary compartido del fork (JSON con fields[] o un nombre por línea): "
                          "un name del GDD de la ingesta que ya existe en él es hallazgo (HF-119)")
    syn.add_argument("--tipo-carga", choices=("completa", "delta"),
                     help="HF-91: tipo de carga (si no se da, se lee de carga.tipo_carga de --insumo)")
    syn.add_argument("--insumo", type=Path, help="HF-91: yaml-skill-synthesis.yaml (carga.tipo_carga y decision_ref)")
    syn.add_argument("--modo", choices=("propio", "colombia"), default="propio",
                     help="propio (por defecto): bloque con raíz y customRulesFile; colombia: bloque solo de "
                          "comentarios con la lista VERIFICAR de las claves compartidas (HF-68)")
    sc = sub.add_parser("statecalc")
    sc.add_argument("--calculation", type=Path, required=True)
    sc.add_argument("--foundation", type=Path)
    sc.add_argument("--source-spec", type=Path,
                    help="source-spec-curation.yaml: el name de cada DERIVED debe ser una clave curada publicada (HF-73)")
    sc.add_argument("--modo", choices=("propio", "colombia"), default="propio",
                    help="propio (por defecto); colombia: configuración compartida, cada sección filtra por fuente y "
                         "ningún nombre choca con los existentes (HF-77)")
    sc.add_argument("--campos-existentes", type=Path,
                    help="modo colombia: foundation compartido (JSON con fields[]) o un nombre por línea")
    sc.add_argument("--secciones-existentes", type=Path,
                    help="modo colombia: calculation compartido (JSON con calculations[]) o un nombre por línea")
    sc.add_argument("--campo-fuente", action="append", default=[],
                    help="obsoleto desde 1.9.16 (HF-88: sin where no hay predicado de fuente); se acepta y no se usa")
    sc.add_argument("--insumo", type=Path,
                    help="yaml-skill-statecalc.yaml: modo_colombia.separacion_por_fuente.decisiones_po y bandera_fuente; "
                         "ambiente.soporta_where + evidencia (HF-155: solo entonces se admite el where de la bandera)")
    sc.add_argument("--foundation-compartido", type=Path,
                    help="HF-156: foundation compartido (JSON con domain y fields[]): sus nombres y alias cuentan como "
                         "existentes (no se re-declaran) y como campos del registro; avisa `datatype` en minúscula")
    args = ap.parse_args(argv)
    hallazgos: list[str] = []
    avisos: list[str] = []
    try:
        if args.etapa == "synthesis":
            if not (args.gdd or args.hocon):
                ap.error("synthesis requiere --gdd y/o --hocon")
            if args.gdd:
                gdd = leer_json(args.gdd)
                hallazgos += [f"GDD: {h}" for h in verificar_gdd(gdd)]
                if args.dictionary_compartido:
                    hallazgos += [f"GDD: {h}" for h in cruce_gdd_compartido(gdd, nombres_de(args.dictionary_compartido,
                                                                                            "fields"))]
            if args.hocon:
                if not args.hocon.is_file():
                    raise ErrorArchivo(f"no existe {args.hocon}")
                texto = args.hocon.read_text(encoding="utf-8")
                hallazgos += [f"HOCON: {h}" for h in verificar_hocon_synthesis(texto, args.modo)]
                carga = ((leer_yaml(args.insumo) if args.insumo else {}).get("carga") or {})
                tipo = args.tipo_carga or carga.get("tipo_carga")
                ref = (carga.get("shouldFilterDeletedEvents") or {}).get("decision_ref") \
                    if isinstance(carga.get("shouldFilterDeletedEvents"), dict) else None
                hallazgos += [f"HOCON: {h}" for h in verificar_borrado_synthesis(texto, tipo, ref)]
        else:
            foundation = leer_json(args.foundation) if args.foundation else None
            publicadas = None
            if args.source_spec:
                publicadas = claves_publicadas(leer_yaml(args.source_spec))
            existentes = nombres_de(args.campos_existentes, "fields") if args.campos_existentes else None
            secc = nombres_de(args.secciones_existentes, "calculations") if args.secciones_existentes else None
            insumo = leer_yaml(args.insumo) if args.insumo else None
            compartido = leer_json(args.foundation_compartido) if args.foundation_compartido else None
            h, a = verificar_statecalc(leer_json(args.calculation), foundation, publicadas=publicadas, modo=args.modo,
                                       campos_existentes=existentes, secciones_existentes=secc,
                                       campos_fuente=tuple(args.campo_fuente),
                                       decisiones=decisiones_separacion(insumo) if insumo is not None else None,
                                       soporta_where=ambiente_where(insumo), compartido=compartido,
                                       bandera_fuente=bandera_insumo(insumo),
                                       campo_recent_by=recent_by_insumo(insumo))
            hallazgos += h
            avisos += a
    except ErrorArchivo as e:
        print(f"ERROR: {e}", file=sys.stderr)
        return 2
    for a in avisos:
        print(f"  ! AVISO {a}")
    for h in hallazgos:
        print(f"  X {h}")
    print("ARTEFACTOS OK" if not hallazgos else f"ARTEFACTOS CON HALLAZGOS ({len(hallazgos)})")
    return 1 if hallazgos else 0


if __name__ == "__main__":
    sys.exit(main())
