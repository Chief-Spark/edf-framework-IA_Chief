"""Regresión HF-176 a HF-178 (framework 1.11.0): hallazgos de QA de SISBEN IV en Experian.

HF-176  generador estándar Colombia (render_estandar_colombia.py): códigos <PREFIJO>[VH|FN|VB|FA], textos por campo,
        bloque de filas del 199, constantes en <Fuente>Constants.scala, un validador por campo en field/.
HF-177  verificador previo a QA (tools/verificar-estandar-colombia.py).
HF-178  entrega: `eliminar`, config `json_insertar_seccion`, datos `catalogo_199_filas`.
"""
from __future__ import annotations

import csv
import io
import json
import re
import shutil
import subprocess
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
SCRIPTS = RAIZ / ".kiro" / "skills" / "edf-validation" / "scripts"
GENERADOR = SCRIPTS / "render_estandar_colombia.py"
EJEMPLO = RAIZ / ".kiro" / "skills" / "edf-validation" / "assets" / "examples" / "sisben" / \
    "source-spec.sisben.estandar-colombia.yaml"
VERIFICADOR = RAIZ / "tools" / "verificar-estandar-colombia.py"
ENTREGA = RAIZ / "tools" / "entrega_docker_colombia.py"
MUESTRA_199 = Path(__file__).resolve().parent / "fixtures" / "hf176" / "199_ERROR_CODES_NH.muestra.csv"
PAQUETE = "src/main/scala/com/experian/edf/oxygen/validation/source/sisbeniv"


def correr(*args: str | Path) -> subprocess.CompletedProcess:
    return subprocess.run([sys.executable, *map(str, args)], capture_output=True, text=True, timeout=300)


@pytest.fixture(scope="module")
def generado(tmp_path_factory) -> Path:
    out = tmp_path_factory.mktemp("gen")
    r = correr(GENERADOR, "--spec", EJEMPLO, "--out", out, "--catalogo-199", MUESTRA_199)
    assert r.returncode == 0, r.stdout + r.stderr
    return out


def test_hf176_solo_verificar_pasa_con_prefijo_de_la_convencion():
    r = correr(GENERADOR, "--spec", EJEMPLO, "--solo-verificar", "--catalogo-199", MUESTRA_199)
    assert r.returncode == 0, r.stdout + r.stderr
    salida = r.stdout + r.stderr
    assert "prefijo SISB" in salida and "PENDIENTE" not in salida


def test_hf176_event_type_propuesto_bloquea_qa(tmp_path):
    texto = EJEMPLO.read_text(encoding="utf-8").replace("event_type_estado: confirmado", "event_type_estado: propuesto", 1)
    spec = tmp_path / "spec.yaml"
    spec.write_text(texto, encoding="utf-8")
    out = tmp_path / "gen"
    r = correr(GENERADOR, "--spec", spec, "--out", out)
    assert r.returncode == 0, r.stdout + r.stderr
    entrega = json.loads((out / "entrega" / "entrega.json").read_text(encoding="utf-8"))
    assert entrega["bloquea_entrega_qa"] and entrega["pendientes_externos"][0]["id"] == "PEXT-EVENT-TYPE"


def test_hf176_event_type_debe_coincidir(tmp_path):
    texto = EJEMPLO.read_text(encoding="utf-8").replace("  event_type: 41                # igual", "  event_type: 30                # igual", 1)
    spec = tmp_path / "spec.yaml"
    spec.write_text(texto, encoding="utf-8")
    r = correr(GENERADOR, "--spec", spec, "--solo-verificar")
    assert r.returncode != 0 and "deben ser iguales" in r.stdout + r.stderr


def test_hf176_rechaza_prefijo_de_otra_fuente(tmp_path):
    texto = EJEMPLO.read_text(encoding="utf-8").replace("prefijo: SISB", "prefijo: SBEN", 1)
    assert "prefijo: SBEN" in texto
    spec = tmp_path / "spec.yaml"
    spec.write_text(texto, encoding="utf-8")
    r = correr(GENERADOR, "--spec", spec, "--solo-verificar", "--catalogo-199", MUESTRA_199)
    assert r.returncode != 0
    assert "SBEN" in r.stdout + r.stderr


