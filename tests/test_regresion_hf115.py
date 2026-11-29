"""Regresión de HF-115 (1.9.22, INT-030 de la corrida SISBEN v2): la plantilla del contrato Curation → Pinning usa la
columna de steering 11 §4 y pide comprobar omitir_si_nulas."""
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent
TPL = RAIZ / ".kiro/skills/edf-analisis/assets/templates/contrato-curation-pinning.md.tpl"
ST11 = RAIZ / ".kiro/steering/11-contrato-curation-pinning.md"


def test_hf115_columna_igual_a_steering_11_y_casilla_de_omitir_si_nulas():
    tpl = TPL.read_text(encoding="utf-8")
    columna = "¿Puede faltar? (nunca `null`, §3)"
    assert columna in tpl and "¿Puede ser `null`?" not in tpl
    assert columna in ST11.read_text(encoding="utf-8")
    casilla = next(l for l in tpl.splitlines() if "omitir_si_nulas" in l)
    assert casilla.startswith("- [ ]") and "HF-115" in casilla and "standardizedId*" in casilla
