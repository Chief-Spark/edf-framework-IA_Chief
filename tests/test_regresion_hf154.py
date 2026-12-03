"""Regresión de HF-154 (1.9.26, decisión del usuario AJ-003): el GDD de Synthesis usa el formato del diccionario del
motor del equipo, "version": 1 (la forma es la de DictionaryFieldV1, DomainDictionaryV1.java:44-51; el lector se elige
por version, DomainDictionaryInternal.scala:90-96; DictionaryFieldV2 no tiene fieldType, así que version 2 + fieldType
es error). Cada entrada de fields[] es exactamente {name, fieldType, handler}, en ese orden, sin description;
handler siempre explícito en {EUC, LAP, LFP} (nunca null ni ausente) y fieldType de los tipos del motor
(DomainDictionaryInternal.scala:36-38 y :56-63). Datos sintéticos; la parte de la corrida SISBEN v2 se omite si la
corrida no está en el repositorio."""
import copy
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parent.parent
SYN = RAIZ / ".kiro/skills/edf-synthesis"
ANA = RAIZ / ".kiro/skills/edf-analisis"
EXP = RAIZ / "ejecuciones/sisben-e2e-v2/expedientes/sisben"
FIX_JURAD = SYN / "evals/fixtures/yaml-skill-synthesis-jurad-sintetico.yaml"
corrida = pytest.mark.skipif(not (EXP / "insumos").is_dir(), reason="sin la corrida SISBEN v2")

CLAVES = ["name", "fieldType", "handler"]
HANDLERS = {"EUC", "LAP", "LFP"}
TIPOS = {"String", "Int", "Integer", "Long", "Double", "Boolean", "Complex", "Period"}


