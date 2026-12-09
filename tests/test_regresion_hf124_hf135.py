"""Regresión de 1.9.23 (corrida SISBEN v2): HF-124 a HF-127 y HF-132 a HF-135. HF-128 a HF-131 están en
test_verificar_artefactos_etapa.py; HF-122, HF-123 y la parte de Curation de HF-134 en
edf-curation/scripts/tests/test_correcciones_1923.py. Datos sintéticos."""
import copy
import importlib.util
import json
import sys
from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parent.parent
KIRO = RAIZ / ".kiro"
SEED = KIRO / "skills/edf-orquestador/templates/estado-ingesta.seed.json"
FIX_PIN = KIRO / "skills/edf-pinning/evals/fixtures/yaml-skill-pinning-colombia-sintetico.yaml"


def cargar(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = mod
    spec.loader.exec_module(mod)
    return mod


ve = cargar("validar_expediente_1923", RAIZ / "tools/validar-expediente.py")
vip = cargar("verificar_insumo_pinning_1923", RAIZ / "tools/verificar-insumo-pinning.py")
vc = cargar("verificar_claves_1923", RAIZ / "tools/verificar-claves.py")
va = cargar("verificar_artefactos_1923", RAIZ / "tools/verificar-artefactos-etapa.py")


def leer(p):
    return Path(p).read_text(encoding="utf-8")


# ── HF-124: transicion_habilitada por arista ──

def apr(aid, desde, hacia):
    return {"id": aid, "tipo": "transicion", "desde_etapa": desde, "hacia_etapa": hacia, "artefactos": [],
            "decision": "aprobada", "actor": {"rol": "Desarrollador", "identificador": "C000001"},
            "timestamp": "2026-11-24T10:00:00-05:00", "riesgo": "bajo", "nivel_friccion": "ligera",
            "justificacion": "ok", "condiciones": [], "resultado": "aplicado", "ref_bitacora": "BIT-0002"}


def pregunta(afectada):
    return {"id": "PA-020", "pregunta": "Pregunta sintética de entrada", "origen": None, "etapa_afectada": afectada,
            "bloqueante": True, "estado": "abierta", "abierta_en": "2026-11-24T11:00:00-05:00", "resuelta_en": None,
            "respuesta": None, "ref_bitacora": None}


def test_hf124_pregunta_de_etapa_hermana_no_dispara_cond4_de_la_otra_rama():
    e = json.loads(leer(SEED))
    etapas = {x["id"]: x for x in e["etapas"]}
    hijas = [eid for eid, x in etapas.items() if "acceptance" in (x.get("depende_de") or [])]
    assert {"curation_flow", "curation_stock"} <= set(hijas), hijas
    etapas["acceptance"].update(estado="aprobada", transicion_habilitada=True, ref_aprobacion="APR-001")
    e["aprobaciones"] = [apr("APR-001", "acceptance", "curation_flow")]
    e["preguntas_abiertas"] = [pregunta("curation_stock")]
    assert not any("cond. 4" in f for f in ve.reglas_preguntas(e))            # antes: hallazgo sobre la otra rama
    e["aprobaciones"].append(apr("APR-002", "acceptance", "curation_stock"))
    assert any("`acceptance` -> `curation_stock`" in f for f in ve.reglas_preguntas(e))
    # Compatibilidad: sin hacia_etapa en ninguna aprobación, cuentan todas las dependientes (como antes).
    viejo = copy.deepcopy(e)
    for a in viejo["aprobaciones"]:
        a["hacia_etapa"] = None
    assert any("curation_stock" in f for f in ve.reglas_preguntas(viejo))
    ref = " ".join(leer(KIRO / "skills/edf-orquestador/references/03-gobierno-riesgo-aprobacion.md").split())
    assert "`transicion_habilitada` es por etapa, no por arista (HF-124)" in ref


# Solo la corrida cerrada: la v2 está en curso y se valida a mano con --cruzado (CHANGELOG 1.9.23).
@pytest.mark.parametrize("corrida", ["sisben-e2e"])
def test_hf124_expedientes_de_las_corridas_siguen_validos(corrida):
    exp = RAIZ / "ejecuciones" / corrida / "expedientes" / "sisben"
    if not exp.is_dir():
        pytest.skip(f"sin la corrida {corrida} (p. ej. en el paquete limpio)")
    assert ve.main([str(exp / "estado-ingesta.json"), "--cruzado", str(exp / "bitacora.md")]) == 0


# ── HF-125: marcadores del comportamiento del motor y del matcher ──

def test_hf125_c_sin_decision_en_comportamiento_es_error():
    base = yaml.safe_load(leer(FIX_PIN))
    assert vip.verificar(base, "", None)[0] == []
    malo = copy.deepcopy(base)
    malo["comportamiento_del_motor_a_tener_en_cuenta"]["comportamientos_fail_silent"].append(
        "Bloques >= nearNeighborBlockSize se descartan (SparkPinner.scala:719-723) [C]")
    assert any("HF-125" in e for e in vip.verificar(malo, "", None)[0])
    ok = copy.deepcopy(base)
    ok["comportamiento_del_motor_a_tener_en_cuenta"]["comportamientos_fail_silent"].append(
        "Bloques se descartan (SparkPinner.scala:719-723) [P] · [C] decisión del PO (PA-SINT-1)")
    assert vip.verificar(ok, "", None)[0] == []
    malo = copy.deepcopy(base)
    malo["modo_colombia"]["umbral_y_matcher_determinista"]["estado"] = "[C] leído en ColombiaMatching"
    assert any("HF-125" in e for e in vip.verificar(malo, "", None)[0])
    cab = leer(KIRO / "skills/edf-analisis/assets/templates/_cabecera-yaml-skill.yaml.tpl")
    assert "HF-125" in cab and "[PM] (RG-nnn)" in cab


# ── HF-126 / HF-127 ──

def test_hf126_oq_tr_6_no_frena_a_la_ingesta_que_la_resolvio():
    skill = " ".join(leer(KIRO / "skills/edf-pinning/SKILL.md").split())
    assert "Si la spec de la ingesta la resuelve" in skill and "**no** te detengas (HF-126)" in skill
    st11 = leer(KIRO / "steering/11-contrato-curation-pinning.md")
    fila = next(l for l in st11.splitlines() if l.startswith("| 6 | Bandera de fuente"))
    assert "Una ingesta que ya la resolvió" in fila and "HF-126" in fila


def test_hf127_valor_unico_de_la_bandera_ausente():
    ref = leer(KIRO / "skills/edf-pinning/references/comportamiento-colombia-matcher.md")
    fila = next(l for l in ref.splitlines() if l.startswith("| Banderas de fuente"))
    assert "Valen `\"\"` `[P]` (HF-127)" in fila and "IdentityMatcher.scala:46-49" in fila
    st11 = leer(KIRO / "steering/11-contrato-curation-pinning.md")
    assert 'bandera ausente → `"false"`.' not in st11 and "bandera ausente → `\"\"` `[P]` (HF-127)" in st11


# ── HF-132 / HF-135: verificar-claves ──

def escribir(base, nombre, datos):
    (base / nombre).write_text(yaml.safe_dump(datos, allow_unicode=True), encoding="utf-8")


def preparar(tmp_path, gdd, mapeo=None):
    escribir(tmp_path, "source-spec-curation.yaml", {"campos_curados": [
        {"destino": d} for d in ("grupoSisben", "fechaActualizacionCns", "nivelSisben")]})
    escribir(tmp_path, "yaml-skill-statecalc.yaml", {
        "instruccion_generacion_foundation": {"contenido_a_escribir": {"campos_a_generar": [
            {"name": "grupoSisben"}, {"name": "nivelSisben", "aliases": ["nivel"]}]}},
        "instruccion_generacion_calculation": {"contenido_a_escribir": {"valor_resultante": {
            "name": "sisben", "plugin": {"recentBy": "fechaActualizacionCns"}}}}})
    escribir(tmp_path, "yaml-skill-synthesis.yaml", {
        "mapeo_campos_handler": {"campos_con_mapeo_confirmado": mapeo or []},
        "instruccion_generacion_gdd": {"contenido_a_escribir": {"campos_a_generar": [{"name": n} for n in gdd]}}})


def test_hf132_clave_de_statecalc_fuera_del_gdd_es_error(tmp_path, capsys):
    preparar(tmp_path, ["grupoSisben", "nivelSisben"])
    assert vc.main(["--dir", str(tmp_path)]) == 1
    out = capsys.readouterr().out
    assert "X NO ESTÁ EN EL GDD  'fechaActualizacionCns' (plugin.recentBy" in out and "EventSynthesizer.scala:105-141" in out
    preparar(tmp_path, ["grupoSisben", "nivelSisben", "fechaActualizacionCns"])
    assert vc.main(["--dir", str(tmp_path)]) == 0
    # En modo Colombia, un nombre que ya está en el GDD compartido cuenta como presente.
    preparar(tmp_path, ["grupoSisben", "nivelSisben"])
    (tmp_path / "gdd.txt").write_text("fechaActualizacionCns\n", encoding="utf-8")
    assert vc.main(["--dir", str(tmp_path), "--gdd-compartido", str(tmp_path / "gdd.txt")]) == 0


def test_hf135_clave_p_en_el_gdd_solo_con_decision(tmp_path, capsys):
    mapeo = [{"campo_curado_sisben": "fechaActualizacionCns", "nombre_en_gdd": "fechaActualizacionCns",
              "estado": "[P] handler LFP por defecto"}]
    preparar(tmp_path, ["grupoSisben", "nivelSisben", "fechaActualizacionCns"], mapeo)
    assert vc.main(["--dir", str(tmp_path)]) == 1
    assert "X SIN DECISIÓN  'fechaActualizacionCns'" in capsys.readouterr().out
    mapeo[0]["decision_ref"] = "PA-018 (SUP-APR-08)"
    preparar(tmp_path, ["grupoSisben", "nivelSisben", "fechaActualizacionCns"], mapeo)
    assert vc.main(["--dir", str(tmp_path)]) == 0
    skill = " ".join(leer(KIRO / "skills/edf-synthesis/SKILL.md").split())
    assert "**Excepción: clave `[P]` creada por una decisión registrada que otra etapa necesita (HF-135).**" in skill


# ── HF-133 / HF-134: Synthesis ──

def test_hf133_lista_verificar_de_colombia():
    for clave in ("shouldFilterDeletedEvents", "deltaMode", "deltaModeAccountLevel", "paths.consistencyReferenceDir"):
        assert f"oxygen.stage.consistencyCheck.{clave}" in va.CLAVES_VERIFICAR_COLOMBIA
    tpl = leer(KIRO / "skills/edf-synthesis/assets/consistency-application-block.conf.template")
    assert "SparkConsistencyChecker.scala:51" in tpl or ":51" in tpl
    assert "VERIFICAR oxygen.stage.consistencyCheck.paths.consistencyReferenceDir" in tpl and "HF-133" in tpl


def test_hf134_synthesis_cruza_el_gdd_compartido(tmp_path, capsys):
    gdd = tmp_path / "dd.json"
    gdd.write_text(json.dumps({"domain": "x", "version": 1, "fields": [{"name": "grupoSisben", "fieldType": "String", "handler": "LFP"},
                                                                    {"name": "nuevo", "fieldType": "Int", "handler": "LFP"}]}),
                   encoding="utf-8")
    compartido = tmp_path / "compartido.txt"
    compartido.write_text("grupoSisben\n", encoding="utf-8")
    assert va.main(["synthesis", "--gdd", str(gdd), "--dictionary-compartido", str(compartido)]) == 1
    out = capsys.readouterr().out
    assert "`grupoSisben` ya existe en el domain dictionary compartido" in out and "`nuevo`" not in out
    assert va.main(["synthesis", "--gdd", str(gdd)]) == 0
    skill = " ".join(leer(KIRO / "skills/edf-synthesis/SKILL.md").split())
    assert "(HF-134)" in skill and "HF-119" in skill and "--dictionary-compartido" in skill
