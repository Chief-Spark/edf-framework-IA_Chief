"""Regresión de 1.9.22 (auditoría de Curation de la corrida SISBEN v2): HF-116 a HF-121. Datos sintéticos.
Ejecutar desde la raíz del skill:  python3 -m pytest scripts/tests -q
"""
from __future__ import annotations

import copy
import json
import unicodedata

import pytest
import yaml

import curation_reference as ref
import render_templates as rt
from conftest import GENERATED, SCHEMA, SKILL, SPEC, TEMPLATES


def test_hf116_no_exige_ni_copia_csv_de_catalogos_que_no_usa_curation(spec, rendered):
    usados = rt.catalogos_de_curation(spec)
    assert [c["tabla"] for c in usados] == ["202_SISBEN_PROCESS_ID_TYPE_HO"]
    out, manifest = rendered
    lk = out / spec["rutas_destino"]["test_resources"] / "lookups"
    assert sorted(p.name for p in lk.glob("*.csv")) == ["202_SISBEN_PROCESS_ID_TYPE_HO.csv"]
    # Un catálogo que Curation registra sí entra.
    alt = copy.deepcopy(spec)
    next(c for c in alt["catalogos"] if c["tabla"] == "201_SISBEN_ZONES_NH").update(
        uso_curation="enriquecer", registrar_en_curation=True)
    assert "201_SISBEN_ZONES_NH" in [c["tabla"] for c in rt.catalogos_de_curation(alt)]
    # registrar_en_curation: false, aunque no sea solo_validation, tampoco.
    next(c for c in alt["catalogos"] if c["tabla"] == "201_SISBEN_ZONES_NH").update(registrar_en_curation=False)
    assert "201_SISBEN_ZONES_NH" not in [c["tabla"] for c in rt.catalogos_de_curation(alt)]


def test_hf117_esquema_declara_descripciones(spec, schema):
    prop = schema["properties"]["homologacion_tipo_documento"]["properties"]["descripciones"]
    assert prop["type"] == "object" and prop["additionalProperties"] == {"type": "string"}
    rt.validar_spec(spec, schema)
    malo = copy.deepcopy(spec)
    malo["homologacion_tipo_documento"]["descripciones"] = {"1": 7}
    with pytest.raises(Exception):
        rt.validar_spec(malo, schema)
    csv = rt.csv_homologacion(spec).splitlines()
    assert all(fila.split(",")[2] for fila in csv[1:] if fila.split(",")[0] in spec["homologacion_tipo_documento"]["descripciones"])


def test_hf118_cur_pt02_tiene_fila_propia():
    filas = [l for l in (SKILL / "references/decisiones-y-abiertos.md").read_text(encoding="utf-8").splitlines()
             if l.startswith("| CUR-PT02 |") or l.startswith("| CUR-PT05 |")]
    assert len(filas) == 2


def test_hf119_avisa_nombres_comunes_y_cruza_el_dictionary(spec, tmp_path, capsys):
    avisos = rt.avisos_dictionary(spec)
    # HF-164 (1.10.0): la lista sale de nombres-comunes-colombia.yaml; currentParty* ya no es un nombre común de
    # Colombia (allí es counterparty*): lo avisa avisos_nombres_colombia, no HF-119.
    assert len(avisos) == 1 and "subscriberBlockStatus" in avisos[0] and "DomainDictionaryInternal.scala:47" in avisos[0]
    assert "currentPartyType" not in avisos[0]
    assert any("currentPartyType" in a and "counterpartyIdType" in a for a in rt.avisos_nombres_colombia(spec))
    assert "conserve la entrada existente" in avisos[0]
    compartido = tmp_path / "dd.json"
    compartido.write_text(json.dumps({"domain": "colombia", "fields": [{"name": "grupoSisben"}]}), encoding="utf-8")
    cruce = rt.avisos_dictionary(spec, rt.leer_nombres_dictionary(compartido))
    assert len(cruce) == 1 and "grupoSisben" in cruce[0] and "currentPartyType" not in cruce[0]
    assert rt.avisos_dictionary(spec, set()) == []
    assert rt.main(["--spec", str(SPEC), "--solo-verificar", "--dictionary-compartido", str(compartido)]) == 0
    assert "ADVERTENCIA HF-119: grupoSisben" in capsys.readouterr().err
    docs = (SKILL / "references/runbook-ejecucion.md").read_text(encoding="utf-8") + \
        (SKILL / "assets/checklist-entrega.md").read_text(encoding="utf-8")
    assert docs.count("HF-119") >= 2 and "conserva la entrada existente" in docs


def test_hf120_runbook_sigue_la_ruta_del_fragmento():
    runbook = (SKILL / "references/runbook-ejecucion.md").read_text(encoding="utf-8")
    assert "a `lookupHome/sisben/`." not in runbook
    assert "La ruta del CSV la manda el fragmento (HF-120)" in runbook and "SparkOxygenLookup.scala:32-38" in runbook
    frag = (GENERATED / "fragmentos/oxygen-lookup-inner.sisben.conf").read_text(encoding="utf-8")
    assert '"/sisben/202_SISBEN_PROCESS_ID_TYPE_HO.csv"' in frag   # el ejemplo: archivo con carpeta sisben/


def test_hf121_enie_descompuesta_se_conserva():
    descompuesta = "Pruebañez"
    assert unicodedata.normalize("NFC", descompuesta) == "Pruebañez" and descompuesta != "Pruebañez"
    assert ref.nombre(descompuesta, conservar_enie=True) == ("PRUEBAÑEZ", None)
    assert ref.nombre(descompuesta, conservar_enie=False) == ("PRUEBANEZ", None)
    plantilla = (TEMPLATES / "Transformations.scala.tpl").read_text(encoding="utf-8")
    assert "Normalizer.normalize(s0, Normalizer.Form.NFC)" in plantilla
    spec_scala = next(GENERATED.rglob("TransformacionesSpec.scala")).read_text(encoding="utf-8")
    assert "HF-121" in spec_scala and '"\\u0303"' in spec_scala
