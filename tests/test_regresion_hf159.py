"""Regresión de 1.9.28: HF-159, observaciones de framework de las auditorías §3c de la corrida SISBEN v2.

- State Calculation: `campo_recent_by` opcional con `where` (sin él, sin `plugin`: orden por asOfPeriod, el defecto del
  motor, decisión humana AJ-004 (AUD-SC3C-01)); choque de nombres solo por mayúsculas con el foundation compartido
  (AUD-SC3C-09, aviso N4); mensaje de la bandera inexistente con `groupBy` (lista vacía, no null).
- Synthesis: `verificar-claves.py` cruza el `fieldType` del GDD GENERADO con el `tipo_salida` de Curation (AUD-SYN3C-05).
- Curation: la bandera de fuente entra siempre en la advertencia HF-119 (AUD-CUR3C-03) y el Spec de la fuente comprueba
  la bandera en el registro ilegible (AUD-CUR3C-05).

Todos los datos son SINTÉTICOS (fuente inventada FUENTEX, foundation compartido inventado); nunca un archivo de un
ambiente real."""
import copy
import importlib.util
import json
import sys
from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parent.parent
KIRO = RAIZ / ".kiro"
SC = KIRO / "skills/edf-statecalc"
CUR = KIRO / "skills/edf-curation"
ANA = KIRO / "skills/edf-analisis"
FIX = SC / "evals/fixtures"
INSUMO_WHERE = FIX / "yaml-skill-statecalc-where-sintetico.yaml"
COMPARTIDO = FIX / "foundation-compartido-sintetico.json"
WHERE_X = "return (field.containsKey('isFUENTEX') && field.isFUENTEX)"
EVID = "[C] decisión humana sintética DH-SINT-01"


