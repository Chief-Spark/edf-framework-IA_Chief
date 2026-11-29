#!/usr/bin/env python3
"""Llena las plantillas de edf-statecalc (modo Colombia) desde yaml-skill-statecalc.yaml. Determinista.
Uso: gen_statecalc.py <skill_dir> <insumo.yaml> <out_dir>"""
import json, re, sys
from pathlib import Path
import yaml

skill, insumo, out = Path(sys.argv[1]), Path(sys.argv[2]), Path(sys.argv[3])
y = yaml.safe_load(insumo.read_text(encoding="utf-8"))
assert (y.get("modo_colombia") or {}).get("aplica") is True, "insumo no declara modo Colombia"
dominio = y["documento"]["ingesta"]

def plantilla(nombre):
    txt = (skill / "assets" / nombre).read_text(encoding="utf-8")
    assert "{{DOMINIO_NOMBRE}}" in txt
    return txt

# --- Foundation (foundation-fields.json.template) ---
plantilla("foundation-fields.json.template")
PROHIBIDOS = {"dataSource", "subscriber", "subscriberRelation", "asOfPeriod", "pin", "parentEventIds"}
campos = []
for c in y["instruccion_generacion_foundation"]["contenido_a_escribir"]["campos_a_generar"]:
    assert c["name"] not in PROHIBIDOS
    f = {"name": c["name"]}                         # DERIVED implícito: sin "type" ni "value" (HF-88)
    dt = str(c.get("dataType") or "STRING").upper()
    if dt != "STRING":
        f["dataType"] = dt
    if "defaultValue" in c:
        f["defaultValue"] = str(c["defaultValue"])
    if c.get("aliases"):
        f["aliases"] = list(c["aliases"])
    campos.append(f)
# nivel A: todo name debe salir de mapeo_campos nivel A
nivel_a = {m["nombre_en_foundation"] for m in y["mapeo_campos"]["campos"] if m["nivel_confianza"] == "A"}
assert {f["name"] for f in campos} <= nivel_a

# --- Calculation (calculation-section.json.template) ---
plantilla("calculation-section.json.template")
v = y["instruccion_generacion_calculation"]["contenido_a_escribir"]["valor_resultante"]
assert v["type"] == "MOST_RECENT_VALUE" and "where" not in v
sec = {"name": v["name"]}
if v.get("description"):
    sec["description"] = v["description"]
sec["type"] = "MOST_RECENT_VALUE"
sec["select"] = list(v["select"])
if v.get("groupBy"):                                 # groupBy [] = sin groupBy (withoutGrouping, CalculationStateCalculator.scala:116)
    sec["groupBy"] = list(v["groupBy"])
sec["plugin"] = {"recentBy": v["plugin"]["recentBy"]}
sec["enabled"] = bool(v.get("enabled", True))
sec["transient"] = bool(v.get("transient", False))

def dump(raiz, clave, items):
    lineas = ",\n".join("    " + json.dumps(i, ensure_ascii=False) for i in items) if clave == "fields" else \
             ",\n".join("    " + json.dumps(i, ensure_ascii=False, indent=2).replace("\n", "\n    ") for i in items)
    return '{\n  "domain": %s,\n  "%s": [\n%s\n  ]\n}\n' % (json.dumps(raiz, ensure_ascii=False), clave, lineas)

out.mkdir(parents=True, exist_ok=True)
(out / "statecalc-foundation-local.json").write_text(dump(dominio, "fields", campos), encoding="utf-8")
(out / "statecalc-calculation-local.json").write_text(dump(dominio, "calculations", [sec]), encoding="utf-8")
for n in ("statecalc-foundation-local.json", "statecalc-calculation-local.json"):
    json.loads((out / n).read_text(encoding="utf-8"))
    assert "//" not in (out / n).read_text(encoding="utf-8") and "{{" not in (out / n).read_text(encoding="utf-8")
print("OK", out)
