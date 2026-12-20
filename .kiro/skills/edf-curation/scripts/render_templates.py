#!/usr/bin/env python3
"""Genera los artefactos de Curation (CUR-TPL-01..12) desde un source-spec. Solo genera: no compila nada.

Vigente desde la 1.7.0 del framework (2026-11-18). Es la traducción del generador Java de ``scripts/java``
(deprecado, ver ``scripts/DEPRECADOS.md``): con el mismo source-spec produce los mismos archivos byte a byte.
Agrega la transformación ``concatenacion``.

Uso (desde la raíz del skill):
    python scripts/render_templates.py \
        --spec assets/examples/sisben/source-spec.sisben.yaml \
        --out  assets/examples/sisben/generated

Pasos: valida el source-spec contra assets/schema/source-spec.schema.yaml, calcula los huecos declarados en
x-placeholders, rellena cada plantilla de assets/templates/, verifica que no quede ningún {{hueco}} sin
resolver y escribe:
  <out>/<ruta del repo destino>      código Scala y recursos de test (mismas rutas del fork)
  <out>/fragmentos/                  HOCON y domain dictionary a FUSIONAR (regla aditiva)
  <out>/expected/                    salida esperada del fixture (implementación de referencia)
  <out>/MANIFEST.json                qué plantilla generó qué archivo y adónde va en el fork
Con --write-expected DIR copia además la salida esperada a DIR (golden versionado). Sin red.
Con --solo-verificar hace todo el cálculo de la generación en memoria y no escribe nada (lo usa edf-analisis):
si pasa, la generación con --out también pasa.
ATENCIÓN: --out se borra y se vuelve a crear.

1.10.0: perfil de motor `motor.perfil: colombia-java17` (HF-160), catálogos reutilizados con tabla_existente y
--lookups-destino (HF-161), contrato Validation -> Curation derivado con contrato_entrada (HF-162), carpeta entrega/
con los bloques para el inner del ambiente (HF-163) y avisos de nombres comunes de Colombia (HF-164). Sin esas claves
la salida no cambia (salvo el aviso HF-164 en MANIFEST.json cuando un nombre no existe en Colombia).
1.10.1: cabecera real de los catálogos (`tabla_existente.cabecera_real`, `cabecera_de`, `nombre_pm`; HF-167); los
nombres de columna de la homologación se escriben como literal escapado (admiten espacios y '/').

Requiere Python 3.9+ con PyYAML y jsonschema. Salida: 0 bien; 1 spec inválida o error de generación;
2 error de uso.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import shutil
import sys
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Callable

import yaml

sys.path.insert(0, str(Path(__file__).resolve().parent))
import curation_reference as ref  # noqa: E402

SKILL_ROOT = Path(__file__).resolve().parent.parent
PERFILES_DIR = SKILL_ROOT / "assets" / "perfiles"
RAIZ_FRAMEWORK = SKILL_ROOT.parent.parent.parent
# HF-164: lista de nombres comunes de Colombia (una sola fuente para el analista, este generador y verificar-claves).
NOMBRES_COMUNES_YAML = SKILL_ROOT.parent / "edf-analisis" / "assets" / "nombres-comunes-colombia.yaml"
# HF-162: generador de Validation, para derivar las claves del evento validado.
GENERADOR_VALIDATION = SKILL_ROOT.parent / "edf-validation" / "scripts" / "render_templates.py"
PERFIL_GENERICO = "generico"
# Marca de sintético de la carpeta de lookups (AC-30): se copia del fixture a los lookups generados.
MARCA_LOOKUPS = "LEEME.md"
# Zona de asOfDate de la etapa anterior si la spec no la declara (D3; ADR-G4).
ZONA_ASOFDATE_POR_DEFECTO = "America/Bogota"
# Origen de zona_horaria_fechas si la spec no lo declara (ADR-G4).
ORIGEN_ZONA_POR_DEFECTO = "supuesto"
HUECO = re.compile(r"\{\{\s*([A-Za-z_][A-Za-z0-9_]*)\s*\}\}")
SCALA_TIPO = {"texto": "String", "entero": "Int", "largo": "Long", "decimal": "Double", "booleano": "Boolean"}
TIPO_SALIDA_SCALA = {"texto": "Texto", "entero": "Entero", "largo": "Largo", "decimal": "Decimal", "booleano": "Booleano"}
# AUD-C1: el fragmento del domain dictionary lleva por campo solo name y description (texto libre con el tipo de
# salida). dataType (versión 2) es un enum de oxygen-global que no está en la copia del motor: un valor inválido
# rompe la lectura de todo el diccionario, así que no se emite (el motor usa STRING por defecto). handler lo fija
# Synthesis (por defecto LFP). Ver C-CUR-06.
DD_DESCRIPCION = "Curation: tipo de salida {tipo}; dataType y handler los fija Synthesis"
DD_DESCRIPCION_ADVERTENCIAS = "Curation: lista de advertencias campo:MOTIVO, sin valores de dato (D13)"
DD_DESCRIPCION_BANDERA = "Curation: bandera de la fuente {Fuente}, booleano true en cada evento curado (HF-157)"
TRANSF_SCALA = {
    "texto": "Transformacion.Texto",
    "original": "Transformacion.Original",
    "nombre": "Transformacion.Nombre",
    "fecha_epoch": "Transformacion.FechaEpoch",
    "homologacion": "Transformacion.Homologacion",
    "documento": "Transformacion.Documento",
}
# Transformaciones que no leen un campo de entrada: no llevan origen.
SIN_ORIGEN = ("desde_archivo", "copia_de", "constante", "concatenacion")
# HF-39 (AUD-C-10): nombre de la skill que firma MANIFEST.json y las cabeceras de las plantillas.
SKILL_NAME = "edf-curation"
# HF-36 (AUD-C-06): marcas de supuesto con ID (mismo mecanismo que edf-validation 1.9.2, AUD-V-08).
ID_SUPUESTO = r"C-CUR-\d{2}|CUR-P[AT]\d{2}|F-\d{2}|D\d{1,2}"
MARCA_RE = re.compile(r"\bASSUMPTION:?[ \t]+(" + ID_SUPUESTO + r")\b")
# HF-15 en Curation: el pedido de confirmación de la misma línea se quita al resolver la marca.
PEDIDO_CONFIRMAR_RE = re.compile(r";\s*(?:confirmar|verificar)\b[^\n]*?(?=\.?\s*(?:\*/)?\s*$)", re.IGNORECASE)
# Huecos que pueden quedar vacíos: representan una lista vacía legítima dentro de un Set(...) de Scala (F-FW-13).
PUEDEN_QUEDAR_VACIOS = {"pendientes_scala", "niveles_no_almacenar_scala", "niveles_anular_scala", "omitir_si_nulas_scala",
                       # HF-157: sin parametros.bandera_fuente no se emite nada (la salida no cambia).
                       "bandera_fuente_put_scala",
                       # HF-159 (AUD-CUR3C-05): ídem para el assert de la bandera en el registro ilegible.
                       "bandera_fuente_assert_ilegible_scala"}


class RenderError(Exception):
    pass


# ---------------------------------------------------------------- utilidades
def q(s: Any) -> str:
    """Literal de cadena Scala/JSON entre comillas dobles."""
    return json.dumps("" if s is None else str(s), ensure_ascii=False)


def tq(s: str) -> str:
    """Literal Scala triple-comillas (para JSON y regex)."""
    if '"""' in s:
        raise RenderError("el texto contiene comillas triples")
    return f'"""{s}"""'


def compacto(obj: Any) -> str:
    """JSON compacto, mismo formato que Gson (serializeNulls, disableHtmlEscaping)."""
    return json.dumps(obj, ensure_ascii=False, separators=(",", ":"))


def leer_texto(ruta: Path) -> str:
    return ruta.read_text(encoding="utf-8").replace("\r\n", "\n").replace("\r", "\n")


def cargar_yaml(ruta: Path) -> Any:
    return yaml.safe_load(leer_texto(ruta))


def escribir(ruta: Path, texto: str) -> None:
    ruta.parent.mkdir(parents=True, exist_ok=True)
    ruta.write_text(texto, encoding="utf-8", newline="\n")


def nombre_archivo(ruta: str) -> str:
    """Último componente de la ruta (separadores / y \\)."""
    return re.split(r"[\\/]", ruta)[-1]


def stem(ruta: str) -> str:
    nombre = nombre_archivo(ruta)
    punto = nombre.rfind(".")
    return nombre[:punto] if punto > 0 else nombre


# ---------------------------------------------------------------- validación
def validar_spec(spec: Any, schema: dict[str, Any]) -> None:
    import jsonschema

    esquema = {k: v for k, v in schema.items() if k != "x-placeholders"}
    errores = []
    for e in jsonschema.Draft202012Validator(esquema).iter_errors(spec):
        ruta = "/".join(str(p) for p in e.absolute_path)
        errores.append((ruta, f"{ruta or '(raíz)'}: {e.message}"))
    if errores:
        errores.sort(key=lambda x: x[0])
        raise RenderError("source-spec inválido: " + "; ".join(m for _, m in errores[:10]))
    validar_coherencia(spec)


def validar_coherencia(spec: dict[str, Any]) -> None:
    """Reglas que el JSON Schema no expresa (CUR-RC05, CUR-TPL-03)."""
    cc = spec["campos_curados"]
    destinos = [m["destino"] for m in cc]
    duplicados = {d for d in destinos if destinos.count(d) > 1}
    if duplicados:
        raise RenderError(f"nombres publicados repetidos: {sorted(duplicados)}")
    if spec["parametros"]["campo_advertencias"] in destinos:
        raise RenderError("el campo de advertencias no puede ser también un campo curado")
    bandera = spec["parametros"].get("bandera_fuente")
    if bandera is not None and (bandera in destinos or bandera == spec["parametros"]["campo_advertencias"]):
        raise RenderError(f"parametros.bandera_fuente {bandera!r}: no puede ser un campo curado ni el campo de "
                          "advertencias (HF-157)")
    entradas = set(spec["campos_entrada"])
    vistos: set[str] = set()
    for m in cc:
        t = m["transformacion"]
        destino, origen, tipo = m["destino"], m.get("origen"), t["tipo"]
        if origen and origen not in entradas:
            raise RenderError(f"{destino}: origen {origen} no está en campos_entrada")
        if tipo in SIN_ORIGEN and origen:
            raise RenderError(f"{destino}: {tipo} no lleva origen")
        if tipo not in SIN_ORIGEN and not origen:
            raise RenderError(f"{destino}: falta origen")
        if tipo == "padding_izquierda" and "longitud" not in t:
            raise RenderError(f"{destino}: padding_izquierda requiere longitud")
        if tipo == "desde_archivo" and "atributo" not in t:
            raise RenderError(f"{destino}: desde_archivo requiere atributo")
        if tipo == "copia_de" and t.get("campo") not in vistos:
            raise RenderError(f"{destino}: copia_de debe referirse a un campo anterior")
        if tipo == "concatenacion":
            campos = t.get("campos")
            if not campos:
                raise RenderError(f"{destino}: concatenacion requiere campos")
            fuera = [c for c in campos if c not in vistos]
            if fuera:
                raise RenderError(f"{destino}: concatenacion debe referirse a campos anteriores: {fuera}")
        vistos.add(destino)
    abiertos = sorted({a["destino"] for a in spec.get("campos_abiertos") or []} & set(destinos))
    if abiertos:
        raise RenderError(f"campos abiertos no pueden generarse: {abiertos}")
    # F-FW-11: los campos de extension_subscriber_relation deben ser campos curados publicados.
    ext = spec.get("extension_subscriber_relation")
    if ext is not None:
        sin_publicar = sorted({c for c in ext.get("campos") or [] if c not in destinos})
        if sin_publicar:
            raise RenderError(f"extension_subscriber_relation: campos que no se publican: {sin_publicar}")
    # AUD-C4: las claves que se omiten si son nulas deben ser campos curados publicados.
    no_publicadas = sorted({c for c in spec["parametros"].get("omitir_si_nulas") or [] if c not in destinos})
    if no_publicadas:
        raise RenderError(f"parametros.omitir_si_nulas: campos que no se publican: {no_publicadas}")
    # HF-38 (AUD-C-09): un código con valor vacío o null en la tabla debe estar en pendientes.
    hom = spec["homologacion_tipo_documento"]
    pend = {str(x).upper() for x in hom.get("pendientes") or []}
    sin_pendiente = sorted(str(k) for k, v in hom["tabla"].items() if v in (None, "") and str(k).upper() not in pend)
    if sin_pendiente:
        raise RenderError(f"homologacion_tipo_documento.tabla: códigos sin valor que no están en pendientes: {sin_pendiente}")
    if not ref.tabla_homologacion(spec):
        raise RenderError("homologacion_tipo_documento.tabla: ningún código con valor Experian")
    # HF-161: una tabla reutilizada se consulta solo por un índice real. HF-167: cabecera real del CSV.
    for c in spec["catalogos"]:
        existente = c.get("tabla_existente")
        if existente and "+".join(c["claves"]) not in existente["indices"]:
            raise RenderError(f"{c['tabla']}: claves {c['claves']} no son un índice del registro real "
                              f"{existente['indices']} (HF-161)")
        errores_cabecera = check_cabecera_catalogo(spec, c)
        if errores_cabecera:
            raise RenderError("; ".join(errores_cabecera))
    # HF-36 (AUD-C-06): supuestos_resueltos sin IDs repetidos; C-CUR-02 se cierra con campos_curados[].estado.
    ids = [r["id"] for r in spec.get("supuestos_resueltos") or []]
    repetidos = sorted({i for i in ids if ids.count(i) > 1})
    if repetidos:
        raise RenderError(f"supuestos_resueltos: IDs repetidos: {repetidos}")
    if "C-CUR-02" in ids:
        raise RenderError("supuestos_resueltos: C-CUR-02 se resuelve con campos_curados[].estado: cerrado, no aquí")
    for codigo, campo in spec["codigos_error"].items():
        if campo not in entradas:
            raise RenderError(f"código {codigo}: campo {campo} no está en campos_entrada")
    zona_asof = zona_asofdate(spec)
    try:
        ref.zona(zona_asof)
    except ValueError:
        raise RenderError(f"parametros.zona_asofdate_etapa_anterior: zona inválida {zona_asof}") from None
    archivo = spec["archivo"]
    # AUD-C2: infoArchivo lee el grupo 1 (prefijo) y el grupo 2 (AAAAMM) de regex_derivacion.
    try:
        derivacion = re.compile(archivo["regex_derivacion"])
    except re.error as e:
        raise RenderError(f"archivo.regex_derivacion no compila: {e}") from None
    if derivacion.groups < 2:
        raise RenderError("archivo.regex_derivacion debe tener al menos 2 grupos: prefijo (1) y AAAAMM (2)")
    pat = re.compile(archivo["file_pattern"])
    for ej in archivo.get("ejemplos_sinteticos") or []:
        if not pat.fullmatch(ej):
            raise RenderError(f"filePattern no cubre el ejemplo {ej}")
    for ej in archivo.get("contraejemplos_sinteticos") or []:
        if pat.fullmatch(ej):
            raise RenderError(f"filePattern cubre el contraejemplo {ej}")


