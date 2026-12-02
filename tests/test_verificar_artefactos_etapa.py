"""Pruebas de tools/verificar-artefactos-etapa.py. Datos sintéticos y golden de edf-statecalc."""
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
_spec = importlib.util.spec_from_file_location("verificar_artefactos_etapa", RAIZ / "tools" / "verificar-artefactos-etapa.py")
va = importlib.util.module_from_spec(_spec)
sys.modules["verificar_artefactos_etapa"] = va
_spec.loader.exec_module(va)

GDD_OK = {"domain": "sintetico", "version": 1,   # HF-154: la forma name/fieldType/handler es de la versión 1
          "fields": [{"name": "grupoSisben", "fieldType": "String", "handler": "LAP"},
                     {"name": "nivelSisben", "fieldType": "Int", "handler": "LFP"}]}
HOCON_OK = """oxygen.stage.consistencyCheck {
  eventTypeList = ["30"]
  paths {
    domainDictionaryFile = ["domaindictionary.json"]
    customRulesFile = ["custom-rules-empty.json"]
  }
}
"""


def test_gdd_correcto():
    assert va.verificar_gdd(GDD_OK) == []


@pytest.mark.parametrize("cambio,texto", [
    (lambda g: g.pop("version"), "sin `version`"),
    (lambda g: g["fields"].append({"name": "fileTag"}), "inyecta el motor"),
    (lambda g: g["fields"].append({"name": "firstEventDate", "handler": "EUC"}), "inyecta el motor"),
    # HF-154 (AJ-003): handler siempre explícito en {EUC, LAP, LFP}, fieldType del motor, sin description, en orden.
    (lambda g: g["fields"].append({"name": "x", "fieldType": "String", "handler": "XYZ"}), "solo acepta EUC, LAP o LFP"),
    (lambda g: g["fields"].append({"name": "x", "fieldType": "String", "handler": None}), "nunca null (HF-78)"),
    (lambda g: g["fields"].append({"name": "x", "fieldType": "String"}), "sin `handler`"),
    (lambda g: g["fields"].append({"name": "x", "handler": "LFP"}), "sin `fieldType`"),
    (lambda g: g["fields"].append({"name": "x", "fieldType": "Lista", "handler": "LFP"}), "fieldType 'Lista'"),
    (lambda g: g["fields"].append({"name": "x", "fieldType": "String", "handler": "LFP", "description": "d"}),
     "lleva `description`"),
    (lambda g: g["fields"].append({"name": "x", "handler": "LFP", "fieldType": "String"}), "orden de claves"),
    (lambda g: g["fields"].append({"name": "x", "fieldType": "String", "handler": "LFP", "type": "string",
                                   "nullable": True}), "ignora: nullable, type"),
    (lambda g: g["fields"].append({"name": "grupoSisben"}), "repetido"),
    (lambda g: g.update(version=2), "GDD con version 2 y entradas con `fieldType`"),
    (lambda g: g["fields"].append({"handler": "LAP"}), "sin `name`"),
])
def test_gdd_con_defectos(cambio, texto):
    gdd = json.loads(json.dumps(GDD_OK))
    cambio(gdd)
    assert any(texto in h for h in va.verificar_gdd(gdd)), va.verificar_gdd(gdd)


def test_hocon_synthesis():
    assert va.verificar_hocon_synthesis(HOCON_OK) == []
    assert any("null" in h for h in va.verificar_hocon_synthesis(HOCON_OK.replace(
        '["custom-rules-empty.json"]', "null")))
    sin = "\n".join(l for l in HOCON_OK.splitlines() if "customRulesFile" not in l)
    assert any("falta paths.customRulesFile" in h for h in va.verificar_hocon_synthesis(sin))
    malo = HOCON_OK.replace("consistencyCheck", "synthesis") + "x = {{HUECO}}\n"
    hall = va.verificar_hocon_synthesis(malo)
    assert len(hall) == 3
    # un comentario que menciona null o la clave vieja no cuenta
    assert va.verificar_hocon_synthesis("# customRulesFile = null\n# oxygen.stage.synthesis\n" + HOCON_OK) == []


def seccion(**kw):
    base = {"name": "s", "type": "AGGREGATES", "select": ["a"], "groupBy": ["a", "b"],
            "aggregates": [{"field": "c", "function": "SUM"}]}
    base.update(kw)
    return {"domain": "d", "calculations": [base]}


