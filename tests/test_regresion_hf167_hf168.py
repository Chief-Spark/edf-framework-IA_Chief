"""Regresión de 1.10.1: HF-167 (catálogos contra el CSV real) y HF-168 (regla `prefijo_de_codigo`).

HF-167: la etapa 0 no cruzaba los catálogos de la spec contra el CSV real. Los nombres de tabla coincidían, pero las
columnas de la spec no existían y los códigos tenían otro significado. Ahora:
- `tabla_existente.cabecera_real` exige que las columnas del insumo sean la cabecera literal del CSV real.
- `cabecera_de` y `nombre_pm` declaran una tabla propia nueva, con la forma de una existente y un nombre provisional [PM].
- El inventario de la etapa 0 registra el cruce de códigos y la decisión. Nunca se agregan filas a un catálogo
  compartido que otra fuente consulta por una llave parcial.

HF-168: una regla entre campos que compara el prefijo de un código con otro campo, rellenando ambos con ceros a la
izquierda (municipio DIVIPOLA de 5 y departamento de 2), para cuando el catálogo real no tiene la columna del prefijo.

Todos los datos son SINTÉTICOS: el ejemplo SISBEN de cada skill y cabeceras con la FORMA de las reales (solo nombres
de columna, ninguna fila de un catálogo real)."""
import copy
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parent.parent
SK = RAIZ / ".kiro" / "skills"
VAL, CUR, ANA = SK / "edf-validation", SK / "edf-curation", SK / "edf-analisis"
SPEC_VAL = VAL / "assets/examples/sisben/source-spec.sisben.yaml"
EJ_CUR = CUR / "assets/examples/sisben"

# Forma de las cabeceras reales (solo nombres de columna).
CAB_DIVIPOLA = ["name", "code/text", "description"]
CAB_TIPO_DOC = ["name", "code/text", "abbreviation", "type id homologated", "file type", "description"]