# ---------------------------------------------------------------- zona (ADR-G4, AC-CUR-10)
def zona_asofdate(spec: dict[str, Any]) -> str:
    """parametros.zona_asofdate_etapa_anterior, o America/Bogota (D3) si la spec no la declara."""
    return str(spec["parametros"].get("zona_asofdate_etapa_anterior", ZONA_ASOFDATE_POR_DEFECTO))


def origen_zona_fechas(spec: dict[str, Any]) -> str:
    """parametros.zona_horaria_fechas_origen (requisito | supuesto), o supuesto si la spec no lo declara."""
    return str(spec["parametros"].get("zona_horaria_fechas_origen", ORIGEN_ZONA_POR_DEFECTO))


def advertencias_zona(spec: dict[str, Any]) -> list[str]:
    """Advertencias para stderr y MANIFEST.json: hoy, la zona de fechas distinta de la de asOfDate (C-CUR-04)."""
    zona_fechas = str(spec["parametros"]["zona_horaria_fechas"])
    zona_asof = zona_asofdate(spec)
    if ref.zona_normalizada(zona_fechas) == ref.zona_normalizada(zona_asof):
        return []
    return [f"ADVERTENCIA: zona_horaria_fechas ({zona_fechas}) difiere de la zona de asOfDate de la etapa "
            f"anterior ({zona_asof}) (C-CUR-04)"]


# ---------------------------------------------------------------- fixture
def epoch_ms(texto: str, zona: str) -> int:
    """Fecha del fixture ("%Y-%m-%d %H:%M:%S", "%d/%m/%Y" o "%Y-%m-%d") a epoch ms en la zona dada."""
    for fmt in ("%Y-%m-%d %H:%M:%S", "%d/%m/%Y", "%Y-%m-%d"):
        try:
            dt = datetime.strptime(texto, fmt)
        except (ValueError, TypeError):
            continue
        return ref._epoch_ms(dt.replace(tzinfo=ref.zona(zona)))
    raise RenderError(f"fecha de fixture inválida: {texto}")


def fecha_recepcion(archivo: str) -> int:
    """receivedDate: marca AAAAMMDDhhmmss±hhmm del nombre del archivo, en epoch ms."""
    m = re.search(r"\.(\d{14})([+-]\d{4})", archivo)
    if not m:
        raise RenderError(f"nombre de fixture sin marca de tiempo: {archivo}")
    marca, off = m.group(1), m.group(2)
    try:
        signo = -1 if off[0] == "-" else 1
        tz = timezone(signo * timedelta(hours=int(off[1:3]), minutes=int(off[3:5])))
        dt = datetime(int(marca[0:4]), int(marca[4:6]), int(marca[6:8]), int(marca[8:10]), int(marca[10:12]),
                      int(marca[12:14]), tzinfo=tz)
    except ValueError:
        raise RenderError(f"marca de tiempo no reconocida: {marca}{off}") from None
    return ref._epoch_ms(dt)


def metadatos_archivo(spec: dict[str, Any], archivo: str) -> tuple[int, str]:
    """HF-40 (AUD-C-04): lineage.fileAsOfDate y fileTag como los emite la etapa anterior (FileMetadata de Validation).

    fileAsOfDate = último día del periodo AAAAMM (grupo 2 de archivo.regex_derivacion), 00:00 en la zona de la
    etapa anterior (zona_asofdate_etapa_anterior), en epoch ms; fileTag = archivo.tipo_por_prefijo del grupo 1.
    Si el nombre no coincide, 0 y "" (los valores de respaldo de Validation).
    """
    tipo, corte = ref.info_archivo(archivo, spec, zona_asofdate(spec))
    return (0 if corte is None else corte), (tipo or "")


def campo_asofdate(spec: dict[str, Any]) -> str:
    """HF-184: parametros.campo_asofdate_etapa_anterior, o FECHA_ACTUALIZACION_CNS si la spec no lo declara."""
    return str(spec["parametros"].get("campo_asofdate_etapa_anterior", "FECHA_ACTUALIZACION_CNS"))


def campo_tipo_documento(spec: dict[str, Any]) -> str:
    """HF-184: clave de entrada del tipo de documento (homologacion_tipo_documento.campo_origen)."""
    return str((spec.get("homologacion_tipo_documento") or {}).get("campo_origen") or "TIP_DOCUMENTO")


def campo_numero_documento(spec: dict[str, Any]) -> str:
    """HF-184: clave de entrada del número de documento (origen del campo curado con transformación documento)."""
    for m in spec.get("campos_curados") or []:
        if ((m.get("transformacion") or {}).get("tipo")) == "documento" and m.get("origen"):
            return str(m["origen"])
    return "NUM_DOCUMENTO"


def construir_eventos(spec: dict[str, Any], fixture: dict[str, Any]) -> list[dict[str, Any]]:
    """Eventos TaggedValidatedEvent sintéticos (forma de 2404, campos que usa Curation)."""
    fuente = spec["fuente"]
    eventos = []
    for e in fixture["eventos"]:
        registro = {**fixture["base_registro"], **(e.get("registro") or {})}
        cns = registro[campo_asofdate(spec)]
        recibido = fecha_recepcion(e["archivo"])
        corte, etiqueta = metadatos_archivo(spec, e["archivo"])
        eventos.append({
            "lineage": {
                "dataSource": fuente["datasource"],
                "receivedDate": recibido,
                "fileName": e["archivo"],
                "subscriber": fuente["subscriber"],
                "fileAsOfDate": corte,  # HF-40: antes receivedDate
                "datasetId": "ds-sintetico-0001",
                "recordHash": f"hash-{e['id']}",
            },
            "eventId": e["id"],
            "validatedRecordJson": compacto(registro),
            "payload": {"fixture": "SINTETICO"},
            "qualityScores": [{"name": "RQS", "score": 1.0}],
            "errorCodes": [
                {"errorCodeName": err["codigo"], "errorCodeValue": err["codigo"], "errorLevel": err["nivel"],
                 "messageKey": "", "errorType": "event"}
                for err in e.get("errores") or []
            ],
            "eventType": fuente["output_event_type"],
            # Guard-rails de Validation (D3): As-Of-Date = campo_asofdate_etapa_anterior en la zona de la etapa
            # anterior (parametros.zona_asofdate_etapa_anterior, por defecto America/Bogota; ADR-G4).
            "asOfDate": epoch_ms(cns, zona_asofdate(spec)),
            "subscriberRelation": registro[campo_numero_documento(spec)].strip(),
            "subscriber": fuente["subscriber"],
            "headerErrors": [],
            "footerErrors": [],
            "keys": "",
            "fileTag": etiqueta,  # HF-40: antes ""
            "_caso": e.get("caso"),
        })
    return eventos


def sin_meta(evento: dict[str, Any]) -> dict[str, Any]:
    return {k: v for k, v in evento.items() if not k.startswith("_")}


def origenes_no_almacenados(evento: dict[str, Any], spec: dict[str, Any]) -> set[str]:
    """HF-45: campos de entrada cuyo código de error tiene un nivel de parametros.niveles_no_almacenar (RF-CUR-10).

    Misma regla que ``curation_reference.curar``: un código sin campo o con nivel nulo no omite nada.
    """
    niveles = {str(n) for n in spec["parametros"].get("niveles_no_almacenar") or []}
    out = set()
    for e in evento.get("errorCodes") or []:
        campo = spec["codigos_error"].get(e.get("errorCodeValue")) if e else None
        if campo is not None and e.get("errorLevel") is not None and str(e["errorLevel"]) in niveles:
            out.add(campo)
    return out


def salida_esperada(spec: dict[str, Any], eventos: list[dict[str, Any]]) -> tuple[list[dict], dict]:
    """Eventos curados y resumen de la salida esperada del fixture."""
    curados, descartados = [], []
    for ev in eventos:
        r = ref.curar_evento(sin_meta(ev), spec)
        if r is None:
            descartados.append({"eventId": ev["eventId"], "fileName": ev["lineage"]["fileName"],
                                "motivo": "sin processor para lineage.fileName (CUR-AP02, descarte sin log)"})
        else:
            curados.append(r)
    campo_adv = spec["parametros"]["campo_advertencias"]
    advertencias, omitidas, omitidas_nulas, homologacion = {}, {}, {}, {}
    con_advertencias = 0
    for c in curados:
        rec = c["curatedRecordJson"]
        ident = str(c["eventId"])
        if rec.get(campo_adv):
            con_advertencias += 1
            advertencias[ident] = rec[campo_adv]
        entrada = next(e for e in eventos if e["eventId"] == c["eventId"])
        # HF-45 (AUD-C-14): una clave ausente sale por una de dos causas, que se informan aparte: el nivel de su
        # código de error (niveles_no_almacenar, RF-CUR-10) o su valor nulo (omitir_si_nulas, AUD-C4).
        no_almacenados = origenes_no_almacenados(entrada, spec)
        faltan = [m for m in spec["campos_curados"] if m["destino"] not in rec]
        por_severidad = [m["destino"] for m in faltan if (m.get("origen") or "") in no_almacenados]
        por_nulas = [m["destino"] for m in faltan if m["destino"] not in por_severidad]
        if por_severidad:
            omitidas[ident] = por_severidad
        if por_nulas:
            omitidas_nulas[ident] = por_nulas
        tip = json.loads(entrada["validatedRecordJson"]).get(campo_tipo_documento(spec))
        homologacion[ident] = [tip, rec.get("tipoDocumento")]
    resumen = {
        "sintetico": True,
        "eventos_entrada": len(eventos),
        "eventos_curados": len(curados),
        "eventos_descartados_por_motor": descartados,
        "eventos_con_advertencias": con_advertencias,
        "advertencias": advertencias,
        "claves_omitidas_por_severidad": omitidas,
        "claves_omitidas_por_nulas": omitidas_nulas,
        "homologacion_tipo_documento": homologacion,
    }
    return curados, resumen


# ---------------------------------------------------------------- huecos
def lista_scala(xs: list[Any]) -> str:
    return ", ".join(q(x) for x in xs)


def mapeo_scala(m: dict[str, Any], ultimo: bool) -> str:
    t = m["transformacion"]
    tipo = t["tipo"]
    if tipo in TRANSF_SCALA:
        tr = TRANSF_SCALA[tipo]
    elif tipo == "padding_izquierda":
        tr = f"Transformacion.PaddingIzquierda({int(t['longitud'])})"
    elif tipo == "desde_archivo":
        tr = f"Transformacion.DesdeArchivo({q(t['atributo'])})"
    elif tipo == "copia_de":
        tr = f"Transformacion.CopiaDe({q(t['campo'])})"
    elif tipo == "concatenacion":
        tr = f"Transformacion.Concatenacion(Seq({lista_scala(t['campos'])}), {q(t.get('separador', ' '))})"
    else:
        tr = "Transformacion.Constante(None)" if t.get("valor") is None else f"Transformacion.Constante(Some({q(t['valor'])}))"
    salida = "TipoSalida." + TIPO_SALIDA_SCALA[m["tipo_salida"]]
    cat = m.get("catalogo")
    cat_s = f"Some(Catalogo({q(cat['tabla'])}, {q(cat['columna'])}))" if cat else "None"
    estado = m.get("estado")
    # AC-35 (2026-10-21): toda marca ASSUMPTION lleva un ID de decisiones-y-abiertos.md; el supuesto de un
    # FieldMapping es el nombre publicado (C-CUR-02).
    if estado == "cerrado":
        marca = ""
    else:
        marca = "  // " + ("ASSUMPTION: C-CUR-02 (supuesto)" if estado == "supuesto" else str(estado))
    coma = "" if ultimo else ","
    return f"    FieldMapping({q(m['destino'])}, {q(m.get('origen'))}, {tr}, {salida}, {cat_s}){coma}{marca}"