def test_hf176_estructura_de_codigos(generado):
    filas = list(csv.DictReader(io.StringIO((generado / "docs" / "plan-codigos-sisben.csv")
                                            .read_text(encoding="utf-8")), delimiter=";"))
    assert filas
    codigos = [next(v for k, v in f.items() if "nuevo" in k.lower() or k.lower() == "codigo") for f in filas]
    assert len(codigos) == len(set(codigos)), "códigos repetidos"
    patron = re.compile(r"^SISB(VB\d{5}|FN\d{5}|VH000\d{2}|FA000\d{2})$")
    malos = [c for c in codigos if not patron.match(c)]
    assert not malos, malos
    # Convención oficial (Confluence CCBR 251208659): XX 01 tipo, 02 lookup, 03 obligatorio, 04 longitud, con su texto.
    esperado = {"tipo": ("01", "Data type error"), "formato_fecha": ("01", "Data type error"),
                "catalogo": ("02", "Lookup error"), "dominio": ("02", "Lookup error"),
                "vacio": ("03", "Mandatory field is empty"), "longitud": ("04", "Incorrect field length error")}
    for f in filas:
        if f["tipo"] in esperado:
            assert f["codigo"][-2:] == esperado[f["tipo"]][0], f
            assert f["description"].startswith(esperado[f["tipo"]][1] + ": "), f   # texto común como prefijo (HF-181)
        elif f["tipo"] == "regla:RV-SIS-06":   # HF-183: rango_por_tipo es error de lookup (XX 02)
            assert f["codigo"][-2:] == "02", f
            assert f["description"].startswith("Lookup error: "), f
        elif f["etapa"] == "VB" and f["codigo"][6:9] != "000":
            assert int(f["codigo"][-2:]) >= 5, f
    fn = {f["codigo"] for f in filas if f["etapa"] == "FN"}
    assert fn == {"SISBFN00001", "SISBFN00301", "SISBFN00401", "SISBFN00402"}   # NNN = componente del nombre


def test_hf181_mensajes_con_campo_razon_y_valor_esperado(generado):
    """Pedido de Experian (Andrés Pérez, 2026-12-16): cada mensaje del 199 lleva el nombre del campo, la razón (con el
    nombre del catálogo si es por catálogo) y qué debe traer el campo para no generar el error."""
    import yaml
    spec = yaml.safe_load(EJEMPLO.read_text(encoding="utf-8"))
    campos = {a: c for c in spec["campos"] for a in c["alias"]}
    filas = list(csv.DictReader(io.StringIO((generado / "docs" / "plan-codigos-sisben.csv")
                                            .read_text(encoding="utf-8")), delimiter=";"))
    for f in filas:
        es, en = f["descripcion"], f["description"]
        assert ";" not in es + en, f            # el 199 es un CSV separado por punto y coma
        assert "debe" in es.lower() and "must" in en.lower(), f
        c = campos.get(f["campo"])
        if c and f["etapa"] == "VB":
            assert c["nombre"] in es and c["nombre"] in en, f
            if f["codigo"].endswith("02") and c.get("catalogo"):
                assert c["catalogo"]["tabla"] in es and c["catalogo"]["tabla"] in en, f


def test_hf176_bloque_199_con_cabecera_real(generado):
    bloque = (generado / "entrega" / "catalogo-199" / "199_ERROR_CODES_NH.sisben.filas.csv").read_text(encoding="utf-8")
    lineas = bloque.splitlines()
    assert lineas[0] == MUESTRA_199.read_text(encoding="utf-8").splitlines()[0]
    for linea in lineas[1:]:
        c = linea.split(";")
        assert len(c) == 21, linea
        assert c[2] == c[3] == c[15], "name, full name y code/text deben ser el código"
        assert c[9] in {"0", "1", "2", "3"}, "severidad por código (el 199 real usa 0 a 3)"
        assert c[7] and c[14], "texto en español e inglés"