def test_calculation_aggregates():
    assert va.verificar_calculation(seccion()) == []
    assert any("OXY-SC-3" in h for h in va.verificar_calculation(seccion(select=["a", "z"])))
    assert any("OXY-SC-2" in h for h in va.verificar_calculation(seccion(groupBy=[])))
    assert any("OXY-SC-1" in h for h in va.verificar_calculation(seccion(aggregates=[])))
    assert any("MAYÚSCULAS: el validador" in h for h in va.verificar_calculation(seccion(type="aggregates")))
    assert any("function 'sum'" in h for h in va.verificar_calculation(seccion(aggregates=[{"field": "c", "function": "sum"}])))
    assert any("anidado" in h for h in va.verificar_calculation(seccion(grouping={"groupBy": ["a"]})))
    assert any("fuera de" in h for h in va.verificar_calculation(seccion(type="CUSTOM_ON_SECTION")))
    assert va.verificar_calculation({"x": 1}) == ["Calculation sin lista `calculations`"]


def test_calculation_contra_foundation():
    f = {"fields": [{"name": "a"}, {"name": "b"}]}
    hall = va.verificar_calculation(seccion(), f)
    assert hall == ["sección `s`: `c` no existe en fields[] de Foundation"]
    assert va.verificar_calculation(seccion(select=["pin"], groupBy=["pin"],
                                            aggregates=[{"field": "a", "function": "COUNT"}]), f) == []


def test_golden_de_statecalc_pasan():
    golden = RAIZ / ".kiro/skills/edf-statecalc/evals/fixtures/golden"
    calcs = sorted(golden.rglob("*calculation*.json"))
    assert calcs, "sin golden de calculation"
    for c in calcs:
        found = next(iter(sorted(c.parent.glob("*foundation*.json"))), None)
        args = ["statecalc", "--calculation", str(c)] + (["--foundation", str(found)] if found else [])
        assert va.main(args) == 0, c


def test_cli(tmp_path, capsys):
    gdd, hocon = tmp_path / "dd.json", tmp_path / "b.conf"
    gdd.write_text(json.dumps(GDD_OK), encoding="utf-8")
    hocon.write_text(HOCON_OK, encoding="utf-8")
    assert va.main(["synthesis", "--gdd", str(gdd), "--hocon", str(hocon)]) == 0
    (tmp_path / "malo.json").write_text("// comentario\n{}", encoding="utf-8")
    assert va.main(["synthesis", "--gdd", str(tmp_path / "malo.json")]) == 2
    assert va.main(["synthesis", "--hocon", str(tmp_path / "no.conf")]) == 2
    assert "comentarios" in capsys.readouterr().err
    with pytest.raises(SystemExit):
        va.main(["synthesis"])


# ── HF-68 (AUD-S defecto 1): modo Colombia del bloque HOCON de Synthesis ──

TPL_BLOQUE = RAIZ / ".kiro/skills/edf-synthesis/assets/consistency-application-block.conf.template"


def bloque_colombia() -> str:
    """Cabecera + sección «Modo Colombia» de la plantilla, como la entregaría edf-synthesis."""
    texto = TPL_BLOQUE.read_text(encoding="utf-8")
    return texto[:texto.index("# ── Fuera de modo Colombia")].replace("{{INGESTA_NOMBRE}}", "sintetica")


def test_hf68_bloque_colombia_de_la_plantilla_pasa_en_modo_colombia():
    bloque = bloque_colombia()
    assert all(not l.strip() or l.lstrip().startswith("#") for l in bloque.splitlines())
    assert va.verificar_hocon_synthesis(bloque, "colombia") == []
    # El mismo bloque en modo propio da los 2 hallazgos de la corrida (raíz y customRulesFile), con la pista del modo.
    propio = va.verificar_hocon_synthesis(bloque)
    assert len(propio) == 2 and "--modo colombia" in propio[0] and "customRulesFile" in propio[1]