def regla_scala(r: dict[str, Any]) -> str:
    pad = f"Some({int(r['padding'])})" if r.get("padding") else "None"
    return (f"ReglaDocumento(quitarCerosIzquierda = {str(r.get('quitar_ceros_izquierda')).lower()}, "
            f"soloDigitos = {str(r.get('solo_digitos')).lower()}, "
            f"conservarOriginal = {str(r.get('conservar_original')).lower()}, padding = {pad})")


def reglas_documento_scala(rd: dict[str, Any]) -> str:
    """Entradas de ReglasDocumento. Sin reglas por tipo (la misma regla para todos), un comentario: Map() vacío."""
    if not rd.get("por_tipo"):
        return "    // Sin reglas por tipo: todos los tipos usan ReglaDocumentoPorDefecto."
    return ",\n".join(f"    {q(k)} -> {regla_scala(v)}" for k, v in rd["por_tipo"].items())


def mapa_scala(d: dict[Any, Any], sangria: str = "", por_linea: bool = False) -> str:
    pares = [f"{q(k)} -> {q(v)}" for k, v in d.items()]
    return ",\n".join(sangria + p for p in pares) if por_linea else ", ".join(pares)


def supuestos(spec: dict[str, Any]) -> str:
    lineas = [f"//   - {m['destino']}: {m.get('estado')}" for m in spec["campos_curados"] if m.get("estado") != "cerrado"]
    lineas += [
        f"//   - paquete compartido: {spec['paquetes'].get('compartido_estado', 'cerrado')} (CUR-PT01)",
        f"//   - reglas de documento: {spec['reglas_documento'].get('estado', 'cerrado')} (RF-CUR-08)",
        f"//   - outputEventType: {spec['fuente'].get('output_event_type_estado', 'cerrado')} (CUR-PA04)",
        f"//   - convención de nombre de archivo: {spec['archivo'].get('estado', 'cerrado')} (D8)",
    ]
    return "\n".join(lineas)


def abiertos(spec: dict[str, Any]) -> str:
    items = spec.get("campos_abiertos") or []
    if not items:
        return "  // Sin campos abiertos."
    cab = "  // Campos pedidos por la frontera que NO se generan hasta cerrar la decisión:"
    return "\n".join([cab] + [f"  //   - {a['destino']}: {a['motivo']}" for a in items])


ENRIQUECIMIENTO_SIN_VALORES = {"businessLineCode", "typeOfData"}  # IN-06 / CUR-PT06


def parte_manual_comentario(spec: dict[str, Any]) -> str:
    """Comentario final del processor: lo que queda manual según la spec (no un texto fijo)."""
    abiertos = {a["destino"] for a in spec.get("campos_abiertos") or []}
    lineas = []
    if abiertos & ENRIQUECIMIENTO_SIN_VALORES:
        lineas += ["  // TODO(manual) IN-06 / CUR-PT06: Business Line Code (catálogo de terceras fuentes) y Type of Data",
                   "  //   (catálogo 170) sin valores. Agregarlos en source-spec cuando se cierren; no inventarlos aquí."]
    for m in spec["campos_curados"]:
        t = m["transformacion"]
        if t["tipo"] == "concatenacion":
            lineas.append(f"  // {m['destino']}: concatenacion de {', '.join(t['campos'])} con separador "
                          f"{q(t.get('separador', ' '))}; se genera desde el source-spec (no es parte manual).")
    if "nombreCompleto" in abiertos:
        lineas.append("  // TODO(manual) CUR-PA01 / P2: nombre completo bloqueado hasta confirmar el orden de concatenación.")
    return "\n".join(lineas) if lineas else "  // Sin parte manual: todos los campos de la spec se generan."


def pruebas_pendientes_comentario(spec: dict[str, Any]) -> str:
    """Pruebas que el generador no puede escribir, según la spec."""
    abiertos = {a["destino"] for a in spec.get("campos_abiertos") or []}
    if abiertos & ENRIQUECIMIENTO_SIN_VALORES:
        return "\n".join([
            "  // TODO(manual): casos de enriquecimiento (IN-06) y de la derivación del tipo de archivo cuando",
            "  // se cierren CUR-PT06 y CUR-PA03. El payload se conserva: probarlo con un TaggedValidatedEvent",
            "  // real del framework (enrichEventWithPayload devuelve event.payload)."])
    return "\n".join([
        "  // En el fork: probar que el payload se conserva con un TaggedValidatedEvent real del framework",
        "  // (enrichEventWithPayload devuelve event.payload); el núcleo ya está cubierto por los casos de arriba."])


def lookups_hocon(spec: dict[str, Any], sangria: str = "    ") -> str:
    """Entradas de oxygen.lookups[] de los catálogos que Curation registra (HF-161: no los reutilizados). Con un perfil
    de rama llevan el processor de lookups de la rama (HF-160)."""
    processor = (((cargar_perfil(perfil_motor(spec)) or {}).get("config") or {}).get("lookups") or {}).get("processor")
    bloques = []
    for c in catalogos_a_registrar(spec):
        bloques.append("\n".join([
            "    {",
            *([f"      processor = {q(processor)}"] if processor else []),
            f"      tableName = {q(c['tabla'])}",
            f"      file = ${{oxygen.application.paths.lookupHome}}{q('/' + str(c['archivo']))}",
            f"      delimiter = {q(c['delimitador'])}",
            "      keys = [",
            f"        {{ index = {q('+'.join(str(x) for x in c['claves']))} }}",
            "      ]",
            "    }",
        ]))
    if not bloques:
        raise RenderError("ningún catálogo con registrar_en_curation = true")
    texto = ",\n".join(bloques)
    return texto if sangria == "    " else "\n".join(l[4:] for l in texto.split("\n"))


def domain_dictionary(spec: dict[str, Any]) -> str:
    """Entradas de fields[] en formato del motor (DomainDictionaryV2): name + description (AUD-C1, C-CUR-06)."""
    filas = [{"name": m["destino"], "description": DD_DESCRIPCION.format(tipo=m["tipo_salida"])}
             for m in spec["campos_curados"]]
    if ref.bandera_fuente(spec):   # HF-157
        filas.append({"name": ref.bandera_fuente(spec),
                      "description": DD_DESCRIPCION_BANDERA.format(Fuente=spec["fuente"]["Fuente"])})
    filas.append({"name": spec["parametros"]["campo_advertencias"], "description": DD_DESCRIPCION_ADVERTENCIAS})
    return ",\n".join("    " + json.dumps(f, ensure_ascii=False) for f in filas)


def nombres_comunes() -> dict[str, Any]:
    """HF-164: edf-analisis/assets/nombres-comunes-colombia.yaml (compartidos, nombres_no_colombia y prefijos)."""
    if not NOMBRES_COMUNES_YAML.is_file():
        raise RenderError(f"falta la lista de nombres comunes de Colombia: {NOMBRES_COMUNES_YAML}")
    return yaml.safe_load(leer_texto(NOMBRES_COMUNES_YAML)) or {}


def compartidos_colombia() -> set[str]:
    return {n for grupo in (nombres_comunes().get("compartidos") or {}).values() for n in grupo}


# HF-119 (AUD-C-14) y HF-164: prefijos de nombres que ya usa el domain dictionary compartido de Colombia (lista
# conocida, no exhaustiva). Synthesis indexa el dictionary por `name` (DomainDictionaryInternal.scala:47): una entrada
# con el mismo nombre pisa sin error la de otra fuente. HF-164: sale de nombres-comunes-colombia.yaml; `currentParty`
# ya no está (no existe en Colombia: allí es counterparty*).
NOMBRES_COMUNES_COLOMBIA = tuple((yaml.safe_load(NOMBRES_COMUNES_YAML.read_text(encoding="utf-8")) or {})
                                 .get("prefijos_compartidos") or ()) if NOMBRES_COMUNES_YAML.is_file() else (
    "standardizedId", "counterparty", "subscriberBlock")


def nombres_dictionary(spec: dict[str, Any]) -> list[str]:
    """Nombres de las entradas de fields[] del fragmento CUR-TPL-08, en su orden."""
    bandera = [ref.bandera_fuente(spec)] if ref.bandera_fuente(spec) else []   # HF-157
    return [m["destino"] for m in spec["campos_curados"]] + bandera + [spec["parametros"]["campo_advertencias"]]


def leer_nombres_dictionary(ruta: Path) -> set[str]:
    """`name` de fields[] de un domain dictionary JSON, o un nombre por línea (# comenta)."""
    texto = ruta.read_text(encoding="utf-8")
    if ruta.suffix.lower() == ".json":
        datos = json.loads(texto)
        return {f["name"] for f in (datos.get("fields") or []) if isinstance(f, dict) and f.get("name")}
    return {l.strip() for l in texto.splitlines() if l.strip() and not l.lstrip().startswith("#")}


def avisos_dictionary(spec: dict[str, Any], existentes: set[str] | None = None) -> list[str]:
    """HF-119: nombres del fragmento que ya pueden existir en el dictionary compartido. Con `existentes` (el dictionary
    del fork), los que coinciden; sin él, los de NOMBRES_COMUNES_COLOMBIA y, siempre, la bandera de fuente
    (parametros.bandera_fuente, HF-157): es un nombre común del ambiente compartido (State Calculation filtra por ella y
    el foundation compartido puede declararla), así que entra en la advertencia aunque no tenga un prefijo conocido
    (HF-159, AUD-CUR3C-03). En los dos casos: antes de fusionar se busca el nombre y, si ya existe, se conserva la
    entrada existente y no se agrega la del fragmento."""
    nombres = nombres_dictionary(spec)
    if existentes is not None:
        chocan = [n for n in nombres if n in existentes]
        origen = "existen en el domain dictionary compartido indicado"
    else:
        bandera = ref.bandera_fuente(spec)
        exactos = compartidos_colombia() if NOMBRES_COMUNES_YAML.is_file() else set()
        chocan = [n for n in nombres if n.startswith(NOMBRES_COMUNES_COLOMBIA) or n == bandera or n in exactos]
        extra = (f"; {bandera} es la bandera de fuente (HF-157), nombre común del ambiente compartido (HF-159)"
                 if bandera else "")
        origen = (f"son nombres comunes del domain dictionary de Colombia (prefijos {', '.join(NOMBRES_COMUNES_COLOMBIA)}"
                  f"{extra}; lista conocida, no exhaustiva: pase --dictionary-compartido para cruzar el real)")
    if not chocan:
        return []
    return [f"ADVERTENCIA HF-119: {', '.join(chocan)} {origen}. Synthesis indexa por name "
            "(DomainDictionaryInternal.scala:47): una entrada repetida pisa sin error la de otra fuente. Antes de "
            "fusionar el fragmento, busque cada nombre en el dictionary del fork y, si ya existe, conserve la entrada "
            "existente (no agregue la del fragmento)"]


def avisos_nombres_colombia(spec: dict[str, Any]) -> list[str]:
    """HF-164: un nombre publicado que no existe en los diccionarios de Colombia y tiene un equivalente compartido
    (currentPartyType -> counterpartyIdType, subscriberBlockReason -> blockReason...). Con
    nombres_comunes.desviaciones (cita de la spec) queda como NOTA; sin ella, ADVERTENCIA. En los dos casos la
    diferencia se escala al PO: el generador no cambia el nombre que pide la spec."""
    if not NOMBRES_COMUNES_YAML.is_file():
        return []
    no_colombia = nombres_comunes().get("nombres_no_colombia") or {}
    desviaciones = {d["nombre"]: d["cita"] for d in (spec.get("nombres_comunes") or {}).get("desviaciones") or []}
    out = []
    for n in nombres_dictionary(spec):
        if n not in no_colombia:
            continue
        eq = no_colombia[n]
        if n in desviaciones:
            out.append(f"NOTA HF-164: {n} no existe en los diccionarios de Colombia (compartido: {eq['usar']}; "
                       f"{eq['nota']}); desviación declarada: {desviaciones[n]}. Escalar al PO")
        else:
            out.append(f"ADVERTENCIA HF-164: {n} no existe en los diccionarios de Colombia; el nombre compartido es "
                       f"{eq['usar']} ({eq['nota']}). Si la spec exige {n}, decláralo en nombres_comunes.desviaciones "
                       "con la cita y escálalo al PO; si no, usa el nombre compartido")
    return out


# ---------------------------------------------------------------- perfil de motor (HF-160)
def perfil_motor(spec: dict[str, Any]) -> str:
    return str((spec.get("motor") or {}).get("perfil") or PERFIL_GENERICO)


def cargar_perfil(nombre: str) -> dict[str, Any] | None:
    if nombre == PERFIL_GENERICO:
        return None
    ruta = PERFILES_DIR / f"{nombre}.yaml"
    if not ruta.is_file():
        raise RenderError(f"motor.perfil {nombre!r}: falta {ruta.name} en assets/perfiles")
    return yaml.safe_load(leer_texto(ruta))