def test_hf176_paquete_estandar(generado):
    base = generado / PAQUETE
    assert (base / "SISBENIVConstants.scala").is_file()
    assert (base / "config" / "SISBENIVDelimitedConfig.scala").is_file()
    assert len(list((base / "field").glob("*Validator.scala"))) == 22
    assert not (base / "config" / "SISBENIVSpec.scala").exists()
    proc = (base / "processor" / "SISBENIVValidationProcessor.scala").read_text(encoding="utf-8")
    assert "addErrorSeverity" in proc
    assert "SISBEN_ERR" not in "".join(p.read_text(encoding="utf-8") for p in base.rglob("*.scala"))


def test_hf177_verificador_pasa_en_lo_generado(generado):
    r = correr(VERIFICADOR, "--fuente", generado / PAQUETE, "--plan", generado / "docs" / "plan-codigos-sisben.csv",
               "--catalogo-199", MUESTRA_199,
               "--catalogo-199", generado / "entrega" / "catalogo-199" / "199_ERROR_CODES_NH.sisben.filas.csv")
    assert r.returncode == 0, r.stdout + r.stderr


def test_hf177_verificador_detecta_lo_que_fue_a_qa(tmp_path):
    fuente = tmp_path / "sisbeniv"
    (fuente / "config").mkdir(parents=True)
    (fuente / "config" / "SISBENIVSpec.scala").write_text(
        'package x\nimport com.experian.edf.oxygen.validation.source.common.FieldSpec\n'
        'object SISBENIVSpec {\n  val PrefijoError = "SISBEN_ERR"\n  def e = "SISBEN_ERR_001"\n}\n', encoding="utf-8")
    r = correr(VERIFICADOR, "--fuente", fuente)
    assert r.returncode == 1
    for regla in ("E1", "E4", "E5", "A1", "A2"):
        assert f"| {regla}" in r.stdout, regla


def test_hf177_codigo_completo_en_constantes_es_aviso(tmp_path):
    fuente = tmp_path / "rsh"
    (fuente / "field").mkdir(parents=True)
    (fuente / "RSHConstants.scala").write_text('package x\nobject RSH_CONSTANTS {\n  val X = "RSHVB00607"\n}\n',
                                               encoding="utf-8")
    r = correr(VERIFICADOR, "--fuente", fuente)
    assert r.returncode == 0, r.stdout
    assert "| A3" in r.stdout