def cargar(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = mod
    spec.loader.exec_module(mod)
    return mod


va = cargar("verificar_artefactos_1928", RAIZ / "tools/verificar-artefactos-etapa.py")
vc = cargar("verificar_claves_1928", RAIZ / "tools/verificar-claves.py")
gsc = cargar("render_statecalc_colombia_1928", SC / "scripts/render_statecalc_colombia.py")
sys.path.insert(0, str(CUR / "scripts"))
import render_templates as rt  # noqa: E402


def leer(p):
    return Path(p).read_text(encoding="utf-8")


def escribir_yaml(ruta, datos):
    ruta.write_text(yaml.safe_dump(datos, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return ruta


def insumo(sin_recent_by=True, sin_plugin=True, **sep):
    y = yaml.safe_load(leer(INSUMO_WHERE))
    if sin_recent_by:
        y["modo_colombia"]["separacion_por_fuente"].pop("campo_recent_by")
    if sin_plugin:
        y["instruccion_generacion_calculation"]["contenido_a_escribir"]["valor_resultante"].pop("plugin")
    y["modo_colombia"]["separacion_por_fuente"].update(sep)
    return y


F_ING = {"domain": "dominiosintetico", "fields": [
    {"name": "valorFuentex", "description": "v", "dataType": "STRING"},
    {"name": "fechaCorteFuentex", "description": "f", "dataType": "LONG"}]}


def calc(**kw):
    s = {"name": "fuentex", "type": "MOST_RECENT_VALUE", "select": ["personIdType", "valorFuentex"],
         "groupBy": ["personIdType"], "where": WHERE_X}
    s.update(kw)
    return {"calculations": [{k: v for k, v in s.items() if v is not None}]}


def compartido():
    return json.loads(leer(COMPARTIDO))


# ── HF-159 (a): campo_recent_by opcional con where ──

def test_hf159_sin_campo_recent_by_no_hay_plugin(tmp_path):
    ruta = escribir_yaml(tmp_path / "yaml-skill-statecalc.yaml", insumo())
    salidas = gsc.generar(ruta, COMPARTIDO)
    sec = json.loads(salidas["statecalc-aggregate-fuentex.json"])["calculations"][0]
    assert "plugin" not in sec and sec["where"] == WHERE_X
    assert list(sec) == ["name", "description", "type", "select", "groupBy", "where"]
    avisos = json.loads(salidas["generacion.json"])["avisos"]
    assert any("asOfPeriod" in a and "HF-159" in a for a in avisos), avisos
    for n, t in salidas.items():
        (tmp_path / n).write_text(t, encoding="utf-8")
    hall, av = va.verificar_statecalc(json.loads(salidas["statecalc-aggregate-fuentex.json"]),
                                      json.loads(salidas["statecalc-foundation-fuentex.json"]), modo="colombia",
                                      compartido=compartido(), soporta_where=EVID, bandera_fuente="isFUENTEX",
                                      campo_recent_by=va.recent_by_insumo(insumo()))
    assert hall == [] and any("ordena por asOfPeriod" in a and "MostRecentValue.scala:17" in a for a in av), av


def test_hf159_campo_recent_by_construye_el_plugin_y_choca_si_difiere(tmp_path):
    solo = escribir_yaml(tmp_path / "a.yaml", insumo(sin_recent_by=False))
    sec = json.loads(gsc.generar(solo, COMPARTIDO)["statecalc-aggregate-fuentex.json"])["calculations"][0]
    assert sec["plugin"] == {"recentBy": "fechaCorteFuentex"}
    igual = escribir_yaml(tmp_path / "b.yaml", insumo(sin_recent_by=False, sin_plugin=False))
    assert json.loads(gsc.generar(igual, COMPARTIDO)["statecalc-aggregate-fuentex.json"])["calculations"][0][
        "plugin"] == {"recentBy": "fechaCorteFuentex"}
    distinto = escribir_yaml(tmp_path / "c.yaml", insumo(sin_recent_by=False, sin_plugin=False,
                                                         campo_recent_by="fechaCorteX"))
    with pytest.raises(ValueError, match="HF-159"):
        gsc.generar(distinto, COMPARTIDO)


def test_hf159_verificador_cruza_plugin_con_el_insumo():
    plugin = {"recentBy": "fechaCorteFuentex"}
    kw = dict(modo="colombia", compartido=compartido(), soporta_where=EVID, bandera_fuente="isFUENTEX")
    hall, _ = va.verificar_statecalc(calc(plugin=plugin), F_ING, campo_recent_by="otroCampo", **kw)
    assert any("campo_recent_by" in h and "HF-159" in h for h in hall), hall
    hall, av = va.verificar_statecalc(calc(plugin=plugin), F_ING, campo_recent_by=None, **kw)
    assert hall == [] and any("no declara" in a and "campo_recent_by" in a for a in av)
    assert any("NullPointerException" in a and "último recurso" in a for a in av)
    hall, _ = va.verificar_statecalc(calc(), F_ING, campo_recent_by="fechaCorteFuentex", **kw)
    assert any("campo_recent_by" in h for h in hall)
    hall, av = va.verificar_statecalc(calc(), F_ING, **kw)          # sin insumo: no se cruza
    assert hall == [] and any("asOfPeriod" in a for a in av)
    assert va.recent_by_insumo(None) is va.NO_DECLARADO
    assert va.recent_by_insumo({"modo_colombia": {"separacion_por_fuente": {"campo_recent_by": ""}}}) is None


def test_hf159_plantilla_y_documentacion():
    tpl_txt = leer(ANA / "assets/templates/yaml-skill-statecalc.yaml.tpl")
    tpl = yaml.safe_load(tpl_txt)
    assert "campo_recent_by" in tpl["modo_colombia"]["separacion_por_fuente"]
    assert "OPCIONAL (HF-159)" in tpl_txt and "asOfPeriod" in tpl_txt
    skill = " ".join(leer(SC / "SKILL.md").split())
    assert "HF-159" in skill and "`asOfPeriod`, **sin** `plugin`" in skill
    ref = " ".join(leer(SC / "references/modo-colombia.md").split())
    assert "Orden por defecto: `asOfPeriod`, **sin** `plugin`" in ref and "solo en mayúsculas" in ref
    # 1.10.0: no se fija la versión exacta; se exige la entrada 1.9.28 y una VERSION igual o posterior.
    assert "[1.9.28]" in leer(RAIZ / "CHANGELOG.md")
    assert tuple(map(int, leer(RAIZ / "VERSION").strip().split("."))) >= (1, 9, 28)


# ── HF-159 (b): choque solo por mayúsculas (AUD-SC3C-09) y mensaje con groupBy ──

def compartido_mayusculas(tmp_path):
    c = compartido()
    c["fields"].append({"name": "VALORFUENTEX", "description": "otra fuente (sintético)", "dataType": "STRING"})
    c["fields"].append({"name": "otraFecha", "description": "x", "dataType": "LONG", "aliases": ["FechaCorteX"]})
    ruta = tmp_path / "compartido-mayusculas.json"
    ruta.write_text(json.dumps(c), encoding="utf-8")
    return ruta


def test_hf159_generador_avisa_mayusculas_sin_nombre_del_compartido(tmp_path, capsys):
    salidas = gsc.generar(INSUMO_WHERE, compartido_mayusculas(tmp_path))
    nombres = [e["name"] for e in json.loads(salidas["statecalc-foundation-fuentex.json"])["fields"]]
    assert "valorFuentex" in nombres                                 # aviso, no error: se genera
    avisos = json.loads(salidas["generacion.json"])["avisos"]
    mayus = [a for a in avisos if "solo en mayúsculas" in a]
    assert len(mayus) == 2 and all("N4" in a and "HF-159" in a for a in mayus), avisos
    assert not any("VALORFUENTEX" in a or "FechaCorteX" in a for a in avisos)   # HF-158: nombres del compartido
    err = capsys.readouterr().err
    assert "VALORFUENTEX" in err and "FechaCorteX" in err


def test_hf159_verificador_avisa_mayusculas(tmp_path, capsys):
    salidas = gsc.generar(INSUMO_WHERE, COMPARTIDO)
    for n, t in salidas.items():
        (tmp_path / n).write_text(t, encoding="utf-8")
    base = ["statecalc", "--modo", "colombia", "--calculation", str(tmp_path / "statecalc-aggregate-fuentex.json"),
            "--foundation", str(tmp_path / "statecalc-foundation-fuentex.json"), "--insumo", str(INSUMO_WHERE)]
    capsys.readouterr()
    assert va.main(base + ["--foundation-compartido", str(compartido_mayusculas(tmp_path))]) == 0
    out = capsys.readouterr().out
    assert "`valorFuentex` coincide solo en mayúsculas con `VALORFUENTEX`" in out and "ARTEFACTOS OK" in out
    assert "`fechaCorteX` coincide solo en mayúsculas con `FechaCorteX`" in out
    assert va.choques_mayusculas(["isFUENTEX"], {"isFUENTEX"}) == []   # exacto: es otro hallazgo, no este aviso


def test_hf159_bandera_inexistente_con_groupby_da_lista_vacia():
    kw = dict(modo="colombia", soporta_where=EVID, bandera_fuente="isFUENTEX")
    hall = va.verificar_calculation(calc(), F_ING, **kw)                         # sin compartido
    msg = [h for h in hall if "no existe" in h and "isFUENTEX" in h]
    assert msg and "lista vacía `[]`" in msg[0] and "null siempre" not in msg[0], hall
    hall = va.verificar_calculation(calc(groupBy=None), F_ING, **kw)
    assert any("null siempre" in h for h in hall), hall
    f = copy.deepcopy(F_ING)
    f["fields"].append({"name": "isFuentex", "description": "b", "dataType": "BOOLEAN"})
    hall = va.verificar_calculation(calc(), f, **kw)
    assert any("existe `isFuentex`, que solo difiere en mayúsculas" in h for h in hall), hall


# ── HF-159 (c): fieldType del GDD generado contra Curation (AUD-SYN3C-05) ──

CUR_MIN = {"campos_curados": [{"destino": "valorFuentex", "tipo_salida": "texto"},
                              {"destino": "fechaCorteFuentex", "tipo_salida": "largo"}],
           "parametros": {"campo_advertencias": "advertencias", "bandera_fuente": "isFUENTEX"}}
SYN_OK = {"instruccion_generacion_gdd": {"contenido_a_escribir": {"campos_a_generar": [
    {"name": "valorFuentex", "fieldType": "String", "handler": "LFP"},
    {"name": "fechaCorteFuentex", "fieldType": "Long", "handler": "LFP"},
    {"name": "isFUENTEX", "fieldType": "Boolean", "handler": "LFP"}]}}}


def _expediente(tmp_path, tipo_bandera):
    ins = tmp_path / "insumos"
    ins.mkdir(parents=True)
    escribir_yaml(ins / "source-spec-curation.yaml", CUR_MIN)
    escribir_yaml(ins / "yaml-skill-synthesis.yaml", SYN_OK)
    sc = yaml.safe_load(leer(INSUMO_WHERE))
    sc.pop("mapeo_campos")
    escribir_yaml(ins / "yaml-skill-statecalc.yaml", sc)
    gdd = tmp_path / "propuestas/synthesis/domaindictionary.json"
    gdd.parent.mkdir(parents=True)
    gdd.write_text(json.dumps({"domain": "fuentex", "version": 1, "fields": [
        {"name": "valorFuentex", "fieldType": "String", "handler": "LFP"},
        {"name": "fechaCorteFuentex", "fieldType": "Long", "handler": "LFP"},
        {"name": "isFUENTEX", "fieldType": tipo_bandera, "handler": "LFP"}]}), encoding="utf-8")
    return ins


def test_hf159_verificar_claves_cruza_el_gdd_generado(tmp_path, capsys):
    ok = _expediente(tmp_path / "ok", "Boolean")
    assert vc.main(["--dir", str(ok)]) == 0, capsys.readouterr().out
    capsys.readouterr()
    # control negativo: el insumo dice Boolean, pero el ART-061 generado (editado o desfasado) dice String
    malo = _expediente(tmp_path / "malo", "String")
    assert vc.main(["--dir", str(malo)]) == 1
    out = capsys.readouterr().out
    assert "X FIELDTYPE GDD  'isFUENTEX'" in out and "'Boolean'" in out and "HF-159" in out
    assert vc.fieldtype_gdd_generado(None, {}, "") == []


# ── HF-159 (d, e): Curation, bandera en HF-119 y en el registro ilegible ──

def spec_con_bandera(tmp_path, bandera="isFUENTEX"):
    spec_ruta = CUR / "assets/examples/sisben/source-spec.sisben.yaml"
    fx = spec_ruta.parent / "fixture"
    for p in fx.rglob("*"):
        if p.is_file():
            destino = tmp_path / "fixture" / p.relative_to(fx)
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_bytes(p.read_bytes())
    spec = yaml.safe_load(leer(spec_ruta))
    if bandera:
        spec["parametros"]["bandera_fuente"] = bandera
    return escribir_yaml(tmp_path / "spec.yaml", spec)


def test_hf159_bandera_siempre_en_la_advertencia_hf119(tmp_path):
    spec = yaml.safe_load(leer(spec_con_bandera(tmp_path)))
    aviso = rt.avisos_dictionary(spec)
    assert len(aviso) == 1 and "isFUENTEX" in aviso[0] and "bandera de fuente (HF-157)" in aviso[0]
    assert aviso[0].index("subscriberBlockReason") < aviso[0].index("isFUENTEX")
    # con el dictionary real manda el cruce: si no la tiene, no se avisa
    assert all("isFUENTEX" not in a for a in rt.avisos_dictionary(spec, {"currentPartyType"}))
    assert any("isFUENTEX" in a for a in rt.avisos_dictionary(spec, {"isFUENTEX"}))
    sin = copy.deepcopy(spec)
    sin["parametros"].pop("bandera_fuente")
    assert "bandera de fuente" not in rt.avisos_dictionary(sin)[0]


def test_hf159_spec_de_la_fuente_comprueba_la_bandera_en_el_registro_ilegible(tmp_path):
    out = tmp_path / "out"
    manifest = rt.render(spec_con_bandera(tmp_path), out, CUR / "assets/templates",
                         CUR / "assets/schema/source-spec.schema.yaml")
    spec_scala = next(out.rglob("*ProcessorSpec.scala")).read_text(encoding="utf-8")
    bloque = spec_scala[spec_scala.index('curar("{no es json"'):]
    bloque = bloque[:bloque.index("  }\n")]
    assert 'assert(record.toJavaMap.get("isFUENTEX") == java.lang.Boolean.TRUE)' in bloque
    assert any("isFUENTEX" in a and a.startswith("ADVERTENCIA HF-119") for a in manifest["advertencias"])
    assert rt.bandera_assert_ilegible_scala({"parametros": {}}) == ""