def spec_efectivo(spec: dict[str, Any]) -> dict[str, Any]:
    """Con motor.prefijo_clases / motor.paquete las clases y los nombres de archivo usan el prefijo propio (p. ej.
    SisbenIv / sisbeniv) para convivir con la implementación existente de la rama. Sin ellos, la misma spec."""
    motor = spec.get("motor") or {}
    if not motor.get("paquete") and not motor.get("prefijo_clases"):
        return spec
    fuente = dict(spec["fuente"])
    fuente["Fuente"] = motor.get("prefijo_clases") or fuente["Fuente"]
    fuente["fuente"] = motor.get("paquete") or fuente["fuente"]
    return {**spec, "fuente": fuente}


def paquete_processor(spec: dict[str, Any]) -> str:
    return spec["paquetes"].get("processor") or f"{spec['paquetes']['fuente']}.processor"


def raiz_processor(spec: dict[str, Any]) -> str:
    r = spec["rutas_destino"]
    return r.get("raiz_processor") or f"{r['raiz_fuente']}processor/"


def catalogos_a_registrar(spec: dict[str, Any]) -> list[dict[str, Any]]:
    """HF-161: catálogos que Curation registra (registrar_en_curation sin tabla_existente)."""
    return [c for c in spec["catalogos"] if c.get("registrar_en_curation") and not c.get("tabla_existente")]


def validar_motor(spec: dict[str, Any]) -> None:
    """HF-160: con un perfil de rama, paquetes y clases propios en la convención de la rama, rutas coherentes con los
    paquetes y declaración de las utilidades compartidas de la rama."""
    motor = spec.get("motor")
    if not motor:
        return
    perfil = perfil_motor(spec)
    if perfil == PERFIL_GENERICO:
        if motor.get("event_type_constante") or motor.get("utilidades_compartidas"):
            raise RenderError("motor: event_type_constante y utilidades_compartidas solo aplican con un perfil de rama")
        return
    datos = cargar_perfil(perfil) or {}
    errores = []
    for clave in ("paquete", "prefijo_clases"):
        if not motor.get(clave):
            errores.append(f"motor.{clave} es obligatorio con el perfil {perfil} (paquete y clases propios, HF-160)")
    if errores:
        raise RenderError("; ".join(errores))
    seg = motor["paquete"]
    paquetes = {"paquete del processor": paquete_processor(spec), "paquetes.fuente": spec["paquetes"]["fuente"],
                "paquetes.compartido": spec["paquetes"]["compartido"]}
    prefijos = {"paquete del processor": datos["paquete_processor_prefijo"],
                "paquetes.fuente": datos["paquete_eventos_prefijo"]}
    for nombre, paquete in paquetes.items():
        if seg not in paquete.split("."):
            errores.append(f"{nombre} {paquete} no está en el paquete propio {seg} (choque de FQCN con la rama, HF-160)")
        if paquete in (datos.get("paquetes_de_la_rama_prohibidos") or []):
            errores.append(f"{nombre} {paquete} ya existe en la rama {perfil} (HF-160)")
        if nombre in prefijos and not paquete.startswith(prefijos[nombre] + "."):
            errores.append(f"{nombre} {paquete}: la convención de la rama lo pone bajo {prefijos[nombre]} (HF-160)")
    rutas = {"raiz_processor": (raiz_processor(spec), paquete_processor(spec)),
             "raiz_fuente": (spec["rutas_destino"]["raiz_fuente"], spec["paquetes"]["fuente"]),
             "raiz_compartido": (spec["rutas_destino"]["raiz_compartido"], spec["paquetes"]["compartido"])}
    for nombre, (ruta, paquete) in rutas.items():
        esperada = "src/main/scala/" + paquete.replace(".", "/") + "/"
        if ruta != esperada:
            errores.append(f"rutas_destino.{nombre} {ruta} no corresponde al paquete {paquete} ({esperada})")
    if not spec["processor"]["nombre_clase"].startswith(motor["prefijo_clases"]):
        errores.append(f"processor.nombre_clase {spec['processor']['nombre_clase']} debe empezar por "
                       f"motor.prefijo_clases {motor['prefijo_clases']} (HF-160)")
    usadas = {m["transformacion"]["tipo"] for m in spec["campos_curados"]} & set(datos.get("utilidades_compartidas") or {})
    declaradas = {u["transformacion"]: u for u in motor.get("utilidades_compartidas") or []}
    for tr in sorted(usadas - set(declaradas)):
        errores.append(f"motor.utilidades_compartidas: la spec usa la transformación {tr} y la rama ya la resuelve con "
                       f"{datos['utilidades_compartidas'][tr]}; declara si se reutiliza (decision) y por qué (motivo) "
                       "(HF-160)")
    for tr, u in declaradas.items():
        if u["decision"] == "reutilizar":
            errores.append(f"motor.utilidades_compartidas {tr}: reutilizar la utilidad de la rama no lo genera 1.10.0; "
                           "queda como parte manual (no_reutilizar con el motivo, o implementación a mano) (HF-160)")
    if errores:
        raise RenderError("; ".join(errores))


def _modulo_validation():
    import importlib.util

    if not GENERADOR_VALIDATION.is_file():
        raise RenderError(f"contrato_entrada: falta el generador de edf-validation ({GENERADOR_VALIDATION})")
    spec_mod = importlib.util.spec_from_file_location("edf_validation_render_hf162", GENERADOR_VALIDATION)
    mod = importlib.util.module_from_spec(spec_mod)
    spec_mod.loader.exec_module(mod)
    return mod


def _modulo_estandar_colombia(rv):
    """HF-176: carga render_estandar_colombia.py de edf-validation con SU render_templates (no el de Curation)."""
    import importlib.util

    ruta = GENERADOR_VALIDATION.parent / "render_estandar_colombia.py"
    if not ruta.is_file():
        raise RenderError(f"contrato_entrada: falta {ruta} (estilo estandar-colombia, HF-176)")
    previo = sys.modules.get("render_templates")
    sys.modules["render_templates"] = rv
    try:
        spec_mod = importlib.util.spec_from_file_location("edf_validation_estandar_hf176", ruta)
        mod = importlib.util.module_from_spec(spec_mod)
        spec_mod.loader.exec_module(mod)
    finally:
        if previo is None:
            sys.modules.pop("render_templates", None)
        else:
            sys.modules["render_templates"] = previo
    return mod


def contrato_entrada(spec: dict[str, Any], spec_path: Path, fixture: dict[str, Any] | None = None) -> str | None:
    """HF-162: claves del evento validado DERIVADAS del generador de Validation. Devuelve la fuente con que se resuelve
    C-CUR-07, o None sin contrato_entrada. Falla si campos_entrada, el fixture o los códigos no coinciden."""
    c = spec.get("contrato_entrada")
    if not c:
        return None
    ruta = (spec_path.parent / c["source_spec"]).resolve()
    if not ruta.is_file():
        raise RenderError(f"contrato_entrada.source_spec: no existe {c['source_spec']} (relativo al source-spec)")
    rv = _modulo_validation()
    vspec = rv.load_spec(ruta)
    errores_v = rv.verify_spec(vspec)
    if errores_v:
        raise RenderError("contrato_entrada: el source-spec de Validation no pasa su verificación: "
                          + "; ".join(errores_v[:5]))
    claves = rv.claves_evento_validado(vspec)
    errores = []
    if list(spec["campos_entrada"]) != claves:
        faltan = [k for k in claves if k not in spec["campos_entrada"]]
        sobran = [k for k in spec["campos_entrada"] if k not in claves]
        errores.append(f"campos_entrada no son las claves que publica el evento validado de edf-validation (faltan "
                       f"{faltan}, sobran {sobran}{', otro orden' if not faltan and not sobran else ''}) (HF-162)")
    if (vspec.get("motor") or {}).get("estilo") == "estandar-colombia":
        # HF-176: Validation con el estándar de Colombia emite <PREFIJO>VB<campo><error>, no los códigos del spec.
        codigos_v = {f["codigo"] for f in _modulo_estandar_colombia(rv).plan_codigos(vspec)["filas"]}
    else:
        codigos_v = set(rv.all_codes(vspec))
    ajenos = sorted(k for k in spec["codigos_error"] if k not in codigos_v)
    if ajenos:
        errores.append(f"codigos_error que Validation no emite: {ajenos} (HF-162)")
    if fixture is not None:
        base = set((fixture.get("base_registro") or {}).keys())
        if base != set(claves):
            errores.append(f"fixture base_registro: claves distintas del evento validado (faltan "
                           f"{sorted(set(claves) - base)}, sobran {sorted(base - set(claves))}) (HF-162)")
    if errores:
        raise RenderError("; ".join(errores))
    return f"contrato derivado de edf-validation, {nombre_archivo(c['source_spec'])}, {len(claves)} claves, HF-162"


def verificar_lookups_destino(spec: dict[str, Any], texto: str) -> list[str]:
    """HF-161: cruza los catálogos que Curation registra o reutiliza contra el archivo de lookups del ambiente."""
    sys.path.insert(0, str(RAIZ_FRAMEWORK / "tools"))
    import hocon_textual as ht  # noqa: E402 - módulo compartido del framework

    try:
        registrados = ht.lookups_registrados(texto)
    except ht.ErrorEdicion as exc:
        return [f"--lookups-destino: {exc}"]
    errores = []
    for c in spec["catalogos"]:
        if not c.get("registrar_en_curation") and not c.get("tabla_existente"):
            continue
        definiciones = registrados.get(c["tabla"])
        existente = c.get("tabla_existente")
        if existente:
            if not definiciones:
                errores.append(f"{c['tabla']}: declarada tabla_existente pero no está en el archivo de lookups (HF-161)")
                continue
            indices = {i for d in definiciones for i in d}
            for i in list(existente["indices"]) + ["+".join(c["claves"])]:
                if i not in indices:
                    errores.append(f"{c['tabla']}: el índice {i!r} no está en el registro real {sorted(indices)} (HF-161)")
        elif definiciones:
            errores.append(f"{c['tabla']}: ya está registrada en el destino con índices {definiciones[0]}; declárala "
                           "tabla_existente (HF-54, HF-161)")
    return errores


def campos_to_map(spec: dict[str, Any]) -> str:
    """Cuerpo de toJavaMap: nulos como null (C-CUR-05) salvo las claves de omitir_si_nulas, que se omiten (AUD-C4)."""
    nulas = set(ref.omitir_si_nulas(spec))
    lineas = []
    for m in spec["campos_curados"]:
        d = m["destino"]
        if d in nulas:
            lineas.append(f"    if (!omitidos({q(d)})) {d}.foreach(v => m.put({q(d)}, v.asInstanceOf[AnyRef]))"
                          "  // AUD-C4: clave de identidad, ausente si es nula")
        else:
            lineas.append(f"    if (!omitidos({q(d)})) m.put({q(d)}, {d}.map(_.asInstanceOf[AnyRef]).orNull)")
    return "\n".join(lineas)


def bandera_assert_ilegible_scala(spec: dict[str, Any]) -> str:
    """HF-159 (AUD-CUR3C-05): assert del Spec de la fuente: el registro ilegible (el vacío de último recurso) también
    publica la bandera con true; vacío si no se declara (el hueco va al inicio de la línea que cierra el test, así la
    salida sin bandera no cambia)."""
    b = ref.bandera_fuente(spec)
    if not b:
        return ""
    return (f"    assert(record.toJavaMap.get({q(b)}) == java.lang.Boolean.TRUE)  // HF-157/HF-159: la bandera también en "
            "el registro ilegible\n")


def bandera_put_scala(spec: dict[str, Any]) -> str:
    """HF-157: línea de toJavaMap que publica la bandera de la fuente con true; vacío si no se declara (el hueco va al
    inicio de la línea de las advertencias, así la salida sin bandera no cambia)."""
    b = ref.bandera_fuente(spec)
    if not b:
        return ""
    return (f"    m.put({q(b)}, java.lang.Boolean.TRUE)  // HF-157: bandera de la fuente, true en cada evento curado "
            "(State Calculation filtra por ella con where, HF-155)\n")