@pytest.mark.parametrize("clave", va.CLAVES_VERIFICAR_COLOMBIA)
def test_hf68_modo_colombia_exige_cada_clave_verificar(clave):
    lineas = [l for l in bloque_colombia().splitlines()
              if not ("VERIFICAR" in l and re.search(re.escape(clave) + r"(?![A-Za-z0-9_])", l))]
    hall = va.verificar_hocon_synthesis("\n".join(lineas), "colombia")
    assert hall == [f"falta `VERIFICAR {clave}` en la lista de verificación del modo Colombia"], hall


def test_hf68_modo_colombia_rechaza_claves_activas_y_huecos():
    activo = bloque_colombia() + 'oxygen.stage.consistencyCheck {\n  eventTypeList = ["sintetica"]\n}\n'
    hall = va.verificar_hocon_synthesis(activo, "colombia")
    assert len(hall) == 3 and all("activa en modo Colombia" in h for h in hall)
    assert any("quedan {{huecos}}" in h for h in va.verificar_hocon_synthesis(bloque_colombia() + "# {{X}}\n", "colombia"))
    # Una lista que solo nombra la clave corta (sin la ruta HOCON completa) no cuenta.
    corto = bloque_colombia().replace("oxygen.stage.consistencyCheck.dateType", "dateType")
    assert va.verificar_hocon_synthesis(corto, "colombia") == [
        "falta `VERIFICAR oxygen.stage.consistencyCheck.dateType` en la lista de verificación del modo Colombia"]


def test_hf68_modo_propio_sigue_exigiendo_raiz_y_custom_rules(tmp_path):
    assert va.verificar_hocon_synthesis(HOCON_OK, "propio") == []
    sin = "\n".join(l for l in HOCON_OK.splitlines() if "customRulesFile" not in l)
    assert any("falta paths.customRulesFile" in h for h in va.verificar_hocon_synthesis(sin, "propio"))
    # Un bloque propio no pasa como Colombia: tiene líneas activas.
    assert any("activa en modo Colombia" in h for h in va.verificar_hocon_synthesis(HOCON_OK, "colombia"))


def test_hf68_cli_modo(tmp_path, capsys):
    b = tmp_path / "bloque.conf"
    b.write_text(bloque_colombia(), encoding="utf-8")
    assert va.main(["synthesis", "--modo", "colombia", "--hocon", str(b)]) == 0
    assert "ARTEFACTOS OK" in capsys.readouterr().out
    assert va.main(["synthesis", "--hocon", str(b)]) == 1
    assert va.main(["synthesis", "--modo", "propio", "--hocon", str(b)]) == 1
    with pytest.raises(SystemExit):
        va.main(["synthesis", "--modo", "otro", "--hocon", str(b)])
    assert "--modo colombia" in va.__doc__ and "--modo propio" in va.__doc__


# ── HF-73 (AUD-SC defecto 1): select contra name o alias; DERIVED cuyo name no es clave curada ──

GOLDEN_SC = RAIZ / ".kiro/skills/edf-statecalc/evals/fixtures/golden/sisben-camino-feliz"
F_ALIAS = {"fields": [{"name": "fechaDigitacion", "dataType": "LONG", "aliases": ["fechaEncuesta"]},
                      {"name": "grupoSisben"}]}


def mrv(**kw):
    base = {"name": "sisben", "type": "MOST_RECENT_VALUE", "select": ["grupoSisben", "fechaEncuesta"]}
    base.update(kw)
    return {"domain": "d", "calculations": [base]}


def test_hf73_select_por_alias_pasa_con_aviso():
    hall, avisos = va.verificar_statecalc(mrv(), F_ALIAS)
    assert hall == [], hall          # antes: «`fechaEncuesta` no existe en fields[] de Foundation» (error por exceso)
    assert len(avisos) == 1 and "alias de `fechaDigitacion`" in avisos[0] and "aliasEnabled" in avisos[0]


def test_hf73_nombre_con_punto_usa_el_nombre_final():
    f = {"fields": [{"name": "domicilio.codMunicipio"}]}
    assert va.verificar_calculation(mrv(select=["codMunicipio"]), f) == []
    assert va.verificar_calculation(mrv(select=["domicilio.codMunicipio"]), f) == [
        "sección `sisben`: `domicilio.codMunicipio` no existe en fields[] de Foundation"]


