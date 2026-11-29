"""Regresión de HF-106 (1.9.18, BIT-0053/0054 de la corrida SISBEN v2): una pregunta que bloquea APROBAR una etapa ya
iniciada (`bloquea: aprobacion`) frente a una que bloquea ENTRAR (`bloquea: entrada`, por defecto).

Las pruebas de HF-101..HF-105 (edf-validation) están en edf-validation/scripts/tests/test_correcciones_1918.py.
Datos sintéticos sobre la semilla del expediente.
"""
import copy
import importlib.util
import json
import sys
from pathlib import Path

import jsonschema
import pytest

RAIZ = Path(__file__).resolve().parent.parent
ORQ = RAIZ / ".kiro" / "skills" / "edf-orquestador"
SEED = ORQ / "templates" / "estado-ingesta.seed.json"
SCHEMA = ORQ / "templates" / "estado-ingesta.schema.json"
_spec = importlib.util.spec_from_file_location("validar_expediente_hf106", RAIZ / "tools" / "validar-expediente.py")
ve = importlib.util.module_from_spec(_spec)
sys.modules["validar_expediente_hf106"] = ve
_spec.loader.exec_module(ve)


def etapa(e, eid):
    return next(x for x in e["etapas"] if x["id"] == eid)


def apr(aid, tipo, desde=None, hacia=None, hora="10:00"):
    return {"id": aid, "tipo": tipo, "desde_etapa": desde, "hacia_etapa": hacia, "artefactos": [],
            "decision": "aprobada", "actor": {"rol": "Desarrollador", "identificador": "C000001"},
            "timestamp": f"2026-11-24T{hora}:00-05:00", "riesgo": "bajo", "nivel_friccion": "ligera",
            "justificacion": "Revisado y aprobado.", "condiciones": [], "resultado": "aplicado", "ref_bitacora": "BIT-0002"}


def pregunta(pid, afectada, bloquea=None, estado="abierta", hora="11:00"):
    p = {"id": pid, "pregunta": "Pregunta sintética de auditoría", "origen": None, "etapa_afectada": afectada,
         "bloqueante": True, "estado": estado, "abierta_en": f"2026-11-24T{hora}:00-05:00", "resuelta_en": None,
         "respuesta": None, "ref_bitacora": None}
    if bloquea:
        p["bloquea"] = bloquea
    return p


@pytest.fixture
def est():
    """Etapa 0 aprobada, transición a Validation habilitada; Validation en progreso (auditoría en curso)."""
    e = json.loads(SEED.read_text(encoding="utf-8"))
    an, va = etapa(e, "analisis"), etapa(e, "validation")
    for a in an["artefactos"]:
        a["estado_artefacto"] = "aprobado"
    an.update(estado="aprobada", transicion_habilitada=True, ref_aprobacion="APR-001")
    va["estado"] = "en_progreso"
    va["artefactos"][0]["estado_artefacto"] = "aprobado"
    e["aprobaciones"] = [apr("APR-001", "transicion", desde="analisis", hacia="validation")]
    e["bitacora"].update(ultimo_evento="BIT-0002", eventos_totales=2)
    return e


def test_hf106_esquema_admite_bloquea_y_rechaza_otro_valor(est):
    esquema = json.loads(SCHEMA.read_text(encoding="utf-8"))
    prop = esquema["$defs"]["preguntaAbierta"]["properties"]["bloquea"]
    assert prop["enum"] == ["entrada", "aprobacion"] and prop["default"] == "entrada" and "HF-106" in prop["description"]
    est["preguntas_abiertas"].append(pregunta("PA-010", "validation", "aprobacion"))
    jsonschema.validate(est, esquema)
    malo = copy.deepcopy(est)
    malo["preguntas_abiertas"][-1]["bloquea"] = "salida"
    with pytest.raises(jsonschema.ValidationError):
        jsonschema.validate(malo, esquema)


def test_hf106_entrada_por_defecto_sigue_bloqueando_la_transicion(est):
    est["preguntas_abiertas"].append(pregunta("PA-010", "validation"))           # sin `bloquea`: compatibilidad
    fallos = ve.reglas_preguntas(est)
    assert len(fallos) == 1 and "`analisis` -> `validation`" in fallos[0]
    est["preguntas_abiertas"][-1]["bloquea"] = "entrada"
    assert ve.reglas_preguntas(est) == fallos


def test_hf106_aprobacion_no_exige_suspender_la_transicion(est):
    est["preguntas_abiertas"].append(pregunta("PA-010", "validation", "aprobacion"))
    assert ve.reglas_preguntas(est) == []                                          # la transición sigue habilitada


def test_hf106_impide_la_aprobacion_contexto_de_la_etapa(est):
    est["preguntas_abiertas"].append(pregunta("PA-010", "validation", "aprobacion"))
    est["aprobaciones"].append(apr("APR-002", "contexto", desde="validation", hora="12:00"))
    fallos = ve.reglas_preguntas(est)
    assert len(fallos) == 1 and fallos[0].startswith("5b.") and "APR-002" in fallos[0] and "PA-010" in fallos[0]
    # La aprobación anterior a la pregunta no es hallazgo (se abrió después).
    est["aprobaciones"][-1]["timestamp"] = "2026-11-24T09:00:00-05:00"
    assert ve.reglas_preguntas(est) == []
    # Resuelta la pregunta, la aprobación posterior pasa.
    est["aprobaciones"][-1]["timestamp"] = "2026-11-24T12:00:00-05:00"
    est["preguntas_abiertas"][-1]["estado"] = "resuelta"
    assert ve.reglas_preguntas(est) == []


def test_hf106_etapa_aprobada_con_la_pregunta_abierta_es_hallazgo(est):
    est["preguntas_abiertas"].append(pregunta("PA-010", "validation", "aprobacion"))
    etapa(est, "validation")["estado"] = "aprobada"
    fallos = ve.reglas_preguntas(est)
    assert any("`validation` aprobada" in f and "PA-010" in f for f in fallos)


def test_hf106_aprobacion_de_otra_etapa_no_se_frena(est):
    est["preguntas_abiertas"].append(pregunta("PA-010", "acceptance", "aprobacion"))
    est["aprobaciones"].append(apr("APR-002", "contexto", desde="validation", hora="12:00"))
    assert ve.reglas_preguntas(est) == []


def test_hf106_references_03_y_prompt_03_lo_documentan():
    ref = " ".join((ORQ / "references" / "03-gobierno-riesgo-aprobacion.md").read_text(encoding="utf-8").split())
    assert "### 3f. Pregunta que bloquea aprobar una etapa ya iniciada (HF-106)" in ref
    assert "**No** obliga a suspender la transición ya habilitada" in ref and "regla 5b" in ref
    assert "Para N+1 solo cuentan las de `bloquea: entrada`" in ref
    p03 = " ".join((ORQ / "prompts" / "03-registrar-aprobacion.md").read_text(encoding="utf-8").split())
    assert "**Preguntas que bloquean la aprobación** (`references/03` §3f, HF-106)" in p03
    assert "La transición ya habilitada hacia la etapa **no** se suspende" in p03
    doc = ve.__doc__
    assert "5b." in doc and "bloquea: aprobacion" in doc