# ---------------------------------------------------------------- subscriberRelation (F-FW-11, D14)
def relacion_override_scala(spec: dict[str, Any]) -> str:
    """Miembros del processor para subscriberRelation; sin la extensión en la spec, solo el no-op recordarCurado."""
    ext = spec.get("extension_subscriber_relation")
    if ext is None:
        return "\n".join([
            "  // subscriberRelation no se sobrescribe: se copia del evento aceptado (D3).",
            f"  private def recordarCurado(event: TaggedValidatedEvent, record: {spec['fuente']['Fuente']}CuratedRecord): Unit = ()",
        ])
    clase = spec["processor"]["nombre_clase"]
    registro = f"{spec['fuente']['Fuente']}CuratedRecord"
    componentes = str(ext["separador"]).join(str(c) for c in ext["campos"])
    return "\n".join([
        "  /**",
        "   * HF-35 (AUD-C-05): Curator.curateEvent llama a curateEvent y después a subscriberRelation con el mismo",
        "   * evento, en el mismo hilo. Se recuerda el último registro curado por hilo para no curar dos veces.",
        "   */",
        f"  @transient private lazy val ultimoCurado = new ThreadLocal[(TaggedValidatedEvent, {registro})]",
        "",
        f"  private def recordarCurado(event: TaggedValidatedEvent, record: {registro}): Unit =",
        "    ultimoCurado.set((event, record))",
        "",
        "  /**",
        f"   * subscriberRelation = {componentes} (extension_subscriber_relation). Usa el registro que ya curó",
        "   * curateEvent (o, si no es el mismo evento, el mismo núcleo); si falta algún componente conserva el del",
        "   * evento aceptado y el registro curado lleva subscriberRelation:COMPONENTE_FALTANTE (AUD-C3).",
        "   * Nunca lanza: los errorCodes nulos se descartan como en curateEvent y todo va dentro del try (HF-35).",
        "   * D14 (AUD-C8): firma del gancho verificada en la copia del motor (CurationProcessor.subscriberRelation(event): String;",
        "   * Curator la invoca por evento). Falta compilar contra el JAR (F-01).",
        "   */",
        "  override def subscriberRelation(event: TaggedValidatedEvent): String = {",
        "    val copiado = Option(event).map(_.subscriberRelation).orNull",
        "    try {",
        "      val previo = Option(ultimoCurado.get).collect { case (ev, record) if ev eq event => record }",
        "      ultimoCurado.remove()",
        "      previo match {",
        f"        case Some(record) => {clase}.relacionDesde(record, copiado)",
        "        case None =>",
        "          val errores = Option(event.errorCodes).map(_.toSeq).getOrElse(Seq.empty)",
        "            .flatMap(Option(_)).map(e => (e.errorCodeValue, e.errorLevel))",
        "          val fileName = Option(event.lineage).map(_.fileName).orNull",
        f"          {clase}.relacion(event.validatedRecordJson, fileName, errores, homologacion, copiado)",
        "      }",
        "    } catch { case NonFatal(_) => copiado }  // SILENCIO-INTENCIONAL D14: se conserva el aceptado",
        "  }",
    ])


def relacion_helper_scala(spec: dict[str, Any]) -> str:
    """Núcleo puro en el objeto del processor: se prueba sin Spark."""
    ext = spec.get("extension_subscriber_relation")
    if ext is None:
        return "\n".join([
            "  // subscriberRelation: sin extension_subscriber_relation en la spec (D3).",
            "  private def advertenciaRelacion(valores: Map[String, Option[Any]]): Option[String] = None",
        ])
    registro = f"{spec['fuente']['Fuente']}CuratedRecord"
    return "\n".join([
        "  /** Campos curados que forman subscriberRelation y su separador (extension_subscriber_relation, D14). */",
        f"  private val CamposRelacion: Seq[String] = Seq({lista_scala(ext['campos'])})",
        f"  private val SeparadorRelacion: String = {q(ext['separador'])}",
        "",
        "  /** AUD-C3: si falta algún componente, subscriberRelation conserva el aceptado y el registro lo advierte. */",
        "  private def advertenciaRelacion(valores: Map[String, Option[Any]]): Option[String] =",
        "    if (CamposRelacion.forall(c => valores.getOrElse(c, None).exists(_.toString.trim.nonEmpty))) None",
        "    else Some(\"subscriberRelation:\" + Motivos.ComponenteFaltante)",
        "",
        "  /**",
        "   * subscriberRelation desde un registro ya curado (HF-35: sin volver a curar); si falta algún campo, el del",
        "   * evento aceptado (`copiado`). Nunca lanza. No se devuelve \"\" (AUD-C3): el doesMatch base de Pinning une",
        "   * registros con igual subscriber y subscriberRelation, y un valor vacío uniría personas distintas.",
        "   */",
        f"  def relacionDesde(record: {registro}, copiado: String): String =",
        "    try {",
        "      val m = record.toJavaMap",
        "      val partes = CamposRelacion.map(c => Option(m.get(c)).map(_.toString.trim).filter(_.nonEmpty))",
        "      if (partes.forall(_.isDefined)) partes.flatten.mkString(SeparadorRelacion) else copiado",
        "    } catch { case NonFatal(_) => copiado }  // SILENCIO-INTENCIONAL D14: se conserva el aceptado",
        "",
        "  /** subscriberRelation curando el registro (curar nunca lanza); lo usan las pruebas y el gancho sin caché. */",
        "  def relacion(json: String, fileName: String, errores: Seq[(String, String)], homologacion: Map[String, String],",
        "               copiado: String): String =",
        "    relacionDesde(curar(json, fileName, errores, homologacion), copiado)",
    ])


def _errores_scala(ev: dict[str, Any]) -> str:
    return ", ".join(f"({q(e['errorCodeValue'])}, {q(e['errorLevel'])})" for e in ev.get("errorCodes") or [])


def casos_relacion_scala(spec: dict[str, Any], eventos: list[dict], curados: list[dict]) -> str:
    """Pruebas de subscriberRelation sobre el fixture; el esperado sale de ref.subscriber_relation."""
    if spec.get("extension_subscriber_relation") is None:
        return "  // Sin extension_subscriber_relation: subscriberRelation se copia del evento aceptado."
    clase = spec["processor"]["nombre_clase"]
    fuente = spec["fuente"]["Fuente"]
    adv = spec["parametros"]["campo_advertencias"]
    falta = f"subscriberRelation:{ref.COMPONENTE_FALTANTE}"
    por_id = {c["eventId"]: c for c in curados}
    lineas = ['  test("subscriberRelation: campos curados unidos; si falta alguno, el del evento aceptado y una advertencia") {']
    for ev in eventos:
        c = por_id.get(ev["eventId"])
        if c is None:
            continue
        esperado = ref.subscriber_relation(c["curatedRecordJson"], spec, "COPIADO")
        args = (f"{tq(ev['validatedRecordJson'])}, {q(ev['lineage']['fileName'])}, Seq({_errores_scala(ev)}), "
                f"{fuente}CurationSpec.Homologacion")
        lineas.append(f"    assert({clase}.relacion({args}, \"COPIADO\") == {q(esperado)})  // {ev['eventId']}")
        advierte = "true" if falta in c["curatedRecordJson"][adv] else "false"
        lineas.append(f"    assert({clase}.curar({args}).{adv}.contains({q(falta)}) == {advierte})  // {ev['eventId']}")
    lineas.append("  }")
    lineas.append("")
    lineas.append(caso_relacion_componente_faltante(spec, eventos, curados))
    return "\n".join(lineas)


def caso_relacion_componente_faltante(spec: dict[str, Any], eventos: list[dict], curados: list[dict]) -> str:
    """HF-48 (AUD-C-17): caso sintético FIJO del camino de respaldo de subscriberRelation (componente faltante).

    Con registros aceptados es inalcanzable desde el fixture (Validation rechaza tipos y números que dejarían un
    componente nulo), así que no se inyecta en el fixture: se toma el primer evento curado sin errores, se vacía
    el campo de entrada de un componente y se exige el aceptado ("COPIADO") y la advertencia COMPONENTE_FALTANTE.
    El esperado se comprueba con la referencia antes de escribirlo.
    """
    ext = spec["extension_subscriber_relation"]
    clase = spec["processor"]["nombre_clase"]
    fuente = spec["fuente"]["Fuente"]
    adv = spec["parametros"]["campo_advertencias"]
    falta = f"subscriberRelation:{ref.COMPONENTE_FALTANTE}"
    curados_id = {c["eventId"] for c in curados}
    por_destino = {m["destino"]: m for m in spec["campos_curados"]}

    def origen_de(campo: str, vistos: frozenset = frozenset()) -> str:
        """Campo de entrada del componente; sigue copia_de (p. ej. standardizedIdType ← tipoDocumento)."""
        m = por_destino.get(campo)
        if m is None or campo in vistos:
            return ""
        if m.get("origen"):
            return m["origen"]
        t = m["transformacion"]
        return origen_de(t["campo"], vistos | {campo}) if t["tipo"] == "copia_de" else ""

    for ev in eventos:
        if ev["eventId"] not in curados_id or ev.get("errorCodes"):
            continue
        for campo in ext.get("campos") or []:
            origen = origen_de(campo)
            datos = json.loads(ev["validatedRecordJson"])
            if not origen or origen not in datos:
                continue
            datos[origen] = ""
            texto = json.dumps(datos, ensure_ascii=False, separators=(",", ":"))
            archivo = ev["lineage"]["fileName"]
            curado = ref.curar(texto, archivo, [], spec)
            if ref.subscriber_relation(curado, spec, "COPIADO") != "COPIADO" or falta not in curado[adv]:
                continue
            args = f"{tq(texto)}, {q(archivo)}, Nil, {fuente}CurationSpec.Homologacion"
            return "\n".join([
                f'  test("subscriberRelation: componente faltante ({campo} vacío) devuelve el aceptado y advierte '
                f'(caso sintético fijo, HF-48)") {{',
                f"    // Sintético: {ev['eventId']} con {origen} vacío. No está en el fixture: con registros aceptados no ocurre.",
                f'    assert({clase}.relacion({args}, "COPIADO") == "COPIADO")',
                f"    assert({clase}.curar({args}).{adv}.contains({q(falta)}))",
                "  }",
            ])
    return ("  // HF-48: no se pudo construir el caso sintético de componente faltante (ningún evento curado sin errores "
            "con el campo de entrada de un componente); el camino de respaldo solo lo prueba curation_reference.py.")


def casos_scala(eventos: list[dict[str, Any]], curados: list[dict[str, Any]]) -> str:
    por_id = {c["eventId"]: c for c in curados}
    bloques = []
    for ev in eventos:
        c = por_id.get(ev["eventId"])
        if c is None:
            continue  # descartado por el motor: se documenta en el resumen, no aplica al núcleo
        bloques.append("\n".join([
            f"  test({q(str(ev['eventId']) + ': ' + str(ev.get('_caso')))}) {{",
            f"    val esperado = {tq(compacto(c['curatedRecordJson']))}",
            f"    assert(curarJson({tq(ev['validatedRecordJson'])}, {q(ev['lineage']['fileName'])}, "
            f"Seq({_errores_scala(ev)})) == esperado)",
            "  }",
        ]))
    return "\n\n".join(bloques)


# AUD-C5: valores JSON no textuales que el lector debe convertir igual que la referencia (Gson).
# HF-34: valores con espacios en los bordes; crudo los conserva y get los recorta.
JSON_CRUDO = '{"a": " 0001000000101", "b": "   ", "c": null}'
JSON_LECTOR = ('{" a ": true, "b": [1, "x", 1.50, null], "c": {"k": 1.5e3, "t": "q\\"z"}, "d": null, '
               '"e": 2.0, "f": 0.10000000000000001, "g": 100, "h": false, "i": -0.0}')


def literal_scala(v: Any, tipo: str | None = None) -> str:
    """Literal Scala de un valor de la referencia (texto, booleano, entero, largo o decimal)."""
    if isinstance(v, bool):
        return "true" if v else "false"
    if isinstance(v, int):
        return f"{v}L" if tipo == "largo" else str(v)
    if isinstance(v, float):
        return repr(v)
    return q(v)


def resultado_scala(r: tuple[Any, str | None], tipo: str | None = None) -> str:
    valor, motivo = r
    if motivo is not None:
        return f"Resultado.advertir({q(motivo)})"
    return "Resultado.nulo" if valor is None else f"Resultado.ok({literal_scala(valor, tipo)})"


def _opcion_scala(v: str | None) -> str:
    return "None" if v is None else f"Some({q(v)})"


def casos_lector_scala(spec: dict[str, Any]) -> str:
    """Pruebas del lector de validatedRecordJson; el esperado sale de la referencia (AUD-C5)."""
    fuente = spec["fuente"]["Fuente"]
    esperado = ref._parse_registro(JSON_LECTOR)
    lineas = ['  test("lector: booleanos, números y JSON anidado como Gson (AUD-C5)") {',
              f"    val r = {fuente}AcceptedRecord.parse({tq(JSON_LECTOR)}).toOption.get"]
    for clave in ("A", "B", "C", "D", "E", "F", "G", "H", "I"):
        v = esperado.get(clave)
        v = None if v is None else (v.strip() or None)
        lineas.append(f"    assert(r.get({q(clave)}) == {_opcion_scala(v)})")
    lineas.append("  }")
    # HF-34 (AUD-C-01): crudo conserva los espacios (lo usa `original`); get los recorta.
    crudo = ref._parse_registro(JSON_CRUDO)
    lineas += ['', '  test("lector: crudo conserva el valor sin recortar; get lo recorta (HF-34)") {',
               f"    val r = {fuente}AcceptedRecord.parse({tq(JSON_CRUDO)}).toOption.get"]
    for clave in ("A", "B", "C"):
        lineas.append(f"    assert(r.crudo({q(clave)}) == {_opcion_scala(crudo.get(clave))})")
        v = crudo.get(clave)
        lineas.append(f"    assert(r.get({q(clave)}) == {_opcion_scala(None if v is None else (v.strip() or None))})")
    lineas.append("  }")
    return "\n".join(lineas)