def test_hf73_derived_con_nombre_de_alias_falla_con_source_spec():
    """La «salida natural» del falso positivo: un DERIVED `fechaEncuesta` vale null siempre."""
    f = {"fields": [{"name": "fechaEncuesta", "dataType": "LONG"}, {"name": "grupoSisben"},
                    {"name": "x", "value": "grupoSisben"}]}
    publicadas = {"grupoSisben", "fechaDigitacion", "x"}
    hall, avisos = va.verificar_statecalc(mrv(), f, publicadas=publicadas)
    assert hall == [next(h for h in hall if "`fechaEncuesta`" in h)] and "que Curation no publica" in hall[0]
    assert any("trae `value`" in a for a in avisos)
    assert va.verificar_statecalc(mrv(), f)[0] == []        # sin --source-spec no se cruza


def test_hf73_cli_source_spec(tmp_path, capsys):
    import yaml
    (tmp_path / "f.json").write_text(json.dumps({"fields": [{"name": "fechaEncuesta"}, {"name": "grupoSisben"}]}), encoding="utf-8")
    (tmp_path / "c.json").write_text(json.dumps(mrv()), encoding="utf-8")
    (tmp_path / "ss.yaml").write_text(yaml.safe_dump({"campos_curados": [{"destino": "grupoSisben"}],
                                                      "parametros": {"campo_advertencias": "advertenciasCuracion"}}),
                                      encoding="utf-8")
    args = ["statecalc", "--calculation", str(tmp_path / "c.json"), "--foundation", str(tmp_path / "f.json")]
    assert va.main(args) == 0
    assert va.main(args + ["--source-spec", str(tmp_path / "ss.yaml")]) == 1
    assert "`fechaEncuesta` lee la clave curada" in capsys.readouterr().out
    assert va.main(args + ["--source-spec", str(tmp_path / "no.yaml")]) == 2


# ── HF-74/HF-75 (1.9.11) y HF-88 (1.9.16): el CALCULATED es hallazgo; el análisis de field.X se conserva ──

def test_hf88_golden_con_aliases_pasa_y_un_calculated_es_hallazgo():
    f = json.loads((GOLDEN_SC / "statecalc-foundation-local.json").read_text(encoding="utf-8"))
    c = json.loads((GOLDEN_SC / "statecalc-calculation-local.json").read_text(encoding="utf-8"))
    publicadas = {"standardizedIdType", "standardizedIdNumber"}
    hall, avisos = va.verificar_statecalc(c, f, publicadas=publicadas)
    assert hall == [] and avisos and all("aliasEnabled" in a for a in avisos)
    assert not any(str(x.get("type", "")).upper() == "CALCULATED" for x in f["fields"])
    viejo = {"fields": [{"name": "personIdType", "type": "CALCULATED", "value": "return field.standardizedIdType"},
                        {"name": "personIdNumber", "type": "CALCULATED", "value": "return field.standardizedIdNumber"}]}
    hall = va.verificar_calculation(c, viejo, publicadas=publicadas)
    assert sum("es CALCULATED" in h and "JDK 17" in h for h in hall) == 2, hall
    assert sum("no es un campo del registro Foundation" in h for h in hall) == 2, hall


def test_hf74_calculated_con_campos_inyectados_y_orden():
    f = {"fields": [{"name": "a", "type": "CALCULATED", "value": "return field.pin + field['dataSource']"},
                    {"name": "b", "type": "CALCULATED", "value": "return field.a + field.c"},
                    {"name": "c", "type": "CALCULATED", "value": "return 1"}]}
    hall = va.verificar_calculation({"calculations": []}, f)
    assert sum("es CALCULATED" in h for h in hall) == 3                      # HF-88: los tres son hallazgo
    orden = [h for h in hall if "field.c" in h]
    assert len(orden) == 1 and "se calcula después" in orden[0]              # HF-74 se conserva
    hall = va.verificar_calculation({"calculations": []}, {"fields": [{"name": "#x", "type": "CALCULATED", "value": "return 1"}]})
    assert any("foundation_calculated_<name>" in h for h in hall)


# ── HF-88: JDK 17, nunca `where`; modo Colombia exige separación por fuente sin `where` ──

F_COL = {"fields": [{"name": "grupoSisben"}, {"name": "nivelSisben", "dataType": "INTEGER"},
                    {"name": "fechaActualizacionCns", "dataType": "LONG", "defaultValue": "0"}]}


