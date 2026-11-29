"""Regresión de 1.9.16: HF-90 (tipo_carga deriva contextualOverride.inferDelete) y la nota HF-92 del ejemplo.

Decisión de origen: carga delta sin borrado inferido (decisiones-externas de la corrida SISBEN v2, Pregunta-R26.md §7).
Datos sintéticos: mutaciones del ejemplo de forma. Ejecutar desde la raíz del skill:  python3 -m pytest scripts/tests -q
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

import pytest

SCRIPTS = Path(__file__).resolve().parent.parent
SKILL = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))

import render_templates as rt  # noqa: E402

SPEC_PATH = SKILL / "assets" / "examples" / "sisben" / "source-spec.sisben.yaml"
SCHEMA_PATH = SKILL / "assets" / "schema" / "source-spec.schema.yaml"
INFER_ON = {"enabled": True, "lookBackPeriod": 1, "deletePredicates": [["subscriberRelation"]]}


@pytest.fixture()
def spec() -> dict:
    return rt.load_yaml(SPEC_PATH)


def con_infer_delete(spec: dict, tipo: str | None, decision: bool = True) -> dict:
    alt = copy.deepcopy(spec)
    if tipo is not None:
        alt["tipo_carga"] = tipo
    co = alt["contextual_override"]
    co["decision_humana"] = decision
    co["decision_ref"] = "ACTA-SINTETICA-001" if decision else None
    co["inferDelete"] = dict(INFER_ON)
    co["explicitDelete"] = {"enabled": False, "lookBackPeriod": 1, "deletePredicates": []}
    return alt


def test_hf90_el_esquema_declara_tipo_carga():
    prop = rt.load_yaml(SCHEMA_PATH)["properties"]["tipo_carga"]
    assert prop["enum"] == ["completa", "delta"] and "HF-90" in prop["description"]


def test_hf90_delta_con_infer_delete_es_error(spec):
    errores = rt.verify_spec(con_infer_delete(spec, "delta"))
    assert any("tipo_carga = delta" in e and "prohibido" in e for e in errores), errores


def test_hf90_infer_delete_sin_tipo_carga_es_error(spec):
    errores = rt.verify_spec(con_infer_delete(spec, None))
    assert any("sin tipo_carga" in e for e in errores), errores


def test_hf90_completa_con_decision_registrada_pasa(spec):
    assert rt.verify_spec(con_infer_delete(spec, "completa")) == []


def test_hf90_completa_sin_decision_no_emite_contextual_override(spec, tmp_path):
    """Con `completa` nada se activa solo: sin decisión humana ACC-TPL-04 se omite (D2)."""
    alt = copy.deepcopy(spec)
    alt["tipo_carga"] = "completa"
    assert rt.verify_spec(alt) == [] and rt.avisos(alt) == []
    rt.generate(alt, tmp_path)               # ACC-TPL-04 es parcial de ACC-TPL-01: solo entra con decision_humana
    assert list((tmp_path / "hocon").glob("*.conf"))
    for f in (tmp_path / "hocon").glob("*.conf"):
        assert "contextualOverride {" not in f.read_text(encoding="utf-8"), f


def test_hf90_delta_sin_infer_delete_pasa_y_la_cli_rechaza_delta_con_infer(spec, tmp_path):
    import yaml
    alt = copy.deepcopy(spec)
    alt["tipo_carga"] = "delta"
    assert rt.verify_spec(alt) == []
    ruta = tmp_path / "spec.yaml"
    ruta.write_text(yaml.safe_dump(con_infer_delete(spec, "delta"), allow_unicode=True), encoding="utf-8")
    assert rt.main(["--spec", str(ruta), "--out", str(tmp_path / "out")]) == 1


def test_hf90_aviso_si_hay_decision_humana_sin_tipo_carga(spec):
    alt = copy.deepcopy(spec)
    alt["contextual_override"]["decision_humana"] = True
    alt["contextual_override"]["decision_ref"] = "ACTA-SINTETICA-001"
    assert any("sin tipo_carga" in a for a in rt.avisos(alt))
    assert rt.avisos(spec) == []          # el ejemplo (sin decisión) no cambia


def test_hf90_tipo_carga_invalido_falla_el_esquema(spec):
    alt = copy.deepcopy(spec)
    alt["tipo_carga"] = "reemplazo"
    assert rt.validate_schema(alt, rt.load_yaml(SCHEMA_PATH))


def test_hf92_el_ejemplo_lleva_la_nota_de_superado():
    texto = SPEC_PATH.read_text(encoding="utf-8")
    assert "HF-92" in texto and "Pregunta-R26.md §7" in texto and "[S]" in texto
    ref = (SKILL / "references" / "especificacion-sisben.md").read_text(encoding="utf-8")
    assert "**`[S]` superado (HF-92, 1.9.16):**" in ref and "Pregunta-R26.md` §7" in ref
    assert "En este ejemplo histórico, SISBEN usaría `inferDelete`" in ref   # se conserva el texto histórico