def casos_transformaciones_scala() -> str:
    """Pruebas de Capa A cuyo esperado sale de la referencia Python (AUD-C5): mismo resultado en las dos."""
    lineas = ['  test("acciones: mismo resultado que la implementación de referencia (AUD-C5)") {']
    for valor in (" José-María ", "Pruebañez", "123", "   "):
        for enie in (False, True):
            lineas.append(f"    assert(Transformaciones.nombre({_opcion_scala(valor)}, conservarEnie = "
                          f"{str(enie).lower()}) == {resultado_scala(ref.nombre(valor, enie))})")
    for valor, n in (("5", 2), ("A1", 2), ("123", 2), ("5001", 5)):
        lineas.append(f"    assert(Transformaciones.paddingIzquierda({_opcion_scala(valor)}, {n}) == "
                      f"{resultado_scala(ref.padding_izquierda(valor, n))})")
    defecto = {"quitar_ceros_izquierda": True, "solo_digitos": False, "conservar_original": False, "padding": None}
    for regla, valor in ((defecto, " 000 9990001 "), ({**defecto, "solo_digitos": True}, "PE0999A0003"),
                         ({**defecto, "padding": 5}, "42"), (defecto, "000")):
        lineas.append(f"    assert(Transformaciones.documento({_opcion_scala(valor)}, {regla_scala(regla)}) == "
                      f"{resultado_scala(ref.documento(valor, regla))})")
    # HF-34 (AUD-C-01): original conserva el valor tal cual (HU SISBEN §5.3: " 0001000000101").
    for valor in (" 0001000000101", " 3 ", None):
        lineas.append(f"    assert(Transformaciones.original({_opcion_scala(valor)}) == {resultado_scala(ref.original(valor))})")
    partes = ["ANA", None, "PRUEBA", " "]
    lineas.append(f"    assert(Transformaciones.concatenar(Seq({', '.join(_opcion_scala(p) for p in partes)}), \" \") == "
                  f"{resultado_scala(ref.concatenar(partes, ' '))})")
    for valor, tipo in (("12", "entero"), ("X1", "entero"), (str(2**31), "entero"), (str(2**31), "largo"),
                        ("1.5", "decimal"), ("1,5", "decimal"), ("TRUE", "booleano"), ("si", "booleano"),
                        (" 7 ", "texto")):
        lineas.append(f"    assert(Transformaciones.convertir({_opcion_scala(valor)}, TipoSalida.{TIPO_SALIDA_SCALA[tipo]}) == "
                      f"{resultado_scala(ref.convertir(valor, tipo), tipo)})")
    lineas.append("  }")
    return "\n".join(lineas)


def huecos(spec: dict[str, Any], fixture: dict[str, Any], eventos: list[dict],
           curados: list[dict]) -> dict[str, Callable[[], Any]]:
    """Valor (perezoso) de cada hueco declarado en x-placeholders."""
    f, p, a = spec["fuente"], spec["parametros"], spec["archivo"]
    hom, rd, cc = spec["homologacion_tipo_documento"], spec["reglas_documento"], spec["campos_curados"]
    paquetes, processor, rutas = spec["paquetes"], spec["processor"], spec["rutas_destino"]
    adv = p["campo_advertencias"]
    return {
        "version_skill": lambda: spec["meta"]["version_skill"],
        "Fuente": lambda: f["Fuente"],
        "fuente": lambda: f["fuente"],
        "output_event_type": lambda: str(f["output_event_type"]),
        "paquete_fuente": lambda: paquetes["fuente"],
        "paquete_compartido": lambda: paquetes["compartido"],
        "processor_clase": lambda: processor["nombre_clase"],
        "processor_fqcn": lambda: f"{paquete_processor(spec)}.{processor['nombre_clase']}",
        "paquete_processor": lambda: paquete_processor(spec),
        **contexto_motor(spec),
        "file_pattern_hocon": lambda: a["file_pattern"].replace("\\", "\\\\").replace('"', '\\"'),
        "regex_derivacion_scala": lambda: a["regex_derivacion"],
        "tipo_por_prefijo_scala": lambda: mapa_scala(a["tipo_por_prefijo"]),
        "archivo_base": lambda: a["ejemplos_sinteticos"][0],
        "zona_fechas": lambda: p["zona_horaria_fechas"],
        "formatos_fecha_scala": lambda: lista_scala(p["formatos_fecha"]),
        "hora_opcional": lambda: str(bool(p.get("hora_opcional"))).lower(),
        "conservar_enie": lambda: str(p["conservar_enie"]).lower(),
        "niveles_no_almacenar_scala": lambda: lista_scala(p["niveles_no_almacenar"]),
        "niveles_anular_scala": lambda: lista_scala(p["niveles_anular"]),
        "campo_advertencias": lambda: adv,
        "campos_entrada_scala": lambda: lista_scala(spec["campos_entrada"]),
        "codigos_error_scala": lambda: mapa_scala(spec["codigos_error"], "    ", por_linea=True),
        "tabla_homologacion": lambda: hom["catalogo"]["tabla"],
        # HF-167: los nombres reales llevan espacios y '/' ("code/text", "type id homologated"): literal escapado.
        "columna_clave_homologacion": lambda: q(hom["catalogo"]["columna_clave"])[1:-1],
        "columna_valor_homologacion": lambda: q(hom["catalogo"]["columna_valor"])[1:-1],
        # HF-38: los códigos sin valor (pendientes) no entran a la tabla embebida ni se consultan en el lookup.
        "homologacion_scala": lambda: mapa_scala(ref.tabla_homologacion(spec)),
        "claves_homologacion_scala": lambda: lista_scala(list(ref.tabla_homologacion(spec).keys())),
        "pendientes_scala": lambda: lista_scala(hom["pendientes"]),
        "campo_tipo_documento": lambda: rd["campo_tipo"],
        "regla_documento_defecto_scala": lambda: regla_scala(rd["por_defecto"]),
        "reglas_documento_scala": lambda: reglas_documento_scala(rd),
        "mapeos_scala": lambda: "\n".join(mapeo_scala(m, i == len(cc) - 1) for i, m in enumerate(cc)),
        "claves_publicadas_scala": lambda: lista_scala([m["destino"] for m in cc]
                                                       + ([ref.bandera_fuente(spec)] if ref.bandera_fuente(spec) else [])
                                                       + [adv]),
        "bandera_fuente_put_scala": lambda: bandera_put_scala(spec),
        "bandera_fuente_assert_ilegible_scala": lambda: bandera_assert_ilegible_scala(spec),
        "campos_record_scala": lambda: ",\n".join(f"  {m['destino']}: Option[{SCALA_TIPO[m['tipo_salida']]}]" for m in cc),
        "campos_to_map_scala": lambda: campos_to_map(spec),
        "omitir_si_nulas_scala": lambda: lista_scala(ref.omitir_si_nulas(spec)),
        "casos_lector_scala": lambda: casos_lector_scala(spec),
        "casos_transformaciones_scala": casos_transformaciones_scala,
        "campos_from_map_scala": lambda: ",\n".join(
            f"      {m['destino']} = valores.get({q(m['destino'])}).flatten.collect {{ case v: {SCALA_TIPO[m['tipo_salida']]} => v }}"
            for m in cc),
        "campos_abiertos_comentario": lambda: abiertos(spec),
        "supuestos_comentario": lambda: supuestos(spec),
        "lookups_hocon_entradas": lambda: lookups_hocon(spec),
        "domain_dictionary_entradas": lambda: domain_dictionary(spec),
        "eventos_jsonl": lambda: "\n".join(compacto(sin_meta(e)) for e in eventos),
        "casos_spec_scala": lambda: casos_scala(eventos, curados),
        "evento_base_json_scala": lambda: tq(compacto(fixture["base_registro"])),
        "subscriber_relation_override_scala": lambda: relacion_override_scala(spec),
        "subscriber_relation_helper_scala": lambda: relacion_helper_scala(spec),
        "casos_relacion_scala": lambda: casos_relacion_scala(spec, eventos, curados),
        "parte_manual_comentario": lambda: parte_manual_comentario(spec),
        "pruebas_pendientes_comentario": lambda: pruebas_pendientes_comentario(spec),
        "ruta_hocon": lambda: rutas["hocon"],
        "ruta_lookups_conf": lambda: rutas["lookups_conf"],
        "ruta_domain_dictionary": lambda: rutas["domain_dictionary"],
    }


IMPORTS_GENERICOS = (
    "com.experian.edf.oxygen.curation.engines.CurationProcessor",
    "com.experian.edf.oxygen.domain.TaggedValidatedEvent",
    "com.experian.edf.oxygen.domain.internal.{CuratedEvent, Payload}",
    "com.experian.edf.oxygen.domain.processors.CurationProcessorContext",
    "com.experian.edf.oxygen.lookup.OxygenLookup",
)


def contexto_motor(spec: dict[str, Any]) -> dict[str, Callable[[], Any]]:
    """HF-160: huecos que dependen del motor destino. Sin perfil, el texto de siempre."""
    marca = ("  // outputEventType: @deprecated en CurationProcessor pero el motor lo usa. ASSUMPTION CUR-PA04; confirmar "
             "el valor inferido.")
    evento = str(spec["fuente"]["output_event_type"])
    datos = cargar_perfil(perfil_motor(spec))
    if datos is None:
        return {"bloque_imports_framework": lambda: "\n".join(f"import {i}" for i in IMPORTS_GENERICOS),
                "import_curated_event": lambda: "com.experian.edf.oxygen.domain.internal.CuratedEvent",
                "output_event_type_scala": lambda: f"{marca}\n  override val outputEventType: Int = {evento}"}
    motor = spec["motor"]
    imports = [datos["import_curation_processor"], "com.experian.edf.oxygen.domain.TaggedValidatedEvent",
               datos["import_curated_event"], datos["import_payload"], datos["import_processor_context"],
               "com.experian.edf.oxygen.lookup.OxygenLookup"]
    constante = motor.get("event_type_constante")
    if constante:
        imports.append(datos["event_type_objeto"])
        objeto = datos["event_type_objeto"].rsplit(".", 1)[-1]
        linea = (f"{marca}\n  // HF-160 (perfil {datos['perfil']}): la constante de la rama {objeto}.EVENT_TYPE.{constante} "
                 f"(= {evento}, fuente.output_event_type).\n  override val outputEventType: Int = {objeto}.EVENT_TYPE.{constante}")
    else:
        linea = f"{marca}\n  override val outputEventType: Int = {evento}"
    miembros = datos.get("sobrescribir_miembros") or []
    if miembros:   # HF-170 (AUD-C5-03): compila aunque la rama los declare abstractos
        bloques = []
        if "readAcceptedEvent" in miembros:
            imports.append(datos["import_validated_event"])
            vev = datos["import_validated_event"].rsplit(".", 1)[-1]
            bloques.append(
                f"  // HF-170 (perfil {datos['perfil']}): el motor no lo llama (la lectura va por curateEvent); se\n"
                f"  // sobrescribe para compilar aunque la rama lo declare abstracto, como el processor existente.\n"
                f"  override def readAcceptedEvent(acceptedRecord: String): {vev} =\n"
                f"    throw new UnsupportedOperationException(s\"${{getClass.getName}}: readAcceptedEvent no se usa; "
                f"la lectura va por curateEvent\")")
        if "curationService" in miembros:
            bloques.append(
                f"  // HF-170 (perfil {datos['perfil']}): sin servicio de curation propio (misma forma que el processor\n"
                f"  // existente de la rama; sin tipo para no depender del FQCN del servicio).\n"
                f"  override val curationService = (None: Option[Null]).orNull")
        linea = linea + "\n\n" + "\n\n".join(bloques)
    orden = sorted(imports, key=lambda s: s.replace("{", " "))
    return {"bloque_imports_framework": lambda: "\n".join(f"import {i}" for i in orden),
            "import_curated_event": lambda: datos["import_curated_event"],
            "output_event_type_scala": lambda: linea}


def plan(spec: dict[str, Any]) -> list[tuple[str, str, str]]:
    """(id, plantilla, ruta de salida relativa a --out). Orden de curation_template.config."""
    r, F, fuente = spec["rutas_destino"], spec["fuente"]["Fuente"], spec["fuente"]["fuente"]
    clase = spec["processor"]["nombre_clase"]
    plan_ = [
        ("CUR-TPL-01", "FieldMapping.scala.tpl", f"{r['raiz_compartido']}FieldMapping.scala"),
        ("CUR-TPL-02", "Transformations.scala.tpl", f"{r['raiz_compartido']}Transformaciones.scala"),
        ("CUR-TPL-10", "TransformationsSpec.scala.tpl", f"{r['raiz_tests_compartido']}TransformacionesSpec.scala"),
        ("CUR-TPL-03", "CurationSpec.scala.tpl", f"{r['raiz_fuente']}config/{F}CurationSpec.scala"),
        ("CUR-TPL-04", "CuratedEvent.scala.tpl", f"{r['raiz_fuente']}{F}CuratedEvent.scala"),
        ("CUR-TPL-05", "AcceptedEventReader.scala.tpl", f"{r['raiz_fuente']}{F}AcceptedRecord.scala"),
        ("CUR-TPL-08", "domain-dictionary.json.tpl", f"fragmentos/{stem(r['domain_dictionary'])}.{fuente}.json"),
        ("CUR-TPL-12", "accepted-events.json.tpl", f"{r['test_resources']}accepted-events.json"),
        ("CUR-TPL-06", "CurationProcessor.scala.tpl", f"{raiz_processor(spec)}{clase}.scala"),
        ("CUR-TPL-11", "SourceProcessorSpec.scala.tpl", f"{r['raiz_tests']}{clase}Spec.scala"),
        ("CUR-TPL-07", "curation-block.conf.tpl", f"fragmentos/{stem(r['hocon'])}.{fuente}.conf"),
        ("CUR-TPL-09", "lookups.conf.tpl", f"fragmentos/{stem(r['lookups_conf'])}.{fuente}.conf"),
    ]
    # HF-161: si todas las tablas se reutilizan del ambiente, no hay fragmento de lookups.
    return [x for x in plan_ if x[0] != "CUR-TPL-09" or catalogos_a_registrar(spec)]