def cargar(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = mod
    spec.loader.exec_module(mod)
    return mod


rv = cargar("render_validation_hf167", VAL / "scripts/render_templates.py")
# prevalidar_archivo importa `spec_utils` y este `render_templates` por nombre: otra suite pudo dejar en sys.modules el
# render_templates de Curation. Se cargan con el de Validation y se restaura lo que había.
_previos = {n: sys.modules.get(n) for n in ("render_templates", "spec_utils")}
sys.modules["render_templates"] = rv
sys.modules.pop("spec_utils", None)
sys.path.insert(0, str(VAL / "scripts"))
try:
    pv = cargar("prevalidar_archivo_hf168", VAL / "scripts/prevalidar_archivo.py")
finally:
    sys.path.remove(str(VAL / "scripts"))
    for _n, _m in _previos.items():
        if _m is None:
            sys.modules.pop(_n, None)
        else:
            sys.modules[_n] = _m
rc = cargar("render_curation_hf167", CUR / "scripts/render_templates.py")
inv = cargar("verificar_inventario_hf167", RAIZ / "tools/verificar-inventario-integracion.py")


@pytest.fixture(autouse=True)
def _modulos_de_validation(monkeypatch):
    """Los imports diferidos de Validation (`prevalidar_archivo`, `render_templates` por nombre) ven los de Validation."""
    monkeypatch.setitem(sys.modules, "render_templates", rv)
    monkeypatch.setitem(sys.modules, "prevalidar_archivo", pv)


def leer(p):
    return Path(p).read_text(encoding="utf-8")


def escribir_yaml(ruta, datos):
    Path(ruta).write_text(yaml.safe_dump(datos, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")
    return Path(ruta)


# =========================================================================== Validation: catálogos reales
def spec_divipola_real():
    """Ejemplo SISBEN con 102 y 2_ reutilizadas con la forma de su cabecera real (code/text, name)."""
    s = rv.load_spec(SPEC_VAL)
    for cat in s["catalogos"]:
        if cat["tabla"] in ("102_DANE_DIVIPOLA_STATES_CODES_NH", "2_DANE_DIVIPOLA_CITIES_CODES_NH"):
            cat["columnas"] = list(CAB_DIVIPOLA)
            cat["keys"] = ["code/text"]
            cat["filas_sinteticas"] = [[r[1], r[0], ""] for r in cat["filas_sinteticas"]]
            cat["tabla_existente"] = {"archivo_registro": "configs/validation-lookup.conf",
                                      "indices": ["code/text", "name", "code/text+name"],
                                      "evidencia": "registro sintético", "cabecera_real": list(CAB_DIVIPOLA)}
    for c in s["campos"]:
        if c["nombre"] in ("COD_DPTO", "COD_MPIO"):
            c["catalogo"]["columna"] = "code/text"
    for r in s["reglas_entre_campos"]:
        if r.get("tipo") == "correspondencia_catalogo":
            r["columna_clave"], r["columna_nombre"] = "code/text", "name"
    return s


def test_hf167_cabecera_real_igual_pasa():
    assert rv.verify_spec(spec_divipola_real()) == []


def test_hf167_columnas_distintas_de_la_cabecera_real_es_error():
    s = spec_divipola_real()
    cat = next(c for c in s["catalogos"] if c["tabla"] == "102_DANE_DIVIPOLA_STATES_CODES_NH")
    cat["tabla_existente"]["cabecera_real"] = ["name", "code/text", "descripcion_real"]
    errores = rv.verify_spec(s)
    assert any("no es la cabecera real" in e and "HF-167" in e for e in errores), errores


def test_hf167_columna_consultada_inexistente_en_el_csv_real():
    s = spec_divipola_real()
    regla = next(r for r in s["reglas_entre_campos"] if r.get("tabla") == "2_DANE_DIVIPOLA_CITIES_CODES_NH")
    regla["columna_nombre"] = "cod_dpto"   # la spec 1.0.3 la declaraba; el CSV real no la tiene
    errores = rv.verify_spec(s)
    assert any("cod_dpto" in e for e in errores), errores


def test_hf167_aviso_sin_cabecera_real():
    s = spec_divipola_real()
    for c in s["catalogos"]:
        (c.get("tabla_existente") or {}).pop("cabecera_real", None)
    assert any("sin cabecera_real" in a for a in rv.avisos_spec(s))


def spec_tabla_propia():
    """La 202 sintética pasa a una tabla propia con la forma de la 202 real y nombre provisional."""
    s = spec_divipola_real()
    cat = next(c for c in s["catalogos"] if c["tabla"] == "202_SISBEN_PROCESS_ID_TYPE_HO")
    cat.update(tabla="SISBEN_IV_PROCESS_ID_TYPE_HO", archivo="SISBEN_IV_PROCESS_ID_TYPE_HO.csv",
               columnas=list(CAB_TIPO_DOC), keys=["code/text"],
               filas_sinteticas=[[r[2], r[0], "", r[1], "FUENTE_SINTETICA", ""] for r in cat["filas_sinteticas"]],
               cabecera_de={"tabla": "202_SISBEN_PROCESS_ID_TYPE_HO", "evidencia": "decisión humana sintética",
                            "cabecera_real": list(CAB_TIPO_DOC)},
               nombre_pm=True)
    for c in s["campos"]:
        if (c.get("catalogo") or {}).get("tabla") == "202_SISBEN_PROCESS_ID_TYPE_HO":
            c["catalogo"] = {"tabla": "SISBEN_IV_PROCESS_ID_TYPE_HO", "columna": "code/text"}
    return s


def test_hf167_tabla_propia_con_nombre_pm(tmp_path):
    s = spec_tabla_propia()
    assert rv.verify_spec(s) == []
    assert any("nombre de tabla provisional" in a for a in rv.avisos_spec(s))
    s["motor"] = {"perfil": "colombia-java17", "evidencia": "decisión sintética", "paquete": "sisbeniv",
                  "prefijo_clases": "SisbenIv", "event_type_constante": "SISBEN"}
    s["paquetes"]["comun"] = "com.experian.edf.oxygen.validation.source.sisbeniv.common"
    out = tmp_path / "gen"
    manifest = rv.render_all(s, out)
    assert manifest["catalogos_nombre_pm"][0]["tabla"] == "SISBEN_IV_PROCESS_ID_TYPE_HO"
    assert manifest["catalogos_nombre_pm"][0]["cabecera_de"] == "202_SISBEN_PROCESS_ID_TYPE_HO"
    entrega = json.loads(leer(out / "entrega/entrega.json"))
    assert entrega["catalogos_nombre_pm"][0]["estado"].startswith("[PM]")
    bloque = leer(out / "entrega/validation-lookup.SISBEN_IV_PROCESS_ID_TYPE_HO.elemento.conf")
    assert '{ index = "code/text" }' in bloque
    csv = leer(next(out.rglob("SISBEN_IV_PROCESS_ID_TYPE_HO.csv")))
    assert csv.splitlines()[0] == ";".join(CAB_TIPO_DOC)
    scala = "\n".join(leer(p) for p in out.rglob("*.scala"))
    assert '"type id homologated" -> ' in scala and 'CatalogoRef("SISBEN_IV_PROCESS_ID_TYPE_HO", "code/text")' in scala


def test_hf167_tabla_existente_incompatible_con_nombre_pm():
    s = spec_divipola_real()
    s["catalogos"][1]["nombre_pm"] = True
    assert any("incompatible" in e for e in rv.verify_spec(s))


def test_hf167_cabecera_de_distinta_es_error():
    s = spec_tabla_propia()
    cat = next(c for c in s["catalogos"] if c.get("cabecera_de"))
    cat["cabecera_de"]["cabecera_real"] = CAB_TIPO_DOC[:-1]
    assert any("no es la cabecera real" in e for e in rv.verify_spec(s))


# =========================================================================== Curation: catálogos reales
def preparar_cur(tmp, mutar):
    base = tmp / "insumos"
    shutil.copytree(EJ_CUR / "fixture", base / "fixture")
    s = yaml.safe_load(leer(EJ_CUR / "source-spec.sisben.yaml"))
    mutar(s)
    return escribir_yaml(base / "source-spec-curation.yaml", s)


def render_cur(ruta, out):
    return rc.render(ruta, out, CUR / "assets/templates", CUR / "assets/schema/source-spec.schema.yaml")


def tabla_propia_cur(s):
    hom = s["homologacion_tipo_documento"]["catalogo"]
    cat = next(c for c in s["catalogos"] if c["tabla"] == hom["tabla"])
    cat.update(tabla="SISBEN_IV_PROCESS_ID_TYPE_HO", archivo="sisben/SISBEN_IV_PROCESS_ID_TYPE_HO.csv",
               delimitador=";", columnas=list(CAB_TIPO_DOC), claves=["code/text"],
               cabecera_de={"tabla": "202_SISBEN_PROCESS_ID_TYPE_HO", "evidencia": "decisión humana sintética",
                            "cabecera_real": list(CAB_TIPO_DOC)}, nombre_pm=True)
    hom.update(tabla="SISBEN_IV_PROCESS_ID_TYPE_HO", columna_clave="code/text", columna_valor="type id homologated")
    for m in s["campos_curados"]:
        if (m.get("catalogo") or {}).get("tabla") == "202_SISBEN_PROCESS_ID_TYPE_HO":
            m["catalogo"] = {"tabla": "SISBEN_IV_PROCESS_ID_TYPE_HO", "columna": "type id homologated"}


def test_hf167_curation_columnas_con_espacios_y_barra(tmp_path):
    out = tmp_path / "gen"
    manifest = render_cur(preparar_cur(tmp_path, tabla_propia_cur), out)
    spec_scala = leer(next(out.rglob("*CurationSpec.scala")))
    assert 'val ColumnaClaveHomologacion: String = "code/text"' in spec_scala
    assert 'val ColumnaValorHomologacion: String = "type id homologated"' in spec_scala
    assert manifest["catalogos_nombre_pm"][0]["tabla"] == "SISBEN_IV_PROCESS_ID_TYPE_HO"
    csv = next(p for p in out.rglob("SISBEN_IV_PROCESS_ID_TYPE_HO.csv"))
    assert leer(csv).splitlines()[0] == ";".join(CAB_TIPO_DOC)
    lookups = "\n".join(leer(p) for p in out.rglob("*.conf"))
    assert 'index = "code/text"' in lookups


def test_hf167_curation_columna_valor_fuera_de_la_cabecera(tmp_path):
    def mutar(s):
        tabla_propia_cur(s)
        s["homologacion_tipo_documento"]["catalogo"]["columna_valor"] = "cod_experian"
    with pytest.raises(rc.RenderError, match="no existen en el CSV real"):
        render_cur(preparar_cur(tmp_path, mutar), tmp_path / "gen")


def test_hf167_curation_columnas_distintas_de_la_cabecera_real(tmp_path):
    def mutar(s):
        cat = next(c for c in s["catalogos"] if c["tabla"] == s["homologacion_tipo_documento"]["catalogo"]["tabla"])
        cat["tabla_existente"] = {"archivo_registro": "inner.conf", "indices": cat["claves"], "evidencia": "sintético",
                                  "cabecera_real": list(CAB_TIPO_DOC)}
    with pytest.raises(rc.RenderError, match="no es la cabecera real"):
        render_cur(preparar_cur(tmp_path, mutar), tmp_path / "gen")


# =========================================================================== Inventario de la etapa 0
def inventario(catalogo):
    i = yaml.safe_load(leer(ANA / "assets/templates/inventario-rama-integracion.yaml.tpl"))["inventario_rama_integracion"]
    i.update(rama_integracion="feature/colombia_java17", rama_trabajo="feature/sisben_agentico_java17",
             fuente_evidencia="árbol sintético")
    i["implementacion_existente"].update(existe=True, archivos=["validation: x"], decision="convivir",
                                         paquete_propio="sisbeniv", prefijo_clases="SisbenIv")
    i["clases_base"]["validation"].update(processor="a.B", contexto="a.C", evidencia="sintética")
    i["clases_base"]["curation"].update(processor="a.D", curated_event="a.E", evidencia="sintética")
    i["catalogos_registrados"] = [dict({"tabla": "T202", "etapa": "validation", "archivo_registro": "x.conf",
                                        "indices": ["code/text"], "evidencia": "sintética"}, **catalogo)]
    i["archivos_configuracion"] = {e: [f"{e}.conf"] for e in ("validation", "curation", "synthesis", "statecalc")}
    i["runtime_por_etapa"] = {e: {"java": 17, "spark": "3.5.3", "scala": "2.12"}
                              for e in ("validation", "acceptance", "curation", "pinning", "synthesis", "statecalc")}
    i["nombres_compartidos"]["revisados"] = True
    return {"inventario_rama_integracion": i}


MOTOR = {"perfil": "colombia-java17", "paquete": "sisbeniv", "prefijo_clases": "SisbenIv"}
DIFIERE = {"cabecera_real": CAB_TIPO_DOC, "evidencia_cabecera": "sintética", "codigos_comparados": "difiere",
           "otras_fuentes_llave_parcial": True, "pregunta": "PA-900"}


def correr_inventario(tmp, catalogo, catalogos_insumo, campos=None):
    (tmp / "insumos").mkdir(parents=True)
    (tmp / "analisis").mkdir()
    escribir_yaml(tmp / "insumos/source-spec-validation.yaml",
                  {"motor": MOTOR, "catalogos": catalogos_insumo, "campos": campos or []})
    escribir_yaml(tmp / "analisis/inventario-rama-integracion.yaml", inventario(catalogo))
    return inv.main(["--expediente", str(tmp)])


PROPIA = [{"tabla": "T_PROPIA", "cabecera_de": {"tabla": "T202", "evidencia": "x", "cabecera_real": CAB_TIPO_DOC},
           "nombre_pm": True}]


@pytest.mark.parametrize("catalogo, insumo, campos, esperado, mensaje", [
    ({"codigos_comparados": "no_verificado"}, [], None, 0, "OK"),
    ({}, [], None, 1, "codigos_comparados"),
    ({"codigos_comparados": "igual"}, [], None, 1, "cabecera_real"),
    (dict(DIFIERE, pregunta=""), PROPIA, None, 1, "registra la pregunta abierta"),
    (DIFIERE, PROPIA, None, 1, "decision"),
    (dict(DIFIERE, decision="agregar_filas"), [], None, 1, "llave parcial"),
    (dict(DIFIERE, decision="tabla_propia"), PROPIA, None, 0, "OK"),
    (dict(DIFIERE, decision="tabla_propia"), [{"tabla": "T202", "tabla_existente": {"indices": ["code/text"]}}],
     None, 1, "sigue reutilizando"),
    (dict(DIFIERE, decision="tabla_propia"), [], None, 1, "ningún catálogo nuevo"),
    (dict(DIFIERE, decision="solo_dominio"), [], [{"nombre": "X", "catalogo": {"tabla": "T202", "columna": "code/text"}}],
     1, "solo_dominio"),
    (dict(DIFIERE, decision="solo_dominio"), [], [{"nombre": "X", "dominio": ["1"]}], 0, "OK"),
])
def test_hf167_inventario_cruce_de_codigos(tmp_path, capsys, catalogo, insumo, campos, esperado, mensaje):
    assert correr_inventario(tmp_path, catalogo, insumo, campos) == esperado
    assert mensaje in capsys.readouterr().out


def test_hf167_inventario_cabecera_distinta_del_insumo(tmp_path, capsys):
    catalogo = {"codigos_comparados": "igual", "cabecera_real": CAB_DIVIPOLA, "evidencia_cabecera": "sintética"}
    insumo = [{"tabla": "T202", "tabla_existente": {"indices": ["code/text"], "cabecera_real": ["code/text"]}}]
    assert correr_inventario(tmp_path, catalogo, insumo) == 1
    assert "distinta del inventario" in capsys.readouterr().out


# =========================================================================== HF-168 prefijo_de_codigo
REGLA = {"id": "RV-PREF", "tipo": "prefijo_de_codigo", "campo_codigo": "COD_MPIO", "longitud_codigo": 5,
         "campo_prefijo": "COD_DPTO", "longitud_prefijo": 2, "codigo": "SISBEN_ERR_028", "severidad": "1"}


def spec_prefijo():
    s = spec_divipola_real()
    s["reglas_entre_campos"].append(dict(REGLA))
    return s


def test_hf168_esquema_y_referencias():
    assert rv.verify_spec(spec_prefijo()) == []
    s = spec_prefijo()
    s["reglas_entre_campos"][-1]["longitud_prefijo"] = 6
    assert any("mayor que longitud_codigo" in e for e in rv.verify_spec(s))
    s = spec_prefijo()
    s["reglas_entre_campos"][-1]["campo_prefijo"] = "NO_EXISTE"
    assert rv.verify_spec(s)


def linea(spec, **cambios):
    valores = list(spec["fixture"]["registro_base"])
    pos = {c["nombre"]: c["posicion"] for c in spec["campos"]}
    for campo, valor in cambios.items():
        valores[pos[campo] - 1] = valor
    return spec["archivo"]["delimitador"].join(valores)


def test_hf168_validador_python():
    s = spec_prefijo()
    cat = pv.Catalog.from_spec(s)
    hoy = __import__("datetime").date(2030, 1, 1)
    base = s["fixture"]["registro_base"]
    pos = {c["nombre"]: c["posicion"] for c in s["campos"]}
    mpio, dpto = base[pos["COD_MPIO"] - 1], base[pos["COD_DPTO"] - 1]
    assert mpio.zfill(5)[:2] == dpto.zfill(2)   # el registro base es coherente
    codigos = lambda **c: [e["codigo"] for e in pv.validate_record(s, linea(s, **c), cat, hoy)]
    assert "SISBEN_ERR_028" not in codigos()
    otro = next(r[1] for r in next(c for c in s["catalogos"] if c["tabla"] == "102_DANE_DIVIPOLA_STATES_CODES_NH")
                ["filas_sinteticas"] if r[1] != dpto)
    errores = pv.validate_record(s, linea(s, COD_DPTO=otro), cat, hoy)
    assert {"campo": "COD_DPTO", "codigo": "SISBEN_ERR_028", "nivel": "1", "causa": "PREFIJO"} in errores
    # Con el campo vacío (o con su propio error) la regla no aplica.
    assert "SISBEN_ERR_028" not in codigos(COD_DPTO="")


def test_hf168_render_scala(tmp_path):
    s = spec_prefijo()
    out = tmp_path / "gen"
    rv.render_all(s, out)
    scala = {p.name: leer(p) for p in out.rglob("*.scala")}
    spec_fuente = next(t for n, t in scala.items() if 'PrefijoDeCodigo(id = "RV-PREF"' in t)
    assert ('PrefijoDeCodigo(id = "RV-PREF", campoCodigo = COD_MPIO, longitudCodigo = 5,\n'
            '      campoPrefijo = COD_DPTO, longitudPrefijo = 2, codigo = "SISBEN_ERR_028", severidad = Severidad.Error)'
            in spec_fuente)
    assert "final case class PrefijoDeCodigo(" in scala["FieldSpec.scala"]
    assert "case r: ReglaEntreCampos.PrefijoDeCodigo =>" in scala["FieldValidators.scala"]
    assert 'val Prefijo = "PREFIJO"' in scala["FieldValidators.scala"]
    assert "PrefijoDeCodigo(" in scala["FieldValidatorsSpec.scala"]
    codigos = leer(next(out.rglob("codigos-error-*.csv")))
    assert "SISBEN_ERR_028;1;COD_DPTO;Regla RV-PREF" in codigos


# =========================================================================== versión
def test_version_y_changelog():
    version = tuple(int(x) for x in leer(RAIZ / "VERSION").strip().split("."))
    assert version >= (1, 10, 1)
    changelog = leer(RAIZ / "CHANGELOG.md")
    assert "## [1.10.1]" in changelog and "HF-167" in changelog and "HF-168" in changelog
