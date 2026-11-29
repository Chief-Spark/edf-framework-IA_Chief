#!/usr/bin/env python3
"""Generador de edf-statecalc en modo Colombia (HF-149): ART-071 y ART-072 desde yaml-skill-statecalc.yaml.

Uso (desde la raíz del framework):
    python3 .kiro/skills/edf-statecalc/scripts/render_statecalc_colombia.py --insumo <yaml-skill-statecalc.yaml> \
        --out <propuestas/statecalc>

Escribe (nombres fijos, SKILL.md «Modo Colombia»):
  - statecalc-foundation-local.json   ART-071: entradas fields[] de la ingesta, con las claves y el orden de la entrada
                                      de assets/foundation-fields.json.template (name, dataType, defaultValue, aliases,
                                      nullable); dataType STRING se omite (default). Solo DERIVED: nunca type ni value.
  - statecalc-calculation-local.json  ART-072: la sección de valor_resultante, con las claves y el orden de la Opción A
                                      de assets/calculation-section.json.template (name, description, type, select,
                                      groupBy opcional, plugin, enabled, transient). groupBy vacío se omite (HF-148).
  - generacion.json                   procedencia (AUD-S-10): script y sha256, framework (VERSION), insumo y sha256, y
                                      el sha256 de cada archivo. Los JSON del motor no admiten comentarios.
Antes de escribir, verifica la salida con tools/verificar-artefactos-etapa.py statecalc --modo colombia (con las
decisiones del PO del insumo). Determinista. Salida: 0 OK; 1 si el insumo o la salida no pasan; 2 si falta un archivo.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
RAIZ = SKILL.parent.parent.parent
TPL_FOUNDATION = SKILL / "assets" / "foundation-fields.json.template"
TPL_CALCULATION = SKILL / "assets" / "calculation-section.json.template"
VERIFICADOR = RAIZ / "tools" / "verificar-artefactos-etapa.py"
CLAVE_ENTRADA = re.compile(r'^\s{6}(?://\s*)?"(\w+)"\s*:')
INYECTADOS = {"dataSource", "subscriber", "subscriberRelation", "asOfPeriod", "pin", "parentEventIds"}


class ErrorUso(Exception):
    pass


def sha256(datos: bytes) -> str:
    return hashlib.sha256(datos).hexdigest()


def claves_de_bloque(texto: str, desde: str, hasta: str | None) -> list[str]:
    """Claves de la entrada de la plantilla (activas o comentadas, sangría de 6), en su orden, entre dos marcas."""
    lineas = texto.splitlines()
    ini = next(i for i, l in enumerate(lineas) if desde in l)
    fin = next((i for i, l in enumerate(lineas) if i > ini and hasta and hasta in l), len(lineas))
    out = []
    for l in lineas[ini:fin]:
        m = CLAVE_ENTRADA.match(l)
        if m and m.group(1) not in out:
            out.append(m.group(1))
    return out


def campo_foundation(c: dict, orden: list[str]) -> dict:
    if c.get("type") not in (None, "DERIVED") or c.get("value") not in (None, ""):
        raise ValueError(f"campo {c.get('name')!r}: solo DERIVED, sin type ni value (HF-88)")
    if c.get("name") in INYECTADOS:
        raise ValueError(f"campo {c['name']!r}: lo inyecta el motor, no se declara")
    f = {}
    for k in orden:
        v = c.get(k)
        if k == "dataType":
            v = str(v or "STRING").upper()
            if v == "STRING":
                continue
        elif k == "defaultValue":
            if v is None:
                continue
            v = str(v)
        elif k in ("aliases",):
            if not v:
                continue
            v = list(v)
        elif v is None:
            continue
        f[k] = v
    if "name" not in f:
        raise ValueError(f"campo sin name: {c}")
    return f


def seccion(v: dict, orden: list[str]) -> dict:
    if "where" in v or str(v.get("type") or "").upper() != "MOST_RECENT_VALUE":
        raise ValueError("valor_resultante: solo MOST_RECENT_VALUE sin where (HF-88)")
    s = {}
    for k in orden:
        if k not in v or v[k] is None:
            continue
        if k == "groupBy" and not v[k]:
            continue  # HF-148: sin groupBy la sección es un objeto (CalculationStateCalculator.scala:116)
        if k == "select":
            s[k] = list(v[k])
        elif k == "plugin":
            s[k] = {"recentBy": v[k]["recentBy"]}
        elif k in ("enabled", "transient"):
            s[k] = bool(v[k])
        else:
            s[k] = v[k]
    return s


def volcar(dominio: str, clave: str, items: list[dict]) -> str:
    if clave == "fields":
        cuerpo = ",\n".join("    " + json.dumps(i, ensure_ascii=False) for i in items)
    else:
        cuerpo = ",\n".join("    " + json.dumps(i, ensure_ascii=False, indent=2).replace("\n", "\n    ") for i in items)
    return '{\n  "domain": %s,\n  "%s": [\n%s\n  ]\n}\n' % (json.dumps(dominio, ensure_ascii=False), clave, cuerpo)


def _verificador():
    spec = importlib.util.spec_from_file_location("verificar_artefactos_etapa_sc", VERIFICADOR)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def generar(insumo_ruta: Path) -> dict[str, str]:
    try:
        import yaml
    except ImportError as exc:  # pragma: no cover
        raise ErrorUso("falta PyYAML: pip install pyyaml") from exc
    for ruta in (insumo_ruta, TPL_FOUNDATION, TPL_CALCULATION, VERIFICADOR):
        if not ruta.is_file():
            raise ErrorUso(f"falta {ruta}")
    crudo = insumo_ruta.read_bytes()
    y = yaml.safe_load(crudo.decode("utf-8")) or {}
    if (y.get("modo_colombia") or {}).get("aplica") is not True:
        raise ValueError("insumo: modo_colombia.aplica no es true; este generador solo cubre el modo Colombia")
    dominio = y["documento"]["ingesta"]
    tpl_f = TPL_FOUNDATION.read_text(encoding="utf-8")
    tpl_c = TPL_CALCULATION.read_text(encoding="utf-8")
    orden_f = claves_de_bloque(tpl_f, '"fields": [', None)
    orden_c = claves_de_bloque(tpl_c, "Opción A", "Opción B")
    if orden_f[:1] != ["name"] or not {"type", "select", "plugin"} <= set(orden_c):
        raise ValueError(f"las plantillas cambiaron de forma: {orden_f} / {orden_c}")
    campos = [campo_foundation(c, orden_f) for c in
              y["instruccion_generacion_foundation"]["contenido_a_escribir"]["campos_a_generar"] or []]
    nivel_a = {m.get("nombre_en_foundation") for m in (y.get("mapeo_campos") or {}).get("campos") or []
               if str(m.get("nivel_confianza")) == "A"}
    fuera = sorted({f["name"] for f in campos} - nivel_a)
    if fuera:
        raise ValueError(f"campos sin cadena de mapeo de nivel A en mapeo_campos: {fuera}")
    sec = seccion(y["instruccion_generacion_calculation"]["contenido_a_escribir"]["valor_resultante"], orden_c)
    foundation = volcar(dominio, "fields", campos)
    calculation = volcar(dominio, "calculations", [sec])
    va = _verificador()
    decisiones = va.decisiones_separacion(y)
    hallazgos, _ = va.verificar_statecalc(json.loads(calculation), json.loads(foundation), modo="colombia",
                                          decisiones=decisiones)
    if hallazgos:
        raise ValueError("la salida no pasa tools/verificar-artefactos-etapa.py statecalc --modo colombia:\n  - "
                         + "\n  - ".join(hallazgos))
    salidas = {"statecalc-foundation-local.json": foundation, "statecalc-calculation-local.json": calculation}
    procedencia = {
        "generador": "edf-statecalc/scripts/render_statecalc_colombia.py",
        "generador_sha256": sha256(Path(__file__).read_bytes()),
        "framework": (RAIZ / "VERSION").read_text(encoding="utf-8").strip(),
        "insumo": insumo_ruta.name, "insumo_sha256": sha256(crudo),
        "plantillas": [TPL_FOUNDATION.name, TPL_CALCULATION.name],
        "archivos": [{"archivo": k, "sha256": sha256(v.encode("utf-8"))} for k, v in salidas.items()],
    }
    salidas["generacion.json"] = json.dumps(procedencia, ensure_ascii=False, indent=2) + "\n"
    return salidas


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--insumo", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    args = ap.parse_args(argv)
    try:
        salidas = generar(args.insumo)
    except ErrorUso as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except (ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    args.out.mkdir(parents=True, exist_ok=True)
    for nombre, texto in salidas.items():
        (args.out / nombre).write_text(texto, encoding="utf-8", newline="\n")
    print(f"OK: {', '.join(salidas)} en {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