def resolver_supuestos(texto: str, resueltos: dict[str, str]) -> tuple[str, set[str]]:
    """HF-36 (AUD-C-06): `ASSUMPTION <ID>` → `RESUELTO <ID> (<fuente>)` para los IDs de supuestos_resueltos.

    Mismo mecanismo que edf-validation (AUD-V-08). En la línea resuelta se quita el pedido «; confirmar …» o
    «; verificar …» (HF-15), salvo que en ella quede otra marca ASSUMPTION abierta.
    """
    usados: set[str] = set()

    def repl(m: re.Match) -> str:
        ident = m.group(1)
        if ident not in resueltos:
            return m.group(0)
        usados.add(ident)
        return f"RESUELTO {ident} ({resueltos[ident]})"

    lineas = []
    for linea in texto.split("\n"):
        nueva = MARCA_RE.sub(repl, linea)
        if nueva != linea and "ASSUMPTION" not in nueva:
            nueva = PEDIDO_CONFIRMAR_RE.sub("", nueva)
        lineas.append(nueva)
    return "\n".join(lineas), usados


def rellenar(texto: str, valores: dict[str, Callable[[], Any]], declarados: set[str], nombre: str) -> str:
    usados = sorted(set(HUECO.findall(texto)))
    sin_declarar = sorted(set(usados) - declarados)
    if sin_declarar:
        raise RenderError(f"{nombre}: huecos no declarados en x-placeholders: {sin_declarar}")
    sin_valor = sorted(set(usados) - set(valores))
    if sin_valor:
        raise RenderError(f"{nombre}: huecos sin cálculo en el renderer: {sin_valor}")
    cache = {k: str(valores[k]()) for k in usados}
    vacios = [k for k, v in cache.items() if v.strip() == "" and k not in PUEDEN_QUEDAR_VACIOS]
    if vacios:
        raise RenderError(f"{nombre}: huecos con valor vacío: {vacios}")
    salida = HUECO.sub(lambda m: cache[m.group(1)], texto)
    if "{{" in salida and HUECO.search(salida):
        raise RenderError(f"{nombre}: quedaron huecos sin resolver")
    return salida


def catalogos_de_curation(spec: dict[str, Any]) -> list[dict[str, Any]]:
    """HF-116 (AUD-C-11): catálogos cuyo CSV sintético exige y copia Curation. Uno con `uso_curation: solo_validation`
    o `registrar_en_curation: false` lo consulta Validation y Curation no lo carga: no se exige ni se copia. La tabla
    de homologación siempre entra (su CSV se genera desde el spec)."""
    tabla_hom = spec["homologacion_tipo_documento"]["catalogo"]["tabla"]
    return [c for c in spec["catalogos"]
            if c["tabla"] == tabla_hom or (c.get("uso_curation") != "solo_validation" and c.get("registrar_en_curation"))]


def columnas_consultadas(spec: dict[str, Any], tabla: str) -> list[str]:
    """HF-167: columnas de `tabla` que consulta el código generado (claves, homologación y catálogo de campos)."""
    cat = next((c for c in spec["catalogos"] if c["tabla"] == tabla), None)
    usadas = [str(x) for x in (cat or {}).get("claves") or []]
    hom = spec["homologacion_tipo_documento"]["catalogo"]
    if hom.get("tabla") == tabla:
        usadas += [hom["columna_clave"], hom["columna_valor"]]
    for m in spec.get("campos_curados") or []:
        if (m.get("catalogo") or {}).get("tabla") == tabla and m["catalogo"].get("columna"):
            usadas.append(m["catalogo"]["columna"])
    return list(dict.fromkeys(usadas))


def check_cabecera_catalogo(spec: dict[str, Any], c: dict[str, Any]) -> list[str]:
    """HF-167: `columnas` es la cabecera literal del CSV real (tabla_existente.cabecera_real o cabecera_de de una
    tabla nueva que copia la forma de otra) y toda columna consultada existe en ella."""
    existente, copia = c.get("tabla_existente"), c.get("cabecera_de")
    errores = []
    if existente and (copia or c.get("nombre_pm")):
        errores.append(f"{c['tabla']}: tabla_existente es incompatible con cabecera_de y nombre_pm (son de una tabla "
                       "nueva) (HF-167)")
    if existente and c.get("contenido_para_ambiente"):
        errores.append(f"{c['tabla']}: tabla_existente es incompatible con contenido_para_ambiente (HF-172)")
    errores += check_filas_catalogo(spec, c)
    for cabecera, origen in (((existente or {}).get("cabecera_real"), "tabla_existente.cabecera_real"),
                             ((copia or {}).get("cabecera_real"), f"cabecera_de {(copia or {}).get('tabla')}")):
        if not cabecera:
            continue
        if list(c["columnas"]) != list(cabecera):
            errores.append(f"{c['tabla']}: `columnas` {list(c['columnas'])} no es la cabecera real {list(cabecera)} "
                           f"({origen}). Usa las columnas reales, en su orden, y declara la desviación si la spec dice "
                           "otras (HF-167)")
        faltan = [x for x in columnas_consultadas(spec, c["tabla"]) if x not in cabecera]
        if faltan:
            errores.append(f"{c['tabla']}: el código consulta columnas que no existen en el CSV real {faltan}; "
                           f"cabecera real {list(cabecera)} (HF-167)")
    return errores


def check_filas_catalogo(spec: dict[str, Any], c: dict[str, Any]) -> list[str]:
    """HF-172: `filas` en el orden de `columnas`; en el catálogo de homologación, iguales a la tabla del spec."""
    filas = c.get("filas")
    if filas is None:
        return []
    errores = [f"{c['tabla']}: fila {i + 1} con {len(f)} celdas; columnas {len(c['columnas'])} (HF-172)"
               for i, f in enumerate(filas) if len(f) != len(c["columnas"])]
    hom = spec["homologacion_tipo_documento"]
    if errores or c["tabla"] != hom["catalogo"]["tabla"]:
        return errores
    ic = c["columnas"].index(hom["catalogo"]["columna_clave"])
    iv = c["columnas"].index(hom["catalogo"]["columna_valor"])
    tabla = {str(k): ("" if v is None else str(v)) for k, v in hom["tabla"].items()}
    vistas = {}
    for f in filas:
        vistas[f[ic]] = f[iv]
    if vistas != tabla:
        dif = sorted(k for k in set(vistas) | set(tabla) if vistas.get(k) != tabla.get(k))
        errores.append(f"{c['tabla']}: `filas` no coincide con homologacion_tipo_documento.tabla en las claves {dif} "
                       "(HF-172)")
    return errores


def catalogos_nombre_pm(spec: dict[str, Any]) -> list[dict[str, Any]]:
    """HF-167: tablas nuevas con nombre provisional [PM] (lo fija el dueño de los catálogos)."""
    return [{"tabla": c["tabla"], "archivo": c["archivo"], "cabecera_de": (c.get("cabecera_de") or {}).get("tabla"),
             "estado": "[PM] nombre provisional"} for c in spec["catalogos"] if c.get("nombre_pm")]


def csv_homologacion(spec: dict[str, Any]) -> str:
    hom = spec["homologacion_tipo_documento"]
    cat = next(c for c in spec["catalogos"] if c["tabla"] == hom["catalogo"]["tabla"])
    sep = cat["delimitador"]
    desc = hom.get("descripciones") or {}
    filas = [sep.join(str(c) for c in cat["columnas"])]
    if cat.get("filas") is not None:   # HF-172: filas completas declaradas (las mismas de Validation)
        return "\n".join(filas + [sep.join(f) for f in cat["filas"]]) + "\n"
    clave, valor = hom["catalogo"]["columna_clave"], hom["catalogo"]["columna_valor"]
    otras = [c for c in cat["columnas"] if c not in (clave, valor)]

    def fila(k: Any, v: Any) -> str:
        # HF-38 (AUD-C-09): un código pendiente declarado sin valor sale con la columna de valor vacía. HF-161: las
        # columnas van en el orden del catálogo (las reales de una tabla reutilizada); la descripción, en la primera
        # columna que no es clave ni valor.
        celdas = {clave: str(k), valor: "" if v is None else str(v)}
        if otras:
            celdas[otras[0]] = str(desc[k]) if k in desc else ""
        return sep.join(celdas.get(c, "") for c in cat["columnas"])

    filas += [fila(k, v) for k, v in hom["tabla"].items()]
    return "\n".join(filas) + "\n"


# ---------------------------------------------------------------- principal
def sha256(archivo: Path) -> str:
    return hashlib.sha256(archivo.read_bytes()).hexdigest()


def preparar(spec_path: Path, templates: Path, schema_path: Path) -> dict[str, Any]:
    """Valida y calcula todo en memoria (plantillas rellenas, salida esperada, lookups); no escribe nada."""
    spec = cargar_yaml(spec_path)
    schema = cargar_yaml(schema_path)
    validar_spec(spec, schema)
    validar_motor(spec)   # HF-160
    declarados = set(schema.get("x-placeholders") or {})
    fixture_spec = spec["fixture"]
    fixture_path = (spec_path.parent / fixture_spec["entrada"]).resolve()
    if not fixture_path.exists():
        raise RenderError(f"no existe el fixture {fixture_spec['entrada']} (relativo al source-spec)")
    fixture = cargar_yaml(fixture_path)
    contrato = contrato_entrada(spec, spec_path, fixture)   # HF-162
    original = spec
    spec = spec_efectivo(spec)   # HF-160: paquete y clases propios
    eventos = construir_eventos(spec, fixture)
    curados, resumen = salida_esperada(spec, eventos)
    valores = huecos(spec, fixture, eventos, curados)
    faltan = sorted(declarados - set(valores))
    if faltan:
        raise RenderError(f"x-placeholders sin cálculo en el renderer: {faltan}")
    resueltos = {r["id"]: r["fuente"] for r in spec.get("supuestos_resueltos") or []}
    if contrato:
        if "C-CUR-07" in resueltos:
            raise RenderError("supuestos_resueltos: C-CUR-07 se resuelve con contrato_entrada (HF-162), no aquí")
        resueltos["C-CUR-07"] = contrato
    usados: set[str] = set()
    contenidos = []
    for tpl_id, tpl, destino in plan(spec):
        texto, u = resolver_supuestos(rellenar(leer_texto(templates / tpl), valores, declarados, tpl), resueltos)
        usados |= u
        contenidos.append((tpl_id, destino, texto))
    sin_marca = sorted(set(resueltos) - usados)
    if sin_marca:
        raise RenderError(f"supuestos_resueltos sin marca ASSUMPTION en la salida: {sin_marca}")
    contenidos = fragmentos_de_referencia(original, contenidos)   # HF-171
    lk_in = fixture_path.parent / fixture_spec["lookups_dir"]
    tabla_hom = spec["homologacion_tipo_documento"]["catalogo"]["tabla"]
    for c in catalogos_de_curation(spec):
        nombre = nombre_archivo(c["archivo"])
        if c["tabla"] != tabla_hom and not (lk_in / nombre).exists():
            raise RenderError(f"falta el lookup sintético {nombre} en {lk_in} (lookups_dir es relativo a la carpeta de fixture.entrada)")
    # AC-30 (plan #9, 2026-10-21): marca de sintético de los lookups entregados al fork. Va en un archivo
    # aparte: un comentario dentro del CSV podría romper la carga de OxygenLookup (lee con cabecera).
    if not (lk_in / MARCA_LOOKUPS).exists():
        raise RenderError(f"falta la marca de sintético de los lookups: {lk_in / MARCA_LOOKUPS}")
    return {"spec": spec, "curados": curados, "resumen": resumen, "contenidos": contenidos,
            "lk_in": lk_in, "tabla_hom": tabla_hom, "resueltos": resueltos, "original": original,
            "contrato": contrato}


def fragmentos_de_referencia(original: dict[str, Any], contenidos: list) -> list:
    """HF-171 (AUD-C5-04, 1.10.3): con un perfil de rama, fragmentos/ es solo REFERENCIA; lo que se integra es entrega/
    (HF-163), que apunta a los archivos que lee el ambiente. Los .conf de fragmentos/ llevan esa advertencia en la
    primera línea y el de lookups deja de nombrar el tercer argumento de CurationApp (en el ambiente es otro inner).
    Sin perfil, la salida no cambia."""
    datos = cargar_perfil(perfil_motor(original))
    if datos is None:
        return contenidos
    aviso = (f"# REFERENCIA (HF-171, perfil {datos['perfil']}): no integrar desde aquí; integrar con entrega/ (HF-163), "
             f"que apunta a los archivos que lee el ambiente.\n")
    salida = []
    for tpl_id, destino, texto in contenidos:
        if destino.startswith("fragmentos/") and destino.endswith(".conf"):
            if tpl_id == "CUR-TPL-09":
                texto = re.sub(r"^# Destino: .*$",
                               f"# Destino real: {datos['config']['lookups']['archivo']} (lista "
                               f"{datos['config']['lookups']['lista']}), vía entrega/.", texto, count=1, flags=re.M)
            texto = aviso + texto
        salida.append((tpl_id, destino, texto))
    return salida


