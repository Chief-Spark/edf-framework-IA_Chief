"""Regresión de 1.9.23: HF-122 (aviso HF-119 en el MANIFEST), HF-123 («no duplicar» y HF-54 en el runbook) y la parte
de Curation de HF-134 (GDD compartido). Datos sintéticos."""
from __future__ import annotations

import json

import render_templates as rt
from conftest import GENERATED, SKILL, SPEC, TEMPLATES


def test_hf122_aviso_hf119_en_el_manifest(rendered, tmp_path):
    _, manifest = rendered
    assert any(a.startswith("ADVERTENCIA HF-119") for a in manifest["advertencias"])
    assert any(a.startswith("ADVERTENCIA HF-119") for a in json.loads((GENERATED / "MANIFEST.json").read_text(
        encoding="utf-8"))["advertencias"])
    compartido = tmp_path / "dd.txt"
    compartido.write_text("grupoSisben\n", encoding="utf-8")
    assert rt.main(["--spec", str(SPEC), "--out", str(tmp_path / "out"), "--dictionary-compartido", str(compartido)]) == 0
    m = json.loads((tmp_path / "out" / "MANIFEST.json").read_text(encoding="utf-8"))
    hf119 = [a for a in m["advertencias"] if a.startswith("ADVERTENCIA HF-119")]
    assert len(hf119) == 1 and "grupoSisben" in hf119[0] and "currentPartyType" not in hf119[0]
    skill = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    seccion3 = skill[skill.index("### 3. Generar"):skill.index("### 4. Verificar")]
    assert "HF-119" in seccion3 and "--dictionary-compartido" in seccion3 and "HF-122" in seccion3


def test_hf123_fragmento_dice_no_duplicar_y_runbook_remite_a_hf54():
    tpl = (TEMPLATES / "domain-dictionary.json.tpl").read_text(encoding="utf-8")
    assert "NO DUPLICAR (HF-119, HF-123)" in tpl
    frag = next((GENERATED / "fragmentos").glob("colombia-domain-dictionary-inner.*.json")).read_text(encoding="utf-8")
    assert "NO DUPLICAR" in frag
    runbook = (SKILL / "references/runbook-ejecucion.md").read_text(encoding="utf-8")
    paso3 = runbook[runbook.index("3. Fusionar `oxygen-lookup-inner"):runbook.index("4. Agregar las entradas")]
    assert "HF-54" in paso3 and "No dupliques la tabla" in paso3


def test_hf134_curation_fija_quien_integra_el_gdd():
    skill = " ".join((SKILL / "SKILL.md").read_text(encoding="utf-8").split())
    assert "**GDD compartido de Colombia: qué se integra y quién (HF-134).**" in skill
    assert "gana la de Synthesis" in skill and "ingeniero del fork" in skill
