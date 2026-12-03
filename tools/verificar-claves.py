#!/usr/bin/env python3
"""Verifica que los nombres de campo curado sean coherentes entre los insumos de una ingesta.

Uso:
    python tools/verificar-claves.py <ingesta-id>                  # expedientes/<ingesta-id>/insumos de la raíz
    python tools/verificar-claves.py --dir <carpeta-con-los-insumos>
En una corrida fuera de la raíz (p. ej. ejecuciones/<corrida>/expedientes/<id>/insumos) usa --dir: con <ingesta-id> la
herramienta solo mira la raíz del framework (HF-70).

Lee (de expedientes/<ingesta-id>/insumos/ o de --dir):
  - source-spec-curation.yaml   -> claves publicadas: campos_curados[].destino
  - yaml-skill-pinning.yaml     -> modo_colombia.claves_obligatorias_en_evento_curado, clave_opcional
                                   y mapeo_identidad.atributos[].campo_curado_* con estado [C]
  - yaml-skill-synthesis.yaml   -> mapeo_campos_handler.campos_con_mapeo_confirmado[].campo_curado_* con estado [C]
  - yaml-skill-statecalc.yaml   -> mapeo_campos.campos[].campo_curado_*_origen con nivel_confianza "A"
  - contrato-curation-pinning.md -> primera columna (entre comillas invertidas) de la tabla del §1: solo la
                                   sección «## 1» hasta el siguiente «## » (sin esa sección, la primera
                                   tabla del archivo). HF-37: las demás tablas (§2 subscriber,
                                   subscriberRelation…) no son claves de curatedRecordJson

  - yaml-skill-synthesis.yaml   -> (1.9.0) nombre_en_gdd de las entradas [C] y los nombres de
                                   instruccion_generacion_gdd.contenido_a_escribir.campos_a_generar[].name
                                   (HF-71). `nombre_en_gdd` en campos_a_generar se acepta como alias
                                   deprecado, con aviso. HF-154 (AJ-003): la entrada es name, fieldType y
                                   handler (sin description). fieldType se cruza con el tipo_salida de
                                   Curation: texto -> String, entero -> Int, largo -> Long, booleano -> Boolean
                                   (HF-157) y el campo de
                                   advertencias (lista de texto) -> String; otro tipo_salida, un fieldType
                                   distinto o un handler fuera de EUC/LAP/LFP es «X FIELDTYPE» o
                                   «X HANDLER» (salida 1). Sin fieldType, con handler null o ausente, o con
                                   description es aviso (el generador de edf-synthesis lo rechaza). El GDD
                                   generado (--gdd-generado o propuestas/synthesis/domaindictionary.json) con
                                   fieldType debe declarar "version": 1 (DictionaryFieldV1); si no, «X VERSION
                                   GDD» (salida 1). HF-159 (AUD-SYN3C-05): el fieldType de cada entrada del GDD
                                   GENERADO (ART-061) también se cruza con el tipo_salida de Curation (con el
                                   mismo mapeo); distinto es «X FIELDTYPE GDD» (salida 1). Así un ART-061 editado
                                   a mano o desfasado del insumo no pasa en verde
  - (HF-157) bandera de fuente: parametros.bandera_fuente de source-spec-curation.yaml es una clave publicada
                                   con tipo_salida booleano (fieldType Boolean en el GDD). La bandera que usa
                                   State Calculation (modo_colombia.separacion_por_fuente.bandera_fuente y el
                                   where `return (field.containsKey('<b>') && field.<b>)`, HF-155) debe ser esa;
                                   si no, «X BANDERA» (salida 1). Si State Calculation la usa, el cruce HF-132
                                   exige que esté en el GDD; si Curation la declara y el GDD no la trae, aviso
  - yaml-skill-statecalc.yaml   -> (HF-74) el `name` de los campos DERIVED de
                                   instruccion_generacion_foundation...campos_a_generar (y `nombre_en_foundation` de un
                                   DERIVED de mapeo_campos): el motor lee un DERIVED por `name`
                                   (FoundationFunctions.scala:24-35); `value` no se usa (aviso si viene)

Contrato Validation -> Acceptance (HF-107, AUD-V-12): con source-spec-validation.yaml y source-spec-acceptance.yaml en
la carpeta, todo nombre de prueba que archivo.file_pattern de Validation selecciona (fixture.nombre_archivo,
fixture.nombres_invalidos y variantes: extensión en mayúsculas o minúsculas y cada prefijo de
archivo.nombre.file_tag_por_prefijo) debe llegar a Acceptance. Validation escribe `<nombre>.<fileId>` o, si emite un
marcador, `<nombre>.errorIn<...>.<fileId>` (SparkValidator.scala:1092); Acceptance quita una extensión, o dos si la
ruta contiene «errorIn» (SparkAcceptor.scala:152-157), y busca la configuración cuyo filePattern cumple esa ruta
(`matches`, :131). Si ninguna la cumple, el archivo no se procesa: «No acceptance configuration found» (:144-146) y el
marcador no llega a rejected/files/ (:544-555). Un nombre que no cumple el archivo.filePattern de Acceptance es error
(«X FILEPATTERN»).

Contrato Validation -> Curation (HF-162, 1.10.0): con source-spec-validation.yaml y source-spec-curation.yaml, las
claves del evento validado (campos[].nombre de Validation, lo que publica comoMapa) deben ser campos_entrada de Curation,
en el mismo orden. Si Curation declara contrato_entrada es error («X CONTRATO V->C»); si no, aviso.

Nombres comunes de Colombia (HF-164, 1.10.0): una clave publicada de nombres_no_colombia de
.kiro/skills/edf-analisis/assets/nombres-comunes-colombia.yaml (currentPartyType, currentPartyIdNumber,
subscriberBlockReason...) es aviso con el nombre compartido (counterpartyIdType, blockReason...), o nota si
source-spec-curation.yaml la declara en nombres_comunes.desviaciones con la cita de la spec. La lista de advertencias
puede ir en el GDD como String o como Complex (convención de Colombia para listas, HF-163).

Contrato Synthesis -> State Calculation (HF-132): con yaml-skill-statecalc.yaml y yaml-skill-synthesis.yaml, cada clave
curada que lee State Calculation (el `name` de los DERIVED de campos_a_generar, los orígenes de nivel A de mapeo_campos y
el campo de plugin.recentBy, resuelto a su DERIVED si es un alias) debe estar en el GDD de Synthesis
(instruccion_generacion_gdd.contenido_a_escribir.campos_a_generar[].name y los nombre_en_gdd [C]). El motor solo copia
al sintetizado los campos del GDD (EventSynthesizer.scala:105-141): una clave que falte llega con su defaultValue (o
null) sin error. Falta = «X NO ESTÁ EN EL GDD» (salida 1). En modo Colombia el GDD es compartido: con
--gdd-compartido <dictionary JSON | nombres.txt> los nombres que ya están en él cuentan como presentes. HF-144: con
--gdd-generado <domaindictionary.json> (o, si existe, ../propuestas/synthesis/domaindictionary.json junto a la carpeta de
insumos) se cruza contra el GDD generado (ART-061) en lugar del insumo. --help imprime esta ayuda (HF-143).

Referencias field.X de los scripts CALCULATED (HF-74): en un CALCULATED `field` es el registro Foundation
(FoundationStateCalculator.scala:52-63), no el evento curado. Cada field.X se cruza con los campos Foundation del
insumo (DERIVED de campos_a_generar y de mapeo_campos, no DERIVED declarados antes, alias con aviso) y los que inyecta
el motor (pin, dataSource, subscriber, subscriberRelation, asOfPeriod, parentEventIds), no con las claves curadas.
Un field.X sin campo Foundation sale «X NO ES CAMPO FOUNDATION» (vale null en silencio).

Regla (steering 11 §6 #5): toda clave citada como confirmada aguas abajo debe existir LITERAL en
campos_curados[].destino o en parametros.campo_advertencias (HF-37), o ser un campo que el motor inyecta,
como subscriber o dataSource (INYECTADOS, también en el contrato). Un nombre
errado no da error en el motor: Synthesis pierde el handler del campo y State Calculation devuelve el valor
por defecto (AUD-S2, AUD-SC1). Las claves declaradas en campos_abiertos se informan como pendientes, y las
citas de entradas no confirmadas ([P], nivel B) como avisos, sin cambiar la salida.
Salida: 0 si todo coincide (o si la carpeta de insumos existe y no hay nada que cruzar), 1 si hay claves
inexistentes, un X FILEPATTERN (HF-107) o un X FIELDTYPE / X FIELDTYPE GDD / X HANDLER (HF-154, HF-159), 2 si falta PyYAML, si no existe el expediente o la carpeta de insumos (HF-70: antes daba «nada que
cruzar» con 0, un falso verde) o si hay citas aguas abajo sin el source-spec de Curation para cruzarlas.
"""
import json
import pathlib
import re
import sys

