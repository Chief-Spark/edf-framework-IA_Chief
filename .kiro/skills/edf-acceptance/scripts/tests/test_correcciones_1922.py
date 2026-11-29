"""Regresión de 1.9.22 (auditoría de Acceptance de la corrida SISBEN v2): HF-112, HF-113 y HF-114.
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
import simular_decision as sim  # noqa: E402

SPEC_PATH = SKILL / "assets" / "examples" / "sisben" / "source-spec.sisben.yaml"
SCHEMA_PATH = SKILL / "assets" / "schema" / "source-spec.schema.yaml"
TPL = SKILL / "assets" / "templates" / "AcceptanceExpressionsSpec.scala.tpl"


@pytest.fixture()
def spec() -> dict:
    return rt.load_yaml(SPEC_PATH)


def test_hf112_audit_recorre_todos_los_elementos_de_cada(spec):
    schema = rt.load_yaml(SCHEMA_PATH)
    assert not [r for r in rt.audit(spec, schema) if r["en_spec"] == "ausente" and r["hueco"] == "reasonCode"]
    alt = copy.deepcopy(spec)
    assert len(alt["condiciones"]) == 1
    otra = copy.deepcopy(alt["condiciones"][0])
    otra.update(nombre="OTRA_CONDICION_SISBEN", reasonCode="SISBFA00002")
    del otra["reasonCode"]                           # hueco vacío en el SEGUNDO elemento
    alt["condiciones"].append(otra)
    filas = [r for r in rt.audit(alt, schema) if r["hueco"] == "reasonCode"]
    assert {r["en_spec"] for r in filas} == {"lleno", "ausente"}, filas   # antes solo se veía el primero: «lleno»


def test_hf112_audit_recorre_todos_los_elementos_de_por_cada(spec, tmp_path):
    schema = rt.load_yaml(SCHEMA_PATH)
    manifest = [e for e in rt.load_manifest(rt.DEFAULT_TEMPLATES) if e.get("por_cada")]
    assert manifest, "ninguna plantilla usa por_cada"
    lista = manifest[0]["por_cada"]
    alt = copy.deepcopy(spec)
    elementos = rt.lookup(lista, (alt,))
    segundo = copy.deepcopy(elementos[0])
    clave = next(k for k, v in segundo.items() if isinstance(v, str) and k not in ("directorio",))
    segundo[clave] = None
    elementos.append(segundo)
    plantilla = manifest[0]["plantilla"]
    filas = [r for r in rt.audit(alt, schema) if r["plantilla"].startswith(plantilla) and r["hueco"] == clave]
    assert "nulo" in {r["en_spec"] for r in filas}, filas


def test_hf113_cita_del_rechazo_automatico():
    texto = TPL.read_text(encoding="utf-8")
    assert "SparkAcceptor.scala:193-200" in texto and "190-198" not in texto


def test_hf114_lineage_y_directorio_sin_configuracion(spec):
    assert rt.verify_spec(spec) == []
    alt = copy.deepcopy(spec)
    alt["fixture"]["archivos"][0]["nombre_lineage"] = "OTRA_FUENTE_202401.txt"
    errores = rt.verify_spec(alt)
    assert any("lineage.fileName OTRA_FUENTE_202401.txt" in e and "HF-114" in e for e in errores), errores
    r = sim.simular_y_comparar(alt)[0]
    assert r["decision"] == "sin_configuracion_lineage" and not r["coincide"]
    alt = copy.deepcopy(spec)
    alt["fixture"]["archivos"][0]["directorio"] = "OTRA_FUENTE_202401.txt.900001"
    assert any("no encontraría configuración" in e and "HF-111" in e for e in rt.verify_spec(alt))
