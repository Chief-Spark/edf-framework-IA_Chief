#!/usr/bin/env python3
"""Genera la etapa Validation con el ESTÁNDAR DE COLOMBIA (HF-176, framework 1.11.0).

Por qué existe. La certificación de QA de SISBEN IV en Experian (revisión de hallazgos, 2026-12) encontró que el código
generado con el modelo genérico de Oxygen (Capa A FieldSpec/FieldValidators + <Fuente>Spec) no sigue el estándar de las
ingestas de Colombia (RSH, MURIC, FNG):

  H1  los códigos de error estaban quemados en el código (SISBEN_ERR_0xx), con su severidad y su causa;
  H2  esos códigos no estaban en el catálogo 199_ERROR_CODES_NH, que es donde el motor lee severidad y descripción;
  H3  su estructura no es la de Experian: <PREFIJO><VB|VH|FN|FA><campo 3 dígitos><error 2 dígitos> (FN/VH/FA: 5 dígitos);
  H4  no había severidad error por error ni un validador por campo (carpeta field/, orden en la configuración);
  H5  los mensajes no eran claros (deben nombrar el campo);
  H6  las constantes estaban declaradas dentro del objeto de la spec y no en <Fuente>Constants.scala.

Este generador toma el MISMO insumo aprobado de edf-analisis (source-spec de Validation) con `motor.estilo:
estandar-colombia` y la sección `estandar_colombia`, y escribe:

  src/main/scala/<base>/<paquete>/<P>Constants.scala                 todas las constantes de la fuente (H6)
  src/main/scala/<base>/<paquete>/config/<P>DelimitedConfig.scala     una FunctionalFieldMetaData por campo, en orden
  src/main/scala/<base>/<paquete>/field/<Campo>Validator.scala        un validador por campo, códigos FieldError.E_nn (H4)
  src/main/scala/<base>/<paquete>/validator/<P>Validator.scala        nombre de archivo, header, reglas entre campos
  src/main/scala/<base>/event/metadata/<P>MetaData.scala              metadata para los reportadores de DOT (HF-183)
  src/main/scala/<base>/<paquete>/metrics/<P>QualityScorePlaceHolder.scala
  src/main/scala/<base>/<paquete>/<P>ValidatedEvent.scala
  src/main/scala/<base>/<paquete>/processor/<P>ValidationProcessor.scala  severidad y descripción desde el 199 (H1)
  src/test/scala/<base>/<paquete>/<P>FieldValidatorsSpec.scala
  entrega/config.json.<seccion>.json                                  sección para src/main/resources/config.json
  entrega/catalogo-199/199_ERROR_CODES_NH.<fuente>.filas.csv          filas para el 199 con su cabecera real (H2, H5)
  docs/plan-codigos-<fuente>.md / .csv                                código nuevo, código anterior, severidad, texto
  entrega/entrega.json · manifest.json

No compila ni ejecuta nada. Todo o nada: si algo falla no escribe ningún archivo.

Uso:
    python render_estandar_colombia.py --spec <source-spec.yaml> --out <carpeta> [--catalogo-199 <199_ERROR_CODES_NH.csv>]
    python render_estandar_colombia.py --spec <source-spec.yaml> --solo-verificar [--catalogo-199 <csv>]
Salida: 0 bien; 2 spec inválida o conflicto con el 199; 1 error inesperado.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import json
import re
import sys
from pathlib import Path
from typing import Any

sys.path.insert(0, str(Path(__file__).resolve().parent))
import render_templates as rt  # noqa: E402

VERSION_GENERADOR = "1.11.3"
ESTILO = "estandar-colombia"
ARCHIVO_199 = "199_ERROR_CODES_NH"
# Cabecera del 199 real (CSV de Collibra, 21 columnas). Se usa si no se da --catalogo-199; con él, manda su cabecera.
CABECERA_199 = ["status", "assettype", "name", "full name", "data source", "security clasification", "mandatory",
                "description", "stage", "severity", "file type spanish", "file type", "field name spanish",
                "field name", "description english", "code/text", "final position", "initial position", "size",
                "pii", "data type"]
# Etapas del código (ERROR_STAGE de util/constants/Constants.scala de la rama) y su columna `stage` en el 199.
# Las ingestas de referencia recientes (RSH, MURIC, FNG) registran FN, VH y VB con stage "Validation".
STAGE_199 = {"FN": "Validation", "VH": "Validation", "VB": "Validation", "FA": "File Acceptance"}
TIPOS_CAMPO = ("vacio", "tipo", "formato_fecha", "longitud", "fecha_futura", "rango", "dominio", "catalogo")
MAX_ERRORES_CAMPO = 29          # FieldError.E_01..E_29 en common/FieldError.scala de la rama

# Convención oficial de Experian «Error Codes Convention - Bureau Colombia» (Confluence CCBR 251208659):
# código AAAABBNNNXX; XX de los chequeos comunes con su descripción obligatoria. Los demás chequeos de un campo
# (fecha futura, rango, reglas entre campos) siguen desde 05 en el orden de evaluación.
CONVENCION = "Error Codes Convention - Bureau Colombia (Confluence CCBR 251208659)"
XX_ESTANDAR = {"tipo": 1, "formato_fecha": 1, "catalogo": 2, "dominio": 2, "vacio": 3, "longitud": 4}
TEXTO_ESTANDAR = {1: ("Error de tipo de dato", "Data type error"), 2: ("Error de lookup", "Lookup error"),
                  3: ("Campo obligatorio vacio", "Mandatory field is empty"),
                  4: ("Error de longitud del campo", "Incorrect field length error")}
PRIMER_XX_PROPIO = 5
# HF-183: columnas del 7_ID_TYPE_NH con los rangos del número por tipo (las mismas de GddUtils.checkIdNumberRangeFromLookup).
COLUMNAS_RANGO = ("minimum value", "maximum value", "minimum value 2", "maximum value 2")
CODIGO_RE = re.compile(r"^[A-Z][A-Z0-9]*(FN|VH|VF|FA)\d{5}$|^[A-Z][A-Z0-9]*VB\d{5}$")


class ErrorEstandar(Exception):
    pass


# ----------------------------------------------------------------------------------------------- utilidades
def sha256(texto: str) -> str:
    return hashlib.sha256(texto.encode("utf-8")).hexdigest()


def s(valor: Any) -> str:
    """Literal de cadena Scala con comillas."""
    return '"' + rt.scala_str(str(valor)) + '"'


def pascal(nombre: str) -> str:
    c = rt.camel(nombre)
    return c[:1].upper() + c[1:]


def java_fecha(patron: str) -> str:
    """yyyy -> uuuu: con ResolverStyle.STRICT, yyyy exige era y ninguna fecha parsea."""
    return patron.replace("yyyy", "uuuu")


def alias_de(campo: dict) -> str:
    return (campo.get("alias") or [campo["nombre"]])[0]


# ------------------------------------------------------------------------------------------- plan de códigos
def es_estandar(spec: dict) -> bool:
    return (spec.get("motor") or {}).get("estilo") == ESTILO


def verificar_entrada(spec: dict) -> list[str]:
    """Reglas propias del estilo (el esquema y verify_spec ya corrieron)."""
    errores = []
    motor = spec.get("motor") or {}
    if motor.get("perfil") != "colombia-java17":
        errores.append("motor.estilo estandar-colombia exige motor.perfil colombia-java17")
    for clave in ("paquete", "prefijo_clases"):
        if not motor.get(clave):
            errores.append(f"motor.{clave} es obligatorio con estandar-colombia")
    if not spec.get("estandar_colombia"):
        errores.append("falta la sección estandar_colombia (prefijo del 199, event type, sección de config.json)")
        return errores
    est = spec["estandar_colombia"]
    nombres = {c["nombre"] for c in spec["campos"]}
    for mapa in ("nombres_en", "claves_salida"):
        for campo in est.get(mapa) or {}:
            if campo not in nombres:
                errores.append(f"estandar_colombia.{mapa}.{campo}: no es un campo de la spec")
    claves = [(est.get("claves_salida") or {}).get(c["nombre"], c["nombre"]) for c in spec["campos"]]
    if len(set(claves)) != len(claves):
        errores.append("estandar_colombia.claves_salida: dos campos publican la misma clave")
    reservadas = {"standardizedIdType", "standardizedIdNumber"}  # HF-184: las publica el evento validado
    if reservadas & set(claves):
        errores.append("estandar_colombia.claves_salida: standardizedIdType y standardizedIdNumber están reservadas "
                       "(las publica Validation desde identificacion, HF-184)")
    ids_reglas = {r["id"] for r in spec["reglas_entre_campos"]}
    for clave in est.get("textos") or {}:
        campo, _, tipo = clave.partition(".")
        if clave in ids_reglas:
            continue
        if campo not in nombres or tipo not in TIPOS_CAMPO:
            errores.append(f"estandar_colombia.textos.{clave}: use <CAMPO>.<tipo> ({', '.join(TIPOS_CAMPO)}) o el id de "
                           "una regla")
    if spec["archivo"].get("formato") != "text" or spec["archivo"].get("filas_footer"):
        errores.append("estandar-colombia genera archivos de texto delimitado sin footer (como RSH); para otro formato "
                       "use el modelo genérico")
    if int(spec["fuente"]["event_type"]) != int(est["event_type"]):
        errores.append(f"fuente.event_type ({spec['fuente']['event_type']}) y estandar_colombia.event_type "
                       f"({est['event_type']}) deben ser iguales: el primero va al registro del ambiente, el segundo "
                       "a <P>Constants.scala")
    # HF-183 (QA de Experian, Julio Morales, 2026-12-18): toda ingesta de Colombia arma subscriberRelation con el tipo
    # y el número estandarizados, valida el rango del número por tipo (7_ID_TYPE_NH) y publica la metadata de DOT.
    ident = est.get("identificacion")
    if not ident:
        errores.append("falta estandar_colombia.identificacion (campo_tipo, campo_numero, homologacion, tabla_rangos): "
                       "subscriberRelation = standardizedIdType_standardizedIdNumber se arma en Validation (HF-183)")
    else:
        for clave in ("campo_tipo", "campo_numero"):
            if ident.get(clave) not in nombres:
                errores.append(f"estandar_colombia.identificacion.{clave}: no es un campo de la spec")
        rangos = [r for r in spec["reglas_entre_campos"] if r["tipo"] == "rango_por_tipo"]
        if len(rangos) != 1 or rangos[0]["campo"] != ident.get("campo_numero"):
            errores.append("reglas_entre_campos: declare una regla rango_por_tipo sobre "
                           f"{ident.get('campo_numero')} (rango del número por tipo en {ident.get('tabla_rangos')}, HF-183)")
    if not est.get("metadata_dot"):
        errores.append("falta estandar_colombia.metadata_dot (file_type, process_type, file_data_type, frecuencia_minima): "
                       "la metadata va en event/metadata/<P>MetaData.scala para los reportadores de DOT (HF-183)")
    condiciones = [c["condicion"] for c in est.get("codigos_aceptacion") or []]
    if len(set(condiciones)) != len(condiciones):
        errores.append("estandar_colombia.codigos_aceptacion: condición repetida")
    # HF-181: todo texto propio del 199 dice la razón y qué se espera (Experian, 2026-12-16), sin ";" (separador del 199).
    propios = [(f"codigos_aceptacion.{c['condicion']}", c) for c in est.get("codigos_aceptacion") or []]
    propios += [(f"textos.{k}", v) for k, v in (est.get("textos") or {}).items()]
    for clave, v in propios:
        es, en = str(v.get("es", "")), str(v.get("en", ""))
        if ";" in es + en:
            errores.append(f"estandar_colombia.{clave}: el texto no puede llevar ';' (es el separador del 199)")
        if "debe" not in es.lower() or "must" not in en.lower():
            errores.append(f"estandar_colombia.{clave}: el texto debe decir la razón del error y qué se espera "
                           "('Debe ...' en es, 'It must ...' en en)")
    return errores


def campo_error_de_regla(regla: dict) -> str:
    """Campo en el que se reporta el error de una regla entre campos (mismo criterio que el modelo genérico)."""
    tipo = regla["tipo"]
    if tipo == "correspondencia_catalogo":
        return regla["campo_nombre"]
    if tipo == "prefijo_de_codigo":
        return regla["campo_prefijo"]
    return regla["campo"]


# El 199 es un CSV separado por ";": la descripción nombra el delimitador en palabras para no romper la fila.
NOMBRE_DELIMITADOR = {";": ("punto y coma", "semicolons"), ",": ("coma", "commas"), "|": ("barra vertical", "pipes"),
                      "\t": ("tabulador", "tabs")}


def _caracteres(n: int) -> tuple[str, str]:
    return ("1 carácter", "1 character") if int(n) == 1 else (f"{n} caracteres", f"{n} characters")


def _mensaje(xx: int | None, razon: tuple[str, str], debe: tuple[str, str]) -> tuple[str, str]:
    """HF-181: descripción del 199 = [texto común de la convención para XX 01 a 04: ] razón del error con el nombre del
    campo (y del catálogo si aplica) + qué debe traer el campo para no generarlo. Pedido de Experian (Andrés Pérez,
    2026-12-16) compatible con la convención oficial (que fija el texto común de 01 a 04)."""
    es = f"{razon[0]}. {debe[0]}."
    en = f"{razon[1]}. {debe[1]}."
    if xx in TEXTO_ESTANDAR:
        es, en = f"{TEXTO_ESTANDAR[xx][0]}: {es}", f"{TEXTO_ESTANDAR[xx][1]}: {en}"
    return es[0].upper() + es[1:], en[0].upper() + en[1:]


def textos_campo(campo: dict, tipo: str, spec: dict) -> tuple[str, str]:
    a = campo["nombre"]
    est = spec["estandar_colombia"]
    xx = XX_ESTANDAR.get(tipo)
    propio = (est.get("textos") or {}).get(f"{campo['nombre']}.{tipo}")
    if propio and xx is None:
        return propio["es"], propio["en"]
    if tipo == "vacio":
        return _mensaje(xx, (f"el campo {a} es obligatorio y llegó vacío", f"the {a} field is mandatory and arrived empty"),
                        ("Debe traer un valor", "It must contain a value"))
    if tipo == "tipo":
        return _mensaje(xx, (f"el campo {a} trae caracteres no numéricos", f"the {a} field contains non-numeric characters"),
                        ("Debe traer solo dígitos", "It must contain digits only"))
    if tipo == "formato_fecha":
        f = " o ".join(campo.get("formatos_fecha") or [])
        return _mensaje(xx, (f"el campo {a} no es una fecha válida", f"the {a} field is not a valid date"),
                        (f"Debe traer una fecha en formato {f}" + (", con o sin hora HH:mm:ss" if campo.get("hora_opcional") else ""),
                         f"It must contain a date in format {f.replace(' o ', ' or ')}" + (", with or without time HH:mm:ss" if campo.get("hora_opcional") else "")))
    if tipo == "longitud":
        n = campo["longitud_max"]
        c = _caracteres(n)
        return _mensaje(xx, (f"el campo {a} supera la longitud máxima de {c[0]}",
                             f"the {a} field exceeds the maximum length of {c[1]}"),
                        (f"Debe traer máximo {c[0]}", f"It must contain at most {c[1]}"))
    if tipo == "fecha_futura":
        return _mensaje(xx, (f"la fecha del campo {a} es posterior a la fecha del sistema",
                             f"the {a} field date is later than the system date"),
                        ("Debe traer una fecha igual o anterior a la fecha de proceso",
                         "It must contain a date on or before the processing date"))
    if tipo == "rango":
        lo, hi = campo["rango"]
        return _mensaje(xx, (f"el valor del campo {a} está fuera del rango permitido", f"the {a} field value is out of the allowed range"),
                        (f"Debe traer un valor entre {lo} y {hi}", f"It must contain a value between {lo} and {hi}"))
    if tipo in ("dominio", "catalogo"):
        vals = ", ".join(campo.get("dominio") or [])
        cat = campo.get("catalogo")
        partes_es, partes_en, debe_es, debe_en = [], [], [], []
        if vals:
            partes_es.append(f"no está entre los valores permitidos ({vals})")
            partes_en.append(f"is not one of the allowed values ({vals})")
            debe_es.append(f"uno de estos valores: {vals}")
            debe_en.append(f"one of these values: {vals}")
        if cat:
            partes_es.append(f"no existe en el catálogo {cat['tabla']}")
            partes_en.append(f"does not exist in the {cat['tabla']} lookup")
            debe_es.append(("presente en" if vals else "un valor de") + f" la columna {cat['columna']} del catálogo {cat['tabla']}")
            debe_en.append(("present in" if vals else "a value from") + f" the {cat['columna']} column of the {cat['tabla']} lookup")
        return _mensaje(xx, (f"el valor del campo {a} " + " o ".join(partes_es), f"the {a} field value " + " or ".join(partes_en)),
                        ("Debe traer " + ", ".join(debe_es), "It must contain " + ", ".join(debe_en)))
    raise ErrorEstandar(f"tipo de error desconocido {tipo}")


def textos_regla(regla: dict, campos: dict, spec: dict) -> tuple[str, str]:
    propio = (spec["estandar_colombia"].get("textos") or {}).get(regla["id"])
    if propio:
        return propio["es"], propio["en"]
    tipo = regla["tipo"]
    if tipo == "correspondencia_catalogo":
        n, c, t_ = regla["campo_nombre"], regla["campo_codigo"], regla["tabla"]
        return _mensaje(None, (f"el campo {n} no corresponde al {c} reportado según el catálogo {t_}",
                               f"the {n} field does not match the reported {c} according to the {t_} lookup"),
                        (f"Debe traer el nombre que el catálogo {t_} asocia al valor del campo {c}",
                         f"It must contain the name that the {t_} lookup associates with the {c} field value"))
    if tipo == "prefijo_de_codigo":
        c, p_, k = regla["campo_codigo"], regla["campo_prefijo"], regla["longitud_prefijo"]
        return _mensaje(None, (f"el campo {p_} no coincide con los primeros {k} dígitos del campo {c}",
                               f"the {p_} field does not match the first {k} digits of the {c} field"),
                        (f"Debe ser igual a los primeros {k} dígitos del campo {c}",
                         f"It must equal the first {k} digits of the {c} field"))
    if tipo == "valor_con_codigo_propio":
        a, v = regla["campo"], ", ".join(regla["valores"])
        return _mensaje(None, (f"el campo {a} trae un valor sin homologación vigente ({v})",
                               f"the {a} field has a value without a current homologation ({v})"),
                        ("Debe traer un valor con homologación vigente", "It must contain a value with a current homologation"))
    if tipo == "solo_ceros":
        a = regla["campo"]
        return _mensaje(None, (f"el campo {a} viene en ceros", f"the {a} field is all zeros"),
                        ("Debe traer un valor distinto de ceros", "It must contain a value other than zeros"))
    if tipo == "rango_por_tipo":   # HF-183: XX 02 (lookup), como el «ID number invalid range» de Bogotá y Cámara de Comercio
        a, t_ = regla["campo"], spec["estandar_colombia"]["identificacion"]["tabla_rangos"]
        return _mensaje(2, (f"el valor del campo {a} está fuera del rango válido para su tipo de documento en el catálogo {t_}",
                            f"the {a} field value is out of the valid range for its document type in the {t_} lookup"),
                        (f"Debe traer un número dentro del rango (minimum value a maximum value, o minimum value 2 a "
                         f"maximum value 2) del tipo de documento homologado en el catálogo {t_}",
                         f"It must contain a number within the range (minimum value to maximum value, or minimum value 2 "
                         f"to maximum value 2) of the homologated document type in the {t_} lookup"))
    raise ErrorEstandar(f"regla {regla['id']}: tipo {tipo} no soportado por estandar-colombia")


def errores_de_campo(campo: dict, spec: dict) -> list[dict]:
    """Errores del campo en el orden de evaluación de la spec (vacío → tipo/formato → longitud → fecha futura → rango
    → dominio → catálogo) y después las reglas entre campos que reportan en él. El consecutivo es la posición."""
    sev = campo["severidad"]
    tipos = []
    if campo["obligatorio"]:
        tipos.append("vacio")
    if campo["tipo"] == "numerico":
        tipos.append("tipo")
    if campo["tipo"] == "fecha":
        tipos.append("formato_fecha")
    if campo.get("longitud_max") and campo["tipo"] != "fecha":
        tipos.append("longitud")
    if campo["tipo"] == "fecha" and campo.get("no_futura"):
        tipos.append("fecha_futura")
    if campo.get("rango"):
        tipos.append("rango")
    if campo.get("dominio"):
        tipos.append("dominio")
    if campo.get("catalogo"):
        tipos.append("catalogo")
    lista = []
    for tipo in tipos:
        es, en = textos_campo(campo, tipo, spec)
        lista.append({"tipo": tipo, "severidad": sev, "es": es, "en": en, "codigo_anterior": campo["codigo"]})
    campos = rt.field_by_name(spec)
    for regla in spec["reglas_entre_campos"]:
        if campo_error_de_regla(regla) == campo["nombre"]:
            es, en = textos_regla(regla, campos, spec)
            lista.append({"tipo": "regla", "regla": regla, "severidad": regla["severidad"], "es": es, "en": en,
                          "codigo_anterior": regla["codigo"]})
    # XX según la convención: 01 tipo de dato, 02 lookup, 03 obligatorio, 04 longitud; el resto desde 05.
    propio = PRIMER_XX_PROPIO
    por_xx: dict[int, dict] = {}
    for e in lista:
        if e["tipo"] == "regla" and e["regla"]["tipo"] == "rango_por_tipo":
            e["n"] = XX_ESTANDAR["catalogo"]   # HF-183: el rango sale del catálogo 7_ID_TYPE_NH (02 lookup)
        elif e["tipo"] in XX_ESTANDAR:
            e["n"] = XX_ESTANDAR[e["tipo"]]
        else:
            e["n"] = propio
            propio += 1
        previo = por_xx.setdefault(e["n"], e)
        if previo is not e and previo["severidad"] != e["severidad"]:
            raise ErrorEstandar(f"{campo['nombre']}: {previo['tipo']} y {e['tipo']} comparten el chequeo "
                                f"{e['n']:02d} con severidades distintas; la convención da un código por chequeo")
    if propio - 1 > MAX_ERRORES_CAMPO:
        raise ErrorEstandar(f"{campo['nombre']}: chequeo {propio - 1:02d}; FieldError llega a E_{MAX_ERRORES_CAMPO}")
    return lista


def plan_codigos(spec: dict) -> dict:
    """Plan completo: por campo (VB), nombre de archivo (FN), header (VH), registro (VB campo 000) y aceptación (FA)."""
    est = spec["estandar_colombia"]
    pref = est["prefijo"]
    especiales = spec["codigos_especiales"]
    nombre = spec["archivo"]["nombre"]
    filas: list[dict] = []

    def fila(codigo, etapa, sev, es, en, campo_es, campo_en, anterior, tipo, extra=None):
        filas.append({"codigo": codigo, "etapa": etapa, "severidad": str(sev), "es": es, "en": en,
                      "campo_es": campo_es, "campo_en": campo_en, "codigo_anterior": anterior or "", "tipo": tipo,
                      **(extra or {})})

    d = nombre["descripcion"]
    fn = [("FORMAT", "El nombre del archivo no cumple el formato. Debe ser " + d,
           "The file name does not match the format. It must be " + d)]
    if nombre.get("periodo_no_futuro"):
        fn.append(("FUTURE_PERIOD", "El periodo del nombre del archivo es posterior al mes actual. Debe ser el mes actual o uno anterior",
                   "The file name period is later than the current month. It must be the current month or an earlier one"))
    if nombre.get("recepcion_no_futura"):
        fn.append(("FUTURE_RECEIVED_DATE", "La fecha de recepción del nombre del archivo es posterior a la fecha del sistema. Debe ser igual o anterior a la fecha de proceso",
                   "The file name received date is later than the system date. It must be on or before the processing date"))
    if nombre.get("recepcion_desde_inicio_periodo"):
        fn.append(("RECEIVED_BEFORE_PERIOD", "La fecha de recepción del nombre del archivo es anterior al inicio del periodo. Debe ser igual o posterior al primer día del periodo",
                   "The file name received date is earlier than the start of the period. It must be on or after the first day of the period"))
    comp = est.get("componentes_nombre_archivo") or {}
    componente = {"FORMAT": 0, "FUTURE_PERIOD": comp.get("periodo"), "FUTURE_RECEIVED_DATE": comp.get("recepcion"),
                  "RECEIVED_BEFORE_PERIOD": comp.get("recepcion")}
    usados: dict[int, int] = {}
    for clave, es, en in fn:
        c = componente[clave]
        if c is None:
            raise ErrorEstandar(f"archivo.nombre activa {clave}: declare estandar_colombia.componentes_nombre_archivo "
                                "(NNN del código FN = componente del nombre del archivo, convención oficial)")
        usados[c] = usados.get(c, 0) + 1
        cons = f"{c:03d}{usados[c]:02d}"
        fila(f"{pref}FN{cons}", "FN", "1", es, en, "Nombre Archivo", "fileName", especiales["nombre_archivo"],
             "nombre_archivo", {"clave": clave, "consecutivo": cons})
    n_campos = len(spec["campos"])
    delim = NOMBRE_DELIMITADOR.get(spec["archivo"]["delimitador"], ("el delimitador de la especificación", "the specification delimiter"))
    vh = [("EMPTY", f"El archivo no trae encabezado. La primera línea debe traer los {n_campos} nombres de columna separados por {delim[0]}",
           f"Header missing. The first line must contain the {n_campos} column names separated by {delim[1]}"),
          ("INCORRECT", f"El encabezado no trae las columnas esperadas. Debe traer los {n_campos} nombres de columna de la especificación, en su orden",
           f"Incorrect header structure. It must contain the {n_campos} column names of the specification, in order")]
    for i, (clave, es, en) in enumerate(vh, start=1):
        fila(f"{pref}VH000{i:02d}", "VH", "1", es, en, "Encabezado", "header", especiales["header"], "header",
             {"clave": clave, "consecutivo": f"000{i:02d}"})
    reg = [("STRUCTURE", f"El registro no tiene {n_campos} columnas. Debe traer {n_campos} columnas separadas por {delim[0]}",
            f"The record does not have {n_campos} columns. It must contain {n_campos} columns separated by {delim[1]}",
            especiales["estructura"]),
           ("INTERNAL", "Error interno al validar el registro. Debe revisarse el log de Validation con el número de línea",
            "Internal error while validating the record. The Validation log must be checked for the line number",
            especiales["interno"])]
    for i, (clave, es, en, anterior) in enumerate(reg, start=1):
        fila(f"{pref}VB000{i:02d}", "VB", "1", es, en, "Registro", "record", anterior, "registro",
             {"clave": clave, "consecutivo": f"000{i:02d}"})
    por_campo = {}
    for orden, campo in enumerate(sorted(spec["campos"], key=lambda c: c["posicion"]), start=1):
        errores = errores_de_campo(campo, spec)
        por_campo[campo["nombre"]] = {"orden": orden, "errores": errores}
        for e in errores:
            e["codigo"] = f"{pref}VB{orden:03d}{e['n']:02d}"
            if any(f["codigo"] == e["codigo"] for f in filas):
                continue   # dos chequeos del mismo tipo (p. ej. dominio y catálogo = 02 lookup): un solo código
            fila(e["codigo"], "VB", e["severidad"], e["es"], e["en"], alias_de(campo),
                 (est.get("nombres_en") or {}).get(campo["nombre"], clave_salida(spec, campo)), e["codigo_anterior"],
                 e["tipo"] if e["tipo"] != "regla" else "regla:" + e["regla"]["id"])
    for i, c in enumerate(est.get("codigos_aceptacion") or [], start=1):
        fila(f"{pref}FA000{i:02d}", "FA", c["severidad"], c["es"], c["en"], "Archivo", "file", "", "aceptacion:" + c["condicion"],
             {"condicion": c["condicion"]})
    return {"prefijo": pref, "filas": filas, "por_campo": por_campo}


def codigos_error_curation(spec: dict, plan: dict) -> str:
    """HF-176: bloque `codigos_error` para el insumo de Curation (código nuevo -> campo de entrada). Curation limpia el
    campo según la severidad del código; con los códigos nuevos cada error de un campo apunta a ese campo."""
    lineas = ["# Generado por render_estandar_colombia.py (HF-176). Reemplaza el bloque codigos_error del insumo de",
              "# Curation (source-spec-curation.yaml) y vuelve a generar Curation: sin esto Curation deja de limpiar",
              "# campos, porque Validation ya no emite los códigos anteriores del spec.",
              f"# Prefijo: {plan['prefijo']} ({spec['estandar_colombia']['prefijo_estado']}).", "codigos_error:"]
    campos = {c["nombre"]: c for c in spec["campos"]}
    vistos = set()
    for nombre, datos in plan["por_campo"].items():
        for e in datos["errores"]:
            if e["codigo"] in vistos:
                continue
            vistos.add(e["codigo"])
            clave = clave_salida(spec, campos[nombre]) if nombre in campos else nombre
            lineas.append(f"  {e['codigo']}: {clave}" + (f"   # antes {e['codigo_anterior']}" if e.get("codigo_anterior") else ""))
    # HF-184: Curation lee validatedRecordJson con las claves de salida de config.json, no con los nombres del layout.
    lineas += ["", "# HF-184: claves de validatedRecordJson (sección de config.json). Reemplaza campos_entrada del insumo de",
               "# Curation y cambia cada `origen`/`campo_origen`/`campo_tipo` del nombre del layout a su clave:"]
    lineas += [f"#   {c['nombre']} -> {clave_salida(spec, c)}" for c in spec["campos"] if clave_salida(spec, c) != c["nombre"]]
    lineas.append("campos_entrada:")
    lineas += [f"  - {clave_salida(spec, c)}" for c in spec["campos"]]
    return "\n".join(lineas) + "\n"


def clave_salida(spec: dict, campo: dict) -> str:
    return (spec["estandar_colombia"].get("claves_salida") or {}).get(campo["nombre"], campo["nombre"])


def pendientes_externos(spec: dict) -> list[dict]:
    est = spec["estandar_colombia"]
    p = []
    if est["prefijo_estado"] != "confirmado":
        p.append({"id": "PEXT-PREFIJO", "que": f"prefijo de la fuente en el 199 (provisional: {est['prefijo']})",
                  "bloquea": "entrega a QA y carga del 199 en S3"})
    if est["event_type_estado"] != "confirmado":
        p.append({"id": "PEXT-EVENT-TYPE", "que": f"event type de la fuente (propuesto: {est['event_type']})",
                  "bloquea": "entrega a QA"})
    if est.get("estandar_estado", "confirmado") != "confirmado":
        p.append({"id": "PEXT-ESTANDAR", "que": f"excepción a la convención oficial ({CONVENCION}) que la ingesta "
                  "espera de Experian", "bloquea": "entrega a QA"})
    return p


# ------------------------------------------------------------------------------------------------ catálogo 199
def leer_199(ruta: Path) -> tuple[list[str], list[list[str]]]:
    texto = ruta.read_text(encoding="utf-8-sig")
    filas = list(csv.reader(io.StringIO(texto), delimiter=";"))
    if not filas or "code/text" not in filas[0]:
        raise ErrorEstandar(f"{ruta.name}: no parece el {ARCHIVO_199} (falta la columna code/text)")
    return filas[0], filas[1:]


def verificar_contra_199(plan: dict, cabecera: list[str], filas: list[list[str]]) -> list[str]:
    """El prefijo no puede ser de otra fuente y ningún código nuevo puede existir ya."""
    i = cabecera.index("code/text")
    existentes = {f[i].strip() for f in filas if len(f) > i and f[i].strip()}
    pref = plan["prefijo"]
    errores = []
    ocupado = sorted(c for c in existentes if re.match(rf"^{re.escape(pref)}(\d{{3}})?(FN|VH|VB|VF|FA|CC)", c))
    if ocupado:
        errores.append(f"el prefijo {pref} ya lo usa otra fuente en el 199 ({len(ocupado)} códigos, p. ej. "
                       f"{', '.join(ocupado[:3])}); pida a Experian el prefijo de la ingesta")
    repetidos = sorted(f["codigo"] for f in plan["filas"] if f["codigo"] in existentes)
    if repetidos:
        errores.append(f"códigos que ya existen en el 199: {', '.join(repetidos[:5])}")
    return errores


def filas_199(plan: dict, spec: dict, cabecera: list[str]) -> str:
    est = spec["estandar_colombia"]
    c199 = est["catalogo_199"]
    salida = io.StringIO()
    w = csv.writer(salida, delimiter=";", lineterminator="\n")
    w.writerow(cabecera)
    for f in plan["filas"]:
        valores = {"status": c199.get("estado", "Cargado"), "assettype": "Code Value", "name": f["codigo"],
                   "full name": f["codigo"], "data source": c199["data_source"],
                   "security clasification": c199.get("seguridad", "Confidential"),
                   "mandatory": "Si" if f["severidad"] == "1" else "No", "description": f["es"],
                   "stage": STAGE_199[f["etapa"]], "severity": f["severidad"], "file type spanish": c199["file_type_es"],
                   "file type": c199["file_type_en"], "field name spanish": f["campo_es"], "field name": f["campo_en"],
                   "description english": f["en"], "code/text": f["codigo"]}
        w.writerow([valores.get(col, "") for col in cabecera])
    return salida.getvalue()


def plan_md(plan: dict, spec: dict) -> str:
    est = spec["estandar_colombia"]
    lineas = [f"# Plan de códigos de {spec['fuente']['Fuente']} (estándar de Colombia, HF-176)", "",
              f"Prefijo en el 199: `{est['prefijo']}` ({est['prefijo_estado']}). Event type: {est['event_type']} "
              f"({est['event_type_estado']}). Evidencia: {est['evidencia']}", "",
              f"Convención oficial: {CONVENCION}. Código `AAAABBNNNXX`: AAAA tipo de archivo (`{plan['prefijo']}`), BB "
              "etapa (FN nombre de archivo, VH header, VB cuerpo, FA aceptación de archivo), NNN posición del campo "
              "(000 = registro o archivo; en FN, el componente del nombre), XX chequeo: 01 tipo de dato, 02 lookup, 03 "
              "obligatorio vacío, 04 longitud y, desde 05, los chequeos propios de la ingesta. Los XX de header, "
              "registro y aceptación (NNN 000) no los fija la convención: son consecutivos. La severidad y la "
              "descripción las lee el motor del 199 (`ErrorSeverityUtil.addErrorSeverity`); el código Scala solo arma el "
              "código con `FieldError.E_nn` y el orden del campo.", ""]
    for p in pendientes_externos(spec):
        lineas.append(f"> PENDIENTE {p['id']}: {p['que']}. Bloquea: {p['bloquea']}.")
    lineas += ["", "| Código | Etapa | Sev. | Campo | Descripción | Código anterior |", "|---|---|:-:|---|---|---|"]
    lineas += [f"| `{f['codigo']}` | {f['etapa']} | {f['severidad']} | {f['campo_es']} | {f['es']} | "
               f"{f['codigo_anterior']} |" for f in plan["filas"]]
    return "\n".join(lineas) + "\n"


def plan_csv(plan: dict) -> str:
    salida = io.StringIO()
    w = csv.writer(salida, delimiter=";", lineterminator="\n")
    w.writerow(["codigo", "etapa", "severidad", "campo", "tipo", "descripcion", "description", "codigo_anterior"])
    for f in plan["filas"]:
        w.writerow([f["codigo"], f["etapa"], f["severidad"], f["campo_es"], f["tipo"], f["es"], f["en"],
                    f["codigo_anterior"]])
    return salida.getvalue()


# ---------------------------------------------------------------------------------------------- Scala
def ctx(spec: dict) -> dict:
    motor = spec["motor"]
    base = spec["paquetes"]["base_fuente"]
    paquete = f"{base}.{motor['paquete']}"
    return {"P": motor["prefijo_clases"], "PU": motor["prefijo_clases"].upper(), "base": base, "pkg": paquete,
            "ruta": paquete.replace(".", "/"), "fuente": spec["fuente"]["fuente"], "Fuente": spec["fuente"]["Fuente"],
            "validation": "com.experian.edf.oxygen.validation"}


CABECERA_SCALA = ("// Generado por edf-validation (render_estandar_colombia.py {v}, estándar de Colombia, HF-176) desde el "
                  "source-spec {sv}.\n// No editar a mano: cambiar el insumo y regenerar.\n")


def cab(spec: dict) -> str:
    return CABECERA_SCALA.format(v=VERSION_GENERADOR, sv=spec["spec_version"])


def regla_const(regla: dict) -> str:
    return re.sub(r"[^A-Z0-9]", "_", regla["id"].upper())


def scala_set(valores: list) -> str:
    return "Set(" + ", ".join(s(v) for v in valores) + ")"


def render_constants(spec: dict, plan: dict) -> str:
    c = ctx(spec)
    P, PU = c["P"], c["PU"]
    est = spec["estandar_colombia"]
    fuente, archivo = spec["fuente"], spec["archivo"]
    campos = sorted(spec["campos"], key=lambda x: x["posicion"])
    filas_fn = [f for f in plan["filas"] if f["etapa"] == "FN"]
    filas_vh = [f for f in plan["filas"] if f["etapa"] == "VH"]
    filas_reg = [f for f in plan["filas"] if f["tipo"] == "registro"]
    filas_fa = [f for f in plan["filas"] if f["etapa"] == "FA"]
    L = [cab(spec), f"package {c['pkg']}", "",
         f"import {c['validation']}.util.constants.Constants.ERROR_STAGE", "",
         f"/** Constantes de {fuente['Fuente']} (estándar de Colombia: un archivo de constantes por fuente, con su prefijo). */",
         f"object {P}Constants {{", "",
         f"  object {PU}_CONSTANTS {{",
         f"    val SUBSCRIBER: String = {s(fuente['subscriber'])}",
         f"    val DATA_SOURCE: String = {s(fuente['datasource'])}",
         f"    /** Event type de la fuente ({est['event_type_estado']}). {rt.scala_str(est['evidencia'])} */",
         f"    val EVENT_TYPE: Int = {est['event_type']}",
         f"    val TIME_ZONE: String = {s(fuente['zona_horaria'])}",
         f"    val FIELD_DELIMITER: String = {s(archivo['delimitador'])}",
         f"    val HEADER_ROWS: Int = {archivo['filas_header']}",
         f"    val NUMBER_OF_FIELDS: Int = {len(campos)}",
         f"    /** Sección de src/main/resources/config.json con los nombres de salida (Config.fileType). */",
         f"    val CONFIG_FILE_TYPE: String = {s(est['seccion_config'])}",
         "  }", "",
         f"  /** Prefijo de la fuente en el catálogo {ARCHIVO_199} ({est['prefijo_estado']}). Es el ÚNICO lugar del código",
         "    * donde aparece: los códigos completos, su severidad y su descripción están en el 199. */",
         f"  object {PU}_ERROR_PREFIX {{",
         f"    val SOURCE_PREFIX: String = {s(est['prefijo'])}",
         "    val FILE_NAME: String = SOURCE_PREFIX + ERROR_STAGE.FILE_NAME",
         "    val HEADER: String = SOURCE_PREFIX + ERROR_STAGE.HEADER",
         "    val BODY: String = SOURCE_PREFIX + ERROR_STAGE.BODY",
         "    val FILE_ACCEPTANCE: String = SOURCE_PREFIX + ERROR_STAGE.FILE_ACCEPTANCE",
         "  }", "",
         f"  object {PU}_ERROR_FILENAME_CONSTANTS {{"]
    L += [f"    val ERROR_CODE_FOR_FILENAME_{f['clave']}: String = {s(f['consecutivo'])}" for f in filas_fn]
    L += ["  }", "", f"  object {PU}_ERROR_HEADER_CONSTANTS {{"]
    L += [f"    val ERROR_CODE_FOR_HEADER_{f['clave']}: String = {s(f['consecutivo'])}" for f in filas_vh]
    L += ["  }", "", "  /** Errores de registro completo: campo 000 del cuerpo (VB). */",
          f"  object {PU}_ERROR_RECORD_CONSTANTS {{"]
    L += [f"    val ERROR_CODE_FOR_RECORD_{f['clave']}: String = {s(f['consecutivo'])}" for f in filas_reg]
    L += ["  }", ""]
    if filas_fa:
        L += [f"  /** Condiciones de Acceptance (las usa el bloque de Acceptance como reasonCode). */",
              f"  object {PU}_ERROR_FILE_ACCEPTANCE_CONSTANTS {{"]
        L += [f"    val {f['condicion']}: String = {s(f['codigo'][len(est['prefijo']) + 2:])}" for f in filas_fa]
        L += ["  }", ""]
    L += [f"  /** Nombres de campo: llaves de la sección {est['seccion_config']} de config.json (getFieldName). */",
          f"  object {PU}_FIELD_NAMES extends Enumeration {{"]
    L += [f"    val {x['nombre']} = Value" for x in campos]
    L += ["  }", "", "  /** Orden de cada campo: es el número de campo del código VB. */", f"  object {PU}_FIELD_ORDER {{"]
    L += [f"    val {x['nombre']}: Int = {plan['por_campo'][x['nombre']]['orden']}" for x in campos]
    L += ["  }", "", "  /** Nombres de columna del header del archivo, en orden. */", f"  object {PU}_HEADER_FIELDS {{"]
    L += [f"    val {x['nombre']}: String = {s(alias_de(x))}" for x in campos]
    L += ["    val ALL: Seq[String] = Seq(" + ", ".join(x["nombre"] for x in campos) + ")", "  }", "",
          f"  object {PU}_FILENAME_PATTERNS {{",
          f"    val FILENAME_REGEX: String = {s(archivo['nombre']['regex'])}",
          f"    val GROUP_PERIOD: Int = {archivo['nombre']['grupos']['periodo']}",
          f"    val GROUP_TIMESTAMP: Int = {archivo['nombre']['grupos']['marca_tiempo']}",
          f"    val GROUP_OFFSET: Int = {archivo['nombre']['grupos']['offset']}",
          f"    val GROUP_PREFIX: Int = {archivo['nombre']['grupos']['prefijo']}",
          '    val PERIOD_FORMAT: String = "uuuuMM"',
          '    val TIMESTAMP_FORMAT: String = "uuuuMMddHHmmss"',
          '    val OFFSET_FORMAT: String = "xx"']
    tags = archivo["nombre"].get("file_tag_por_prefijo") or {"": "REGULAR"}
    L.append("    val FILE_TAG_BY_PREFIX: Map[String, String] = Map(" + ", ".join(f"{s(k)} -> {s(v)}" for k, v in tags.items()) + ")")
    L.append(f"    val FILE_AS_OF_DATE_LAST_DAY: Boolean = {str(archivo['nombre'].get('file_as_of_date') != 'primer_dia_periodo').lower()}")
    L += ["  }", "", "  /** Reglas de cada campo (longitudes, dominios, rangos, formatos). */", f"  object {PU}_FIELD_RULES {{",
          '    val NUMERIC_PATTERN: String = "^[0-9]+$"',
          '    val DATE_WITH_TIME_PATTERN: String = "^(\\\\S+) ([01]\\\\d|2[0-3]):[0-5]\\\\d:[0-5]\\\\d(\\\\.\\\\d{1,3})?$"']
    for x in campos:
        n = x["nombre"]
        if x.get("longitud_max") and x["tipo"] != "fecha":
            L.append(f"    val {n}_MAX_LENGTH: Int = {x['longitud_max']}")
        if x.get("rango"):
            L.append(f"    val {n}_MIN_VALUE: Long = {x['rango'][0]}L")
            L.append(f"    val {n}_MAX_VALUE: Long = {x['rango'][1]}L")
        if x.get("dominio"):
            L.append(f"    val {n}_DOMAIN: Set[String] = {scala_set(x['dominio'])}")
        if x["tipo"] == "fecha":
            L.append(f"    val {n}_DATE_FORMATS: Seq[String] = Seq(" + ", ".join(s(java_fecha(f)) for f in x["formatos_fecha"]) + ")")
            L.append(f"    val {n}_OPTIONAL_TIME: Boolean = {str(bool(x.get('hora_opcional'))).lower()}")
    filtro = spec["filtro_filas"]
    L.append(f"    val FILTER_EMPTY_LINES: Boolean = {str(bool(filtro.get('lineas_vacias'))).lower()}")
    if filtro.get("campo"):
        L.append(f"    val FILTER_FIELD_ORDER: Int = {plan['por_campo'][filtro['campo']]['orden']}")
        L.append(f"    val FILTER_FIELD_VALUES: Set[String] = {scala_set(filtro['valores'])}")
    L += ["  }", "", "  /** Reglas entre campos (spec §4). */", f"  object {PU}_RULE_CONSTANTS {{"]
    for r in spec["reglas_entre_campos"]:
        k = regla_const(r)
        if r["tipo"] == "prefijo_de_codigo":
            L += [f"    val {k}_CODE_LENGTH: Int = {r['longitud_codigo']}", f"    val {k}_PREFIX_LENGTH: Int = {r['longitud_prefijo']}"]
        if r["tipo"] == "valor_con_codigo_propio":
            L.append(f"    val {k}_VALUES: Set[String] = {scala_set(r['valores'])}")
    L += ["  }", "", f"  object {PU}_LOOKUP_CONSTANTS {{"]
    tablas, columnas = {}, set()
    for x in campos:
        if x.get("catalogo"):
            tablas[x["catalogo"]["tabla"]] = None
            columnas.add(x["catalogo"]["columna"])
    for r in spec["reglas_entre_campos"]:
        if r["tipo"] == "correspondencia_catalogo":
            tablas[r["tabla"]] = None
            columnas.update([r["columna_clave"], *columnas_nombre(r)])
    ident = spec["estandar_colombia"].get("identificacion")
    if ident:   # HF-183
        h = ident.get("homologacion")
        if h:
            tablas[h["tabla"]] = None
            columnas.update([h["columna_clave"], h["columna_tipo"]])
        tablas[ident["tabla_rangos"]] = None
        columnas.update(["code/text", *COLUMNAS_RANGO])
    for t in tablas:
        L.append(f"    val {nombre_tabla(t)}: String = {s(t)}")
    for col in sorted(columnas):
        L.append(f"    val {nombre_columna(col)}: String = {s(col)}")
    L += ["  }", "", "  /** Calidad: RQS = 0 si el registro tiene un error de estas severidades (spec §7). */",
          f"  object {PU}_QUALITY_SCORE {{"]
    qs = spec["quality_scores"][0]
    L += [f"    val NAME: String = {s(qs['nombre'])}", f"    val NULLIFYING_LEVELS: Set[String] = {scala_set(qs['anulan_niveles'])}",
          "  }", "", "  object " + PU + "_DUPLICATES {",
          '    val DUPLICATE_ERROR_FIELD: String = "OxygenDuplicateError"',
          '    val DUPLICATE_ERROR_CODE: String = "OxygenDuplicate"',
          '    val NO_KEY: String = "SIN_CLAVE"', "  }"]
    if ident:
        L += ["", "  /** subscriberRelation = standardizedIdType_standardizedIdNumber, armado en Validation (HF-183). */",
              f"  object {PU}_SUBSCRIBER_RELATION {{", '    val SEPARATOR: String = "_"', "  }"]
    md = spec["estandar_colombia"].get("metadata_dot")
    if md:
        L += ["", "  /** Metadata del archivo para los reportadores de DOT (estructura de event/metadata, HF-183). */",
              f"  object {PU}_METADATA {{",
              f"    val FILE_TYPE: String = {s(md['file_type'])}",
              f"    val PROCESS_TYPE: String = {s(md.get('process_type', md['file_type']))}",
              f"    val FILE_DATA_TYPE: String = {s(md.get('file_data_type', md['file_type']))}",
              f"    val FILE_SPLIT_IND: String = {s(md.get('file_split_ind', '0'))}",
              "    /** Carga completa: Consistency filtra por FULL LOAD para tomar el archivo más reciente. */",
              f"    val FILE_LOAD_TYPE: String = {s(md.get('file_load_type', 'FULLLOAD'))}", "  }"]
    L += ["}", ""]
    return "\n".join(L)


def columnas_nombre(regla: dict) -> list[str]:
    """correspondencia_catalogo (HF-182): `columna_nombre` más `columnas_nombre_alternas` (el nombre puede coincidir
    con cualquiera, p. ej. name y full name)."""
    return [regla["columna_nombre"], *(regla.get("columnas_nombre_alternas") or [])]


def nombre_tabla(tabla: str) -> str:
    return "TABLE_" + re.sub(r"[^A-Z0-9]", "_", tabla.upper()).strip("_")


def nombre_columna(col: str) -> str:
    return "COLUMN_" + re.sub(r"[^A-Z0-9]", "_", col.upper()).strip("_")


def render_field_validator(spec: dict, campo: dict, plan: dict) -> str:
    c = ctx(spec)
    P, PU, n = c["P"], c["PU"], campo["nombre"]
    errores = [e for e in plan["por_campo"][n]["errores"] if e["tipo"] != "regla"]
    obj = f"{pascal(n)}Validator"
    imports = [f"import {c['validation']}.common.{{FieldError, FieldOutput, FunctionalFieldMetaData, StatelessRecord}}",
               f"import {c['pkg']}.{P}Constants.{PU}_FIELD_RULES",
               f"import {c['pkg']}.validator.{P}Validator"]
    if campo.get("catalogo"):
        imports.append(f"import {c['pkg']}.{P}Constants.{PU}_LOOKUP_CONSTANTS")
    L = [cab(spec), f"package {c['pkg']}.field", ""] + imports + ["",
         f"/** {alias_de(campo)} (posición {campo['posicion']}, {'obligatorio' if campo['obligatorio'] else 'opcional'}). "
         "Un solo error por campo, en el orden de la spec;",
         "  * el número de cada FieldError es el consecutivo del código en el 199 (descripción y severidad allá). */",
         f"object {obj} {{", "",
         f"  val {rt.camel(n)}: (String, StatelessRecord, FunctionalFieldMetaData) => FieldOutput =",
         "    (value: String, record: StatelessRecord, metadata: FunctionalFieldMetaData) => {",
         f"      val normalized = {normalizacion(campo, P)}"]
    ramas = []
    for e in errores:
        cond = condicion(e["tipo"], campo, P, PU)
        ramas.append((cond, f"FieldError.E_{e['n']:02d}.code"))
    if not campo["obligatorio"]:
        L.append("      val errors: Set[String] =")
        L.append("        if (normalized.isEmpty) Set.empty[String]")
        prefijo = "        else if"
    else:
        L.append("      val errors: Set[String] =")
        prefijo = "        if"
    primero = True
    for cond, cod in ramas:
        kw = prefijo if primero else "        else if"
        L.append(f"{kw} ({cond}) Set({cod})")
        primero = False
    L.append("        else Set.empty[String]" if ramas else ("        Set.empty[String]" if campo["obligatorio"] else "        else Set.empty[String]"))
    L += ["      FieldOutput(normalized, errors)", "    }", "}", ""]
    return "\n".join(L)


def normalizacion(campo: dict, P: str, base: str = "Option(value).getOrElse(\"\").trim") -> str:
    expr = base
    for n in campo.get("normalizacion") or []:
        if n == "quitar_espacios":
            expr = f"{P}Validator.withoutSpaces({expr})"
        elif n == "quitar_ceros_izquierda":
            expr = f"{P}Validator.withoutLeadingZeros({expr})"
        else:
            raise ErrorEstandar(f"{campo['nombre']}: normalización {n} no soportada por estandar-colombia")
    return expr


def condicion(tipo: str, campo: dict, P: str, PU: str) -> str:
    n = campo["nombre"]
    if tipo == "vacio":
        return "normalized.isEmpty"
    if tipo == "tipo":
        return f"!normalized.matches({PU}_FIELD_RULES.NUMERIC_PATTERN)"
    if tipo == "formato_fecha":
        return f"{P}Validator.parseDate(normalized, {PU}_FIELD_RULES.{n}_DATE_FORMATS, {PU}_FIELD_RULES.{n}_OPTIONAL_TIME).isEmpty"
    if tipo == "longitud":
        return f"normalized.length > {PU}_FIELD_RULES.{n}_MAX_LENGTH"
    if tipo == "fecha_futura":
        return f"{P}Validator.parseDate(normalized, {PU}_FIELD_RULES.{n}_DATE_FORMATS, {PU}_FIELD_RULES.{n}_OPTIONAL_TIME).exists({P}Validator.isFuture)"
    if tipo == "rango":
        return (f"!{P}Validator.inRange(normalized, {PU}_FIELD_RULES.{n}_MIN_VALUE, {PU}_FIELD_RULES.{n}_MAX_VALUE)")
    if tipo == "dominio":
        return f"!{PU}_FIELD_RULES.{n}_DOMAIN.contains(normalized)"
    if tipo == "catalogo":
        cat = campo["catalogo"]
        return (f"!{P}Validator.existsInLookup({PU}_LOOKUP_CONSTANTS.{nombre_tabla(cat['tabla'])}, "
                f"{PU}_LOOKUP_CONSTANTS.{nombre_columna(cat['columna'])}, normalized)")
    raise ErrorEstandar(tipo)


def render_config(spec: dict, plan: dict) -> str:
    c = ctx(spec)
    P, PU = c["P"], c["PU"]
    campos = sorted(spec["campos"], key=lambda x: x["posicion"])
    objetos = [f"{pascal(x['nombre'])}Validator" for x in campos]
    L = [cab(spec), f"package {c['pkg']}.config", "",
         f"import {c['validation']}.common.{{Config, FunctionalFieldMetaData, FunctionalRecordMetaData}}",
         f"import {c['validation']}.common.constants.Constants.{{FIELD_DELIMITER, RECORD_TYPE}}",
         f"import {c['pkg']}.{P}Constants.{PU}_CONSTANTS.CONFIG_FILE_TYPE",
         f"import {c['pkg']}.{P}Constants.{PU}_FIELD_NAMES._",
         f"import {c['pkg']}.{P}Constants.{PU}_FIELD_ORDER",
         f"import {c['pkg']}.field.{{{', '.join(objetos)}}}", "",
         f"/** Campos de {spec['fuente']['Fuente']} en orden (como RSHDelimitedConfig). El segundo argumento es el número de campo",
         "  * del código VB; los nombres de salida salen de la sección CONFIG_FILE_TYPE de config.json. */",
         f"object {P}DelimitedConfig extends Config {{",
         '  override def configFiles: List[String] = List("config.json")',
         "  override def fileType: String = CONFIG_FILE_TYPE", "",
         f"  private val fields = List[FunctionalFieldMetaData]("]
    filas = []
    for x in campos:
        n = x["nombre"]
        filas.append(f"    FunctionalFieldMetaData(getFieldName({n}), {PU}_FIELD_ORDER.{n}, {pascal(n)}Validator.{rt.camel(n)}, "
                     f"{PU}_FIELD_ORDER.{n}, mandatoryField = {str(x['obligatorio']).lower()})")
    L.append(",\n".join(filas))
    L += ["  )", "",
          "  val recordList: FunctionalRecordMetaData = FunctionalRecordMetaData tupled (RECORD_TYPE.DELIMITED.toString,",
          "    FIELD_DELIMITER.SEMICOLON.toString, fields)" if spec["archivo"]["delimitador"] == ";" else
          "    FIELD_DELIMITER.SEMICOLON.toString, fields) // ver FIELD_DELIMITER de la fuente en " + P + "Constants",
          "", "  /** Nombre del campo (config.json) -> metadatos. */",
          "  val configMap: Map[String, FunctionalFieldMetaData] = fields.map(f => f.name -> f).toMap", "",
          "  override def getRecordList(): FunctionalRecordMetaData = this.recordList", "}", ""]
    return "\n".join(L)


def render_validator(spec: dict, plan: dict) -> str:
    c = ctx(spec)
    P, PU = c["P"], c["PU"]
    campos = sorted(spec["campos"], key=lambda x: x["posicion"])
    gr = spec["guard_rails"]
    dup = spec["duplicados"]
    nombre = spec["archivo"]["nombre"]
    L = [cab(spec), f"package {c['pkg']}.validator", "",
         "import java.text.Normalizer",
         "import java.time.{Instant, LocalDate, YearMonth, ZoneId, ZoneOffset}",
         "import java.time.format.{DateTimeFormatter, ResolverStyle}", "",
         "import scala.util.Try", "",
         f"import {c['validation']}.common.ValidationEngine.generateErrorCode",
         f"import {c['validation']}.common.constants.Constants.{{STANDARDIZED_ID_NUMBER, STANDARDIZED_ID_TYPE}}",
         f"import {c['validation']}.util.constants.LookupUtil",
         f"import {c['pkg']}.{P}Constants._",
         "import org.apache.commons.io.FilenameUtils", "",
         f"/** Validaciones de archivo, header y reglas entre campos de {spec['fuente']['Fuente']}, y utilidades de los validadores",
         "  * de campo. Solo arma códigos con el prefijo y los consecutivos de las constantes; severidad y descripción están en",
         f"  * el catálogo {ARCHIVO_199}. Ningún método lanza por un dato. */",
         f"object {P}Validator {{", "",
         "  private val zone: ZoneId = ZoneId.of(" + PU + "_CONSTANTS.TIME_ZONE)", "",
         "  /** Consulta de catálogos. Se puede reemplazar en las pruebas (sin lookup del motor). */",
         "  @volatile var lookup: (String, Map[String, String], String) => List[String] =",
         "    (table, keys, column) => LookupUtil.getLookup(table, keys, column)", "",
         "  def existsInLookup(table: String, column: String, value: String): Boolean =",
         "    Try(lookup(table, Map(column -> value), column)).toOption.exists(_.exists(v => v != null && v.nonEmpty))", "",
         "  def lookupValue(table: String, keyColumn: String, key: String, column: String): Option[String] =",
         "    Try(lookup(table, Map(keyColumn -> key), column)).toOption.flatMap(_.find(v => v != null && v.nonEmpty))", "",
         "  def withoutSpaces(value: String): String = value.replaceAll(\"\\\\s+\", \"\")", "",
         "  def withoutLeadingZeros(value: String): String = value.replaceAll(\"^0+(?!$)\", \"\")", "",
         "  def comparable(value: String): String =",
         "    Normalizer.normalize(Option(value).getOrElse(\"\").trim, Normalizer.Form.NFD).replaceAll(\"\\\\p{M}\", \"\")",
         "      .replace(\"\\uFEFF\", \"\").toUpperCase(java.util.Locale.ROOT)", "",
         "  def inRange(value: String, min: Long, max: Long): Boolean =",
         "    Try(value.toLong).toOption.exists(v => v >= min && v <= max)", "",
         "  /** Fecha con hora opcional (hora_opcional en la spec): «fecha HH:mm:ss[.SSS]» separada por un espacio; se usa solo",
         "    * la fecha. Una hora inválida hace inválida la fecha. */",
         f"  private val dateWithTime = {PU}_FIELD_RULES.DATE_WITH_TIME_PATTERN.r", "",
         "  def parseDate(value: String, formats: Seq[String], optionalTime: Boolean = false): Option[LocalDate] = {",
         "    val v = Option(value).getOrElse(\"\")",
         "    val dateOnly: Option[String] =",
         "      if (!optionalTime || !v.contains(\" \")) Some(v)",
         "      else v match { case dateWithTime(d, _, _) => Some(d); case _ => None }",
         "    dateOnly.flatMap(d => formats.view.flatMap(f => Try(LocalDate.parse(d, DateTimeFormatter.ofPattern(f).withResolverStyle(ResolverStyle.STRICT))).toOption).headOption)",
         "  }", "",
         "  /** Comparación DIVIPOLA: mayúsculas, sin tildes, todo lo que no sea A-Z o 0-9 a espacio, espacios colapsados. */",
         "  def divipola(value: String): String =",
         "    Normalizer.normalize(Option(value).getOrElse(\"\"), Normalizer.Form.NFD).replaceAll(\"\\\\p{M}\", \"\").toUpperCase(java.util.Locale.ROOT)",
         "      .replaceAll(\"[^A-Z0-9]\", \" \").replaceAll(\"\\\\s+\", \" \").trim", "",
         "  /** Nombre corto de un nombre largo de catálogo: antes del primer «_» y, de ese, antes del primer «.» o «,». */",
         "  def shortName(value: String): String = Option(value).getOrElse(\"\").split(\"_\", 2)(0).split(\"[.,]\", 2)(0)", "",
         "  def today: LocalDate = LocalDate.now(zone)", "",
         "  def isFuture(date: LocalDate): Boolean = date.isAfter(today)", "",
         "  /** Valores de la fila tal como llegaron (split con -1: conserva columnas vacías al final). */",
         f"  def split(row: String): Array[String] = Option(row).getOrElse(\"\").split(java.util.regex.Pattern.quote({PU}_CONSTANTS.FIELD_DELIMITER), -1)", "",
         "  private def value(values: Array[String], order: Int): String =",
         "    if (order >= 1 && order <= values.length) Option(values(order - 1)).getOrElse(\"\").trim else \"\"", "",
         "  // ------------------------------------------------------------------------------------------ nombre de archivo",
         f"  private val fileNamePattern = {PU}_FILENAME_PATTERNS.FILENAME_REGEX.r.pattern", "",
         "  case class FileNameInfo(prefix: String, period: YearMonth, received: Instant)", "",
         "  def parseFileName(fileName: String): Option[FileNameInfo] = Try {",
         "    val m = fileNamePattern.matcher(FilenameUtils.getName(Option(fileName).getOrElse(\"\")))",
         "    if (!m.matches()) None",
         "    else {",
         f"      val period = YearMonth.parse(m.group({PU}_FILENAME_PATTERNS.GROUP_PERIOD), DateTimeFormatter.ofPattern({PU}_FILENAME_PATTERNS.PERIOD_FORMAT).withResolverStyle(ResolverStyle.STRICT))",
         f"      val local = java.time.LocalDateTime.parse(m.group({PU}_FILENAME_PATTERNS.GROUP_TIMESTAMP), DateTimeFormatter.ofPattern({PU}_FILENAME_PATTERNS.TIMESTAMP_FORMAT).withResolverStyle(ResolverStyle.STRICT))",
         f"      val offset = ZoneOffset.of(m.group({PU}_FILENAME_PATTERNS.GROUP_OFFSET).patch(3, \":\", 0))",
         f"      Some(FileNameInfo(Option(m.group({PU}_FILENAME_PATTERNS.GROUP_PREFIX)).getOrElse(\"\"), period, local.toInstant(offset)))",
         "    }", "  }.toOption.flatten", "",
         "  def validateFilename(fileName: String, now: Instant): Set[String] = {",
         f"    import {PU}_ERROR_FILENAME_CONSTANTS._",
         f"    val prefix = {PU}_ERROR_PREFIX.FILE_NAME",
         "    parseFileName(fileName) match {",
         "      case None => Set(prefix + ERROR_CODE_FOR_FILENAME_FORMAT)",
         "      case Some(info) =>",
         "        val errors = scala.collection.mutable.LinkedHashSet[String]()"]
    if nombre.get("periodo_no_futuro"):
        L.append("        if (info.period.isAfter(YearMonth.from(now.atZone(zone)))) errors += prefix + ERROR_CODE_FOR_FILENAME_FUTURE_PERIOD")
    if nombre.get("recepcion_no_futura"):
        L.append("        if (info.received.isAfter(now)) errors += prefix + ERROR_CODE_FOR_FILENAME_FUTURE_RECEIVED_DATE")
    if nombre.get("recepcion_desde_inicio_periodo"):
        L.append("        if (info.received.atZone(zone).toLocalDate.isBefore(info.period.atDay(1))) errors += prefix + ERROR_CODE_FOR_FILENAME_RECEIVED_BEFORE_PERIOD")
    L += ["        errors.toSet", "    }", "  }", "",
          "  def receivedDate(fileName: String): Long = parseFileName(fileName).map(_.received.toEpochMilli).getOrElse(0L)", "",
          "  def fileAsOfDate(fileName: String): Long = parseFileName(fileName).map { info =>",
          f"    val day = if ({PU}_FILENAME_PATTERNS.FILE_AS_OF_DATE_LAST_DAY) info.period.atEndOfMonth else info.period.atDay(1)",
          "    day.atStartOfDay(zone).toInstant.toEpochMilli", "  }.getOrElse(0L)", "",
          f"  def fileTag(fileName: String): String = parseFileName(fileName).flatMap(i => {PU}_FILENAME_PATTERNS.FILE_TAG_BY_PREFIX.get(i.prefix)).getOrElse(\"\")", "",
          "  // -------------------------------------------------------------------------------------------------- header",
          "  def isHeaderRow(row: String): Boolean =",
          f"    comparable(value(split(row), 1)) == comparable({PU}_HEADER_FIELDS.ALL.head)", "",
          "  /** Header: los nombres de columna en orden, sin distinguir mayúsculas ni tildes. */",
          "  def validateHeader(header: String): Set[String] = {",
          f"    import {PU}_ERROR_HEADER_CONSTANTS._",
          f"    val prefix = {PU}_ERROR_PREFIX.HEADER",
          "    val raw = Option(header).getOrElse(\"\")",
          "    if (raw.trim.isEmpty) Set(prefix + ERROR_CODE_FOR_HEADER_EMPTY)",
          f"    else if (split(raw).map(comparable).toSeq != {PU}_HEADER_FIELDS.ALL.map(comparable)) Set(prefix + ERROR_CODE_FOR_HEADER_INCORRECT)",
          "    else Set.empty", "  }", "",
          "  // -------------------------------------------------------------------------------------------------- filtro",
          "  def shouldFilterRow(row: String): Boolean = {",
          "    val raw = Option(row).getOrElse(\"\")"]
    filtro = spec["filtro_filas"]
    if filtro.get("campo"):
        L += [f"    if (raw.trim.isEmpty) {PU}_FIELD_RULES.FILTER_EMPTY_LINES",
              f"    else {PU}_FIELD_RULES.FILTER_FIELD_VALUES.contains(value(split(raw), {PU}_FIELD_RULES.FILTER_FIELD_ORDER))"]
    else:
        L.append(f"    raw.trim.isEmpty && {PU}_FIELD_RULES.FILTER_EMPTY_LINES")
    L += ["  }", "",
          "  // -------------------------------------------------------------------------------------------------- registro",
          f"  def hasExpectedColumns(values: Array[String]): Boolean = values.length == {PU}_CONSTANTS.NUMBER_OF_FIELDS", "",
          f"  def structureError: String = {PU}_ERROR_PREFIX.BODY + {PU}_ERROR_RECORD_CONSTANTS.ERROR_CODE_FOR_RECORD_STRUCTURE", "",
          f"  def internalError: String = {PU}_ERROR_PREFIX.BODY + {PU}_ERROR_RECORD_CONSTANTS.ERROR_CODE_FOR_RECORD_INTERNAL", "",
          "  /** Mapa campo -> valor RECIBIDO (sin recortar), con la clave de salida de config.json. Es validatedRecordJson. */",
          "  def publishedMap(values: Array[String], outputName: String => String): scala.collection.mutable.LinkedHashMap[String, String] = {",
          "    val m = scala.collection.mutable.LinkedHashMap[String, String]()",
          f"    {PU}_FIELD_NAMES.values.toSeq.foreach(f => m.put(outputName(f.toString), if (f.id < values.length) Option(values(f.id)).getOrElse(\"\") else \"\"))",
          "    m", "  }", "",
          "  /** Mapa campo -> valor recortado, con la misma clave (lo que validan los validadores de campo). */",
          "  def trimmedMap(values: Array[String], outputName: String => String): scala.collection.mutable.LinkedHashMap[String, String] =",
          "    publishedMap(values, outputName).map { case (k, v) => k -> v.trim }", ""]
    # reglas entre campos
    L += ["  // ------------------------------------------------------------------------------------- reglas entre campos",
          "  /** Reglas de la spec §4. Una regla no se evalúa si alguno de sus campos ya tiene error. */",
          "  def validateCrossFieldRules(values: Array[String], fieldErrors: scala.collection.Map[Integer, Set[String]]): Set[String] = {",
          "    def hasError(order: Int): Boolean = fieldErrors.get(Integer.valueOf(order)).exists(_.nonEmpty)",
          "    def v(order: Int): String = value(values, order)",
          f"    def code(order: Int, error: String): String = generateErrorCode(order, error, {PU}_ERROR_PREFIX.BODY)",
          "    val errors = scala.collection.mutable.LinkedHashSet[String]()"]
    for r in spec["reglas_entre_campos"]:
        campo_err = campo_error_de_regla(r)
        e = next(x for x in plan["por_campo"][campo_err]["errores"] if x["tipo"] == "regla" and x["regla"]["id"] == r["id"])
        err = f"{c['validation']}.common.FieldError.E_{e['n']:02d}.code"
        o = lambda campo: f"{PU}_FIELD_ORDER.{campo}"  # noqa: E731
        k = regla_const(r)
        L.append(f"    // {r['id']} ({r['tipo']})")
        if r["tipo"] == "correspondencia_catalogo":
            cc, cn = r["campo_codigo"], r["campo_nombre"]
            cols = ", ".join(f"{PU}_LOOKUP_CONSTANTS.{nombre_columna(x)}" for x in columnas_nombre(r))
            norm = "divipola" if r.get("comparacion") == "divipola" else "comparable"
            corto = ".flatMap(n => Seq(n, shortName(n)))" if r.get("nombre_corto") else ""
            L += [f"    if (!hasError({o(cc)}) && !hasError({o(cn)}) && v({o(cc)}).nonEmpty && v({o(cn)}).nonEmpty) {{",
                  f"      val expected = Seq({cols}).flatMap(col => lookupValue({PU}_LOOKUP_CONSTANTS.{nombre_tabla(r['tabla'])}, {PU}_LOOKUP_CONSTANTS.{nombre_columna(r['columna_clave'])}, v({o(cc)}), col)){corto}",
                  "      // Sin fila para el código no se reporta aquí: lo diagnostica el catálogo del campo código.",
                  f"      if (expected.nonEmpty && !expected.map({norm}).contains({norm}(v({o(cn)})))) errors += code({o(cn)}, {err})",
                  "    }"]
        elif r["tipo"] == "prefijo_de_codigo":
            cc, cp = r["campo_codigo"], r["campo_prefijo"]
            L += [f"    if (!hasError({o(cc)}) && !hasError({o(cp)}) && v({o(cc)}).nonEmpty && v({o(cp)}).nonEmpty) {{",
                  f"      val full = (\"0\" * {PU}_RULE_CONSTANTS.{k}_CODE_LENGTH + v({o(cc)})).takeRight({PU}_RULE_CONSTANTS.{k}_CODE_LENGTH)",
                  f"      val prefix = (\"0\" * {PU}_RULE_CONSTANTS.{k}_PREFIX_LENGTH + v({o(cp)})).takeRight({PU}_RULE_CONSTANTS.{k}_PREFIX_LENGTH)",
                  f"      if (!full.startsWith(prefix)) errors += code({o(cp)}, {err})",
                  "    }"]
        elif r["tipo"] == "valor_con_codigo_propio":
            cf = r["campo"]
            L.append(f"    if ({PU}_RULE_CONSTANTS.{k}_VALUES.contains(v({o(cf)}))) errors += code({o(cf)}, {err})")
        elif r["tipo"] == "solo_ceros":
            cf = r["campo"]
            L.append(f"    if (!hasError({o(cf)}) && withoutSpaces(v({o(cf)})).matches(\"0+\")) errors += code({o(cf)}, {err})")
        elif r["tipo"] == "rango_por_tipo":   # HF-183
            ct, cn = spec["estandar_colombia"]["identificacion"]["campo_tipo"], r["campo"]
            L += ["    // No se evalúa si el tipo o el número ya tienen error, si el número viene en ceros o si el tipo no tiene",
                  "    // homologación (lo reporta el validador del tipo).",
                  f"    if (!hasError({o(ct)}) && !hasError({o(cn)}) && v({o(cn)}).nonEmpty && !withoutSpaces(v({o(cn)})).matches(\"0+\")) {{",
                  "      standardizedIdType(values).foreach { tipo =>",
                  f"        if (!idNumberInRange(tipo, standardizedIdNumber(values))) errors += code({o(cn)}, {err})",
                  "      }", "    }"]
    L += ["    errors.toSet", "  }", ""]
    # duplicados y guard-rails
    clave = dup.get("clave") or []
    partes = ", ".join(normalizacion(next(x for x in campos if x["nombre"] == k), P,
                                     f"value(values, {PU}_FIELD_ORDER.{k})") for k in clave)
    L += ["  // ------------------------------------------------------------------------------------- duplicados y guard-rails",
          "  /** Clave de duplicado normalizada; sin todos sus campos, una clave única (no se agrupa con otros). */",
          "  def duplicateKey(values: Array[String]): Array[Any] = {",
          f"    val parts = Seq[String]({partes})",
          f"    if (parts.isEmpty || parts.exists(_.isEmpty)) Array[Any]({PU}_DUPLICATES.NO_KEY, java.util.UUID.randomUUID().toString)",
          "    else parts.toArray[Any]", "  }", ""]
    asof = next(x for x in campos if x["nombre"] == gr["as_of_date"])
    if asof["tipo"] == "fecha":
        L += ["  /** asOfDate del registro (inicio del día en la zona de la fuente); None si la fecha no es válida. */",
              "  def asOfDate(values: Array[String]): Option[Long] =",
              f"    parseDate(value(values, {PU}_FIELD_ORDER.{asof['nombre']}), {PU}_FIELD_RULES.{asof['nombre']}_DATE_FORMATS, {PU}_FIELD_RULES.{asof['nombre']}_OPTIONAL_TIME).map(_.atStartOfDay(zone).toInstant.toEpochMilli)", ""]
    else:
        L += ["  def asOfDate(values: Array[String]): Option[Long] = None", ""]
    ident = spec["estandar_colombia"].get("identificacion")
    if ident:
        L += render_identificacion(spec, ident)
    else:
        L += [f"  def subscriberRelation(values: Array[String]): String = value(values, {PU}_FIELD_ORDER.{gr['subscriber_relation']})", ""]
    L += [
          "  /** Índice del evento a conservar: mayor asOfDate; empate, mayor eventId. */",
          "  def indexToKeep(candidates: Seq[(Long, String)]): Int =",
          "    if (candidates.isEmpty) -1 else candidates.zipWithIndex.maxBy { case ((date, tie), _) => (date, tie) }._2",
          "}", ""]
    return "\n".join(L)


def render_identificacion(spec: dict, ident: dict) -> list[str]:
    """HF-183: tipo y número estandarizados, rango por tipo (7_ID_TYPE_NH) y subscriberRelation con valores
    estandarizados (QA de Experian, Julio Morales, 2026-12-18)."""
    c = ctx(spec)
    PU = c["PU"]
    ct, cn, h = ident["campo_tipo"], ident["campo_numero"], ident.get("homologacion")
    LK = f"{PU}_LOOKUP_CONSTANTS"
    if h:
        tipo = [f"  /** Tipo de documento estandarizado de Experian: columna «{h['columna_tipo']}» del {h['tabla']} para el tipo recibido.",
                "    * None si el tipo no tiene homologación o el catálogo no responde. */",
                "  def standardizedIdType(values: Array[String]): Option[String] = {",
                f"    val tipo = value(values, {PU}_FIELD_ORDER.{ct})",
                "    if (tipo.isEmpty) None",
                f"    else lookupValue({LK}.{nombre_tabla(h['tabla'])}, {LK}.{nombre_columna(h['columna_clave'])}, tipo,",
                f"      {LK}.{nombre_columna(h['columna_tipo'])}).map(_.trim).filter(_.nonEmpty)", "  }", ""]
    else:
        tipo = ["  /** El tipo de documento ya llega con el código de Experian (sin catálogo de homologación). */",
                "  def standardizedIdType(values: Array[String]): Option[String] =",
                f"    Option(value(values, {PU}_FIELD_ORDER.{ct})).map(_.trim).filter(_.nonEmpty)", ""]
    return tipo + [
        "  /** Número de documento estandarizado: sin espacios, sin ceros a la izquierda y con las letras en mayúscula. */",
        "  def standardizedIdNumber(values: Array[String]): String =",
        f"    withoutLeadingZeros(withoutSpaces(value(values, {PU}_FIELD_ORDER.{cn}))).toUpperCase(java.util.Locale.ROOT)", "",
        f"  /** Rango del número por tipo, según el {ident['tabla_rangos']} (misma semántica que GddUtils.checkIdNumberRangeFromLookup):",
        "    * válido si cae en el primer rango o, cuando existe, en el segundo. Un tipo sin rango en el catálogo, un número",
        "    * no numérico (p. ej. pasaporte) o un catálogo que no responde no se rechazan aquí. */",
        "  def idNumberInRange(standardizedType: String, standardizedNumber: String): Boolean = {",
        f"    if (!standardizedNumber.matches({PU}_FIELD_RULES.NUMERIC_PATTERN)) true",
        "    else {",
        "      val n = BigInt(standardizedNumber)",
        "      def column(c: String): List[String] =",
        f"        Try(lookup({LK}.{nombre_tabla(ident['tabla_rangos'])}, Map({LK}.{nombre_columna('code/text')} -> standardizedType), c)).toOption",
        "          .getOrElse(Nil).map(x => Option(x).getOrElse(\"\").replace(\".\", \"\").trim)",
        f"      def isNumber(x: String): Boolean = x.matches({PU}_FIELD_RULES.NUMERIC_PATTERN)",
        "      def within(mins: List[String], maxs: List[String]): Boolean = mins.zip(maxs).exists {",
        "        case (min, max) if min.isEmpty || max.isEmpty => true",
        "        case (min, max) if isNumber(min) && isNumber(max) => BigInt(min) <= n && n <= BigInt(max)",
        "        case _ => false",
        "      }",
        f"      val min1 = column({LK}.{nombre_columna(COLUMNAS_RANGO[0])})",
        f"      val max1 = column({LK}.{nombre_columna(COLUMNAS_RANGO[1])})",
        "      if (min1.isEmpty || max1.isEmpty) true",
        "      else {",
        f"        val min2 = column({LK}.{nombre_columna(COLUMNAS_RANGO[2])})",
        f"        val max2 = column({LK}.{nombre_columna(COLUMNAS_RANGO[3])})",
        "        within(min1, max1) || (min2.exists(_.nonEmpty) && max2.exists(_.nonEmpty) && within(min2, max2))",
        "      }", "    }", "  }", "",
        "  /** Campos estandarizados que se publican en el evento validado, con los nombres comunes de",
        "    * common.constants.Constants (como RSH y MURIC). Sin homologación del tipo, standardizedIdType queda vacío. */",
        "  def standardizedFields(values: Array[String]): Map[String, String] =",
        "    Map(STANDARDIZED_ID_TYPE -> standardizedIdType(values).getOrElse(\"\"), STANDARDIZED_ID_NUMBER -> standardizedIdNumber(values))", "",
        "  /** subscriberRelation = standardizedIdType_standardizedIdNumber, con los mismos valores que se publican. Si el tipo",
        "    * no tiene homologación, el registro ya va rechazado por el validador del tipo y se devuelve el número",
        "    * estandarizado: nunca un tipo sin estandarizar. */",
        "  def subscriberRelation(standardized: Map[String, String]): String = {",
        "    val tipo = standardized.getOrElse(STANDARDIZED_ID_TYPE, \"\")",
        "    val numero = standardized.getOrElse(STANDARDIZED_ID_NUMBER, \"\")",
        f"    if (tipo.nonEmpty && numero.nonEmpty) tipo + {PU}_SUBSCRIBER_RELATION.SEPARATOR + numero else numero",
        "  }", "",
        "  def subscriberRelation(values: Array[String]): String = subscriberRelation(standardizedFields(values))", ""]


def render_metrics(spec: dict) -> str:
    c = ctx(spec)
    P, PU = c["P"], c["PU"]
    return "\n".join([cab(spec), f"package {c['pkg']}.metrics", "",
                      "import com.experian.edf.oxygen.domain.internal.events.QualityScore",
                      "import com.experian.edf.oxygen.validator.internal.ObjectError",
                      f"import {c['pkg']}.{P}Constants.{PU}_QUALITY_SCORE", "",
                      "/** RQS = 0 si el registro tiene un error de severidad anulante (la severidad viene del 199). */",
                      f"object {P}QualityScorePlaceHolder {{", "",
                      "  def appendQualityScore(errorList: Array[ObjectError]): Array[QualityScore] = {",
                      f"    val nullified = errorList.exists(e => {PU}_QUALITY_SCORE.NULLIFYING_LEVELS.contains(Option(e.errorLevel).getOrElse(\"\").trim))",
                      f"    Array(QualityScore({PU}_QUALITY_SCORE.NAME, if (nullified) 0.0 else 1.0))", "  }", "}", ""])


def render_event(spec: dict) -> str:
    c = ctx(spec)
    P = c["P"]
    return "\n".join([cab(spec), f"package {c['pkg']}", "",
                      "import scala.collection.JavaConverters._", "",
                      "import com.experian.edf.oxygen.utils.JsonUtils",
                      f"import {c['validation']}.ValidatedEvent",
                      f"import {c['pkg']}.config.{P}DelimitedConfig",
                      f"import {c['pkg']}.validator.{P}Validator", "",
                      "/** Evento validado construido desde la línea cruda. validatedRecordJson publica el valor RECIBIDO, sin",
                      "  * recortar, con la clave de salida de config.json (contrato con Curation), más los campos estandarizados",
                      "  * standardizedIdType y standardizedIdNumber que arma el processor (patrón de RSHValidatedEvent: se calculan una",
                      "  * vez al crear el evento, no al escribirlo). Ningún accesor lanza. */",
                      f"class {P}ValidatedEvent(rec: String, standardized: Map[String, String] = Map.empty) extends ValidatedEvent(rec) {{", "",
                      f"  val valores: Array[String] = {P}Validator.split(rec)", "",
                      "  def comoMapa: java.util.Map[String, String] =",
                      f"    ({P}Validator.publishedMap(valores, f => {P}DelimitedConfig.getFieldName(f)) ++= standardized).asJava", "",
                      "  /** Conserva los campos estandarizados solo si es la misma línea; nunca los de otro registro. */",
                      "  override def read(rawRecord: String): ValidatedEvent =",
                      f"    new {P}ValidatedEvent(rawRecord, if (rawRecord == rec) standardized else Map.empty)", "",
                      "  override def write: String = JsonUtils.toJson(comoMapa)", "}", ""])


def render_metadata(spec: dict) -> str:
    """HF-183: metadata en event/metadata/<P>MetaData.scala con la estructura que leen los reportadores de DOT
    (fileType, subSubscriber, minFrequency, additionalInformation, fileLoadType), como SISBENMetaData."""
    c = ctx(spec)
    P, PU = c["P"], c["PU"]
    md = spec["estandar_colombia"]["metadata_dot"]
    return "\n".join([cab(spec), f"package {c['validation']}.event.metadata", "",
                      "import com.experian.edf.oxygen.domain.internal.{FileMetadata, Frequency}",
                      f"import {c['validation']}.util.constants.FileMetadataConstants.{{FILE_DATA_TYPE, FILE_SPLIT_IND, PROCESS_TYPE, SUB_SUBSCRIBER_CODE}}",
                      f"import {c['pkg']}.{P}Constants.{{{PU}_CONSTANTS, {PU}_METADATA}}",
                      f"import {c['pkg']}.validator.{P}Validator", "",
                      f"/** Metadata del archivo de {spec['fuente']['Fuente']} en la ruta y con la estructura que leen los reportadores de DOT.",
                      "  * Las fechas salen del nombre del archivo; nunca lanza: si el nombre no coincide, las fechas quedan en 0. */",
                      f"class {P}MetaData(fileName: String, headers: Array[String]) extends FileMetadata(fileName, headers) {{",
                      f"  override def headerRowCount: Int = {PU}_CONSTANTS.HEADER_ROWS", "",
                      f"  override val receivedDate: Long = {P}Validator.receivedDate(fileName)",
                      f"  override val fileAsOfDate: Long = {P}Validator.fileAsOfDate(fileName)",
                      f"  override val dataSource: String = {PU}_CONSTANTS.DATA_SOURCE",
                      f"  override val fileType = {PU}_METADATA.FILE_TYPE",
                      f"  override val subscriber: String = {PU}_CONSTANTS.SUBSCRIBER",
                      f"  override val subSubscriber: String = {PU}_CONSTANTS.SUBSCRIBER",
                      "  override val additionalInformation = Map(",
                      f"    FILE_DATA_TYPE -> {PU}_METADATA.FILE_DATA_TYPE,",
                      f"    PROCESS_TYPE -> {PU}_METADATA.PROCESS_TYPE,",
                      f"    FILE_SPLIT_IND -> {PU}_METADATA.FILE_SPLIT_IND,",
                      "    SUB_SUBSCRIBER_CODE -> subSubscriber)",
                      f"  override val minFrequency = Frequency.{md['frecuencia_minima']}",
                      f"  override val fileTag: String = {P}Validator.fileTag(fileName)",
                      f"  val fileLoadType: String = {PU}_METADATA.FILE_LOAD_TYPE", "}", ""])


def render_processor(spec: dict) -> str:
    c = ctx(spec)
    P, PU = c["P"], c["PU"]
    v = c["validation"]
    return "\n".join([
        cab(spec), f"package {c['pkg']}.processor", "",
        "import java.time.Instant", "",
        "import scala.collection.mutable",
        "import scala.util.control.NonFatal", "",
        "import com.experian.edf.oxygen.domain.TaggedValidatedEvent",
        "import com.experian.edf.oxygen.domain.internal.{DomainData, FileMetadata, Payload}",
        "import com.experian.edf.oxygen.domain.internal.events.QualityScore",
        "import com.experian.edf.oxygen.domain.internal.processors.ProcessorContext",
        "import com.experian.edf.oxygen.exception.MalformedFileException",
        f"import {v}.{{ValidatedEvent, ValidatedEventValueObject, ValidationContext, ValidationProcessor}}",
        f"import {v}.common.{{StatelessRecord, ValidationEngine}}",
        f"import {v}.util.constants.LookupUtil",
        f"import {v}.util.validation.ErrorSeverityUtil.addErrorSeverity",
        "import com.experian.edf.oxygen.validator.internal.{ObjectError, ValidationData, ValidationError, ValidationResult, ValidationSuccess}",
        f"import {c['pkg']}.{P}Constants.{{{PU}_CONSTANTS, {PU}_DUPLICATES, {PU}_ERROR_PREFIX}}",
        f"import {c['pkg']}.{P}ValidatedEvent",
        f"import {c['pkg']}.config.{P}DelimitedConfig",
        f"import {c['pkg']}.metrics.{P}QualityScorePlaceHolder.appendQualityScore",
        f"import {v}.event.metadata.{P}MetaData",
        f"import {c['pkg']}.validator.{P}Validator",
        "import org.slf4j.LoggerFactory.getLogger", "",
        f"/** Processor de {spec['fuente']['Fuente']} con el estándar de Colombia: los validadores de campo devuelven el consecutivo",
        "  * (FieldError.E_nn), ValidationEngine arma <PREFIJO>VB<campo><error> y addErrorSeverity toma la severidad y la",
        f"  * descripción del catálogo {ARCHIVO_199} (S3). Ningún código, severidad ni mensaje está escrito aquí. */",
        f"class {P}ValidationProcessor(context: ProcessorContext) extends ValidationProcessor(context) {{", "",
        "  @transient private lazy val logger = getLogger(this.getClass)", "",
        "  private val fileName: String = Option(context.fileName).getOrElse(\"\")",
        "  private val headers: Array[String] = Option(context.headers).getOrElse(Array.empty[String])", "",
        f"  override val outputEventType: Int = {PU}_CONSTANTS.EVENT_TYPE", "",
        f"  private val duplicateMark = ObjectError({PU}_DUPLICATES.DUPLICATE_ERROR_FIELD, {PU}_DUPLICATES.DUPLICATE_ERROR_CODE, \"\", \"\")", "",
        "  private def result(codes: Set[String]): ValidationResult = {",
        "    LookupUtil.init(context)",
        "    if (codes.isEmpty) new ValidationSuccess(new ValidationData, Array.empty[ObjectError])",
        "    else new ValidationError(new ValidationData, addErrorSeverity(codes))", "  }", "",
        "  @throws(classOf[MalformedFileException])",
        f"  override def createFileMetadata: FileMetadata = new {P}MetaData(fileName, headers)", "",
        f"  override def isHeaderRow(row: String): Boolean = {P}Validator.isHeaderRow(row)", "",
        "  override def isFooterRow(row: String): Boolean = false", "",
        f"  override def shouldFilterRow(row: String): Boolean = {P}Validator.shouldFilterRow(row)", "",
        "  override def validateFilename(validationContext: ValidationContext): ValidationResult =",
        f"    result({P}Validator.validateFilename(fileName, Instant.now()))", "",
        "  override def validateHeader(validationContext: ValidationContext): ValidationResult =",
        f"    result({P}Validator.validateHeader(headers.headOption.getOrElse(\"\")))", "",
        "  override def validateFooter(validationContext: ValidationContext): ValidationResult =",
        "    new ValidationSuccess(new ValidationData, Array.empty[ObjectError])", "",
        "  override def enrichEventWithPayload(event: ValidatedEvent): Payload = new Payload(Map[String, String]())", "",
        "  override def createValidatedEvents(rawRecord: String, validationContext: ValidationContext): Array[ValidatedEventValueObject] = {",
        "    LookupUtil.init(context)",
        "    val raw = Option(rawRecord).getOrElse(\"\")",
        f"    val values = {P}Validator.split(raw)",
        "    // Campos estandarizados calculados una sola vez: se publican en el evento y arman el subscriberRelation.",
        "    val standardized: Map[String, String] =",
        f"      try {P}Validator.standardizedFields(values)",
        "      catch { case NonFatal(_) => Map.empty[String, String] }",
        f"    val event = new {P}ValidatedEvent(raw, standardized)",
        "    val codes: Set[String] = try {",
        f"      if (!{P}Validator.hasExpectedColumns(values)) Set({P}Validator.structureError)",
        "      else {",
        f"        val fields = {P}Validator.trimmedMap(values, f => {P}DelimitedConfig.getFieldName(f))",
        "        val record = StatelessRecord(fields, mutable.LinkedHashMap.empty[String, Any])",
        "        val (_, fieldErrors) = ValidationEngine.validateFieldsFunctional(record, "
        f"{P}DelimitedConfig.configMap, {PU}_ERROR_PREFIX.BODY, Option({P}DelimitedConfig.recordList))",
        f"        fieldErrors.values.flatten.toSet ++ {P}Validator.validateCrossFieldRules(values, fieldErrors)",
        "      }",
        "    } catch {",
        "      // Sin PII en el log: solo el código.",
        "      case NonFatal(_) =>",
        f"        logger.warn(s\"Error interno al validar un registro; codigo=${{{P}Validator.internalError}}\")",
        f"        Set({P}Validator.internalError)",
        "    }",
        "    val errors: Array[ObjectError] = addErrorSeverity(codes)",
        "    val scores: Array[QualityScore] = appendQualityScore(errors)",
        f"    Array(new ValidatedEventValueObject(event, Some(DomainData({P}Validator.asOfDate(values), {P}Validator.subscriberRelation(standardized))), scores, errors))",
        "  }", "",
        "  override def subscriberRelation(pendingValidatedEvent: TaggedValidatedEvent): String = pendingValidatedEvent.subscriberRelation", "",
        "  override def contextPredicates(pendingTaggedValidatedEvent: TaggedValidatedEvent): Map[String, (String, String, String, Int)] = Map.empty", "",
        "  override def keysForDuplicate(rawRecord: ValidatedEvent): Array[Any] = rawRecord match {",
        f"    case e: {P}ValidatedEvent => {P}Validator.duplicateKey(e.valores)",
        f"    case other => Array[Any]({PU}_DUPLICATES.NO_KEY, System.identityHashCode(other))",
        "  }", "",
        "  /** deDupVersion = EXTN: se conserva el de mayor asOfDate; empate, mayor eventId. Los demás llevan OxygenDuplicate. */",
        "  override def listDuplicateEvents(events: List[TaggedValidatedEvent]): List[TaggedValidatedEvent] =",
        "    if (events.size < 2) events",
        "    else {",
        f"      val keep = {P}Validator.indexToKeep(events.map(e => (e.asOfDate, Option(e.eventId).getOrElse(\"\"))))",
        "      events.zipWithIndex.map {",
        "        case (tve, i) if i == keep => tve",
        "        case (tve, _) => tve.copy(errorCodes = tve.errorCodes :+ duplicateMark)",
        "      }",
        "    }",
        "}", ""])


def render_tests(spec: dict, plan: dict) -> str:
    """Pruebas de los validadores de campo con el fixture sintético: cada caso con un solo código esperado debe dar el
    código NUEVO del plan (traducido desde el código anterior del caso). Sin lookup del motor: catálogo en memoria."""
    c = ctx(spec)
    P, PU = c["P"], c["PU"]
    fx = spec["fixture"]
    campos = sorted(spec["campos"], key=lambda x: x["posicion"])
    base = fx["registro_base"]
    tablas: dict[str, list] = {}
    for cat in spec["catalogos"]:
        tablas[cat["tabla"]] = [dict(zip(cat["columnas"], f)) for f in cat["filas_sinteticas"]]
    lineas_cat = []
    for t, filas in tablas.items():
        lineas_cat.append(f"    {s(t)} -> Seq(" + ", ".join(
            "Map(" + ", ".join(f"{s(k)} -> {s(v)}" for k, v in f.items()) + ")" for f in filas) + ")")
    anterior_a_nuevos: dict[str, list[str]] = {}
    for f in plan["filas"]:
        if f["codigo_anterior"]:
            anterior_a_nuevos.setdefault(f["codigo_anterior"], []).append(f["codigo"])
    pruebas = []
    for caso in fx["casos"]:
        esp = caso.get("esperado") or {}
        if esp.get("filtrado") or "linea" in caso or caso.get("columnas") or caso.get("columnas_extra"):
            continue
        codigos = esp.get("codigos") or []
        if len(codigos) > 1:
            continue
        valores = list(base)
        for k, val in (caso.get("cambios") or {}).items():
            pos = next(x["posicion"] for x in campos if x["nombre"] == k)
            valores[pos - 1] = val
        linea = spec["archivo"]["delimitador"].join(valores)
        if codigos:
            candidatos = anterior_a_nuevos.get(codigos[0], [])
            esperado = "Set(" + ", ".join(s(x) for x in candidatos) + ")"
            check = f"assert(codes.size == 1 && {esperado}.contains(codes.head), s\"{caso['id']}: $codes\")"
        else:
            check = f"assert(codes.isEmpty, s\"{caso['id']}: $codes\")"
        pruebas.append(f"  test({s(caso['id'] + ': ' + caso.get('descripcion', ''))}) {{\n"
                       f"    val codes = validate({s(linea)})\n    {check}\n  }}\n")
    return "\n".join([
        cab(spec), f"package {c['pkg']}", "",
        "import scala.collection.mutable", "",
        f"import {c['validation']}.common.{{StatelessRecord, ValidationEngine}}",
        f"import {c['pkg']}.{P}Constants.{PU}_ERROR_PREFIX",
        f"import {c['pkg']}.config.{P}DelimitedConfig",
        f"import {c['pkg']}.validator.{P}Validator",
        "import org.junit.runner.RunWith",
        "import org.scalatest.funsuite.AnyFunSuite",
        "import org.scalatestplus.junit.JUnitRunner", "",
        "/** Validadores de campo y reglas entre campos con el fixture SINTÉTICO del insumo. Cada código esperado es el código",
        "  * nuevo del plan de códigos (docs/plan-codigos). Catálogos en memoria: no usa el lookup del motor. */",
        "@RunWith(classOf[JUnitRunner])",
        f"class {P}FieldValidatorsSpec extends AnyFunSuite {{", "",
        "  private val tablas: Map[String, Seq[Map[String, String]]] = Map(",
        ",\n".join(lineas_cat), "  )", "",
        f"  {P}Validator.lookup = (table, keys, column) => {{",
        "    val filas = tablas.getOrElse(table, Seq.empty).filter(f => keys.forall { case (k, v) => f.get(k).contains(v) })",
        "    if (filas.isEmpty) List(\"\") else filas.map(_.getOrElse(column, \"\")).toList", "  }", "",
        "  private def validate(line: String): Set[String] = {",
        f"    val values = {P}Validator.split(line)",
        f"    val fields = {P}Validator.trimmedMap(values, f => {P}DelimitedConfig.getFieldName(f))",
        "    val record = StatelessRecord(fields, mutable.LinkedHashMap.empty[String, Any])",
        f"    val (_, errors) = ValidationEngine.validateFieldsFunctional(record, {P}DelimitedConfig.configMap, {PU}_ERROR_PREFIX.BODY, Option({P}DelimitedConfig.recordList))",
        f"    errors.values.flatten.toSet ++ {P}Validator.validateCrossFieldRules(values, errors)", "  }", "",
        "\n".join(pruebas),
        "  test(\"header esperado no produce codigos\") {",
        f"    assert({P}Validator.validateHeader({s(spec['archivo']['delimitador'].join(alias_de(x) for x in campos))}).isEmpty)",
        "  }", "",
        "  test(\"header vacio produce el codigo VH de encabezado vacio\") {",
        f"    assert({P}Validator.validateHeader(\"\") == Set({PU}_ERROR_PREFIX.HEADER + {c['pkg']}.{P}Constants.{PU}_ERROR_HEADER_CONSTANTS.ERROR_CODE_FOR_HEADER_EMPTY))",
        "  }", "}", ""])


def render_config_json(spec: dict) -> str:
    est = spec["estandar_colombia"]
    campos = sorted(spec["campos"], key=lambda x: x["posicion"])
    return json.dumps({est["seccion_config"]: {x["nombre"]: clave_salida(spec, x) for x in campos}},
                      ensure_ascii=False, indent=2) + "\n"


# --------------------------------------------------------------------------------------------- generación
def entrega_ambiente(spec: dict) -> tuple[dict[str, str], dict]:
    """HF-180: lo que la fuente necesita en los archivos que lee el ambiente (no en el código): el elemento de
    configs/validation-application.conf (filePattern, processor, validate, metrics), los lookups nuevos de
    configs/validation-lookup.conf y el CSV de las tablas nuevas. Se toman del generador genérico con el perfil de rama
    (archivos_entrega, HF-163), que es el que ya conoce esos archivos: el código cambia de estilo, el registro no."""
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        base = Path(tmp)
        rt.render_all(spec, base)
        entrega = json.loads((base / "entrega" / "entrega.json").read_text(encoding="utf-8"))
        archivos = {}
        for ruta in (base / "entrega").rglob("*"):
            rel = ruta.relative_to(base).as_posix()
            if ruta.is_file() and rel != "entrega/entrega.json":
                archivos[rel] = ruta.read_text(encoding="utf-8")
    return archivos, entrega


def generar(spec: dict, out: Path, insumo: Path | None = None, catalogo_199: Path | None = None) -> dict:
    errores = rt.verify_spec(spec) + verificar_entrada(spec)
    if errores:
        raise ErrorEstandar("el source-spec no pasa la verificación:\n  - " + "\n  - ".join(errores))
    plan = plan_codigos(spec)
    cabecera = CABECERA_199
    if catalogo_199 is not None:
        cabecera, filas = leer_199(catalogo_199)
        conflicto = verificar_contra_199(plan, cabecera, filas)
        if conflicto:
            raise ErrorEstandar("conflicto con el catálogo 199 real:\n  - " + "\n  - ".join(conflicto))
    c = ctx(spec)
    P, ruta, fuente = c["P"], c["ruta"], c["fuente"]
    main = f"src/main/scala/{ruta}"
    archivos: dict[str, str] = {
        f"{main}/{P}Constants.scala": render_constants(spec, plan),
        f"{main}/config/{P}DelimitedConfig.scala": render_config(spec, plan),
        f"{main}/validator/{P}Validator.scala": render_validator(spec, plan),
        f"src/main/scala/{c['validation'].replace('.', '/')}/event/metadata/{P}MetaData.scala": render_metadata(spec),
        f"{main}/metrics/{P}QualityScorePlaceHolder.scala": render_metrics(spec),
        f"{main}/{P}ValidatedEvent.scala": render_event(spec),
        f"{main}/processor/{P}ValidationProcessor.scala": render_processor(spec),
        f"src/test/scala/{ruta}/{P}FieldValidatorsSpec.scala": render_tests(spec, plan),
    }
    for campo in spec["campos"]:
        archivos[f"{main}/field/{pascal(campo['nombre'])}Validator.scala"] = render_field_validator(spec, campo, plan)
    est = spec["estandar_colombia"]
    rel_cfg = f"entrega/config.json.{est['seccion_config']}.json"
    rel_199 = f"entrega/catalogo-199/{ARCHIVO_199}.{fuente}.filas.csv"
    archivos[rel_cfg] = render_config_json(spec)
    archivos[rel_199] = filas_199(plan, spec, cabecera)
    archivos[f"docs/plan-codigos-{fuente}.md"] = plan_md(plan, spec)
    archivos[f"docs/plan-codigos-{fuente}.csv"] = plan_csv(plan)
    rel_cur = f"entrega/curation/codigos_error.{fuente}.yaml"
    archivos[rel_cur] = codigos_error_curation(spec, plan)
    problemas = []
    for rel, texto in archivos.items():
        problemas += [f"{rel}: patrón prohibido {p}" for p in rt.scan_forbidden(texto)]
    if problemas:
        raise ErrorEstandar("; ".join(problemas))
    pendientes = pendientes_externos(spec)
    codigo = sorted(r for r in archivos if r.startswith("src/"))
    amb_archivos, amb = entrega_ambiente(spec)
    archivos.update(amb_archivos)
    clase = f"{c['pkg']}.processor.{P}ValidationProcessor"
    for rel, texto in amb_archivos.items():
        if "validation-application." in rel and clase and clase not in texto:
            raise ErrorEstandar(f"{rel}: el elemento no registra {clase}")
    entrega = {
        "formato": "edf-entrega/1", "etapa": "validation", "estilo": ESTILO, "perfil": "colombia-java17",
        "repo": "oxygen-validation", "fuente": spec["fuente"]["fuente"],
        "copiar": [{"origen": r, "destino": r} for r in codigo],
        # HF-183: la metadata pasa de validator/<P>FileMetadata.scala (1.11.0) a event/metadata/<P>MetaData.scala.
        "eliminar": list(est.get("reemplaza_implementacion") or []) + [f"{main}/validator/{P}FileMetadata.scala"],
        "config": list(amb.get("config") or []) + [
            {"operacion": "json_insertar_seccion", "archivo": "src/main/resources/config.json",
             "seccion": est["seccion_config"], "bloque": rel_cfg}],
        "catalogos_reutilizados": amb.get("catalogos_reutilizados") or [],
        "claves_validated_record_json": [clave_salida(spec, x) for x in sorted(spec["campos"], key=lambda x: x["posicion"])],
        "datos": list(amb.get("datos") or []) + [{"tipo": "catalogo_199_filas", "tabla": ARCHIVO_199, "origen": rel_199,
                   "archivo": f"{ARCHIVO_199}.csv", "destino_relativo": f"{ARCHIVO_199}.csv",
                   "evidencia": "HF-176: filas nuevas del 199 para el lookupHome local (Docker). En los ambientes de "
                                "Experian las carga el equipo de Experian (dev y demo manual a S3; producción por ticket)"}],
        "pendientes_externos": pendientes,
        "bloquea_entrega_qa": bool(pendientes),
        "verificar": [f"El processor se registra igual que antes ({P}ValidationProcessor en el elemento de la fuente de "
                      "configs/validation-application.conf); si el nombre de la clase cambió, actualizar el elemento",
                      f"Cargar {rel_199} en el {ARCHIVO_199}.csv del lookupHome ANTES de correr: sin las filas, "
                      "addErrorSeverity no encuentra la severidad y el registro no se rechaza (HF-176)",
                      f"Curation va en la misma entrega: reemplazar codigos_error del insumo de Curation por {rel_cur} "
                      "y regenerar Curation; si no, Curation deja de limpiar campos (sus códigos ya no llegan)"]
                     + list(amb.get("verificar") or [])
                     + [f"PENDIENTE {p['id']}: {p['que']}" for p in pendientes],
    }
    archivos["entrega/entrega.json"] = json.dumps(entrega, ensure_ascii=False, indent=2) + "\n"
    manifest = {
        "skill": rt.SKILL_NAME, "generador": f"render_estandar_colombia.py {VERSION_GENERADOR}", "estilo": ESTILO,
        "spec_version": spec["spec_version"], "prefijo_199": est["prefijo"], "prefijo_estado": est["prefijo_estado"],
        "event_type": est["event_type"], "event_type_estado": est["event_type_estado"],
        "codigos": len(plan["filas"]), "pendientes_externos": pendientes,
        "catalogo_199_verificado": catalogo_199 is not None,
        "archivos": [{"ruta": r, "sha256": sha256(t)} for r, t in sorted(archivos.items())],
    }
    if insumo is not None:
        manifest["insumo"] = {"ruta": rt._ruta_portable_insumo(insumo), "sha256": hashlib.sha256(insumo.read_bytes()).hexdigest()}
    archivos["manifest.json"] = json.dumps(manifest, ensure_ascii=False, indent=2) + "\n"
    for rel, texto in archivos.items():
        destino = out / rel
        destino.parent.mkdir(parents=True, exist_ok=True)
        destino.write_text(texto, encoding="utf-8", newline="\n")
    return manifest


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Validation con el estándar de Colombia (HF-176).")
    parser.add_argument("--spec", required=True, type=Path)
    parser.add_argument("--out", type=Path)
    parser.add_argument("--solo-verificar", action="store_true")
    parser.add_argument("--catalogo-199", type=Path, help="199_ERROR_CODES_NH.csv real: verifica prefijo y códigos nuevos")
    args = parser.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, OSError):
            pass
    try:
        spec = rt.load_spec(args.spec)
        if not es_estandar(spec):
            print("ERROR: el insumo no declara motor.estilo: estandar-colombia; use render_templates.py", file=sys.stderr)
            return 2
        errores = rt.verify_spec(spec) + verificar_entrada(spec)
        if errores:
            print("El source-spec NO pasa la verificación:", file=sys.stderr)
            for e in errores:
                print(f"  - {e}", file=sys.stderr)
            return 2
        plan = plan_codigos(spec)
        if args.catalogo_199:
            cabecera, filas = leer_199(args.catalogo_199)
            conflicto = verificar_contra_199(plan, cabecera, filas)
            if conflicto:
                print("Conflicto con el catálogo 199 real:", file=sys.stderr)
                for e in conflicto:
                    print(f"  - {e}", file=sys.stderr)
                return 2
        print(f"source-spec OK (estándar de Colombia): {len(spec['campos'])} campos, {len(plan['filas'])} códigos "
              f"con prefijo {plan['prefijo']}.")
        for p in pendientes_externos(spec):
            print(f"  ! PENDIENTE {p['id']}: {p['que']} (bloquea {p['bloquea']})")
        if args.solo_verificar:
            return 0
        if args.out is None:
            print("ERROR: --out es obligatorio salvo con --solo-verificar", file=sys.stderr)
            return 2
        manifest = generar(spec, args.out, insumo=args.spec, catalogo_199=args.catalogo_199)
    except (ErrorEstandar, rt.SpecError, OSError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except Exception as exc:  # noqa: BLE001
        print(f"ERROR inesperado: {exc!r}", file=sys.stderr)
        return 1
    print(f"Generados {len(manifest['archivos'])} archivos en {args.out}. Estado: PROPUESTA (revisar y aprobar).")
    if manifest["pendientes_externos"]:
        print("La entrega a QA queda BLOQUEADA hasta cerrar los pendientes externos (manifest.json).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