def col(**kw):
    base = {"name": "sisben", "type": "MOST_RECENT_VALUE", "select": ["grupoSisben", "nivelSisben"],
            "plugin": {"recentBy": "fechaActualizacionCns"}}
    base.update(kw)
    return {"domain": "d", "calculations": [base]}


def test_hf88_where_es_hallazgo_en_los_dos_modos():
    for modo in ("propio", "colombia"):
        for where in ("return field.dataSource == 'DNP'", "return field.balance < 0"):
            hall = va.verificar_calculation(col(where=where), F_COL, modo=modo)
            assert any("trae `where`" in h and "JDK 17" in h for h in hall), (modo, hall)
    assert va.verificar_calculation(col(name="#sisben"), F_COL) == []        # sin where, el name no es función JS


def test_hf88_modo_propio_no_exige_separacion():
    assert va.verificar_calculation(col(plugin=None), F_COL) == []


def test_hf88_colombia_mrv_con_recent_by_y_default_pasa_con_aviso_pm():
    hall, avisos = va.verificar_statecalc(col(), F_COL, modo="colombia", campos_existentes=set(),
                                          secciones_existentes=set())
    assert hall == [], hall
    aviso = next(a for a in avisos if "recentBy" in a)
    assert "[P]" in aviso and "[PM]" in aviso and "MostRecentValue.scala:17-24" in aviso
    assert "XPM o Hydration descarta secciones con todos sus valores nulos" in aviso


def test_hf88_colombia_mrv_sin_mecanismo_es_hallazgo():
    hall = va.verificar_calculation(col(plugin=None), F_COL, modo="colombia")
    assert len(hall) == 1 and "sin plugin.recentBy" in hall[0] and "MostRecentValue.scala:20-24" in hall[0]
    assert "FoundationStateCalculator.scala:37-42" in hall[0]
    # sin where y con groupBy [dataSource], sin decisión declarada: también hallazgo
    hall = va.verificar_calculation(col(plugin=None, groupBy=["dataSource"]), F_COL, modo="colombia")
    assert any("decisión del PO" in h for h in hall) and any("HF-150" in h for h in hall)
    # recentBy sobre un campo inyectado no separa
    hall = va.verificar_calculation(col(plugin={"recentBy": "asOfPeriod"}), F_COL, modo="colombia")
    assert any("inyecta el motor" in h for h in hall)
    # otro tipo de sección sin decisión
    agg = col(type="DISTINCT", plugin=None)
    assert any("plugin.recentBy solo existe en MOST_RECENT_VALUE" in h
               for h in va.verificar_calculation(agg, F_COL, modo="colombia"))
    assert va.verificar_calculation(col(plugin=None, enabled=False), F_COL, modo="colombia") == []


def test_hf88_colombia_recent_by_sin_default_es_hallazgo_npe():
    f = {"fields": [{"name": "grupoSisben"}, {"name": "nivelSisben", "dataType": "INTEGER"},
                    {"name": "fechaActualizacionCns", "dataType": "LONG"}]}
    hall = va.verificar_calculation(col(), f, modo="colombia")
    assert len(hall) == 1 and "sin defaultValue" in hall[0] and "NullPointerException" in hall[0]
    assert "MostRecentValue.scala:22" in hall[0]
    f["fields"][2].update(defaultValue="nunca")
    assert any("usa un entero" in h for h in va.verificar_calculation(col(), f, modo="colombia"))
    f["fields"][2].update(defaultValue="0", dataType="STRING")
    assert any("declara LONG o INTEGER" in h for h in va.verificar_calculation(col(), f, modo="colombia"))
    assert any("no es un DERIVED" in h for h in va.verificar_calculation(col(plugin={"recentBy": "otro"}), F_COL,
                                                                          modo="colombia"))


def test_hf88_colombia_otro_mecanismo_solo_con_decision_del_po_declarada():
    seccion = col(plugin=None, groupBy=["dataSource"])
    ok = {"modo_colombia": {"separacion_por_fuente": {"decisiones_po": [
        {"seccion": "sisben", "mecanismo": "groupBy [dataSource]", "estado": "[C] decisión del PO",
         "fuente": "acta sintética ACTA-SINT-9"}]}}}
    decisiones = va.decisiones_separacion(ok)
    hall, avisos = va.verificar_statecalc(seccion, F_COL, modo="colombia", decisiones=decisiones)
    assert hall == [] and any("decisión del PO" in a for a in avisos)
    for cambio in ({"estado": "[P] propuesta"}, {"fuente": ""}, {"mecanismo": ""}, {"seccion": "otra"}):
        malo = json.loads(json.dumps(ok))
        malo["modo_colombia"]["separacion_por_fuente"]["decisiones_po"][0].update(cambio)
        assert va.verificar_calculation(seccion, F_COL, modo="colombia",
                                        decisiones=va.decisiones_separacion(malo)), cambio


