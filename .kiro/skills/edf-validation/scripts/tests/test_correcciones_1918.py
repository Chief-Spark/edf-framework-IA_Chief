"""Regresión de 1.9.18 (auditoría de Validation de la corrida SISBEN v2): HF-101 a HF-105.

HF-101 `columnas` >= número de campos es error y `--solo-verificar` contrasta cada caso del fixture con su `esperado`;
HF-102 el motor no cuenta filas filtradas (documental); HF-103 aviso de `nombres_invalidos` fuera de `file_pattern`;
HF-104 aserciones de valores del nombre, causa y quality scores en la prueba generada; HF-105 insumo en el manifiesto.
Datos sintéticos: mutaciones del ejemplo de forma. Ejecutar desde la raíz del skill:  python3 -m pytest scripts/tests -q
"""
from __future__ import annotations

import copy
import hashlib
import json
import sys
from pathlib import Path

import pytest
import yaml

SCRIPTS = Path(__file__).resolve().parent.parent
SKILL = SCRIPTS.parent
sys.path.insert(0, str(SCRIPTS))

import render_templates as rt  # noqa: E402

SPEC_PATH = SKILL / "assets" / "examples" / "sisben" / "source-spec.sisben.yaml"
GEN_SPEC = (SKILL / "assets" / "examples" / "sisben" / "generated" / "src" / "test" / "scala" / "com" / "experian" / "edf"
            / "oxygen" / "validation" / "source" / "sisben" / "SISBENValidationProcessorSpec.scala")


@pytest.fixture()
def spec() -> dict:
    return rt.load_spec(SPEC_PATH)


def caso(spec: dict, cid: str) -> dict:
    return next(c for c in spec["fixture"]["casos"] if c["id"] == cid)


def avisos_fixture(spec: dict) -> list[str]:
    return [a for a in rt.avisos_spec(spec) if "HF-101" in a or "HF-103" in a]


# ── HF-101 ──

@pytest.mark.parametrize("columnas", [22, 23])
def test_hf101_columnas_que_no_recorta_es_error(spec, columnas):
    alt = copy.deepcopy(spec)
    caso(alt, "TRUNCADA")["columnas"] = columnas
    errores = rt.verify_spec(alt)
    assert any("TRUNCADA" in e and "columnas_extra" in e and "HF-101" in e for e in errores), errores
    caso(alt, "TRUNCADA")["columnas"] = 21
    assert rt.verify_spec(alt) == []


def test_hf101_el_ejemplo_coincide_con_la_replica(spec):
    assert avisos_fixture(spec) == []


def test_hf101_contraste_avisa_codigos_filtrado_y_duplicado(spec):
    alt = copy.deepcopy(spec)
    caso(alt, "SALVOCONDUCTO")["esperado"]["codigos"] = ["SISBEN_ERR_004"]
    caso(alt, "MENOR_RC")["esperado"] = {"codigos": []}
    caso(alt, "DUP_RECIENTE")["esperado"]["duplicado"] = True
    avisos = avisos_fixture(alt)
    assert any("SALVOCONDUCTO" in a and "SISBEN_ERR_023" in a for a in avisos), avisos
    assert any("MENOR_RC" in a and "filtrado = True" in a for a in avisos), avisos
    assert any("DUP_RECIENTE" in a and "duplicado = False" in a for a in avisos), avisos


def test_hf101_cli_avisa_y_sigue_en_ok(spec, tmp_path, capsys):
    alt = copy.deepcopy(spec)
    caso(alt, "SALVOCONDUCTO")["esperado"]["codigos"] = []
    ruta = tmp_path / "spec.yaml"
    ruta.write_text(yaml.safe_dump(alt, allow_unicode=True, sort_keys=False), encoding="utf-8")
    assert rt.main(["--spec", str(ruta), "--solo-verificar"]) == 0
    assert "AVISO fixture SALVOCONDUCTO" in capsys.readouterr().out


# ── HF-102 ──