def verificar(spec_path: Path, schema_path: Path, templates: Path) -> str:
    """Verificación completa sin escribir: esquema, coherencia, fixture, lookups y las 12 plantillas rellenas.

    Si pasa, la generación con --out también pasa (mismo cálculo).
    """
    ctx = preparar(spec_path, templates, schema_path)
    cc = ctx["spec"]["campos_curados"]
    concat = sum(1 for m in cc if m["transformacion"]["tipo"] == "concatenacion")
    return (f"source-spec OK ({len(cc)} campos curados, {concat} con concatenacion; "
            f"{len(ctx['contenidos'])} plantillas y {len(ctx['curados'])} eventos esperados calculados)")


def render(spec_path: Path, out: Path, templates: Path, schema_path: Path,
           write_expected: Path | None = None, dictionary_existentes: set[str] | None = None) -> dict[str, Any]:
    # Todo o nada: se calcula todo antes de tocar --out.
    ctx = preparar(spec_path, templates, schema_path)
    spec, curados, resumen = ctx["spec"], ctx["curados"], ctx["resumen"]
    contenidos, lk_in, tabla_hom = ctx["contenidos"], ctx["lk_in"], ctx["tabla_hom"]
    rutas = spec["rutas_destino"]

    if out.exists():
        shutil.rmtree(out)
    meta = spec["meta"]
    manifest: dict[str, Any] = {"skill": SKILL_NAME, "version": meta["version_skill"],
                                "compilacion": meta.get("compilacion"), "sintetico": True, "archivos": []}
    for tpl_id, destino, contenido in contenidos:
        escribir(out / destino, contenido)
        manifest["archivos"].append({"plantilla": tpl_id, "archivo": destino,
                                     "fusionar": destino.startswith("fragmentos/"),
                                     "sha256": sha256(out / destino)})  # HF-55 (AUD-C-24)

    # Lookups sintéticos de prueba (CUR-TPL-12 complementa): el de homologación desde el spec, el resto copiado.
    lk_out = out / rutas["test_resources"] / "lookups"
    lk_out.mkdir(parents=True, exist_ok=True)
    otras = []
    for c in catalogos_de_curation(spec):
        nombre = nombre_archivo(c["archivo"])
        otras.append(f"{rutas['test_resources']}lookups/{nombre}")
        if c["tabla"] == tabla_hom:
            escribir(lk_out / nombre, csv_homologacion(spec))
        else:
            shutil.copyfile(lk_in / nombre, lk_out / nombre)
    shutil.copyfile(lk_in / MARCA_LOOKUPS, lk_out / MARCA_LOOKUPS)
    marca = f"{rutas['test_resources']}lookups/{MARCA_LOOKUPS}"
    manifest["marcas_sintetico"] = [{"ruta": marca, "sha256": sha256(out / marca)}]  # HF-55 (AUD-C-24)

    exp = out / "expected"
    escribir(exp / "curated-events.json", json.dumps(curados, ensure_ascii=False, indent=2) + "\n")
    escribir(exp / "resumen.json", json.dumps(resumen, ensure_ascii=False, indent=2) + "\n")
    # AC-25 (ADR-G3, 2026-10-21): el manifest cubre todo lo generado, cada archivo con su sha256 (HF-55: también
    # `archivos` y `marcas_sintetico`). MANIFEST.json no se lista a sí mismo.
    otras += ["expected/curated-events.json", "expected/resumen.json"]
    manifest["otros_archivos"] = [{"ruta": r, "sha256": sha256(out / r)} for r in otras]
    # AC-CUR-10 (ADR-G4): valor y origen de la zona; advertencia si difiere de la de asOfDate (main la escribe
    # en stderr).
    manifest["zona_horaria_fechas"] = {"valor": spec["parametros"]["zona_horaria_fechas"],
                                       "origen": origen_zona_fechas(spec)}
    # HF-122: el aviso HF-119 (nombres del domain dictionary compartido) también queda en el manifiesto. HF-164: y el de
    # los nombres que no existen en Colombia.
    manifest["advertencias"] = (advertencias_zona(spec) + avisos_dictionary(spec, dictionary_existentes)
                                + avisos_nombres_colombia(spec))
    original = ctx["original"]
    if original.get("motor"):   # HF-160: solo con la clave (sin ella el manifiesto no cambia)
        manifest["motor"] = {"perfil": perfil_motor(original), "evidencia": original["motor"]["evidencia"],
                             "processor_fqcn": f"{paquete_processor(spec)}.{spec['processor']['nombre_clase']}",
                             "utilidades_compartidas": original["motor"].get("utilidades_compartidas") or []}
    if ctx["contrato"]:   # HF-162
        manifest["contrato_entrada"] = {"fuente": ctx["contrato"], "claves": list(spec["campos_entrada"])}
    reutilizados = [c for c in spec["catalogos"] if c.get("tabla_existente")]
    if reutilizados:   # HF-161
        manifest["catalogos_reutilizados"] = [
            {"tabla": c["tabla"], "archivo_registro": c["tabla_existente"]["archivo_registro"],
             "consulta": "+".join(c["claves"]), "columnas_pm": list(c["tabla_existente"].get("columnas_pm") or [])}
            for c in reutilizados]
    if catalogos_nombre_pm(spec):   # HF-167
        manifest["catalogos_nombre_pm"] = catalogos_nombre_pm(spec)
    if cargar_perfil(perfil_motor(original)) is not None:   # HF-171
        manifest["fragmentos_referencia"] = ("fragmentos/ es solo referencia: no integrar desde ahí; integrar con "
                                             "entrega/ (HF-163)")
    entrega = escribir_entrega(original, spec, out, manifest)   # HF-163
    if entrega:
        manifest["entrega"] = entrega
    if ctx["resueltos"]:  # HF-36: solo con la clave en la spec; sin ella el manifest no cambia
        manifest["supuestos_resueltos"] = [{"id": i, "fuente": ctx["resueltos"][i]} for i in sorted(ctx["resueltos"])]
    if write_expected is not None:
        write_expected.mkdir(parents=True, exist_ok=True)
        for nombre in ("curated-events.json", "resumen.json"):
            shutil.copyfile(exp / nombre, write_expected / nombre)
    escribir(out / "MANIFEST.json", json.dumps(manifest, ensure_ascii=False, indent=2) + "\n")
    return manifest


def escribir_entrega(original: dict[str, Any], spec: dict[str, Any], out: Path, manifest: dict[str, Any]) -> list[dict]:
    """HF-163: con un perfil de rama escribe entrega/ (elementos para el inner del ambiente y entrega.json, que consume
    tools/entrega_docker_colombia.py). Devuelve la lista {ruta, sha256} de lo escrito (vacía sin perfil)."""
    datos = cargar_perfil(perfil_motor(original))
    if datos is None:
        return []
    cfg = datos["config"]
    fuente = spec["fuente"]["fuente"]
    cabecera = (f"# EDF {spec['fuente']['Fuente']} ({fuente}): generado por {SKILL_NAME} v{spec['meta']['version_skill']}; "
                "HF-163")
    patron = spec["archivo"]["file_pattern"].replace("\\", "\\\\").replace('"', '\\"')
    elemento = "\n".join([cabecera, "{", f'  filePattern = "{patron}"',
                          f'  processor = "{paquete_processor(spec)}.{spec["processor"]["nombre_clase"]}"', "}"]) + "\n"
    escritos: dict[str, str] = {f"entrega/curation-configs.{fuente}.elemento.conf": elemento}
    operaciones = [{"operacion": "hocon_insertar_elemento", "archivo": cfg["aplicacion"]["archivo"],
                    "lista": cfg["aplicacion"]["lista"], "clave": cfg["aplicacion"]["clave"],
                    "despues_de": cfg["aplicacion"]["despues_de"],
                    "bloque": f"entrega/curation-configs.{fuente}.elemento.conf"}]
    for c in catalogos_a_registrar(spec):
        rel = f"entrega/curation-lookups.{c['tabla']}.elemento.conf"
        uno = {**spec, "catalogos": [c]}
        escritos[rel] = cabecera + "\n" + lookups_hocon(uno, sangria="") + "\n"
        operaciones.append({"operacion": "hocon_insertar_elemento", "archivo": cfg["lookups"]["archivo"],
                            "lista": cfg["lookups"]["lista"], "clave": cfg["lookups"]["clave"], "bloque": rel})
    datos_lookup = []
    for c in spec["catalogos"]:   # HF-172: contenido real de las tablas nuevas para el lookupHome del ambiente
        if not c.get("contenido_para_ambiente"):
            continue
        rel = f"entrega/catalogos/{nombre_archivo(c['archivo'])}"
        if c["tabla"] == spec["homologacion_tipo_documento"]["catalogo"]["tabla"]:
            escritos[rel] = csv_homologacion(spec)
        else:
            escritos[rel] = "\n".join([c["delimitador"].join(c["columnas"])]
                                      + [c["delimitador"].join(f) for f in c.get("filas") or []]) + "\n"
        datos_lookup.append({"tipo": "lookup_csv", "tabla": c["tabla"], "origen": rel,
                             "archivo": nombre_archivo(c["archivo"]), "destino_relativo": nombre_archivo(c["archivo"]),
                             "evidencia": c["contenido_para_ambiente"]["evidencia"]})
    codigo = sorted({a["archivo"] for a in manifest["archivos"] if a["archivo"].startswith("src/")}
                    | {a["ruta"] for a in manifest.get("otros_archivos") or [] if a["ruta"].startswith("src/")}
                    | {a["ruta"] for a in manifest.get("marcas_sintetico") or [] if a["ruta"].startswith("src/")})
    entrega = {
        "formato": "edf-entrega/1", "etapa": "curation", "perfil": datos["perfil"], "repo": datos["repo"],
        "fuente": original["fuente"]["fuente"],
        "copiar": [{"origen": r, "destino": r} for r in codigo],
        "config": operaciones,
        "catalogos_reutilizados": [c["tabla"] for c in spec["catalogos"] if c.get("tabla_existente")],
        **({"catalogos_nombre_pm": catalogos_nombre_pm(spec)} if catalogos_nombre_pm(spec) else {}),
        **({"datos": datos_lookup} if datos_lookup else {}),
        "verificar": [f"Curation del Docker está en `main` genérico: compilar desde la rama de integración "
                      f"({datos['perfil']}); el inner nombra processors de Colombia que el `main` no trae"]
                     + ([f"tablas nuevas de la ingesta: copiar sus CSV de datos/ al lookupHome ANTES de aplicar el "
                         f"bloque de lookups: {', '.join(d['archivo'] for d in datos_lookup)} (HF-172)"]
                        if datos_lookup else []),
    }
    escritos["entrega/entrega.json"] = json.dumps(entrega, ensure_ascii=False, indent=2) + "\n"
    salida = []
    for rel, texto in escritos.items():
        escribir(out / rel, texto)
        salida.append({"ruta": rel, "sha256": sha256(out / rel)})
    return salida


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--spec", type=Path, default=SKILL_ROOT / "assets/examples/sisben/source-spec.sisben.yaml")
    ap.add_argument("--out", type=Path, default=SKILL_ROOT / "assets/examples/sisben/generated")
    ap.add_argument("--templates", type=Path, default=SKILL_ROOT / "assets/templates")
    ap.add_argument("--schema", type=Path, default=SKILL_ROOT / "assets/schema/source-spec.schema.yaml")
    ap.add_argument("--write-expected", type=Path, default=None)
    ap.add_argument("--solo-verificar", action="store_true", help="valida el source-spec y no genera nada")
    ap.add_argument("--dictionary-compartido", type=Path, default=None,
                    help="HF-119: domain dictionary del fork (JSON con fields[] o un nombre por línea) para cruzar "
                         "los nombres del fragmento; sin él se avisa con la lista de nombres comunes conocidos")
    ap.add_argument("--lookups-destino", type=Path, default=None,
                    help="HF-161: archivo de lookups que lee Curation en el ambiente (p. ej. configs-colombia/"
                         "curation-common-application-inner.conf) para cruzar tabla_existente y tablas ya registradas")
    args = ap.parse_args(argv)
    try:
        if args.lookups_destino is not None:
            errores = verificar_lookups_destino(cargar_yaml(args.spec), args.lookups_destino.read_text(encoding="utf-8-sig"))
            if errores:
                for e in errores:
                    print(f"ERROR: {e}", file=sys.stderr)
                return 1
        existentes = leer_nombres_dictionary(args.dictionary_compartido) if args.dictionary_compartido else None
        if args.solo_verificar:
            print(verificar(args.spec, args.schema, args.templates))
            spec_v = cargar_yaml(args.spec)
            for a in avisos_dictionary(spec_v, existentes) + avisos_nombres_colombia(spec_v):
                print(a, file=sys.stderr)
            return 0
        manifest = render(args.spec, args.out, args.templates, args.schema, args.write_expected, existentes)
    except (RenderError, OSError, yaml.YAMLError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except ImportError as exc:
        print(f"ERROR: falta una dependencia ({exc.name}); instale PyYAML y jsonschema", file=sys.stderr)
        return 1
    except Exception as exc:  # noqa: BLE001 - spec con forma inesperada
        print(f"ERROR inesperado: {type(exc).__name__}: {exc}", file=sys.stderr)
        return 1
    for a in manifest["advertencias"]:
        print(a, file=sys.stderr)  # stderr: stdout sigue terminando en OK (ADR-G4)
    print(f"OK: {len(manifest['archivos'])} artefactos en {args.out} (compilación {manifest['compilacion']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