DEFECTUOSOS = RAIZ / ".kiro/skills/edf-statecalc/evals/fixtures/defectuosos"


@pytest.mark.parametrize("carpeta,motivos", [
    ("16-calculated-nashorn", ["es CALCULATED"]),
    ("17-where-cualquiera", ["trae `where`"]),
    ("18-calculated-lee-campo-sin-origen", ["es CALCULATED", "no es un campo del registro Foundation"]),
    ("19-select-alias-no-declarado", ["no existe en fields[] de Foundation"]),
])
def test_hf88_fixtures_defectuosos_adaptados(carpeta, motivos, capsys):
    d = DEFECTUOSOS / carpeta
    rc = va.main(["statecalc", "--calculation", str(d / "statecalc-calculation-local.json"),
                  "--foundation", str(d / "statecalc-foundation-local.json")])
    out = capsys.readouterr().out
    assert rc == 1 and all(m in out for m in motivos), out


def test_hf77_modo_colombia_nombres_que_chocan(tmp_path):
    compartido = {"domain": "colombia", "fields": [{"name": "nivelSisben", "dataType": "STRING"},
                                                   {"name": "otra.grupoSisben"}]}
    (tmp_path / "fc.json").write_text(json.dumps(compartido), encoding="utf-8")
    (tmp_path / "secc.txt").write_text("# secciones de Colombia\nsisben\nregistraduria\n", encoding="utf-8")
    existentes = va.nombres_de(tmp_path / "fc.json", "fields")
    assert existentes == {"nivelSisben", "grupoSisben"}
    hall, _ = va.verificar_statecalc(col(), F_COL, modo="colombia", campos_existentes=existentes,
                                     secciones_existentes=va.nombres_de(tmp_path / "secc.txt", "calculations"))
    assert sum("ya existe en el foundation compartido" in h for h in hall) == 2
    assert sum("ya existe en el calculation compartido" in h for h in hall) == 1
    _, avisos = va.verificar_statecalc(col(), F_COL, modo="colombia")
    assert any("--campos-existentes" in a for a in avisos) and any("--secciones-existentes" in a for a in avisos)


def test_hf77_hf88_cli_modo_colombia(tmp_path, capsys):
    import yaml
    (tmp_path / "f.json").write_text(json.dumps(F_COL), encoding="utf-8")
    (tmp_path / "c.json").write_text(json.dumps(col(plugin=None)), encoding="utf-8")
    (tmp_path / "fc.txt").write_text("nivelSisben\n", encoding="utf-8")
    base = ["statecalc", "--calculation", str(tmp_path / "c.json"), "--foundation", str(tmp_path / "f.json")]
    assert va.main(base) == 0
    capsys.readouterr()
    assert va.main(base + ["--modo", "colombia", "--campos-existentes", str(tmp_path / "fc.txt")]) == 1
    out = capsys.readouterr().out
    assert "sin plugin.recentBy" in out and "`nivelSisben` ya existe" in out and "! AVISO" in out
    assert "sin `where` en modo Colombia" not in out
    (tmp_path / "i.yaml").write_text(yaml.safe_dump({"modo_colombia": {"separacion_por_fuente": {"decisiones_po": [
        {"seccion": "sisben", "mecanismo": "groupBy [dataSource]", "estado": "[C] decisión del PO",
         "fuente": "acta sintética"}]}}}), encoding="utf-8")
    assert va.main(base + ["--modo", "colombia", "--insumo", str(tmp_path / "i.yaml")]) == 0
    assert va.main(base + ["--modo", "colombia", "--campos-existentes", str(tmp_path / "no.txt")]) == 2
    assert "--modo colombia" in va.__doc__ and "--campos-existentes" in va.__doc__ and "--source-spec" in va.__doc__