def test_hf102_skill_e_interpretar_salida_advierten_filas_filtradas():
    for ruta in (SKILL / "SKILL.md", SKILL / "references" / "interpretar-salida.md"):
        texto = " ".join(ruta.read_text(encoding="utf-8").split())
        assert "**Filas filtradas: el motor no las cuenta (HF-102).**" in texto, ruta
        assert "`SparkValidator.scala:1127-1131`" in texto and "**Un contador por motivo no sale de Validation.**" in texto
    assert "HF-102" in (SKILL / "assets" / "checklist-entrega.md").read_text(encoding="utf-8")


# ── HF-103 ──

def test_hf103_nombre_invalido_fuera_de_file_pattern_avisa(spec):
    alt = copy.deepcopy(spec)
    alt["fixture"]["nombres_invalidos"] = ["OTRO_PROVEEDOR_202406.txt", "SISBEN_EXPERIAN_202413.20240630120000-0500.txt"]
    assert rt.verify_spec(alt) == []
    avisos = [a for a in avisos_fixture(alt) if "HF-103" in a]
    assert len(avisos) == 1 and "OTRO_PROVEEDOR_202406.txt" in avisos[0] and "Capa A" in avisos[0]
    skill = " ".join((SKILL / "SKILL.md").read_text(encoding="utf-8").split())
    assert "(AUD-V-04, decisión de la spec)" not in skill and "(HF-103)" in skill


# ── HF-104 ──

def test_hf104_prueba_generada_afirma_nombre_causa_y_qs(spec):
    nombre = rt.render_name_tests(spec)
    assert "parsearNombre" in nombre and "java.time.YearMonth.of(2024, 6)" in nombre
    assert "java.time.LocalDateTime.of(2024, 6, 30, 12, 0, 0)" in nombre and 'fileTag == "REGULAR"' in nombre
    casos = rt.render_fixture_tests(spec)
    salvo = casos[casos.index("fixture SALVOCONDUCTO"):casos.index("fixture DPTO_NO_CORRESPONDE")]
    assert '.map(_.causa) == Seq("TIPO_PENDIENTE_CREACION")' in salvo and 'Map("RQS" -> 0.0)' in salvo
    inc = casos[casos.index("fixture SOLO_INCONSISTENCIA"):casos.index("fixture DUP_ANTIGUO")]
    assert 'Map("RQS" -> 1.0)' in inc                                        # RQS = 1 con solo severidad 3
    base = casos[casos.index("fixture BASE"):casos.index("fixture MENOR_RC")]
    assert "validarRegistro" not in base                                    # sin códigos: no se repite
    generado = GEN_SPEC.read_text(encoding="utf-8")
    assert "TIPO_PENDIENTE_CREACION" in generado and "valores extraídos" in generado   # el ejemplo está regenerado


# ── HF-105 ──

def test_hf105_manifest_registra_el_insumo(spec, tmp_path):
    ruta = tmp_path / "source-spec.yaml"
    ruta.write_bytes(SPEC_PATH.read_bytes())
    assert rt.main(["--spec", str(ruta), "--out", str(tmp_path / "out")]) == 0
    manifest = json.loads((tmp_path / "out" / "manifest.json").read_text(encoding="utf-8"))
    assert manifest["insumo"] == {"ruta": rt._ruta_portable_insumo(ruta), "sha256": hashlib.sha256(ruta.read_bytes()).hexdigest()}
    sin = rt.render_all(spec, tmp_path / "otro")                            # sin insumo (API): sin la clave
    assert "insumo" not in sin


def test_hf108_ruta_del_insumo_sin_parte_del_entorno():
    """HF-108: la ruta del insumo en el manifiesto no depende del entorno ni de cómo se escribió."""
    from pathlib import Path as _P
    assert rt._ruta_portable_insumo(_P("/home/x/ej/expedientes/f/insumos/source-spec-validation.yaml")) == \
        "insumos/source-spec-validation.yaml"
    assert rt._ruta_portable_insumo(_P("expedientes/f/insumos/source-spec-validation.yaml")) == \
        "insumos/source-spec-validation.yaml"
    assert rt._ruta_portable_insumo(_P("/tmp/otro/spec.yaml")) == "spec.yaml"
