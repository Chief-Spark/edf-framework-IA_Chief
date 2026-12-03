"""Regresión de 1.9.27 (decisiones humanas AJ-004): HF-155 (`where` según el ambiente), HF-156 (forma y nombre de los
artefactos de State Calculation en modo Colombia) y HF-157 (bandera de fuente en Curation, Synthesis y State
Calculation). Todos los datos son SINTÉTICOS: el foundation compartido es un archivo inventado con la bandera isFUENTEX
(`edf-statecalc/evals/fixtures/foundation-compartido-sintetico.json`), nunca un archivo de un ambiente real."""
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
SYN = KIRO / "skills/edf-synthesis"
ANA = KIRO / "skills/edf-analisis"
FIX = SC / "evals/fixtures"
INSUMO_WHERE = FIX / "yaml-skill-statecalc-where-sintetico.yaml"
COMPARTIDO = FIX / "foundation-compartido-sintetico.json"
WHERE_X = "return (field.containsKey('isFUENTEX') && field.isFUENTEX)"


def cargar(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = mod
    spec.loader.exec_module(mod)
    return mod


va = cargar("verificar_artefactos_1927", RAIZ / "tools/verificar-artefactos-etapa.py")
vc = cargar("verificar_claves_1927", RAIZ / "tools/verificar-claves.py")
gsc = cargar("render_statecalc_colombia_1927", SC / "scripts/render_statecalc_colombia.py")
gsyn = cargar("render_synthesis_colombia_1927", SYN / "scripts/render_synthesis_colombia.py")
sys.path.insert(0, str(CUR / "scripts"))
import render_templates as rt  # noqa: E402


def leer(p):
    return Path(p).read_text(encoding="utf-8")


def insumo_where():
    return yaml.safe_load(leer(INSUMO_WHERE))


def escribir_yaml(ruta, datos):
    ruta.write_text(yaml.safe_dump(datos, allow_unicode=True, sort_keys=False), encoding="utf-8")
    return ruta


def compartido():
    return json.loads(leer(COMPARTIDO))


F_ING = {"domain": "dominiosintetico", "fields": [
    {"name": "valorFuentex", "description": "v", "dataType": "STRING"},
    {"name": "fechaCorteFuentex", "description": "f", "dataType": "LONG"}]}


def calc(**kw):
    s = {"name": "fuentex", "type": "MOST_RECENT_VALUE", "select": ["personIdType", "valorFuentex"],
         "where": WHERE_X, "plugin": {"recentBy": "fechaCorteFuentex"}}
    s.update(kw)
    return {"calculations": [{k: v for k, v in s.items() if v is not None}]}


EVID = "[C] decisión humana sintética DH-SINT-01"


# ── HF-155: where solo con ambiente.soporta_where y con la forma de la bandera ──

def test_hf155_where_admitido_solo_con_soporta_where():
    sin = va.verificar_calculation(calc(), F_ING, modo="colombia", compartido=compartido())
    assert any("trae `where`" in h and "JDK 17" in h and "HF-155" in h for h in sin), sin
    hall, avisos = va.verificar_statecalc(calc(), F_ING, modo="colombia", compartido=compartido(),
                                          soporta_where=EVID, bandera_fuente="isFUENTEX", secciones_existentes=set())
    assert hall == [], hall
    assert any("admitido por ambiente.soporta_where" in a and "HF-157" in a for a in avisos)
    # con where no se exige defaultValue en el campo de orden ni la excepción HF-130
    assert not any("defaultValue" in h or "HF-130" in h for h in hall)


def test_hf155_ambiente_exige_true_y_evidencia():
    ok = {"ambiente": {"soporta_where": True, "evidencia": EVID}}
    assert va.ambiente_where(ok) == EVID
    for malo in ({"ambiente": {"soporta_where": True}}, {"ambiente": {"soporta_where": "true", "evidencia": EVID}},
                 {"ambiente": {"soporta_where": True, "evidencia": "[PM] por confirmar"}}, {}, None):
        assert va.ambiente_where(malo) is None, malo


@pytest.mark.parametrize("where", [
    "return field.isFUENTEX",
    "return (field.containsKey('isFUENTEX') && field.isFUENTEY)",
    "return (field.containsKey('isFUENTEX') && field.isFUENTEX) || true",
    "return (field.containsKey(\"isFUENTEX\") && field.isFUENTEX)",
    "return field.dataSource == 'FUENTEX'",
])
def test_hf155_forma_exacta_del_where(where):
    hall = va.verificar_calculation(calc(where=where), F_ING, modo="colombia", compartido=compartido(),
                                    soporta_where=EVID)
    assert any("fuera de la forma admitida" in h for h in hall), hall
    assert va.forma_where("isFUENTEX") == WHERE_X and va.bandera_de_where(WHERE_X) == "isFUENTEX"


def test_hf155_bandera_inexistente_o_no_booleana_es_hallazgo():
    w = "return (field.containsKey('isOTRA') && field.isOTRA)"
    hall = va.verificar_calculation(calc(where=w), F_ING, modo="colombia", compartido=compartido(), soporta_where=EVID)
    assert any("isOTRA" in h and "no existe" in h for h in hall), hall
    # sin el compartido y sin declararla en la ingesta: también hallazgo, con la pista de --foundation-compartido
    hall = va.verificar_calculation(calc(), F_ING, modo="colombia", soporta_where=EVID)
    assert any("--foundation-compartido" in h for h in hall), hall
    # isFUENTEY trae `datatype` en minúscula en el compartido: el motor la lee STRING, no BOOLEAN
    w = "return (field.containsKey('isFUENTEY') && field.isFUENTEY)"
    hall = va.verificar_calculation(calc(where=w), F_ING, modo="colombia", compartido=compartido(), soporta_where=EVID)
    assert any("debe ser BOOLEAN" in h and "minúscula" in h for h in hall), hall
    # declarada en el foundation de la ingesta como BOOLEAN: vale sin el compartido
    f = copy.deepcopy(F_ING)
    f["fields"].insert(0, {"name": "isFUENTEX", "description": "b", "dataType": "BOOLEAN"})
    assert va.verificar_calculation(calc(select=["valorFuentex"]), f, modo="colombia", soporta_where=EVID) == []
    # bandera distinta de la declarada en el insumo
    hall = va.verificar_calculation(calc(select=["valorFuentex"]), f, modo="colombia", soporta_where=EVID,
                                    bandera_fuente="isFUENTEZ")
    assert any("bandera_fuente `isFUENTEZ`" in h for h in hall), hall


def test_hf155_group_by_en_select_y_recent_by_numerico():
    hall = va.verificar_calculation(calc(groupBy=["personIdNumber"]), F_ING, modo="colombia", compartido=compartido(),
                                    soporta_where=EVID)
    assert any("no está en select" in h for h in hall), hall
    hall, avisos = va.verificar_statecalc(calc(groupBy=["personIdType"]), F_ING, modo="colombia",
                                          compartido=compartido(), soporta_where=EVID)
    assert hall == [] and any("LISTA con un elemento por grupo" in a for a in avisos)
    f = copy.deepcopy(F_ING)
    f["fields"][1]["dataType"] = "STRING"
    assert any("declara LONG o INTEGER" in h for h in
               va.verificar_calculation(calc(), f, modo="colombia", compartido=compartido(), soporta_where=EVID))


def test_hf155_sin_declaracion_todo_sigue_como_antes():
    """El caso sin ambiente.soporta_where no cambia: where = hallazgo y separación por recentBy + defaultValue."""
    f = {"fields": [{"name": "valorFuentex"}, {"name": "fechaCorteFuentex", "dataType": "LONG", "defaultValue": "0"}]}
    sin_where = calc(where=None, select=["valorFuentex"])
    assert va.verificar_calculation(sin_where, f, modo="colombia") == []
    f["fields"][1].pop("defaultValue")
    assert any("NullPointerException" in h for h in va.verificar_calculation(sin_where, f, modo="colombia"))


def test_hf155_calculated_sigue_prohibido_con_soporta_where():
    f = copy.deepcopy(F_ING)
    f["fields"].append({"name": "calc", "type": "CALCULATED", "value": "return 1"})
    hall = va.verificar_calculation(calc(), f, modo="colombia", compartido=compartido(), soporta_where=EVID)
    assert any("es CALCULATED" in h for h in hall)


def test_hf155_cli_lee_ambiente_y_compartido_del_insumo(tmp_path, capsys):
    salidas = gsc.generar(INSUMO_WHERE, COMPARTIDO)
    for n, t in salidas.items():
        (tmp_path / n).write_text(t, encoding="utf-8")
    base = ["statecalc", "--modo", "colombia", "--calculation", str(tmp_path / "statecalc-aggregate-fuentex.json"),
            "--foundation", str(tmp_path / "statecalc-foundation-fuentex.json")]
    assert va.main(base + ["--foundation-compartido", str(COMPARTIDO), "--insumo", str(INSUMO_WHERE)]) == 0
    out = capsys.readouterr().out
    assert "ARTEFACTOS OK" in out and "isFUENTEY" in out          # aviso de `datatype` en minúscula
    assert va.main(base + ["--foundation-compartido", str(COMPARTIDO)]) == 1   # sin --insumo no hay soporta_where
    assert "HF-155" in capsys.readouterr().out


# ── HF-156: generador, nombres de archivo y forma ──

def test_hf156_nombres_y_forma_de_los_artefactos():
    salidas = gsc.generar(INSUMO_WHERE, COMPARTIDO)
    assert set(salidas) == {"statecalc-foundation-fuentex.json", "statecalc-aggregate-fuentex.json", "generacion.json"}
    agg = json.loads(salidas["statecalc-aggregate-fuentex.json"])
    assert list(agg) == ["calculations"]                            # sin domain
    sec = agg["calculations"][0]
    assert list(sec) == ["name", "description", "type", "select", "groupBy", "where", "plugin"]
    assert sec["where"] == WHERE_X and "enabled" not in sec and "transient" not in sec
    assert set(sec["groupBy"]) <= set(sec["select"])
    fnd = json.loads(salidas["statecalc-foundation-fuentex.json"])
    assert fnd["domain"] == compartido()["domain"]
    for e in fnd["fields"]:
        assert list(e)[:3] == ["name", "description", "dataType"] and set(e) <= {"name", "description", "dataType",
                                                                                 "aliases"}, e
        assert "defaultValue" not in e
    proc = json.loads(salidas["generacion.json"])
    assert proc["where"]["admitido"] and proc["where"]["bandera_fuente"] == "isFUENTEX"
    assert proc["foundation_compartido"] == COMPARTIDO.name


def test_hf156_no_redeclara_un_nombre_del_compartido(capsys):
    salidas = gsc.generar(INSUMO_WHERE, COMPARTIDO)
    nombres = [e["name"] for e in json.loads(salidas["statecalc-foundation-fuentex.json"])["fields"]]
    assert "isFUENTEX" not in nombres
    avisos = json.loads(salidas["generacion.json"])["avisos"]
    assert any("isFUENTEX" in a and "no se re-declara" in a for a in avisos)
    # HF-158: generacion.json (va al repositorio) solo da el número; los nombres internos van a la consola
    assert any("datatype" in a and "1 entrada" in a for a in avisos)
    assert not any("isFUENTEY" in a for a in avisos)
    assert "isFUENTEY" in capsys.readouterr().err
    # sin el compartido no se puede comprobar el select sobre sus campos (personIdType): el generador no escribe
    with pytest.raises(ValueError, match="--foundation-compartido"):
        gsc.generar(INSUMO_WHERE)


@pytest.mark.parametrize("cambio,texto", [
    (lambda y: y["instruccion_generacion_foundation"]["contenido_a_escribir"]["campos_a_generar"][0].update(
        dataType="STRING"), "bloqueo N4"),
    (lambda y: y["instruccion_generacion_foundation"]["contenido_a_escribir"]["campos_a_generar"][2].update(
        aliases=["puntajeY"]), "alias"),
    (lambda y: y["instruccion_generacion_foundation"]["contenido_a_escribir"]["campos_a_generar"][2].update(
        defaultValue="0"), "sin defaultValue"),
    (lambda y: y["instruccion_generacion_foundation"]["contenido_a_escribir"]["campos_a_generar"][1].pop(
        "description"), "sin description"),
    (lambda y: y["instruccion_generacion_calculation"]["contenido_a_escribir"]["valor_resultante"].update(
        where="return true"), "solo se admite"),
    (lambda y: y.pop("ambiente"), "bandera_fuente sin ambiente.soporta_where"),
    (lambda y: y["modo_colombia"]["foundation_compartido"].update(domain="otro"), "distinto del domain"),
    (lambda y: y["modo_colombia"].update(fuente="Fuente X"), "minúsculas"),
    (lambda y: y["instruccion_generacion_foundation"]["contenido_a_escribir"]["campos_a_generar"][1].update(
        type="CALCULATED", value="return 1"), "HF-88"),
])
def test_hf156_generador_rechaza(tmp_path, cambio, texto):
    y = insumo_where()
    cambio(y)
    with pytest.raises(ValueError, match=texto):
        gsc.generar(escribir_yaml(tmp_path / "i.yaml", y), COMPARTIDO)


def test_hf156_sin_where_conserva_la_separacion_por_recent_by(tmp_path):
    """Compatibilidad: sin ambiente.soporta_where el generador sigue con recentBy + defaultValue (HF-88, HF-130); solo
    cambian los nombres y la forma (aggregate sin domain, dataType escrito, defectos omitidos)."""
    y = insumo_where()
    y.pop("ambiente")
    y["modo_colombia"]["separacion_por_fuente"].pop("bandera_fuente")
    y["modo_colombia"].pop("foundation_compartido")
    gen = y["instruccion_generacion_foundation"]["contenido_a_escribir"]["campos_a_generar"]
    gen[2] = {"name": "fechaCorteFuentex", "dataType": "LONG", "defaultValue": "0"}
    gen.append({"name": "fechaCorteFuentex", "dataType": "LONG", "aliases": ["fechaCorteX"]})
    vr = y["instruccion_generacion_calculation"]["contenido_a_escribir"]["valor_resultante"]
    vr["groupBy"] = []
    vr["select"] = ["valorFuentex", "fechaCorteX"]
    salidas = gsc.generar(escribir_yaml(tmp_path / "i.yaml", y))
    sec = json.loads(salidas["statecalc-aggregate-fuentex.json"])["calculations"][0]
    assert "where" not in sec and "groupBy" not in sec and sec["plugin"] == {"recentBy": "fechaCorteFuentex"}
    campos = json.loads(salidas["statecalc-foundation-fuentex.json"])["fields"]
    assert {"name": "fechaCorteFuentex", "dataType": "LONG", "defaultValue": "0"} in campos
    assert all("dataType" in c for c in campos)


def test_hf156_plantillas_con_el_orden_nuevo():
    assert gsc.claves_de_bloque(leer(SC / "assets/foundation-fields.json.template"), '"fields": [', None) == \
        ["name", "description", "dataType", "aliases", "defaultValue", "nullable"]
    assert gsc.claves_de_bloque(leer(SC / "assets/calculation-section.json.template"), "Opción A", "Opción B") == \
        ["name", "description", "type", "select", "groupBy", "where", "plugin", "enabled", "transient"]
    motor = RAIZ / "Motor-Oxigen/oxygen-statecalculation/src/main/java/com/experian/edf/oxygen/statecalculation"
    dto = motor / "config/calculation/CalculationSection.java"
    if dto.is_file():                                           # defectos que el generador omite
        t = leer(dto)
        assert "isTransient = false" in t and "enabled = true" in t


# ── HF-157: bandera de fuente en Curation, Synthesis y el cruce de claves ──

def spec_con_bandera(tmp_path, bandera="isFUENTEX"):
    spec_ruta = CUR / "assets/examples/sisben/source-spec.sisben.yaml"
    fx = spec_ruta.parent / "fixture"
    for p in fx.rglob("*"):
        if p.is_file():
            destino = tmp_path / "fixture" / p.relative_to(fx)
            destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_bytes(p.read_bytes())
    spec = yaml.safe_load(leer(spec_ruta))
    spec["parametros"]["bandera_fuente"] = bandera
    return escribir_yaml(tmp_path / "spec.yaml", spec)


def test_hf157_curation_emite_la_bandera(tmp_path):
    out = tmp_path / "out"
    rt.render(spec_con_bandera(tmp_path), out, CUR / "assets/templates", CUR / "assets/schema/source-spec.schema.yaml")
    evento = next(out.rglob("*CuratedEvent.scala")).read_text(encoding="utf-8")
    assert 'm.put("isFUENTEX", java.lang.Boolean.TRUE)' in evento
    assert evento.index('m.put("isFUENTEX"') < evento.index("java.util.Arrays.asList")
    spec_scala = next(out.rglob("*CurationSpec.scala")).read_text(encoding="utf-8")
    assert '"isFUENTEX"' in spec_scala[spec_scala.index("ClavesPublicadas"):][:2000]
    dd = json.loads(next((out / "fragmentos").glob("*domain-dictionary*.json")).read_text(encoding="utf-8"))
    assert any(f["name"] == "isFUENTEX" for f in dd["fields"])
    curados = json.loads((out / "expected/curated-events.json").read_text(encoding="utf-8"))
    assert curados and all(c["curatedRecordJson"]["isFUENTEX"] is True for c in curados)


def test_hf157_curation_sin_bandera_no_cambia_y_rechaza_choque(tmp_path):
    vacio = rt.bandera_put_scala({"parametros": {}})
    assert vacio == ""
    spec = yaml.safe_load(leer(spec_con_bandera(tmp_path, "grupoSisben")))
    with pytest.raises(rt.RenderError, match="HF-157"):
        rt.validar_coherencia(spec)
    esquema = yaml.safe_load(leer(CUR / "assets/schema/source-spec.schema.yaml"))
    assert "bandera_fuente" in esquema["properties"]["parametros"]["properties"]


def test_hf157_gdd_con_boolean(tmp_path):
    y = yaml.safe_load(leer(SYN / "evals/fixtures/yaml-skill-synthesis-jurad-sintetico.yaml"))
    y["documento"]["ingesta"] = "jurad"
    y["modo_colombia"] = {"aplica": True}          # el generador solo cubre el modo Colombia (como test_regresion_hf154)
    y["carga"] = {"tipo_carga": "delta"}
    y["instruccion_generacion_gdd"]["contenido_a_escribir"]["campos_a_generar"].append(
        {"name": "isFUENTEX", "fieldType": "Boolean", "handler": "LFP"})
    gdd = json.loads(gsyn.generar(escribir_yaml(tmp_path / "s.yaml", y))["domaindictionary.json"])
    assert {"name": "isFUENTEX", "fieldType": "Boolean", "handler": "LFP"} in gdd["fields"] and gdd["version"] == 1
    assert vc.FIELD_TYPE_POR_TIPO_SALIDA["booleano"] == "Boolean"


CUR_MIN = {"campos_curados": [{"destino": "valorFuentex", "tipo_salida": "texto"},
                              {"destino": "fechaCorteFuentex", "tipo_salida": "largo"}],
           "parametros": {"campo_advertencias": "advertencias", "bandera_fuente": "isFUENTEX"}}


def _dir(tmp_path, cur, syn, sc):
    escribir_yaml(tmp_path / "source-spec-curation.yaml", cur)
    escribir_yaml(tmp_path / "yaml-skill-synthesis.yaml", syn)
    escribir_yaml(tmp_path / "yaml-skill-statecalc.yaml", sc)
    return tmp_path


def _syn(*extra):
    gen = [{"name": "valorFuentex", "fieldType": "String", "handler": "LFP"},
           {"name": "fechaCorteFuentex", "fieldType": "Long", "handler": "LFP"}, *extra]
    return {"instruccion_generacion_gdd": {"contenido_a_escribir": {"campos_a_generar": gen}}}


def _sc():
    y = insumo_where()
    y.pop("mapeo_campos")
    return y


def test_hf157_verificar_claves_cruza_la_bandera(tmp_path, capsys):
    ok = _dir(tmp_path, CUR_MIN, _syn({"name": "isFUENTEX", "fieldType": "Boolean", "handler": "LFP"}), _sc())
    assert vc.main(["--dir", str(ok)]) == 0, capsys.readouterr().out
    capsys.readouterr()
    # bandera fuera del GDD: el cruce HF-132 la exige (State Calculation la lee del sintetizado)
    _dir(tmp_path, CUR_MIN, _syn(), _sc())
    assert vc.main(["--dir", str(tmp_path)]) == 1
    out = capsys.readouterr().out
    assert "X NO ESTÁ EN EL GDD  'isFUENTEX'" in out and "no está en el GDD" in out
    # fieldType distinto de Boolean
    _dir(tmp_path, CUR_MIN, _syn({"name": "isFUENTEX", "fieldType": "String", "handler": "LFP"}), _sc())
    assert vc.main(["--dir", str(tmp_path)]) == 1 and "X FIELDTYPE" in capsys.readouterr().out
    # Curation publica otra bandera
    otra = copy.deepcopy(CUR_MIN)
    otra["parametros"]["bandera_fuente"] = "isOTRA"
    _dir(tmp_path, otra, _syn({"name": "isOTRA", "fieldType": "Boolean", "handler": "LFP"}), _sc())
    assert vc.main(["--dir", str(tmp_path)]) == 1 and "X BANDERA" in capsys.readouterr().out
    # Curation no declara bandera
    sin = copy.deepcopy(CUR_MIN)
    sin["parametros"].pop("bandera_fuente")
    _dir(tmp_path, sin, _syn(), _sc())
    assert vc.main(["--dir", str(tmp_path)]) == 1 and "X BANDERA" in capsys.readouterr().out


def test_hf157_verificar_artefactos_cuenta_la_bandera_como_publicada():
    assert "isFUENTEX" in va.claves_publicadas(CUR_MIN)


# ── Documentación: la regla nueva está escrita donde se aplica ──

def test_hf155_hf157_documentacion():
    s = " ".join(leer(SC / "SKILL.md").split())
    for frase in ("HF-155", "ambiente.soporta_where", "HF-156", "statecalc-aggregate-<fuente>.json",
                  "statecalc-foundation-<fuente>.json", "--foundation-compartido"):
        assert frase in s, frase
    ref = " ".join(leer(SC / "references/modo-colombia.md").split())
    assert "HF-155" in ref and "return (field.containsKey('<bandera>') && field.<bandera>)" in ref
    tpl = yaml.safe_load(leer(ANA / "assets/templates/yaml-skill-statecalc.yaml.tpl"))
    assert {"soporta_where", "evidencia"} <= set(tpl["ambiente"])
    assert {"fuente", "foundation_compartido"} <= set(tpl["modo_colombia"])
    assert "bandera_fuente" in tpl["modo_colombia"]["separacion_por_fuente"]
    cur = " ".join(leer(CUR / "SKILL.md").split())
    assert "bandera_fuente" in cur and "HF-157" in cur
    syn = " ".join(leer(SYN / "SKILL.md").split())
    assert "booleano` → `Boolean`" in syn
    version = tuple(map(int, leer(RAIZ / "VERSION").strip().split(".")))
    assert "[1.9.27]" in leer(RAIZ / "CHANGELOG.md") and version >= (1, 9, 27)