def test_hf178_entrega_elimina_inserta_seccion_y_filas_199(generado, tmp_path):
    exp = tmp_path / "exp" / "propuestas"
    exp.mkdir(parents=True)
    shutil.copytree(generado, exp / "validation")
    repo = tmp_path / "repos" / "oxygen-validation"
    (repo / "src" / "main" / "resources").mkdir(parents=True)
    (repo / "src" / "main" / "resources" / "config.json").write_text('{\n  "Otra": {\n    "A": "a"\n  }\n}\n',
                                                                     encoding="utf-8")
    (repo / "configs").mkdir()
    (repo / "configs" / "validation-application.conf").write_text(
        'oxygen {\n  stage {\n    validation {\n      configs = [\n        {\n          filePattern = ".*muric/x.json"\n'
        '          processor = "a.muric.Processor"\n        }\n      ]\n    }\n  }\n}\n', encoding="utf-8")
    (repo / "configs" / "validation-lookup.conf").write_text(
        'oxygen {\n  lookups = [\n    {\n      tableName = "T1"\n      file = "t1.csv"\n    },\n    {\n'
        '      tableName = "234_SISBEN_GROUP_SUBGROUP_NH"\n      keys = [{index = "account_type"},{index = "subtype+account_type"}]\n'
        '    }\n  ]\n}\n', encoding="utf-8")
    viejo = repo / PAQUETE / "config" / "SISBENIVSpec.scala"
    viejo.parent.mkdir(parents=True)
    viejo.write_text("object SISBENIVSpec\n", encoding="utf-8")
    salida = tmp_path / "salida"
    r = correr(ENTREGA, "--expediente", tmp_path / "exp", "--destino", tmp_path / "repos", "--salida", salida)
    assert r.returncode == 0, r.stdout + r.stderr
    plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
    acciones = {a["ruta"]: a["accion"] for a in plan["repos"][0]["archivos"]}
    assert acciones[f"{PAQUETE}/config/SISBENIVSpec.scala"] == "eliminar"
    assert acciones["src/main/resources/config.json"] == "modificar"
    # HF-180: el registro de la fuente en los archivos que lee el ambiente (elemento y lookups nuevos)
    assert acciones["configs/validation-application.conf"] == "modificar"
    # HF-182 (spec 1.0.4): todas las tablas ya existen; solo se agrega el índice name al 234 (aditivo)
    assert acciones["configs/validation-lookup.conf"] == "modificar"
    lk = (salida / "archivos" / "oxygen-validation" / "configs" / "validation-lookup.conf").read_text(encoding="utf-8")
    assert '{index = "subtype+account_type"},{index = "name"}]' in lk and lk.count("tableName") == 2
    app = (salida / "archivos" / "oxygen-validation" / "configs" / "validation-application.conf").read_text(encoding="utf-8")
    assert "source.sisbeniv.processor.SISBENIVValidationProcessor" in app
    config = json.loads((salida / "archivos" / "oxygen-validation" / "src" / "main" / "resources" / "config.json")
                        .read_text(encoding="utf-8"))
    assert list(config) == ["Otra", "SisbenIv"] and len(config["SisbenIv"]) == 22
    assert {d["tipo"] for d in plan["datos"]} == {"catalogo_199_filas"}
    ps1 = (salida / "entregar-sisben.ps1").read_text(encoding="utf-8-sig")
    assert "catalogo_199_filas" in ps1 and "'rm'" in ps1


def test_hf178_seccion_distinta_es_error():
    sys.path.insert(0, str(RAIZ / "tools"))
    import entrega_docker_colombia as ed
    texto = '{\n  "SisbenIv": {"A": "a"}\n}'
    assert ed.insertar_seccion_json(texto, "SisbenIv", {"A": "a"})[0] == texto
    with pytest.raises(ed.ErrorEntrega):
        ed.insertar_seccion_json(texto, "SisbenIv", {"A": "b"})
    with pytest.raises(ed.ErrorEntrega):
        ed.insertar_seccion_json('{"sisbeniv": {}}', "SisbenIv", {})


INSUMOS_E2E = RAIZ / "ejecuciones" / "sisben-e2e-v2" / "expedientes" / "sisben" / "insumos"
CURATION = RAIZ / ".kiro" / "skills" / "edf-curation" / "scripts" / "render_templates.py"


