#!/usr/bin/env python3
"""Llena las plantillas de edf-synthesis (modo Colombia) desde yaml-skill-synthesis.yaml. Determinista."""
import hashlib
import json
import pathlib
import sys

import yaml

insumo_p, plantilla_conf_p, out_dir = map(pathlib.Path, sys.argv[1:4])
raw = insumo_p.read_bytes()
sha = hashlib.sha256(raw).hexdigest()
ins = yaml.safe_load(raw.decode("utf-8"))
assert ins["modo_colombia"]["aplica"] is True
assert ins["carga"]["tipo_carga"] == "delta"
ingesta = ins["documento"]["ingesta"]
version = ins["documento"]["version"]

# ART-061: GDD v2, LFP = sin clave handler (HF-78)
campos = ins["instruccion_generacion_gdd"]["contenido_a_escribir"]["campos_a_generar"]
fields = []
for c in campos:
    h = c.get("handler")
    e = {"name": c["name"], "description": c["description"]}
    if h is not None:
        assert h in ("EUC", "LAP"), h
        e["handler"] = h
    fields.append(e)
gdd = {"domain": ingesta, "version": 2, "fields": fields}
lineas = [json.dumps(f, ensure_ascii=False) for f in fields]
texto_gdd = ('{\n  "domain": ' + json.dumps(ingesta) + ',\n  "version": 2,\n  "fields": [\n    '
             + ",\n    ".join(lineas) + "\n  ]\n}\n")
assert json.loads(texto_gdd) == gdd

# ART-062: solo la sección «Modo Colombia» de la plantilla, todo comentario
tpl = plantilla_conf_p.read_text(encoding="utf-8").splitlines()
ini = next(i for i, l in enumerate(tpl) if "VERIFICAR oxygen.stage.consistencyCheck.paths.dictionaryFile" in l)
fin = next(i for i, l in enumerate(tpl) if "Fuera de modo Colombia" in l)
verificar = [l for l in tpl[ini:fin] if l.strip() != "#" or True]
while verificar and verificar[-1].strip() == "#":
    verificar.pop()
cab = f"""# ─────────────────────────────────────────────────────────────────────────
# ART-062 · Bloque HOCON de Synthesis/Consistency para {ingesta} — MODO COLOMBIA
# Lista de verificación: SOLO COMENTARIOS, ninguna clave activa (HF-68).
# ─────────────────────────────────────────────────────────────────────────
#
# Generado por edf-synthesis (framework EDF 1.9.23) desde
# assets/consistency-application-block.conf.template, sección «Modo Colombia»,
# con el insumo aprobado insumos/yaml-skill-synthesis.yaml (ART-060 v{version},
# APR-024, sha256 {sha[:16]}…). Propuesta para revisión humana (Z1).
#
# NOTA DE NOMBRE REAL: la clave del motor es oxygen.stage.consistencyCheck, no
# oxygen.stage.synthesis (references/convenciones-oxygen-synthesis.md §1).
#
# La configuración de Synthesis de Colombia es COMPARTIDA: una corrida lee la
# última carpeta *-pin-hc de pinnedDir (SynthesisIOUtils.scala:146-171), UN solo
# GDD (domainDictionaryFile.head), UN diccionario de consistencia
# (dictionaryFile(0)) y UN customRulesFile.head (SparkConsistencyChecker.scala:
# 241-245), y procesa todo el HC de Colombia. Por eso {ingesta} no escribe ninguna
# clave de oxygen.stage.consistencyCheck (tampoco eventTypeList, dateType,
# checkFileTagEnabled, paths.*, customRulesFile ni shouldFilterDeletedEvents).
# La pieza que aporta la ingesta son sus {len(fields)} entradas del GDD (ART-061,
# propuestas/synthesis/domaindictionary.json, todas LFP: sin clave handler).
# Si {ingesta} necesitara otro valor en una clave compartida, es un bloqueo N3
# que se reporta, no una clave que se escribe.
#
# Carga de la ingesta: tipo_carga = {ins['carga']['tipo_carga']} (insumo carga.tipo_carga). Con delta,
# shouldFilterDeletedEvents debe valer false en el conf compartido (HF-91).
#
# Verificación:
#   python3 tools/verificar-artefactos-etapa.py synthesis --modo colombia \\
#     --gdd domaindictionary.json --hocon consistency-application-block.{ingesta}.conf \\
#     --insumo insumos/yaml-skill-synthesis.yaml
#
# ── Lista VERIFICAR (valor vigente que el equipo confirma en el conf compartido) ──
#
"""
pie = """#
# ── Pendientes [PM] del insumo (no bloquean la generación) ──
#   gdd-nombres-existentes: los 34 name contra el GDD compartido del fork
#     (HF-119, HF-134; verificar-artefactos-etapa.py synthesis --dictionary-compartido).
#   reglas-compartidas: CONS-*, custom y processor de migración no cambian la
#     síntesis de la ingesta (AUD-S-02); si alguna aplica, N3.
#   pinnedDir: la corrida lee la salida *-pin-hc del job compartido que incluye
#     a la ingesta (SynthesisIOUtils.scala:146-171).
#   RG-010: subscriberBlockStatus = NO_BLOQUEADO frente a bloqueos de QP.
"""
texto_conf = cab + "\n".join(verificar) + "\n" + pie
out_dir.mkdir(parents=True, exist_ok=True)
(out_dir / "domaindictionary.json").write_text(texto_gdd, encoding="utf-8")
(out_dir / f"consistency-application-block.{ingesta}.conf").write_text(texto_conf, encoding="utf-8")
print(f"insumo sha256 {sha}; {len(fields)} fields")