def cargar(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = mod
    spec.loader.exec_module(mod)
    return mod


gsyn = cargar("render_synthesis_colombia_hf154", SYN / "scripts/render_synthesis_colombia.py")
va = cargar("verificar_artefactos_hf154", RAIZ / "tools/verificar-artefactos-etapa.py")
vc = cargar("verificar_claves_hf154", RAIZ / "tools/verificar-claves.py")


def leer(p):
    return Path(p).read_text(encoding="utf-8")


def insumo_ejemplo():
    """El fixture Jurad de evals (modo propio) con modo Colombia activado: el generador solo cubre ese modo."""
    insumo = yaml.safe_load(leer(FIX_JURAD))
    insumo["documento"]["ingesta"] = "jurad"
    insumo["modo_colombia"] = {"aplica": True}
    insumo["carga"] = {"tipo_carga": "delta"}
    return insumo


def escribir(tmp_path, insumo):
    ruta = tmp_path / "yaml-skill-synthesis.yaml"
    ruta.write_text(yaml.safe_dump(insumo, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return ruta


def comprobar_forma(gdd_texto):
    gdd = json.loads(gdd_texto)
    assert gdd["version"] == 1                          # HF-154: forma de DictionaryFieldV1
    assert gdd["fields"], "GDD vacío"
    for f in gdd["fields"]:
        assert list(f) == CLAVES, f                     # exactamente esas claves, en ese orden
        assert f["handler"] in HANDLERS, f
        assert f["fieldType"] in TIPOS, f
        assert "description" not in f
    assert '"handler": null' not in gdd_texto
    assert va.verificar_gdd(gdd) == []
    return gdd


# ── Vocabulario: el mismo en el generador, los dos verificadores y el motor ──

def test_vocabulario_igual_al_del_motor():
    assert set(va.HANDLERS_MOTOR) == set(vc.HANDLERS_MOTOR) == HANDLERS
    assert set(va.FIELD_TYPES_MOTOR) == set(vc.FIELD_TYPES_MOTOR) == TIPOS
    motor = RAIZ / "Motor-Oxigen/oxygen-synthesis/src/main/scala/com/experian/edf/oxygen/consistencycheck/domain"
    if (motor / "DomainDictionaryInternal.scala").is_file():
        texto = leer(motor / "DomainDictionaryInternal.scala")
        for t in TIPOS:
            assert f'Type = "{t}"' in texto, t
        for h in HANDLERS:
            assert f'FieldHandler = "{h}"' in texto, h
    # HF-157 (1.9.27): booleano -> Boolean, para la bandera de fuente
    assert vc.FIELD_TYPE_POR_TIPO_SALIDA == {"texto": "String", "entero": "Int", "largo": "Long", "booleano": "Boolean"}


def test_plantilla_del_gdd_tiene_la_forma_nueva():
    claves, entrada, version = gsyn.esqueleto_gdd(leer(SYN / "assets/domaindictionary.json.template"))
    assert claves == ["domain", "version", "fields"] and entrada == CLAVES and version == 1
    assert gsyn.VERSION_GDD == 1
    tpl = leer(SYN / "assets/domaindictionary.json.template")
    assert "omitir esta clave por completo si es LFP" not in tpl
    sin_comentarios = "\n".join(l.split("//")[0] for l in tpl.splitlines())
    assert '"description"' not in sin_comentarios


# ── Generador con el insumo de ejemplo ──

def test_generador_con_el_insumo_de_ejemplo(tmp_path):
    salidas = gsyn.generar(escribir(tmp_path, insumo_ejemplo()))
    gdd = comprobar_forma(salidas["domaindictionary.json"])
    assert [(f["name"], f["fieldType"], f["handler"]) for f in gdd["fields"]] == [
        ("filingDate", "Long", "EUC"), ("caseStatus", "String", "LAP"), ("caseNumber", "String", "LFP")]
    # determinista: mismo insumo, mismos bytes
    assert gsyn.generar(escribir(tmp_path, insumo_ejemplo()))["domaindictionary.json"] == salidas["domaindictionary.json"]


@pytest.mark.parametrize("cambio,texto", [
    (lambda c: c.update(handler=None), "sin handler (o handler null)"),
    (lambda c: c.pop("handler"), "sin handler"),
    (lambda c: c.update(handler="XYZ"), "handler 'XYZ'"),
    (lambda c: c.update(handler="lfp"), "handler 'lfp'"),
    (lambda c: c.update(fieldType="Lista"), "fieldType 'Lista'"),
    (lambda c: c.pop("fieldType"), "sin fieldType"),
    (lambda c: c.update(description="texto"), "trae description"),
])
def test_generador_rechaza_entradas_invalidas(tmp_path, cambio, texto):
    insumo = insumo_ejemplo()
    cambio(insumo["instruccion_generacion_gdd"]["contenido_a_escribir"]["campos_a_generar"][2])
    with pytest.raises(ValueError, match=r"(?s).*" + texto.replace("(", r"\(").replace(")", r"\)")):
        gsyn.generar(escribir(tmp_path, insumo))


def test_generador_admite_trazabilidad_que_no_pasa_al_gdd(tmp_path):
    insumo = insumo_ejemplo()
    insumo["instruccion_generacion_gdd"]["contenido_a_escribir"]["campos_a_generar"][2]["decision_ref"] = "APR-999"
    gdd = comprobar_forma(gsyn.generar(escribir(tmp_path, insumo))["domaindictionary.json"])
    assert all("decision_ref" not in f for f in gdd["fields"])


def test_main_falla_con_rc_1_y_no_escribe(tmp_path, capsys):
    insumo = insumo_ejemplo()
    insumo["instruccion_generacion_gdd"]["contenido_a_escribir"]["campos_a_generar"][0]["handler"] = None
    out = tmp_path / "out"
    assert gsyn.main(["--insumo", str(escribir(tmp_path, insumo)), "--out", str(out)]) == 1
    assert "handler" in capsys.readouterr().err and not out.exists()


# ── Verificador de artefactos: controles negativos sobre el GDD ──

@pytest.mark.parametrize("entrada,texto", [
    ({"name": "x", "fieldType": "String", "handler": None}, "nunca null"),
    ({"name": "x", "fieldType": "String", "handler": "XYZ"}, "solo acepta EUC, LAP o LFP"),
    ({"name": "x", "fieldType": "Lista", "handler": "LFP"}, "fieldType 'Lista'"),
    ({"name": "x", "fieldType": "String"}, "sin `handler`"),
    ({"name": "x", "fieldType": "String", "handler": "LFP", "description": "d"}, "lleva `description`"),
])
def test_verificador_de_artefactos_rechaza(entrada, texto):
    gdd = {"domain": "d", "version": 1, "fields": [{"name": "a", "fieldType": "Int", "handler": "LFP"}, entrada]}
    assert any(texto in h for h in va.verificar_gdd(gdd)), va.verificar_gdd(gdd)


# ── Versión del GDD: version 2 + fieldType es error ──

def test_version_2_con_fieldtype_falla_en_el_verificador_de_artefactos():
    gdd = {"domain": "d", "version": 2, "fields": [{"name": "a", "fieldType": "Int", "handler": "LFP"}]}
    hall = va.verificar_gdd(gdd)
    assert any("version 2 y entradas con `fieldType`" in h and "DomainDictionaryInternal.scala:90-96" in h for h in hall)
    gdd["version"] = 1
    assert va.verificar_gdd(gdd) == []


def test_version_2_en_la_plantilla_falla_en_el_generador(tmp_path, monkeypatch):
    tpl = tmp_path / "domaindictionary.json.template"
    tpl.write_text(leer(gsyn.TPL_GDD).replace('"version": 1,', '"version": 2,'), encoding="utf-8")
    monkeypatch.setattr(gsyn, "TPL_GDD", tpl)
    with pytest.raises(ValueError, match="exige version 1"):
        gsyn.generar(escribir(tmp_path, insumo_ejemplo()))


def test_version_2_con_fieldtype_falla_en_verificar_claves(tmp_path, capsys):
    (tmp_path / "source-spec-curation.yaml").write_text(yaml.safe_dump({
        "campos_curados": [{"destino": "nivelSisben", "tipo_salida": "entero"}]}), encoding="utf-8")
    (tmp_path / "yaml-skill-synthesis.yaml").write_text(yaml.safe_dump(
        gen({"name": "nivelSisben", "fieldType": "Int", "handler": "LFP"})), encoding="utf-8")
    gdd = tmp_path / "dd.json"
    gdd.write_text(json.dumps({"domain": "d", "version": 2,
                               "fields": [{"name": "nivelSisben", "fieldType": "Int", "handler": "LFP"}]}), encoding="utf-8")
    assert vc.main(["--dir", str(tmp_path), "--gdd-generado", str(gdd)]) == 1
    assert "X VERSION GDD" in capsys.readouterr().out
    gdd.write_text(json.dumps({"domain": "d", "version": 1,
                               "fields": [{"name": "nivelSisben", "fieldType": "Int", "handler": "LFP"}]}), encoding="utf-8")
    assert vc.main(["--dir", str(tmp_path), "--gdd-generado", str(gdd)]) == 0


# ── verificar-claves: fieldType frente al tipo_salida de Curation ──

TIPOS_SALIDA = {"grupoSisben": "texto", "nivelSisben": "entero", "fechaDigitacion": "largo", "monto": "decimal"}


def gen(*entradas):
    return {"instruccion_generacion_gdd": {"contenido_a_escribir": {"campos_a_generar": list(entradas)}}}


def test_verificar_claves_acepta_el_mapeo_de_hf154():
    syn = gen({"name": "grupoSisben", "fieldType": "String", "handler": "LFP"},
              {"name": "nivelSisben", "fieldType": "Int", "handler": "LAP"},
              {"name": "fechaDigitacion", "fieldType": "Long", "handler": "EUC"},
              {"name": "advertenciasCuracion", "fieldType": "String", "handler": "LFP"})
    assert vc.forma_gdd_synthesis(syn, TIPOS_SALIDA, "advertenciasCuracion") == ([], [])


@pytest.mark.parametrize("entrada,marca,texto", [
    ({"name": "nivelSisben", "fieldType": "String", "handler": "LFP"}, "X FIELDTYPE", "corresponde 'Int'"),
    ({"name": "monto", "fieldType": "Double", "handler": "LFP"}, "X FIELDTYPE", "sin fieldType decidido"),
    ({"name": "advertenciasCuracion", "fieldType": "Lista", "handler": "LFP"}, "X FIELDTYPE", "fieldType 'Lista'"),
    ({"name": "grupoSisben", "fieldType": "String", "handler": "XYZ"}, "X HANDLER", "handler 'XYZ'"),
])
def test_verificar_claves_errores(entrada, marca, texto):
    errores, _ = vc.forma_gdd_synthesis(gen(entrada), TIPOS_SALIDA, "advertenciasCuracion")
    assert any(m == marca and texto in t for m, _, t in errores), errores


def test_verificar_claves_avisa_la_forma_vieja():
    _, avisos = vc.forma_gdd_synthesis(gen({"name": "grupoSisben", "description": "d", "handler": None}),
                                       TIPOS_SALIDA, "")
    assert len(avisos) == 3 and all("HF-154" in a for a in avisos)


def test_verificar_claves_main_sale_1_con_fieldtype_errado(tmp_path, capsys):
    (tmp_path / "source-spec-curation.yaml").write_text(yaml.safe_dump({
        "campos_curados": [{"destino": "nivelSisben", "tipo_salida": "entero"}],
        "parametros": {"campo_advertencias": "advertenciasCuracion"}}), encoding="utf-8")
    (tmp_path / "yaml-skill-synthesis.yaml").write_text(yaml.safe_dump(
        gen({"name": "nivelSisben", "fieldType": "Long", "handler": "LFP"})), encoding="utf-8")
    assert vc.main(["--dir", str(tmp_path)]) == 1
    assert "X FIELDTYPE" in capsys.readouterr().out


# ── Plantilla del insumo (edf-analisis) ──

def test_plantilla_del_insumo_pide_fieldtype_y_handler_explicito():
    tpl = leer(ANA / "assets/templates/yaml-skill-synthesis.yaml.tpl")
    entrada = yaml.safe_load(tpl)["instruccion_generacion_gdd"]["contenido_a_escribir"]["campos_a_generar"][0]
    assert list(entrada) == CLAVES and entrada["handler"] != None   # noqa: E711
    assert "null = LFP" not in tpl and "fuente_fieldType" in tpl


# ── Corrida SISBEN v2 (ART-060 v1.4.0, ART-061, ART-062) ──

@corrida
def test_corrida_insumo_y_gdd():
    """ART-060 v1.5.0 (AJ-003, AJ-004 y AJ-005): 35 entradas, la bandera isSISBEN como Boolean LFP (HF-157). Con AJ-005
    (HF-163) ART-061 se generó con --gdd-destino (GDD real del ambiente, que no está en el repositorio): las entradas que
    ya existen iguales allí se omiten y generacion.json las lista en omitidos_por_existir."""
    insumo = yaml.safe_load(leer(EXP / "insumos/yaml-skill-synthesis.yaml"))
    assert insumo["documento"]["version"] == "1.5.0"
    spec = yaml.safe_load(leer(EXP / "insumos/source-spec-curation.yaml"))
    tipos = {c["destino"]: c["tipo_salida"] for c in spec["campos_curados"]}
    campos = insumo["instruccion_generacion_gdd"]["contenido_a_escribir"]["campos_a_generar"]
    assert len(campos) == 35 and all(c["handler"] == "LFP" for c in campos)
    bandera = spec["parametros"]["bandera_fuente"]
    assert [c["fieldType"] for c in campos if c["name"] == bandera] == ["Boolean"]
    assert vc.forma_gdd_synthesis(insumo, tipos, spec["parametros"]["campo_advertencias"]) == ([], [])
    salidas = gsyn.generar(EXP / "insumos/yaml-skill-synthesis.yaml")
    comprobar_forma(salidas["domaindictionary.json"])
    omitidos = json.loads(leer(EXP / "propuestas/synthesis/generacion.json")).get("omitidos_por_existir") or []
    gdd = comprobar_forma(leer(EXP / "propuestas/synthesis/domaindictionary.json"))
    esperado = json.loads(salidas["domaindictionary.json"])
    assert gdd["fields"] == [f for f in esperado["fields"] if f["name"] not in omitidos]
    assert {k: v for k, v in gdd.items() if k != "fields"} == {k: v for k, v in esperado.items() if k != "fields"}
    assert [f["name"] for f in gdd["fields"]] == [c["name"] for c in campos if c["name"] not in omitidos]
    assert all(f["handler"] == "LFP" for f in gdd["fields"])


@corrida
def test_corrida_art062_solo_cambia_la_cabecera():
    nuevo = gsyn.generar(EXP / "insumos/yaml-skill-synthesis.yaml")["consistency-application-block.sisben.conf"]
    # 1.9.27: la cabecera lleva la versión del framework que generó; la corrida se generó con una versión anterior.
    # 1.10.0 (HF-163): el generador cambió, así que el sha256 del script de la cabecera también; se normaliza.
    sin_version = lambda t: re.sub(r"(sha256 del script:\n#   )[0-9a-f]{64}", r"\1<sha>",  # noqa: E731
                                   re.sub(r"EDF \d+\.\d+\.\d+", "EDF <version>",
                                          re.sub(r"son sus \d+ entradas", "son sus <n> entradas", t)))
    # AJ-005: el número de entradas depende de --gdd-destino (omitidos_por_existir), que la prueba no tiene.
    assert sin_version(nuevo) == sin_version(leer(EXP / "propuestas/synthesis/consistency-application-block.sisben.conf"))
    assert all(not l.strip() or l.startswith("#") for l in nuevo.splitlines())
    proc = json.loads(leer(EXP / "propuestas/synthesis/generacion.json"))
    assert re.fullmatch(r"\d+\.\d+\.\d+", proc["framework"]) and tuple(map(int, proc["framework"].split("."))) <= tuple(map(int, leer(RAIZ / "VERSION").strip().split(".")))


def test_controles_negativos_no_dependen_del_fixture():
    """El fixture de ejemplo no se modifica al probar los controles negativos."""
    antes = leer(FIX_JURAD)
    insumo = copy.deepcopy(insumo_ejemplo())
    insumo["instruccion_generacion_gdd"]["contenido_a_escribir"]["campos_a_generar"][0]["handler"] = "XYZ"
    assert leer(FIX_JURAD) == antes