@pytest.mark.skipif(not (INSUMOS_E2E / "source-spec-curation.yaml").is_file(), reason="sin insumos de la corrida e2e-v2")
def test_hf176_curation_exige_los_codigos_nuevos(generado, tmp_path):
    """Validation estándar Colombia ya no emite SISBEN_ERR/INC: Curation con los códigos viejos debe fallar, y con el
    bloque codigos_error que genera Validation debe pasar."""
    shutil.copytree(INSUMOS_E2E / "fixture-curation", tmp_path / "fixture-curation")
    shutil.copy(EJEMPLO, tmp_path / "source-spec-validation.yaml")
    viejo = (INSUMOS_E2E / "source-spec-curation.yaml").read_text(encoding="utf-8")
    (tmp_path / "viejo.yaml").write_text(viejo, encoding="utf-8")
    r = correr(CURATION, "--spec", tmp_path / "viejo.yaml", "--solo-verificar")
    assert r.returncode != 0 and "codigos_error que Validation no emite" in r.stdout + r.stderr
    entrega = (generado / "entrega" / "curation" / "codigos_error.sisben.yaml").read_text(encoding="utf-8")
    sin_comentarios = "\n".join(l for l in entrega.splitlines() if not l.startswith("#"))
    bloque = sin_comentarios.split("\ncampos_entrada:")[0].strip() + "\n\n"
    entradas = "campos_entrada:" + sin_comentarios.split("\ncampos_entrada:")[1].rstrip() + "\n\n"
    # HF-184: renombra cada referencia a un campo del layout a su clave de salida (lista del archivo de entrega).
    renombres = dict(re.findall(r"^#\s+(\w+) -> (\w+)$", entrega, flags=re.M))
    base = re.sub(r"\b(" + "|".join(sorted(renombres, key=len, reverse=True)) + r")\b", lambda m: renombres[m.group(1)], viejo)
    base = re.sub(r"^campos_entrada:.*?\n(?=\S)", lambda _: entradas, base, count=1, flags=re.S | re.M)
    base = re.sub(r"^(\s+)zona_asofdate_etapa_anterior:", lambda m: f"{m.group(1)}campo_asofdate_etapa_anterior: "
                  f"{renombres.get('FECHA_ACTUALIZACION_CNS', 'FECHA_ACTUALIZACION_CNS')}\n{m.group(1)}zona_asofdate_etapa_anterior:",
                  base, count=1, flags=re.M)
    nuevo = re.sub(r"^codigos_error:.*?\n(?=\S)", lambda _: bloque, base, count=1, flags=re.S | re.M)
    fixture = tmp_path / "fixture-curation" / "accepted-events.input.yaml"
    fixture.write_text(re.sub(r"\b(" + "|".join(sorted(renombres, key=len, reverse=True)) + r")\b",
                              lambda m: renombres[m.group(1)], fixture.read_text(encoding="utf-8")), encoding="utf-8")
    assert nuevo != viejo
    (tmp_path / "nuevo.yaml").write_text(nuevo, encoding="utf-8")
    r = correr(CURATION, "--spec", tmp_path / "nuevo.yaml", "--solo-verificar")
    assert r.returncode == 0, r.stdout + r.stderr