# ── HF-91: shouldFilterDeletedEvents se deriva del tipo de carga ──

HOCON_BORRADO = HOCON_OK.replace("  eventTypeList", "  shouldFilterDeletedEvents = true\n  eventTypeList")


def test_hf91_borrado_prohibido_con_delta_y_sin_tipo_de_carga():
    assert any("delta" in h and "prohibido" in h for h in va.verificar_borrado_synthesis(HOCON_BORRADO, "delta"))
    assert any("sin tipo de carga" in h for h in va.verificar_borrado_synthesis(HOCON_BORRADO, None))
    assert any("sin decisión humana" in h for h in va.verificar_borrado_synthesis(HOCON_BORRADO, "completa"))
    assert va.verificar_borrado_synthesis(HOCON_BORRADO, "completa", "APR-901") == []
    comentado = HOCON_OK + "  // shouldFilterDeletedEvents = true\n"
    assert va.verificar_borrado_synthesis(comentado, "delta") == []          # comentado = default false
    assert va.verificar_borrado_synthesis(HOCON_OK, "delta") == []


def test_hf91_cli_lee_el_tipo_de_carga_del_insumo(tmp_path, capsys):
    import yaml
    b = tmp_path / "b.conf"
    b.write_text(HOCON_BORRADO, encoding="utf-8")
    base = ["synthesis", "--hocon", str(b)]
    assert va.main(base + ["--tipo-carga", "delta"]) == 1
    assert "prohibido" in capsys.readouterr().out
    ins = tmp_path / "y.yaml"
    ins.write_text(yaml.safe_dump({"carga": {"tipo_carga": "completa",
                                             "shouldFilterDeletedEvents": {"decision_ref": "APR-901"}}}), encoding="utf-8")
    assert va.main(base + ["--insumo", str(ins)]) == 0
    ins.write_text(yaml.safe_dump({"carga": {"tipo_carga": "delta"}}), encoding="utf-8")
    assert va.main(base + ["--insumo", str(ins)]) == 1
    assert va.main(base) == 1                                                # sin tipo de carga
    b.write_text(HOCON_OK, encoding="utf-8")
    assert va.main(base + ["--tipo-carga", "delta"]) == 0


# ── HF-128 / HF-130 (1.9.23, PA-018 / SUP-APR-08): campo de orden separado del publicado ──

def f_orden(**cambios):
    """Dos entradas DERIVED de la misma clave: la de orden (defaultValue) y la publicada (alias, sin defaultValue)."""
    orden = {"name": "fechaActualizacionCns", "dataType": "LONG", "defaultValue": "0"}
    publicada = {"name": "fechaActualizacionCns", "dataType": "LONG", "aliases": ["fechaModificacion"]}
    publicada.update(cambios)
    return {"fields": [{"name": "grupoSisben"}, orden, publicada]}


def c_orden(select=("grupoSisben", "fechaModificacion")):
    return {"domain": "d", "calculations": [{"name": "sisben", "type": "MOST_RECENT_VALUE", "select": list(select),
                                             "plugin": {"recentBy": "fechaActualizacionCns"}}]}


def test_hf130_repetido_admitido_positivo():
    hall, avisos = va.verificar_statecalc(c_orden(), f_orden(), modo="colombia", campos_existentes={"otro"},
                                          secciones_existentes=set())
    assert hall == [], hall
    assert any("repetido admitido (HF-130" in a and "FoundationStateCalculator.scala:52-58" in a and "[P]" in a
               for a in avisos)
    # sin poder comprobar el foundation compartido: queda [PM]
    _, avisos = va.verificar_statecalc(c_orden(), f_orden(), modo="colombia")
    assert any("repetido admitido" in a and "[PM]" in a for a in avisos)


@pytest.mark.parametrize("cambio,motivo", [
    ({"type": "CALCULATED", "value": "return 1"}, "no todas las entradas son DERIVED"),
    ({"name": "otro.fechaActualizacionCns"}, "no leen la misma clave curada"),
    ({"dataType": "INTEGER"}, "distinto dataType"),
    ({"nullable": False}, "algo más que defaultValue o aliases"),
])
def test_hf130_repetido_no_admitido_por_condicion(cambio, motivo):
    hall = va.verificar_calculation(c_orden(), f_orden(**cambio), modo="colombia", campos_existentes=set())
    assert any("repetido en fields[]" in h and motivo in h for h in hall), hall