try:
    import yaml
except ImportError:
    print("Falta PyYAML: pip install pyyaml")
    sys.exit(2)

RAIZ = pathlib.Path(__file__).resolve().parent.parent


def cargar(ruta):
    if not ruta.is_file():
        return None
    with ruta.open(encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def confirmado(valor):
    return isinstance(valor, str) and valor.strip().startswith("[C]")


def campo_curado(item, sufijo=""):
    for k, v in (item or {}).items():
        if k.startswith("campo_curado") and k.endswith(sufijo) and isinstance(v, str):
            return v
    return None


# Campos que el motor agrega al evento sin que Curation los publique (StateCalculator, DomainDictionaryInternal).
INYECTADOS = {"dataSource", "subscriber", "subscriberRelation", "asOfPeriod", "asOfDate", "fileTag",
              "subscriberRelationStartDate", "subscriberRelationEndDate", "firstEventDate"}
IDENT = re.compile(r"^[A-Za-z_][A-Za-z0-9_]*$")
# HF-74: campos que el motor pone en el registro Foundation antes de los configurados (FoundationStateCalculator.scala:46-51).
BASE_FOUNDATION = {"pin", "dataSource", "subscriber", "subscriberRelation", "asOfPeriod", "parentEventIds"}
REF_FIELD = re.compile(r"\bfield\.([A-Za-z_][A-Za-z0-9_]*)")
# HF-154 (AJ-003): vocabulario del motor (mismos conjuntos que tools/verificar-artefactos-etapa.py) y tipo del motor
# que corresponde a cada tipo_salida de Curation. La lista de advertencias no tiene tipo lista en el motor: String,
# el valor por defecto (DomainDictionaryInternal.scala:33) [P].
HANDLERS_MOTOR = ("EUC", "LAP", "LFP")
FIELD_TYPES_MOTOR = ("String", "Int", "Integer", "Long", "Double", "Boolean", "Complex", "Period")
FIELD_TYPE_POR_TIPO_SALIDA = {"texto": "String", "entero": "Int", "largo": "Long", "booleano": "Boolean"}   # HF-157
FIELD_TYPE_ADVERTENCIAS = "String"
# HF-163: en el GDD de Colombia las listas van como Complex; se acepta para la lista de advertencias.
FIELD_TYPE_ADVERTENCIAS_COLOMBIA = "Complex"
NOMBRES_COMUNES = RAIZ / ".kiro" / "skills" / "edf-analisis" / "assets" / "nombres-comunes-colombia.yaml"


def concreto(valor):
    """Un nombre de campo real (no vacío ni un marcador como [PM])."""
    return isinstance(valor, str) and bool(IDENT.match(valor.strip()))


def citas_synthesis(syn):
    """(archivo, clave, obligatoria) de yaml-skill-synthesis.yaml."""
    out = []
    for c in ((syn.get("mapeo_campos_handler") or {}).get("campos_con_mapeo_confirmado") or []):
        ok = confirmado(c.get("estado"))
        if campo_curado(c) and concreto(campo_curado(c)):
            out.append(("yaml-skill-synthesis.yaml", campo_curado(c).strip(), ok))
        if concreto(c.get("nombre_en_gdd")):
            out.append(("yaml-skill-synthesis.yaml (nombre_en_gdd)", c["nombre_en_gdd"].strip(), ok))
    gen = (((syn.get("instruccion_generacion_gdd") or {}).get("contenido_a_escribir") or {})
           .get("campos_a_generar") or [])
    for c in gen:
        nombre = nombre_a_generar(c)
        if concreto(nombre):
            out.append(("yaml-skill-synthesis.yaml (campos_a_generar)", nombre.strip(), True))
    return out


def nombre_a_generar(entrada):
    """HF-71: `name` (forma del GDD v2); `nombre_en_gdd` se acepta como alias deprecado."""
    if not isinstance(entrada, dict):
        return entrada
    return entrada.get("name") if entrada.get("name") is not None else entrada.get("nombre_en_gdd")


def avisos_synthesis(syn):
    """HF-71: entradas de campos_a_generar con el alias deprecado o sin nombre (no se cruzarían en silencio)."""
    gen = (((syn.get("instruccion_generacion_gdd") or {}).get("contenido_a_escribir") or {})
           .get("campos_a_generar") or [])
    out = []
    for i, c in enumerate(gen):
        if not isinstance(c, dict):
            continue
        if c.get("name") is None and c.get("nombre_en_gdd") is not None:
            out.append(f"campos_a_generar[{i}] usa `nombre_en_gdd` (deprecado): usar `name` (entrada del GDD: name, "
                       "fieldType, handler; HF-154)")
        elif not concreto(c.get("name")) and not concreto(c.get("nombre_en_gdd")) and any(
                str(v).strip() for v in c.values() if v is not None):
            out.append(f"campos_a_generar[{i}] sin `name`: la entrada no se cruza con Curation")
    return out


def tipo_esperado(nombre, tipos_salida, advertencias):
    """HF-154/HF-159: (fieldType que corresponde | None, origen, error) del `name` según Curation. (None, None, None) si
    Curation no publica el name (eso lo reporta X NO EXISTE)."""
    if nombre == advertencias:
        return FIELD_TYPE_ADVERTENCIAS, "lista de texto (parametros.campo_advertencias)", None
    if nombre in tipos_salida:
        origen = f"tipo_salida {tipos_salida[nombre]!r}"
        esperado = FIELD_TYPE_POR_TIPO_SALIDA.get(tipos_salida[nombre])
        if esperado is None:
            return None, origen, (f"{origen} de Curation sin fieldType decidido: HF-154 solo mapea "
                                  + ", ".join(f"{k} -> {v}" for k, v in FIELD_TYPE_POR_TIPO_SALIDA.items())
                                  + " y la lista de advertencias -> String; otro tipo es una decisión humana")
        return esperado, origen, None
    return None, None, None


def fieldtype_gdd_generado(ruta, tipos_salida, advertencias):
    """HF-159 (AUD-SYN3C-05): [(nombre, motivo)] de las entradas del GDD GENERADO (ART-061) cuyo fieldType no es el que
    corresponde al tipo_salida de Curation. El cruce de forma_gdd_synthesis mira el insumo; este mira lo que lee el
    motor (DomainDictionaryV1.java:49)."""
    if ruta is None or ruta.suffix.lower() != ".json" or not ruta.is_file():
        return []
    import json
    gdd = json.loads(ruta.read_text(encoding="utf-8"))
    out = []
    for f in ((gdd.get("fields") or []) if isinstance(gdd, dict) else []):
        if not isinstance(f, dict) or not concreto(f.get("name")) or "fieldType" not in f:
            continue
        nombre = f["name"].strip()
        esperado, origen, error = tipo_esperado(nombre, tipos_salida, advertencias)
        if error:
            out.append((nombre, error))
        elif esperado is not None and f["fieldType"] != esperado and not (
                nombre == advertencias and f["fieldType"] == FIELD_TYPE_ADVERTENCIAS_COLOMBIA):
            out.append((nombre, f"fieldType {f['fieldType']!r} en {ruta.name}, pero Curation lo publica con {origen}: "
                                f"corresponde {esperado!r} (HF-154, HF-159)"))
    return out


def forma_gdd_synthesis(syn, tipos_salida, advertencias):
    """HF-154 (AJ-003): (errores, avisos) de la forma de campos_a_generar: name, fieldType, handler.
    tipos_salida: {destino: tipo_salida} de campos_curados; advertencias: parametros.campo_advertencias."""
    gen = (((syn.get("instruccion_generacion_gdd") or {}).get("contenido_a_escribir") or {})
           .get("campos_a_generar") or [])
    errores, avisos = [], []
    for i, c in enumerate(gen):
        nombre = nombre_a_generar(c)
        if not isinstance(c, dict) or not concreto(nombre):
            continue   # sin name: ya lo avisa HF-71
        nombre = nombre.strip()
        handler = c.get("handler")
        if handler is None:
            avisos.append(f"campos_a_generar[{i}] (`{nombre}`) sin handler explícito (null o ausente): va EUC, LAP o "
                          "LFP, también LFP (HF-154)")
        elif handler not in HANDLERS_MOTOR:
            errores.append(("X HANDLER", nombre, f"handler {handler!r}: el motor solo acepta EUC, LAP o LFP "
                                                 "(DomainDictionaryInternal.scala:36-38)"))
        if "description" in c:
            avisos.append(f"campos_a_generar[{i}] (`{nombre}`) trae description: la entrada del GDD es name, fieldType "
                          "y handler (HF-154)")
        tipo = c.get("fieldType")
        if tipo is None:
            avisos.append(f"campos_a_generar[{i}] (`{nombre}`) sin fieldType: se deriva del tipo_salida de Curation "
                          "(HF-154)")
            continue
        if tipo not in FIELD_TYPES_MOTOR:
            errores.append(("X FIELDTYPE", nombre, f"fieldType {tipo!r}: el motor solo conoce "
                                                   f"{', '.join(FIELD_TYPES_MOTOR)} (DomainDictionaryInternal.scala:56-63)"))
            continue
        esperado, origen, error = tipo_esperado(nombre, tipos_salida, advertencias)
        if error:
            errores.append(("X FIELDTYPE", nombre, error))
            continue
        if esperado is None:
            continue   # name que Curation no publica: ya lo reporta X NO EXISTE
        if tipo != esperado and not (nombre == advertencias and tipo == FIELD_TYPE_ADVERTENCIAS_COLOMBIA):
            errores.append(("X FIELDTYPE", nombre, f"fieldType {tipo!r}, pero Curation lo publica con {origen}: "
                                                   f"corresponde {esperado!r} (HF-154)"))
    return errores, avisos


def contrato_validation_curation(val, spec):
    """HF-162: (es_error, mensaje) si campos_entrada de Curation no son las claves del evento validado de Validation."""
    if not val or not spec:
        return None
    claves = [c.get("nombre") for c in (val.get("campos") or []) if isinstance(c, dict)]
    entrada = list(spec.get("campos_entrada") or [])
    if not claves or claves == entrada:
        return None
    faltan = [k for k in claves if k not in entrada]
    sobran = [k for k in entrada if k not in claves]
    msg = (f"campos_entrada de Curation no son las claves que publica el evento validado (faltan {faltan}, sobran "
           f"{sobran}{', otro orden' if not faltan and not sobran else ''})")
    return bool(spec.get("contrato_entrada")), msg


def avisos_nombres_colombia(spec, publicadas):
    """HF-164: claves publicadas que no existen en Colombia (nombres_no_colombia) con su nombre compartido."""
    if not NOMBRES_COMUNES.is_file():
        return []
    import yaml
    datos = yaml.safe_load(NOMBRES_COMUNES.read_text(encoding="utf-8")) or {}
    no_col = datos.get("nombres_no_colombia") or {}
    desv = {d.get("nombre"): d.get("cita") for d in ((spec.get("nombres_comunes") or {}).get("desviaciones") or [])
            if isinstance(d, dict)}
    out = []
    for n in sorted(publicadas & set(no_col)):
        if n in desv:
            out.append(f"NOTA HF-164: {n!r} no existe en Colombia (compartido: {no_col[n]['usar']}); desviación "
                       f"declarada: {desv[n]}. Escalar al PO")
        else:
            out.append(f"AVISO HF-164: {n!r} no existe en los diccionarios de Colombia; el nombre compartido es "
                       f"{no_col[n]['usar']} ({no_col[n]['nota']}). Si la spec lo exige, declara "
                       "nombres_comunes.desviaciones en source-spec-curation.yaml con la cita y escálalo al PO")
    return out


def es_derived(tipo):
    """`type` omitido es DERIVED; en mapeo_campos el tipo puede venir como «DERIVED + aliases [...]»."""
    return str(tipo or "DERIVED").strip().upper().startswith("DERIVED")


def nombre_registro(nombre):
    """`a.b` lee el anidado `a` y se guarda como `b` en el registro (FoundationFunctions.scala:63-71)."""
    partes = str(nombre).split(".")
    return partes[1] if len(partes) == 2 else str(nombre)


def clave_leida(nombre):
    """Clave curada que lee un DERIVED: su `name`, o la raíz `a` de un `name` anidado `a.b`."""
    partes = str(nombre).strip().split(".")
    return partes[0] if len(partes) == 2 else str(nombre).strip()


def _gen_statecalc(sc):
    gen = (((sc.get("instruccion_generacion_foundation") or {}).get("contenido_a_escribir") or {})
           .get("campos_a_generar") or [])
    return [c for c in gen if isinstance(c, dict)]


def citas_statecalc(sc):
    """(archivo, clave, obligatoria) de yaml-skill-statecalc.yaml que deben ser claves curadas publicadas.

    HF-74: un DERIVED se lee por `name` (FoundationFunctions.scala:24-35), así que la clave que se cruza es su `name`,
    no su `value`. Las referencias field.X de un CALCULATED no son claves curadas: ver refs_foundation_statecalc.
    """
    out = []
    for c in ((sc.get("mapeo_campos") or {}).get("campos") or []):
        ok = str(c.get("nivel_confianza")) == "A"
        origen = campo_curado(c, "_origen")
        if origen and concreto(origen):
            out.append(("yaml-skill-statecalc.yaml", origen.strip(), ok))
        nombre = c.get("nombre_en_foundation")
        if es_derived(c.get("tipo_foundation")) and concreto(nombre) and nombre.strip() != (origen or "").strip():
            out.append(("yaml-skill-statecalc.yaml (mapeo DERIVED name)", nombre.strip(), ok))
    for c in _gen_statecalc(sc):
        nombre = c.get("name")
        if es_derived(c.get("type")) and isinstance(nombre, str) and concreto(clave_leida(nombre)):
            out.append(("yaml-skill-statecalc.yaml (foundation DERIVED name)", clave_leida(nombre), True))
    for b, origen in banderas_statecalc(sc):   # HF-157: Curation debe publicar la bandera (parametros.bandera_fuente)
        out.append((f"yaml-skill-statecalc.yaml (bandera de fuente, {origen})", b, True))
    return out


def avisos_statecalc(sc):
    """HF-74: un `value` en un DERIVED no se usa (el motor lee la clave `name`)."""
    out = []
    for i, c in enumerate(_gen_statecalc(sc)):
        if es_derived(c.get("type")) and str(c.get("value") or "").strip():
            out.append(f"campos_a_generar[{i}] (`{c.get('name')}`) es DERIVED y trae `value` {c['value']!r}: el motor no "
                       "lo usa, lee la clave curada igual a `name` (FoundationFunctions.scala:24-35)")
    return out


def refs_foundation_statecalc(sc):
    """HF-74: (archivo, X, obligatoria, campos_validos, alias) por cada field.X de un CALCULATED.

    `field` es el registro Foundation (FoundationStateCalculator.scala:52-63): valen los DERIVED declarados (todos se
    calculan antes que cualquier CALCULATED), los no DERIVED declarados antes y los campos que inyecta el motor.
    """
    gen = _gen_statecalc(sc)
    derivados = {nombre_registro(c["name"]) for c in gen if es_derived(c.get("type")) and c.get("name")}
    alias = {a for c in gen for a in (c.get("aliases") or []) if isinstance(a, str)}
    mapeo = (sc.get("mapeo_campos") or {}).get("campos") or []
    derivados_mapeo = {c["nombre_en_foundation"].strip() for c in mapeo
                       if es_derived(c.get("tipo_foundation")) and concreto(c.get("nombre_en_foundation"))}
    out = []
    previos = set()
    for c in gen:
        if not es_derived(c.get("type")):
            validos = BASE_FOUNDATION | derivados | previos
            for ref in REF_FIELD.findall(str(c.get("value") or "")):
                out.append(("yaml-skill-statecalc.yaml (foundation field.X)", ref, True, validos, alias))
            if c.get("name"):
                previos.add(c["name"])
    todos = BASE_FOUNDATION | derivados | derivados_mapeo | previos
    for c in mapeo:
        ok = str(c.get("nivel_confianza")) == "A"
        for ref in REF_FIELD.findall(str(c.get("valor_calculated") or "")):
            out.append(("yaml-skill-statecalc.yaml (field.X)", ref, ok, todos, alias))
    return out


FILA_CLAVE = re.compile(r"^\|\s*`([A-Za-z_][A-Za-z0-9_]*)`\s*\|")
SECCION_1 = re.compile(r"^##\s+(?:§\s*)?1(?:[.)]|\s|$)")


def claves_contrato(texto):
    """HF-37 (AUD-C-08): primera columna (entre comillas invertidas) de la tabla del §1 del contrato.

    Solo la sección «## 1…» hasta el siguiente «## ». Sin esa sección, la primera tabla del archivo.
    """
    lineas = texto.splitlines()
    inicio = next((i + 1 for i, linea in enumerate(lineas) if SECCION_1.match(linea)), None)
    if inicio is not None:
        fin = next((j for j in range(inicio, len(lineas)) if lineas[j].startswith("## ")), len(lineas))
        bloque = lineas[inicio:fin]
    else:
        primera = next((i for i, linea in enumerate(lineas) if linea.lstrip().startswith("|")), len(lineas))
        fin = next((j for j in range(primera, len(lineas)) if not lineas[j].lstrip().startswith("|")), len(lineas))
        bloque = lineas[primera:fin]
    return [m.group(1) for m in map(FILA_CLAVE.match, bloque) if m]


MARCADORES_VALIDATION = ("errorInFileName", "errorInHeader", "errorInFooter", "errorInEmptyFileBody")
FILE_ID_SINTETICO = "900001"


def remove_extension(ruta):
    """Réplica de FilenameUtils.removeExtension: quita desde el último punto si está después del último separador."""
    sep = max(ruta.rfind("/"), ruta.rfind("\\"))
    punto = ruta.rfind(".")
    return ruta if punto <= sep else ruta[:punto]


def remove_file_extension(ruta):
    """Réplica de SparkAcceptor.removeFileExtension (SparkAcceptor.scala:152-157)."""
    return remove_extension(remove_extension(ruta)) if "errorIn" in ruta else remove_extension(ruta)


def nombres_de_prueba_validation(val):
    """Nombres del fixture de Validation y variantes razonables (extensión en otra caja, prefijos de fileTag)."""
    archivo = val.get("archivo") or {}
    fixture = val.get("fixture") or {}
    base = [n for n in [fixture.get("nombre_archivo")] + list(fixture.get("nombres_invalidos") or []) if n]
    prefijos = [p for p in ((archivo.get("nombre") or {}).get("file_tag_por_prefijo") or {}) if p]
    nombres = []
    for n in base:
        variantes = [n]
        raiz, punto, ext = n.rpartition(".")
        if punto and ext:
            variantes += [f"{raiz}.{ext.upper()}", f"{raiz}.{ext.lower()}"]
        variantes += [p + v for p in prefijos for v in list(variantes) if not v.startswith(p)]
        for v in variantes:
            if v not in nombres:
                nombres.append(v)
    return nombres


def cruce_file_pattern(val, acc):
    """HF-107: (errores, nombres revisados que Validation selecciona). Cada error es (nombre, ruta que ve Acceptance)."""
    try:
        patron_val = re.compile(str((val.get("archivo") or {}).get("file_pattern") or ""))
        patron_acc = re.compile(str((acc.get("archivo") or {}).get("filePattern") or ""))
    except re.error as exc:
        return [("<regex>", f"filePattern inválido: {exc}")], 0
    errores, revisados = [], 0
    for nombre in nombres_de_prueba_validation(val):
        if not patron_val.fullmatch("/ruta/sintetica/prepared/" + nombre):
            continue  # Validation no lo selecciona (SparkValidator.scala:176): no llega nada a Acceptance
        revisados += 1
        for salida in [nombre] + [f"{nombre}.{m}" for m in MARCADORES_VALIDATION]:
            ruta = remove_file_extension(f"/ruta/sintetica/validated/{salida}.{FILE_ID_SINTETICO}")
            if not patron_acc.fullmatch(ruta):
                errores.append((nombre, ruta))
                break
    return errores, revisados


def _recent_by(nodo):
    """Valores de plugin.recentBy en cualquier parte de una estructura del insumo."""
    out = []
    if isinstance(nodo, dict):
        plugin = nodo.get("plugin")
        if isinstance(plugin, dict) and isinstance(plugin.get("recentBy"), str):
            out.append(plugin["recentBy"].strip())
        for v in nodo.values():
            out += _recent_by(v)
    elif isinstance(nodo, list):
        for v in nodo:
            out += _recent_by(v)
    return out


WHERE_BANDERA = re.compile(r"return \(field\.containsKey\('([A-Za-z_$][A-Za-z0-9_$]*)'\) && field\.([A-Za-z_$][A-Za-z0-9_$]*)\)")


def banderas_statecalc(sc):
    """HF-155/HF-157: (bandera, de dónde sale) que State Calculation usa para separar por fuente: la de
    modo_colombia.separacion_por_fuente.bandera_fuente y la de cada `where` con la forma
    return (field.containsKey('<b>') && field.<b>). Un where con otra forma no da bandera."""
    out = []
    sep = (((sc or {}).get("modo_colombia") or {}).get("separacion_por_fuente") or {})
    b = sep.get("bandera_fuente") if isinstance(sep, dict) else None
    if isinstance(b, str) and concreto(b):
        out.append((b.strip(), "modo_colombia.separacion_por_fuente.bandera_fuente"))

    def recorrer(nodo):
        if isinstance(nodo, dict):
            w = nodo.get("where")
            if isinstance(w, str):
                m = WHERE_BANDERA.fullmatch(w.strip())
                if m and m.group(1) == m.group(2):
                    out.append((m.group(1), "where de valor_resultante"))
            for v in nodo.values():
                recorrer(v)
        elif isinstance(nodo, list):
            for v in nodo:
                recorrer(v)
    recorrer((sc or {}).get("instruccion_generacion_calculation") or {})
    return out


def claves_statecalc_para_gdd(sc):
    """HF-132: (clave curada, de dónde sale) que State Calculation lee del sintetizado."""
    out, alias_de = [], {}
    for c in _gen_statecalc(sc):
        nombre = c.get("name")
        if es_derived(c.get("type")) and isinstance(nombre, str) and concreto(clave_leida(nombre)):
            out.append((clave_leida(nombre), "foundation DERIVED name"))
            for a in c.get("aliases") or []:
                alias_de[str(a)] = clave_leida(nombre)
            alias_de[nombre_registro(nombre)] = clave_leida(nombre)
    for c in ((sc.get("mapeo_campos") or {}).get("campos") or []):
        origen = campo_curado(c, "_origen")
        if str(c.get("nivel_confianza")) == "A" and origen and concreto(origen):
            out.append((origen.strip(), "mapeo_campos nivel A"))
    for r in _recent_by(sc.get("instruccion_generacion_calculation") or {}):
        if concreto(r):
            out.append((alias_de.get(r, r), f"plugin.recentBy = {r}"))
    for b, origen in banderas_statecalc(sc):   # HF-157: la bandera del where se lee del sintetizado
        out.append((b, f"bandera de fuente ({origen})"))
    vistos, unicas = set(), []
    for clave, origen in out:
        if clave not in vistos and clave not in INYECTADOS and clave not in BASE_FOUNDATION:
            vistos.add(clave)
            unicas.append((clave, origen))
    return unicas


def nombres_gdd_synthesis(syn):
    """HF-132: nombres del GDD que genera Synthesis (campos_a_generar y nombre_en_gdd confirmados)."""
    return {clave for archivo, clave, ok in citas_synthesis(syn)
            if ok and ("campos_a_generar" in archivo or "nombre_en_gdd" in archivo)}


def sin_decision_synthesis(syn):
    """HF-135: nombres de campos_a_generar cuya entrada de mapeo_campos_handler no es [C] y no cita una decisión
    registrada (`decision_ref`, en la entrada del mapeo o en la de campos_a_generar)."""
    mapeo = {}
    for c in ((syn.get("mapeo_campos_handler") or {}).get("campos_con_mapeo_confirmado") or []):
        for n in (c.get("nombre_en_gdd"), campo_curado(c)):
            if concreto(n):
                mapeo.setdefault(n.strip(), c)
    out = []
    gen = (((syn.get("instruccion_generacion_gdd") or {}).get("contenido_a_escribir") or {})
           .get("campos_a_generar") or [])
    for c in gen:
        nombre = nombre_a_generar(c)
        entrada = mapeo.get(str(nombre or "").strip())
        if entrada is None or confirmado(entrada.get("estado")):
            continue
        if not str(entrada.get("decision_ref") or (c.get("decision_ref") if isinstance(c, dict) else "") or "").strip():
            out.append(nombre.strip())
    return out


def version_gdd_generado(ruta):
    """HF-154: un GDD generado (ART-061) con entradas `fieldType` va con version 1: la forma name, fieldType, handler es
    de DictionaryFieldV1 (DomainDictionaryV1.java:44-51), el lector se elige por version (DomainDictionaryInternal.scala:
    90-96) y DictionaryFieldV2 no tiene fieldType. Devuelve el motivo del error, o None."""
    if ruta is None or ruta.suffix.lower() != ".json" or not ruta.is_file():
        return None
    import json
    gdd = json.loads(ruta.read_text(encoding="utf-8"))
    campos = (gdd.get("fields") or []) if isinstance(gdd, dict) else []
    if any(isinstance(f, dict) and "fieldType" in f for f in campos) and gdd.get("version") != 1:
        return (f"{ruta.name} declara version {gdd.get('version')!r} y sus entradas llevan fieldType: esa forma es de "
                "DictionaryFieldV1 (DomainDictionaryV1.java:44-51) y el motor elige el lector por version "
                "(DomainDictionaryInternal.scala:90-96); con version 2 el fieldType no se lee (DictionaryFieldV2 no lo "
                "tiene: los tipos quedarían String, DomainDictionaryV2.java:51, o Jackson fallaría por la propiedad "
                "desconocida [PM]). Usa \"version\": 1")
    return None


def omitidos_por_existir(gdd_generado: pathlib.Path) -> list[str]:
    """HF-173: nombres que render_synthesis_colombia.py --gdd-destino omitió (generacion.json junto al GDD generado)."""
    proc = gdd_generado.parent / "generacion.json"
    if not proc.is_file():
        return []
    try:
        return list(json.loads(proc.read_text(encoding="utf-8")).get("omitidos_por_existir") or [])
    except (ValueError, AttributeError):
        return []


def leer_nombres(ruta):
    """`name` de fields[] de un dictionary JSON, o un nombre por línea."""
    texto = ruta.read_text(encoding="utf-8")
    if ruta.suffix.lower() == ".json":
        import json
        return {f["name"] for f in (json.loads(texto).get("fields") or []) if isinstance(f, dict) and f.get("name")}
    return {l.strip() for l in texto.splitlines() if l.strip() and not l.lstrip().startswith("#")}


def main(argv=None):
    args = list(sys.argv[1:] if argv is None else argv)
    if args and args[0] in ("-h", "--help"):   # HF-143
        print(__doc__)
        return 0
    gdd_generado = None
    if "--gdd-generado" in args:   # HF-144
        i = args.index("--gdd-generado")
        if i + 1 >= len(args) or not pathlib.Path(args[i + 1]).is_file():
            print("--gdd-generado necesita el domaindictionary.json generado (ART-061).")
            return 2
        gdd_generado = pathlib.Path(args[i + 1])
        del args[i:i + 2]
    gdd_compartido = set()
    if "--gdd-compartido" in args:
        i = args.index("--gdd-compartido")
        if i + 1 >= len(args) or not pathlib.Path(args[i + 1]).is_file():
            print("--gdd-compartido necesita un archivo existente (dictionary JSON o un nombre por línea).")
            return 2
        gdd_compartido = leer_nombres(pathlib.Path(args[i + 1]))
        del args[i:i + 2]
    if not args:
        print(__doc__)
        return 2
    if args[0] == "--dir":
        if len(args) < 2:
            print(__doc__)
            return 2
        base = pathlib.Path(args[1])
        if not base.is_dir():
            print(f"No existe la carpeta de insumos {base}: no hay nada que verificar (no es un resultado verde).")
            return 2
    else:
        expediente = RAIZ / "expedientes" / args[0]
        base = expediente / "insumos"
        if not expediente.is_dir() or not base.is_dir():
            falta = expediente if not expediente.is_dir() else base
            print(f"No existe {falta}: <ingesta-id> busca en expedientes/<id>/insumos de la raíz del framework. "
                  "En una corrida fuera de la raíz usa --dir <expediente>/insumos (no es un resultado verde).")
            return 2

    # HF-107: contrato de nombres Validation -> Acceptance.
    val, acc = cargar(base / "source-spec-validation.yaml"), cargar(base / "source-spec-acceptance.yaml")
    errores_patron = []
    if val and acc:
        errores_patron, revisados = cruce_file_pattern(val, acc)
        print(f"filePattern Validation -> Acceptance: {revisados} nombre(s) de prueba seleccionados por Validation")
        for nombre, ruta in errores_patron:
            print(f"  X FILEPATTERN  {nombre!r}: Validation lo selecciona y su salida llega a Acceptance como {ruta!r} "
                  "(se quita una extensión, o dos con «errorIn», SparkAcceptor.scala:152-157), que el filePattern de "
                  "Acceptance no acepta: «No acceptance configuration found» (:144-146) y el marcador no llega a "
                  "rejected/files/ (:544-555). Amplía archivo.filePattern de Acceptance (HF-107)")

    # HF-132: contrato Synthesis -> State Calculation.
    syn_132, sc_132 = cargar(base / "yaml-skill-synthesis.yaml"), cargar(base / "yaml-skill-statecalc.yaml")
    fuera_gdd = []
    if gdd_generado is None and (base.parent / "propuestas" / "synthesis" / "domaindictionary.json").is_file():
        gdd_generado = base.parent / "propuestas" / "synthesis" / "domaindictionary.json"   # HF-144
    if gdd_generado is not None and sc_132:
        # HF-144: con el GDD generado (ART-061) se cruza contra él, que es lo que lee el motor; si no, contra el insumo.
        en_gdd = leer_nombres(gdd_generado) | gdd_compartido
        print(f"GDD de Synthesis para el cruce HF-132: {gdd_generado} (generado, ART-061)")
        omitidos = omitidos_por_existir(gdd_generado)   # HF-173 (AUD-SS5-01)
        if omitidos:
            en_gdd |= set(omitidos)
            print(f"  ! NOTA HF-173: {len(omitidos)} entrada(s) omitida(s) al generar porque ya existen iguales en el GDD "
                  f"destino (generacion.json omitidos_por_existir): {', '.join(omitidos)}. Se dan por presentes; la "
                  "entrega comprueba que sigan en el destino (requiere_existentes)")
        fuera_gdd = [(c, o) for c, o in claves_statecalc_para_gdd(sc_132) if c not in en_gdd]
    elif syn_132 and sc_132:
        en_gdd = nombres_gdd_synthesis(syn_132) | gdd_compartido
        fuera_gdd = [(c, o) for c, o in claves_statecalc_para_gdd(sc_132) if c not in en_gdd]
    sin_decision = sin_decision_synthesis(syn_132) if syn_132 else []
    error_version = version_gdd_generado(gdd_generado)   # HF-154

    spec = cargar(base / "source-spec-curation.yaml")
    if spec is None:
        aguas_abajo = [n for n in ("yaml-skill-pinning.yaml", "yaml-skill-synthesis.yaml", "yaml-skill-statecalc.yaml",
                                   "contrato-curation-pinning.md") if (base / n).is_file()]
        if not aguas_abajo:
            if errores_patron:
                print("RESULTADO: filePattern de Acceptance incoherente con el de Validation (HF-107).")
                return 1
            print("Aún no hay source-spec-curation.yaml ni insumos aguas abajo: nada que cruzar."
                  + (" filePattern Validation -> Acceptance coherente." if val and acc else ""))
            return 0
        print(f"Falta {base / 'source-spec-curation.yaml'}: es la fuente de las claves publicadas y hacen falta "
              f"para cruzar {', '.join(aguas_abajo)}.")
        return 2
    publicadas = {c.get("destino") for c in spec.get("campos_curados", []) if c.get("destino")}
    # HF-37 (AUD-C-08): el campo de advertencias también es una clave publicada de curatedRecordJson (D13).
    advertencias = (spec.get("parametros") or {}).get("campo_advertencias")
    if isinstance(advertencias, str) and advertencias.strip():
        publicadas.add(advertencias.strip())
    abiertas = {str(c.get("destino")) for c in spec.get("campos_abiertos", []) if c.get("destino")}
    tipos_salida = {c["destino"]: c.get("tipo_salida") for c in spec.get("campos_curados", []) if c.get("destino")}
    # HF-157: la bandera de la fuente es una clave publicada BOOLEAN (true en cada evento curado).
    bandera_cur = (spec.get("parametros") or {}).get("bandera_fuente")
    bandera_cur = bandera_cur.strip() if isinstance(bandera_cur, str) and bandera_cur.strip() else None
    if bandera_cur:
        publicadas.add(bandera_cur)
        tipos_salida[bandera_cur] = "booleano"
    contrato_vc = contrato_validation_curation(val, spec)   # HF-162
    avisos_164 = avisos_nombres_colombia(spec, publicadas)   # HF-164

    citas = []  # (archivo, clave)
    avisos_previos = []  # (archivo, clave) de entradas no confirmadas
    pin = cargar(base / "yaml-skill-pinning.yaml")
    if pin:
        mc = pin.get("modo_colombia") or {}
        if mc.get("aplica"):
            for k in mc.get("claves_obligatorias_en_evento_curado", []) or []:
                citas.append(("yaml-skill-pinning.yaml (obligatoria)", k))
            if mc.get("clave_opcional"):
                citas.append(("yaml-skill-pinning.yaml (opcional)", mc["clave_opcional"]))
        for a in ((pin.get("mapeo_identidad") or {}).get("atributos") or []):
            if confirmado(a.get("estado")) and campo_curado(a):
                citas.append(("yaml-skill-pinning.yaml", campo_curado(a)))
    syn = cargar(base / "yaml-skill-synthesis.yaml")
    sc = cargar(base / "yaml-skill-statecalc.yaml")
    avisos_forma = [("yaml-skill-synthesis.yaml", a) for a in (avisos_synthesis(syn) if syn else [])]
    avisos_forma += [("yaml-skill-statecalc.yaml", a) for a in (avisos_statecalc(sc) if sc else [])]
    # HF-154: forma de campos_a_generar (name, fieldType, handler) y fieldType frente al tipo_salida de Curation.
    errores_forma, avisos_154 = forma_gdd_synthesis(syn, tipos_salida, (advertencias or "").strip()) if syn else ([], [])
    # HF-159 (AUD-SYN3C-05): el fieldType del GDD generado (ART-061), que es lo que lee el motor, contra Curation.
    errores_gdd_tipo = fieldtype_gdd_generado(gdd_generado, tipos_salida, (advertencias or "").strip())
    avisos_forma += [("yaml-skill-synthesis.yaml", a) for a in avisos_154]
    # HF-74: field.X de un CALCULATED se cruza con los campos Foundation, no con las claves curadas.
    sin_foundation, avisos_foundation, refs = [], [], 0
    for archivo, ref, obligatoria, validos, alias in (refs_foundation_statecalc(sc) if sc else []):
        refs += 1
        if ref in validos:
            continue
        if ref in alias:
            avisos_foundation.append((archivo, ref, "es un alias: solo existe con aliasEnabled = true en el conf "
                                                    "(FoundationStateCalculator.scala:103-105) [PM]"))
        elif obligatoria:
            sin_foundation.append((archivo, ref))
        else:
            avisos_foundation.append((archivo, ref, "(entrada no confirmada) no es un campo Foundation del insumo"))
    for archivo, clave, obligatoria in (citas_synthesis(syn) if syn else []) + (citas_statecalc(sc) if sc else []):
        if clave in INYECTADOS:
            continue
        (citas if obligatoria else avisos_previos).append((archivo, clave))
    # HF-157: la bandera que usa State Calculation (where / bandera_fuente) es la que publica Curation, y el GDD de
    # Synthesis la incluye con fieldType Boolean (si State Calculation la usa, el cruce HF-132 ya exige que esté).
    errores_bandera, avisos_bandera = [], []
    for b, origen in (banderas_statecalc(sc) if sc else []):
        if bandera_cur and b != bandera_cur:
            errores_bandera.append((b, f"{origen} en yaml-skill-statecalc.yaml usa `{b}`, pero Curation publica la "
                                       f"bandera `{bandera_cur}` (parametros.bandera_fuente)"))
        elif not bandera_cur:
            errores_bandera.append((b, f"{origen} en yaml-skill-statecalc.yaml usa `{b}` y source-spec-curation.yaml no "
                                       "declara parametros.bandera_fuente: nadie la emite y el where deja la sección "
                                       "null siempre"))
    if bandera_cur and syn:
        en_gdd_syn = nombres_gdd_synthesis(syn) | gdd_compartido
        if bandera_cur not in en_gdd_syn:   # su fieldType (Boolean) lo cruza forma_gdd_synthesis (X FIELDTYPE)
            avisos_bandera.append(f"la bandera `{bandera_cur}` de Curation no está en el GDD de yaml-skill-synthesis.yaml "
                                  "(ni en --gdd-compartido): sin ella no llega al sintetizado (EventSynthesizer.scala:"
                                  "105-141). Agrégala como {name, \"fieldType\": \"Boolean\", \"handler\": \"LFP\"} "
                                  "(HF-157)")
    contrato = base / "contrato-curation-pinning.md"
    if contrato.is_file():
        for clave in claves_contrato(contrato.read_text(encoding="utf-8")):
            if clave not in INYECTADOS:  # HF-37: subscriber/subscriberRelation viven fuera de curatedRecordJson
                citas.append(("contrato-curation-pinning.md", clave))

    faltan, pendientes = [], []
    for archivo, clave in citas:
        if clave in publicadas:
            continue
        (pendientes if clave in abiertas else faltan).append((archivo, clave))

    print(f"Claves publicadas por Curation: {len(publicadas)} · citas revisadas: {len(citas)}"
          + (f" · referencias field.X: {refs}" if refs else ""))
    for archivo, aviso in avisos_forma:
        print(f"  ! AVISO      {archivo}: {aviso}")
    for aviso in avisos_164:
        print(f"  ! {aviso}")
    if contrato_vc and not contrato_vc[0]:
        print(f"  ! AVISO      contrato Validation -> Curation: {contrato_vc[1]} (HF-162; declara contrato_entrada para "
              "que el generador de Curation lo derive)")
    for archivo, ref, motivo in avisos_foundation:
        print(f"  ! AVISO      field.{ref} en {archivo}: {motivo}")
    for archivo, clave in avisos_previos:
        if clave not in publicadas:
            print(f"  ! AVISO      {clave!r} citada en {archivo} (entrada no confirmada): no está en campos_curados[].destino")
    for archivo, clave in pendientes:
        print(f"  ! PENDIENTE  {clave!r} citada en {archivo}: está en campos_abiertos (Curation aún no la publica)")
    for archivo, clave in faltan:
        detalle = (": el motor lee el DERIVED por `name` (FoundationFunctions.scala:24-35); vale null siempre"
                   if "DERIVED name" in archivo else "")
        print(f"  X NO EXISTE  {clave!r} citada en {archivo}: no está en campos_curados[].destino{detalle}")
    for archivo, ref in sin_foundation:
        print(f"  X NO ES CAMPO FOUNDATION  {ref!r} leída como field.{ref} en {archivo}: `field` es el registro Foundation "
              "(FoundationStateCalculator.scala:52-63), no el evento curado; declara el DERIVED "
              f"{ref!r} (si es una clave publicada) o usa un campo inyectado (pin, dataSource…). Sin él vale null")
    for clave, origen in fuera_gdd:
        print(f"  X NO ESTÁ EN EL GDD  {clave!r} ({origen} en yaml-skill-statecalc.yaml): State Calculation la lee del "
              "sintetizado, pero no está en el GDD de yaml-skill-synthesis.yaml (ni en --gdd-compartido). El motor solo "
              "copia al sintetizado los campos del GDD (EventSynthesizer.scala:105-141): llegaría con su defaultValue o "
              "null, sin error (HF-132)")
    for nombre in sin_decision:
        print(f"  X SIN DECISIÓN  {nombre!r} en campos_a_generar de yaml-skill-synthesis.yaml: su entrada de "
              "mapeo_campos_handler no es [C] y no cita la decisión registrada que la crea (decision_ref). Solo una "
              "clave [P] creada por una decisión registrada que otra etapa necesita entra al GDD (HF-135)")
    for marca, nombre, motivo in errores_forma:
        print(f"  {marca}  {nombre!r} en campos_a_generar de yaml-skill-synthesis.yaml: {motivo}")
    for nombre, motivo in errores_gdd_tipo:
        print(f"  X FIELDTYPE GDD  {nombre!r} en el GDD generado (ART-061): {motivo}")
    for aviso in avisos_bandera:
        print(f"  ! AVISO      {aviso}")
    for nombre, motivo in errores_bandera:
        print(f"  X BANDERA  {nombre!r}: {motivo} (HF-155, HF-157)")
    if error_version:
        print(f"  X VERSION GDD  {error_version} (HF-154)")
    if contrato_vc and contrato_vc[0]:
        print(f"  X CONTRATO V->C  {contrato_vc[1]} (HF-162)")
    if errores_patron:
        print("RESULTADO: filePattern de Acceptance incoherente con el de Validation (HF-107).")
        return 1
    if contrato_vc and contrato_vc[0]:
        print("RESULTADO: Curation no lee las claves que publica el evento validado de Validation (HF-162).")
        return 1
    if errores_bandera:
        print("RESULTADO: la bandera de fuente de State Calculation no coincide con la que publica Curation (HF-157).")
        return 1
    if errores_forma or error_version or errores_gdd_tipo:
        print("RESULTADO: entradas del GDD de Synthesis (insumo o generado) con handler o fieldType fuera del motor o "
              "distinto del tipo_salida de Curation, o GDD generado con fieldType sin version 1 (HF-154, HF-159).")
        return 1
    if fuera_gdd or sin_decision:
        print("RESULTADO: claves de State Calculation fuera del GDD de Synthesis (HF-132) o [P] sin decisión (HF-135).")
        return 1
    if sin_foundation and not faltan:
        print("RESULTADO: referencias field.X sin campo Foundation. Declarar el DERIVED en campos_a_generar.")
        return 1
    if faltan:
        print("RESULTADO: claves incoherentes. Corregir el insumo o marcar la cita como [A:mapeo-claves-curation-pinning].")
        return 1
    print("RESULTADO: claves coherentes" + (" (con pendientes)." if pendientes else "."))
    return 0


if __name__ == "__main__":
    sys.exit(main())
