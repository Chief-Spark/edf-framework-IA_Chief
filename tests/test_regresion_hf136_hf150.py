"""Regresión del lote de cierre 1.9.24 de la corrida SISBEN v2: HF-138 a HF-149 (HF-136, HF-137 y HF-150 están en
test_verificar_artefactos_etapa.py). Las pruebas de los generadores comparan, con los insumos de la corrida, la salida
con ART-061, ART-062, ART-071 y ART-072 (se omiten si la corrida no está en el repositorio)."""
import copy
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parent.parent
KIRO = RAIZ / ".kiro"
EXP = RAIZ / "ejecuciones/sisben-e2e-v2/expedientes/sisben"
SYN = KIRO / "skills/edf-synthesis"
SC = KIRO / "skills/edf-statecalc"
PIN = KIRO / "skills/edf-pinning"


def cargar(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = mod
    spec.loader.exec_module(mod)
    return mod


vip = cargar("verificar_insumo_pinning_1924", RAIZ / "tools/verificar-insumo-pinning.py")
vc = cargar("verificar_claves_1924", RAIZ / "tools/verificar-claves.py")
va = cargar("verificar_artefactos_1924", RAIZ / "tools/verificar-artefactos-etapa.py")
rb = cargar("render_bloque_colombia_1924", PIN / "scripts/render_bloque_colombia.py")
gsyn = cargar("render_synthesis_colombia_1924", SYN / "scripts/render_synthesis_colombia.py")
gsc = cargar("render_statecalc_colombia_1924", SC / "scripts/render_statecalc_colombia.py")
FIX_PIN = PIN / "evals/fixtures/yaml-skill-pinning-colombia-sintetico.yaml"
corrida = pytest.mark.skipif(not (EXP / "insumos").is_dir(), reason="sin la corrida SISBEN v2")


def leer(p):
    return Path(p).read_text(encoding="utf-8")


# ── Pinning ──

def test_hf138_marcadores_en_instruccion_generacion():
    base = yaml.safe_load(leer(FIX_PIN))
    assert vip.verificar(base, "", None)[0] == []
    malo = copy.deepcopy(base)
    malo["instruccion_generacion"]["contenido_a_escribir"]["estado"] = "[C] no se regenera"
    assert any("instruccion_generacion" in e and "HF-125" in e for e in vip.verificar(malo, "", None)[0])


def test_hf141_huecos_dentro_de_linea_se_ajustan_a_78(tmp_path):
    insumo = yaml.safe_load(leer(FIX_PIN))
    insumo["modo_colombia"]["identity_matcher"] = "com.experian.edf.oxygen.pinning.extension.ColombiaIdentityMatcher"
    ruta = tmp_path / "yaml-skill-pinning.yaml"
    ruta.write_text(yaml.safe_dump(insumo, allow_unicode=True, sort_keys=False), encoding="utf-8")
    bloque = rb.generar(ruta)
    tpl = leer(PIN / "assets/pinning-application-block.conf.template").splitlines()
    con_hueco = [l.split("{{")[0].strip("# ").strip() for l in tpl
                 if l.startswith("#") and re.search(r"\S\s*\{\{|\}\}\s*\S", l)]
    con_hueco = [c for c in con_hueco if c]
    largas = [l for l in bloque.splitlines() if len(l) > 78 and any(c in l for c in con_hueco)
              and not re.search(r"\S{60,}", l)]
    assert con_hueco and largas == [], largas
    assert "ColombiaIdentityMatcher" in bloque
    assert rb.verificar_bloque(bloque, insumo=insumo, sha256=hashlib.sha256(ruta.read_bytes()).hexdigest()) == []


@corrida
def test_hf141_bloque_de_la_corrida_sigue_valido(tmp_path):
    ruta = EXP / "insumos/yaml-skill-pinning.yaml"
    try:
        bloque = rb.generar(ruta, EXP / "insumos/contrato-curation-pinning.md")
    except ValueError as exc:   # el insumo de la corrida puede tener errores HF-125/HF-138 pendientes
        pytest.skip(f"insumo de la corrida con errores pendientes: {exc}")
    insumo, sha = rb.cargar_insumo(ruta)
    assert rb.verificar_bloque(bloque, insumo=insumo, sha256=sha) == []
    assert rb._normal(bloque) == rb._normal(leer(EXP / "propuestas/pinning/pinning-application-block.sisben.conf"))


def test_hf142_cita_unica_del_lector():
    st11 = leer(KIRO / "steering/11-contrato-curation-pinning.md")
    assert "Cita canónica del lector (HF-142): `PinningIOUtils.scala:23-31`" in st11
    for p in (PIN / "SKILL.md", PIN / "assets/pinning-application-block.conf.template", KIRO / "steering/11-contrato-curation-pinning.md"):
        assert "PinningIOUtils.scala:23-30" not in leer(p), p


# ── Orquestador ──

def test_hf139_hf140_documentados():
    ref = " ".join(leer(KIRO / "skills/edf-orquestador/references/03-gobierno-riesgo-aprobacion.md").split())
    assert "**No** cuenta como cambio de dependencias (HF-139, como HF-83 en (c))" in ref
    for p in ("02-proponer-transicion.md", "03-registrar-aprobacion.md"):
        t = " ".join(leer(KIRO / "skills/edf-orquestador/prompts" / p).split())
        assert "**Etapa con varias dependencias (HF-140, regla 7a del validador):**" in t and "por arista" in t, p


# ── Herramientas ──

def test_hf143_help_de_verificar_claves(capsys):
    assert vc.main(["--help"]) == 0 and "Verifica que los nombres" in capsys.readouterr().out


def test_hf144_cruce_contra_el_gdd_generado(tmp_path, capsys):
    ins = tmp_path / "insumos"
    ins.mkdir()
    (ins / "source-spec-curation.yaml").write_text(yaml.safe_dump({"campos_curados": [{"destino": "a"}, {"destino": "b"}]}),
                                                   encoding="utf-8")
    (ins / "yaml-skill-statecalc.yaml").write_text(yaml.safe_dump({"instruccion_generacion_foundation": {
        "contenido_a_escribir": {"campos_a_generar": [{"name": "a"}, {"name": "b"}]}}}), encoding="utf-8")
    (ins / "yaml-skill-synthesis.yaml").write_text(yaml.safe_dump({"instruccion_generacion_gdd": {
        "contenido_a_escribir": {"campos_a_generar": [{"name": "a"}, {"name": "b"}]}}}), encoding="utf-8")
    assert vc.main(["--dir", str(ins)]) == 0
    gen = tmp_path / "propuestas" / "synthesis"
    gen.mkdir(parents=True)
    (gen / "domaindictionary.json").write_text(json.dumps({"fields": [{"name": "a"}]}), encoding="utf-8")
    assert vc.main(["--dir", str(ins)]) == 1                       # lo encuentra junto a insumos/: falta b
    assert "generado, ART-061" in capsys.readouterr().out
    otro = tmp_path / "gdd.json"
    otro.write_text(json.dumps({"fields": [{"name": "a"}, {"name": "b"}]}), encoding="utf-8")
    assert vc.main(["--dir", str(ins), "--gdd-generado", str(otro)]) == 0


def test_hf145_version_desde_version(capsys):
    with pytest.raises(SystemExit):
        va.main(["--help"])
    assert f"(framework {leer(RAIZ / 'VERSION').strip()})" in capsys.readouterr().out
    assert "1.9.0)." not in leer(RAIZ / "tools/verificar-artefactos-etapa.py")


# ── Synthesis y State Calculation: generadores ──

def _sin_assert_comentarios(ruta):
    texto = leer(ruta)
    assert 'assert "//" not in' not in texto
    return texto


def test_hf146_hf149_generadores_usan_las_plantillas_y_declaran_procedencia():
    for ruta in (SYN / "scripts/render_synthesis_colombia.py", SC / "scripts/render_statecalc_colombia.py"):
        texto = _sin_assert_comentarios(ruta)
        assert "generador_sha256" in texto and ".template" in texto
    # HF-156 (1.9.27): forma del foundation compartido (name, description, dataType, aliases) y where (HF-155)
    assert gsc.claves_de_bloque(leer(SC / "assets/foundation-fields.json.template"), '"fields": [', None)[:5] == \
        ["name", "description", "dataType", "aliases", "defaultValue"]
    orden = gsc.claves_de_bloque(leer(SC / "assets/calculation-section.json.template"), "Opción A", "Opción B")
    assert orden == ["name", "description", "type", "select", "groupBy", "where", "plugin", "enabled", "transient"]
    claves, entrada, version = gsyn.esqueleto_gdd(leer(SYN / "assets/domaindictionary.json.template"))
    assert claves == ["domain", "version", "fields"] and entrada == ["name", "fieldType", "handler"] and version == 1   # HF-154
    for skill, nombres in ((SYN, ("domaindictionary.json", "consistency-application-block.<ingesta>.conf")),
                           (SC, ("statecalc-foundation-<fuente>.json", "statecalc-aggregate-<fuente>.json"))):
        t = leer(skill / "SKILL.md")
        assert "**nombres fijos**" in t and all(n in t for n in nombres)


@corrida
def test_hf146_synthesis_con_los_insumos_de_la_corrida():
    salidas = gsyn.generar(EXP / "insumos/yaml-skill-synthesis.yaml")
    # AJ-005 (HF-163): ART-061 se generó con --gdd-destino; las entradas que ya existen en el GDD real se omiten.
    omitidos = json.loads(leer(EXP / "propuestas/synthesis/generacion.json")).get("omitidos_por_existir") or []
    esperado = json.loads(salidas["domaindictionary.json"])
    assert json.loads(leer(EXP / "propuestas/synthesis/domaindictionary.json"))["fields"] == [
        f for f in esperado["fields"] if f["name"] not in omitidos]
    nuevo = salidas["consistency-application-block.sisben.conf"]
    viejo = leer(EXP / "propuestas/synthesis/consistency-application-block.sisben.conf")
    verif = lambda t: [re.search(r"VERIFICAR (\S+)", l).group(1) for l in t.splitlines() if "VERIFICAR oxygen" in l]  # noqa: E731
    assert verif(nuevo) == verif(viejo)                                    # misma lista, mismo orden
    assert all(not l.strip() or l.startswith("#") for l in nuevo.splitlines())
    proc = json.loads(salidas["generacion.json"])
    assert proc["generador_sha256"] == hashlib.sha256((SYN / "scripts/render_synthesis_colombia.py").read_bytes()).hexdigest()
    assert proc["generador_sha256"] in nuevo.replace("#", "").replace(" ", "").replace("\n", "")


@corrida
def test_hf149_statecalc_con_los_insumos_de_la_corrida(tmp_path):
    """HF-155 a HF-157 (1.9.27; AJ-004): ART-070 v1.2.0 de la corrida declara el where sobre isSISBEN. La bandera vive
    en el foundation compartido del ambiente, que no está en el repositorio: la prueba usa un compartido mínimo
    sintético con solo esa entrada. La salida es igual, byte a byte, a ART-071 y ART-072 de la corrida."""
    comp = tmp_path / "foundation-compartido-minimo.json"
    comp.write_text(json.dumps({"domain": "creaditbureau", "fields": [
        {"name": "isSISBEN", "description": "bandera sintética", "dataType": "BOOLEAN"}]}), encoding="utf-8")
    salidas = gsc.generar(EXP / "insumos/yaml-skill-statecalc.yaml", comp)
    for nombre in ("statecalc-foundation-sisben.json", "statecalc-aggregate-sisben.json"):
        assert salidas[nombre] == leer(EXP / "propuestas/statecalc" / nombre), nombre   # byte a byte
    assert not (EXP / "propuestas/statecalc/statecalc-foundation-local.json").exists()
    assert not (EXP / "propuestas/statecalc/statecalc-calculation-local.json").exists()
    a = json.loads(salidas["statecalc-aggregate-sisben.json"])
    s = a["calculations"][0]
    assert list(a) == ["calculations"] and s["where"] == "return (field.containsKey('isSISBEN') && field.isSISBEN)"
    assert s["groupBy"] == ["tipoDocumento", "numeroDocumento"] and s["select"][:2] == s["groupBy"]
    assert all("defaultValue" not in c for c in json.loads(salidas["statecalc-foundation-sisben.json"])["fields"])
    proc = json.loads(salidas["generacion.json"])
    assert proc["plantillas"] == ["foundation-fields.json.template", "calculation-section.json.template"]
    assert proc["where"]["admitido"] is True and proc["where"]["bandera_fuente"] == "isSISBEN"


def test_hf149_statecalc_rechaza_calculated_y_where(tmp_path):
    base = {"documento": {"ingesta": "colsint"}, "modo_colombia": {"aplica": True},
            "mapeo_campos": {"campos": [{"nombre_en_foundation": "a", "nivel_confianza": "A"}]},
            "instruccion_generacion_foundation": {"contenido_a_escribir": {"campos_a_generar": [{"name": "a"}]}},
            "instruccion_generacion_calculation": {"contenido_a_escribir": {"valor_resultante": {
                "name": "s", "type": "MOST_RECENT_VALUE", "select": ["a"], "plugin": {"recentBy": "a"}}}}}
    for cambio in (lambda y: y["instruccion_generacion_foundation"]["contenido_a_escribir"]["campos_a_generar"][0].update(
            type="CALCULATED", value="return 1"),
                   lambda y: y["instruccion_generacion_calculation"]["contenido_a_escribir"]["valor_resultante"].update(
            where="return true")):
        y = copy.deepcopy(base)
        cambio(y)
        ruta = tmp_path / "i.yaml"
        ruta.write_text(yaml.safe_dump(y), encoding="utf-8")
        with pytest.raises(ValueError, match="HF-88"):
            gsc.generar(ruta)


def test_hf147_regla_de_borrado_igual_que_el_insumo():
    for p in (SYN / "assets/consistency-application-block.conf.template", SYN / "SKILL.md"):
        t = " ".join(leer(p).replace("#", " ").split())
        assert "HF-147" in t and "inferredAsDeleted" in t and "N4" in t, p
        assert "debe ser false (HF-91): si es true, escalar" not in t, p


def test_hf148_group_by_opcional_en_la_plantilla():
    t = leer(SC / "assets/calculation-section.json.template")
    bloque = t[t.index("Opción A"):t.index("Opción B")]
    assert '      "groupBy": [' not in bloque and '// "groupBy"' in bloque and "HF-148" in bloque
