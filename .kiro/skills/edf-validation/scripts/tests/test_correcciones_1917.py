"""Regresión de HF-100 (1.9.17, AUD-E0-11 de la corrida SISBEN v2): `--solo-verificar` avisa cuando faltan las reglas
de fecha del nombre o cuando una regla «solo ceros» va como lista literal (checklist-entrega.md §2, AUD-V-02/03).

Datos sintéticos: mutaciones del ejemplo de forma. Ejecutar desde la raíz del skill:  python3 -m pytest scripts/tests -q
"""
from __future__ import annotations

import copy
import sys
from pathlib import Path

import pytest
import yaml

SCRIPTS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(SCRIPTS))

import render_templates as rt  # noqa: E402

SKILL = SCRIPTS.parent
SPEC_PATH = SKILL / "assets" / "examples" / "sisben" / "source-spec.sisben.yaml"
CEROS = {"id": "RV-SINT-05", "tipo": "valor_con_codigo_propio", "campo": "NUM_DOCUMENTO",
         "valores": ["0", "00", "000"], "codigo": "SISBEN_ERR_029", "severidad": "1", "causa": "DOCUMENTO_CERO"}


@pytest.fixture()
def spec() -> dict:
    return rt.load_spec(SPEC_PATH)


def con_reglas_fecha(spec: dict) -> dict:
    alt = copy.deepcopy(spec)
    alt["archivo"]["nombre"].update(periodo_no_futuro=True, recepcion_no_futura=True,
                                    recepcion_desde_inicio_periodo=True)
    return alt


def test_hf100_sin_reglas_de_fecha_avisa_y_explica_como_silenciar(spec):
    avisos = rt.avisos_spec(spec)
    assert len(avisos) == 1 and "ninguna regla de fecha" in avisos[0]
    assert "reglas_fecha_no_aplican" in avisos[0] and "AUD-V-02" in avisos[0] and "desviación declarada" in avisos[0]


def test_hf100_una_regla_de_fecha_activa_o_la_declaracion_silencian(spec):
    alt = copy.deepcopy(spec)
    alt["archivo"]["nombre"]["recepcion_no_futura"] = True
    assert rt.avisos_spec(alt) == []
    alt = copy.deepcopy(spec)
    alt["archivo"]["nombre"]["reglas_fecha_no_aplican"] = "spec sintética §2: el nombre no se valida por fecha"
    assert rt.avisos_spec(alt) == [] and rt.verify_spec(alt) == []        # la clave nueva es válida en el esquema


def test_hf100_lista_literal_de_ceros_avisa(spec):
    alt = con_reglas_fecha(spec)
    alt["reglas_entre_campos"].append(dict(CEROS))
    avisos = rt.avisos_spec(alt)
    assert len(avisos) == 1 and "RV-SINT-05" in avisos[0] and "`tipo: solo_ceros`" in avisos[0]
    assert "lista_literal_intencional" in avisos[0] and "AUD-V-03" in avisos[0]


def test_hf100_solo_ceros_lista_con_otros_valores_o_declarada_no_avisa(spec):
    alt = con_reglas_fecha(spec)
    solo = {k: v for k, v in CEROS.items() if k != "valores"}
    alt["reglas_entre_campos"].append(dict(solo, tipo="solo_ceros"))
    assert rt.avisos_spec(alt) == []
    alt = con_reglas_fecha(spec)
    alt["reglas_entre_campos"].append(dict(CEROS, valores=["0", "7"]))          # no es una lista de ceros
    assert rt.avisos_spec(alt) == []
    alt = con_reglas_fecha(spec)
    alt["reglas_entre_campos"].append(dict(CEROS, lista_literal_intencional="spec sintética §3"))
    assert rt.avisos_spec(alt) == []


def test_hf100_cli_solo_verificar_imprime_los_avisos_y_sigue_en_ok(spec, tmp_path, capsys):
    alt = copy.deepcopy(spec)
    alt["reglas_entre_campos"].append(dict(CEROS))
    ruta = tmp_path / "spec.yaml"
    ruta.write_text(yaml.safe_dump(alt, allow_unicode=True, sort_keys=False), encoding="utf-8")
    assert rt.main(["--spec", str(ruta), "--solo-verificar"]) == 0               # aviso, no error
    out = capsys.readouterr().out
    assert out.startswith("source-spec OK") and out.count("! AVISO") == 2


def test_hf100_checklist_y_analisis_lo_citan():
    checklist = (SKILL / "assets" / "checklist-entrega.md").read_text(encoding="utf-8")
    assert "HF-100" in checklist and "reglas_fecha_no_aplican" in checklist
    analisis = (SKILL.parent / "edf-analisis" / "SKILL.md").read_text(encoding="utf-8")
    assert "`edf-validation/assets/checklist-entrega.md` §1-§2" in analisis and "HF-100" in analisis