def test_hf130_repetido_en_select_o_en_el_compartido_no_se_admite():
    hall = va.verificar_calculation(c_orden(select=("fechaActualizacionCns",)), f_orden(), modo="colombia",
                                    campos_existentes=set())
    assert any("repetido en fields[]" in h and "está en el select" in h for h in hall), hall
    hall = va.verificar_calculation(c_orden(), f_orden(), modo="colombia", campos_existentes={"fechaActualizacionCns"})
    assert any("repetido en fields[]" in h and "ya existe en el foundation compartido" in h for h in hall), hall
    # modo propio, sin calculation que mirar: la regla absoluta de siempre
    assert any("repetido en fields[]" in h for h in va.verificar_foundation(f_orden())[0])


def test_hf128_campo_de_orden_o_su_alias_en_select_es_hallazgo():
    f = {"fields": [{"name": "grupoSisben"},
                    {"name": "fechaActualizacionCns", "dataType": "LONG", "defaultValue": "0", "aliases": ["orden"]}]}
    for sel in (("grupoSisben", "fechaActualizacionCns"), ("grupoSisben", "orden")):
        hall = va.verificar_calculation(c_orden(select=sel), f, modo="colombia")
        assert any("lleva el defaultValue" in h and "HF-128" in h for h in hall), (sel, hall)
    assert not any("lleva el defaultValue" in h for h in va.verificar_calculation(c_orden(select=("grupoSisben",)), f,
                                                                                   modo="colombia"))


def test_hf129_hf131_documentado():
    sc = RAIZ / ".kiro/skills/edf-statecalc"
    esquema = (sc / "references/esquema-foundation-calculation.md").read_text(encoding="utf-8")
    assert "| `plugin` | objeto |" in esquema and "CalculationSection.java:46" in esquema
    assert '"plugin": { "recentBy"' in (sc / "assets/calculation-section.json.template").read_text(encoding="utf-8")
    mc = " ".join((sc / "references/modo-colombia.md").read_text(encoding="utf-8").split())
    assert "**deserialización de `plugin.recentBy` a `MostRecentValueConfig` (HF-131):**" in mc
    assert "(HF-130, PA-018 / SUP-APR-08)" in mc and "**El campo de orden con `defaultValue` no va en `select` (HF-128):**" in mc


# ── HF-136 / HF-137 / HF-150 (1.9.24) ──

def test_hf136_dos_default_value_no_se_admiten():
    f = f_orden(defaultValue="1")
    hall = va.verificar_calculation(c_orden(), f, modo="colombia", campos_existentes=set())
    assert any("más de una entrada lleva defaultValue" in h and "HF-136" in h for h in hall), hall


def test_hf137_aviso_ultimo_valor_y_hallazgo_una_vez_por_name():
    _, avisos = va.verificar_statecalc(c_orden(), f_orden(), modo="colombia", campos_existentes=set(),
                                       secciones_existentes=set())
    aviso = next(a for a in avisos if "repetido admitido" in a)
    assert "queda el ÚLTIMO valor no nulo escrito (put, :56)" in aviso and "la primera queda" not in aviso
    hall = va.verificar_calculation(c_orden(), f_orden(), modo="colombia", campos_existentes={"fechaActualizacionCns"})
    assert sum("ya existe en el foundation compartido de Colombia" in h for h in hall) == 1, hall


def test_hf150_group_by_sin_decision_en_colombia_es_hallazgo():
    hall = va.verificar_calculation(c_orden() | {}, f_orden(), modo="colombia")
    assert not any("HF-150" in h for h in hall)
    con = c_orden()
    con["calculations"][0]["groupBy"] = ["dataSource"]
    hall = va.verificar_calculation(con, f_orden(), modo="colombia")
    assert any("HF-150" in h and "CalculationStateCalculator.scala:116-143" in h for h in hall), hall
    decision = {"sisben": "groupBy [dataSource]; [C] decisión del PO; acta sintética"}
    hall = va.verificar_calculation(con, f_orden(), modo="colombia", decisiones=decision)
    assert not any("HF-150" in h for h in hall)
    assert not any("HF-150" in h for h in va.verificar_calculation(con, f_orden()))   # modo propio: no aplica
