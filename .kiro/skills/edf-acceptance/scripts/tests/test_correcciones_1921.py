"""Regresión de 1.9.21 (auditoría de Acceptance de la corrida SISBEN v2): HF-109 (AUD-A-02), HF-110 (AUD-A-03) y
HF-111 (AUD-A-04). Datos sintéticos: mutaciones del ejemplo de forma.
Ejecutar desde la raíz del skill:  python3 -m pytest scripts/tests -q
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

import pytest
import yaml

SCRIPTS = Path(__file__).resolve().parent.parent
SKILL = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))

import render_templates as rt  # noqa: E402
import simular_decision as sim  # noqa: E402

SPEC_PATH = SKILL / "assets" / "examples" / "sisben" / "source-spec.sisben.yaml"
SCHEMA_PATH = SKILL / "assets" / "schema" / "source-spec.schema.yaml"
GEN_SPEC = next((SKILL / "assets" / "examples" / "sisben" / "generated").rglob("*AcceptanceExpressionsSpec.scala"))


@pytest.fixture()
def spec() -> dict:
    return rt.load_yaml(SPEC_PATH)


def acepta_cuerpo_vacio(spec: dict) -> dict:
    alt = copy.deepcopy(spec)
    alt["rechazo_automatico"]["aceptar_cuerpo_vacio"] = True
    alt["fileActions"]["accept"] = "isEmptyBodyFile or " + spec["fileActions"]["accept"]
    vacio = next(a for a in alt["fixture"]["archivos"] if a["marcador"] == "errorInEmptyFileBody")
    vacio["decision_esperada"] = "aceptado"
    return alt


# ── HF-109 ──

def test_hf109_verifica_los_dos_sentidos(spec):
    falta = copy.deepcopy(spec)
    falta["rechazo_automatico"]["aceptar_cuerpo_vacio"] = True
    assert any("no empieza por 'isEmptyBodyFile or '" in e and "HF-109" in e for e in rt.verify_spec(falta))
    sobra = copy.deepcopy(spec)
    sobra["fileActions"]["accept"] = "isEmptyBodyFile or " + spec["fileActions"]["accept"]
    assert "accept contiene isEmptyBodyFile pero aceptar_cuerpo_vacio es false" in rt.verify_spec(sobra)
    assert rt.verify_spec(acepta_cuerpo_vacio(spec)) == []
    assert rt.verify_spec(spec) == []


def test_hf109_con_true_se_genera_accept_y_la_prueba_lo_afirma(spec, tmp_path):
    alt = acepta_cuerpo_vacio(spec)
    rt.generate(alt, tmp_path)
    conf = (tmp_path / "hocon" / "sisben-acc-tpl-01-acceptance-block.conf").read_text(encoding="utf-8")
    assert 'accept = "isEmptyBodyFile or average(\\"qs.RQS\\") >= 0.90"' in conf
    prueba = next(tmp_path.rglob("*AcceptanceExpressionsSpec.scala")).read_text(encoding="utf-8")
    assert "private val AceptarCuerpoVacio = true" in prueba
    assert 'FileAccept.contains("isEmptyBodyFile") == AceptarCuerpoVacio' in prueba
    assert '!FileAccept.contains("isEmptyBodyFile"))\n  }' not in prueba          # ya no se afirma un solo sentido
    # El ejemplo (false) también afirma según su insumo.
    assert "private val AceptarCuerpoVacio = false" in GEN_SPEC.read_text(encoding="utf-8")


def test_hf109_simulador_acepta_el_marcador_de_cuerpo_vacio(spec):
    alt = acepta_cuerpo_vacio(spec)
    resultados = sim.simular_y_comparar(alt)
    assert all(r["coincide"] for r in resultados), resultados
    vacio = next(r for r in resultados if "errorInEmptyFileBody" in r["directorio"])
    assert vacio["decision"] == "aceptado"


def test_hf109_skill_ya_no_fija_el_valor_de_sisben():
    skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert "No se acepta para SISBEN" not in skill
    assert "Según `rechazo_automatico.aceptar_cuerpo_vacio` del insumo" in skill


# ── HF-110 ──

def test_hf110_supuestos_del_analista_validan_y_audit_los_imprime(spec, tmp_path, capsys):
    alt = copy.deepcopy(spec)
    alt["supuestos"].append({"id": "SUP-T2-001", "supuesto": "supuesto sintético del analista",
                             "impacto": "cambia accept", "donde": "fileActions.accept",
                             "dueno": "PO", "estado": "[A:PA-901]", "fuente": "spec sintética §2"})
    assert rt.validate_schema(alt, rt.load_yaml(SCHEMA_PATH)) == []
    ruta = tmp_path / "spec.yaml"
    ruta.write_text(yaml.safe_dump(alt, allow_unicode=True, sort_keys=False), encoding="utf-8")
    assert rt.main(["--spec", str(ruta), "--out", str(tmp_path / "o"), "--audit"]) == 0
    linea = next(l for l in capsys.readouterr().out.splitlines() if "SUP-T2-001" in l)
    assert linea.startswith("supuesto  SUP-T2-001  impacto=cambia accept") and "dueno=PO" in linea
    assert "estado=[A:PA-901]" in linea
    malo = copy.deepcopy(alt)
    malo["supuestos"][-1]["id"] = "S-T2-001"
    assert rt.validate_schema(malo, rt.load_yaml(SCHEMA_PATH))


# ── HF-111 ──

def test_hf111_directorio_sin_configuracion_falla_en_el_simulador(spec):
    assert all(r["coincide"] for r in sim.simular_y_comparar(spec))
    alt = copy.deepcopy(spec)
    alt["archivo"]["filePattern"] = r".*SISBEN_EXPERIAN_\d{6}\.\d{14}[+-]\d{4}\.TXT"   # no acepta .txt
    resultados = sim.simular_y_comparar(alt)
    assert resultados and all(r["decision"] == "sin_configuracion" and not r["coincide"]
                              for r in resultados if "directorio" in r)
    assert sim.engine_file_key("/v/X.txt.errorInHeader.900003") == "/v/X.txt"
    assert sim.engine_file_key("/v/X.txt.900001") == "/v/X.txt"


def test_hf111_la_prueba_generada_lo_comprueba(spec):
    prueba = GEN_SPEC.read_text(encoding="utf-8")
    assert "cada directorio del fixture encuentra configuración por filePattern (E3, HF-111)" in prueba
    assert 'engineFileKey("/ruta/sintetica/validated/" + dir)' in prueba