def test_hf182_capacidades_genericas_de_la_spec_104(generado):
    """HF-182: fecha con hora opcional y correspondencia DIVIPOLA con columnas alternas y nombre corto."""
    consts = (generado / PAQUETE / "SISBENIVConstants.scala").read_text(encoding="utf-8")
    assert "FECHA_ACTUALIZACION_CNS_OPTIONAL_TIME: Boolean = true" in consts
    assert "ID_NIVEL_OPTIONAL_TIME" not in consts
    val = (generado / PAQUETE / "validator" / "SISBENIVValidator.scala").read_text(encoding="utf-8")
    assert "DATE_WITH_TIME_PATTERN.r" in val and "shortName(n)" in val and ".map(divipola)" in val
    codigo = (
        "import prevalidar_archivo as pv\n"
        "assert pv.parse_date('2026-01-10 13:47:28.337', ['yyyy-MM-dd'], True) is not None\n"
        "assert pv.parse_date('2026-01-10 25:00:00', ['yyyy-MM-dd'], True) is None\n"
        "assert pv.parse_date('2026-01-10 13:47:28', ['yyyy-MM-dd']) is None\n"
        "assert pv.divipola('Bogotá, D.C.') == 'BOGOTA D C'\n"
        "assert pv.nombre_corto('CARTAGENA DE INDIAS. DISTRITO TURISTICO Y CULTURAL_13001') == 'CARTAGENA DE INDIAS'\n")
    r = subprocess.run([sys.executable, "-c", codigo], cwd=SCRIPTS, capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_hf183_identificacion_rango_y_metadata(generado):
    """HF-183 (QA de Experian, 2026-12-18): subscriberRelation estandarizado armado en Validation, rango del número por
    tipo desde el 7_ID_TYPE_NH (XX 02) y metadata en event/metadata/<P>MetaData.scala para los reportadores de DOT."""
    base = generado / "src" / "main" / "scala" / "com" / "experian" / "edf" / "oxygen" / "validation"
    validador = (base / "source" / "sisbeniv" / "validator" / "SISBENIVValidator.scala").read_text(encoding="utf-8")
    assert "def standardizedIdType(" in validador and "def standardizedIdNumber(" in validador
    assert "def idNumberInRange(" in validador
    assert "SISBENIV_SUBSCRIBER_RELATION.SEPARATOR" in validador
    assert "FieldError.E_02.code" in validador
    constantes = (base / "source" / "sisbeniv" / "SISBENIVConstants.scala").read_text(encoding="utf-8")
    for txt in ('"7_ID_TYPE_NH"', '"type id homologated"', '"minimum value 2"', "object SISBENIV_METADATA",
                '"FULLLOAD"'):
        assert txt in constantes, txt
    meta = base / "event" / "metadata" / "SISBENIVMetaData.scala"
    assert meta.exists()
    texto = meta.read_text(encoding="utf-8")
    assert "package com.experian.edf.oxygen.validation.event.metadata" in texto
    for txt in ("FILE_DATA_TYPE ->", "PROCESS_TYPE ->", "FILE_SPLIT_IND ->", "SUB_SUBSCRIBER_CODE ->",
                "Frequency.onceEveryMonth", "fileLoadType"):
        assert txt in texto, txt
    assert not (base / "source" / "sisbeniv" / "validator" / "SISBENIVFileMetadata.scala").exists()
    procesador = (base / "source" / "sisbeniv" / "processor" / "SISBENIVValidationProcessor.scala").read_text(encoding="utf-8")
    assert "new SISBENIVMetaData(" in procesador
    filas = (generado / "entrega" / "catalogo-199" / "199_ERROR_CODES_NH.sisben.filas.csv").read_text(encoding="utf-8")
    assert ";SISBVB01502;SISBVB01502;" in filas and "7_ID_TYPE_NH" in filas


def test_hf184_claves_de_salida_y_campos_estandarizados(generado):
    """HF-184 (Arley, QA de Experian): nombres de salida estandarizados en config.json y standardizedIdType /
    standardizedIdNumber publicados en el evento validado (patrón RSH); Curation recibe las claves nuevas."""
    import json as _json
    seccion = _json.loads((generado / "entrega" / "config.json.SisbenIv.json").read_text(encoding="utf-8"))["SisbenIv"]
    assert seccion["NUM_DOCUMENTO"] == "idNumber" and seccion["PRI_NOMBRE"] == "firstName"
    assert seccion["ID_HOGAR"] == "homeClasification" and seccion["FECHA_ACTUALIZACION_CNS"] == "modificationDate"
    base = generado / "src" / "main" / "scala" / "com" / "experian" / "edf" / "oxygen" / "validation" / "source" / "sisbeniv"
    evento = (base / "SISBENIVValidatedEvent.scala").read_text(encoding="utf-8")
    assert "standardized: Map[String, String] = Map.empty" in evento and "++= standardized" in evento
    validador = (base / "validator" / "SISBENIVValidator.scala").read_text(encoding="utf-8")
    assert "def standardizedFields(" in validador and "Constants.{STANDARDIZED_ID_NUMBER, STANDARDIZED_ID_TYPE}" in validador
    procesador = (base / "processor" / "SISBENIVValidationProcessor.scala").read_text(encoding="utf-8")
    assert "new SISBENIVValidatedEvent(raw, standardized)" in procesador
    assert "subscriberRelation(standardized)" in procesador
    cur = (generado / "entrega" / "curation" / "codigos_error.sisben.yaml").read_text(encoding="utf-8")
    assert "SISBVB01502: idNumber" in cur and "  - idNumber" in cur and "#   NUM_DOCUMENTO -> idNumber" in cur
