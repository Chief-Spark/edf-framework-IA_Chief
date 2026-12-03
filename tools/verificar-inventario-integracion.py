#!/usr/bin/env python3
"""Verifica el inventario de la rama de integración de la etapa 0 y su coherencia con los insumos (HF-165, 1.10.0).

Uso:
    python tools/verificar-inventario-integracion.py --expediente <expediente>
    (lee <expediente>/analisis/inventario-rama-integracion.yaml y <expediente>/insumos/)

Reglas:
  - Si algún insumo declara `motor.perfil: colombia-java17` (source-spec de Validation o Curation, yaml-skill de
    Synthesis o State Calculation), el inventario es OBLIGATORIO.
  - El inventario tiene las claves de .kiro/skills/edf-analisis/assets/templates/inventario-rama-integracion.yaml.tpl
    llenas: ramas, implementación existente (con decisión, paquete propio y prefijo), clases base de Validation y
    Curation, catálogos registrados, archivos de configuración por etapa, runtime de las seis etapas y nombres
    compartidos revisados.
  - Los insumos son coherentes con él: motor.paquete / motor.prefijo_clases = paquete_propio / prefijo_clases; cada
    catálogo con tabla_existente está en catalogos_registrados de su etapa y sus índices están entre los registrados;
    con implementacion_existente.decision = convivir, todo insumo con código (Validation, Curation) declara
    motor.paquete.
Salida: 0 bien (o no aplica); 1 hallazgos; 2 error de uso. Requiere PyYAML.
"""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

ETAPAS_RUNTIME = ("validation", "acceptance", "curation", "pinning", "synthesis", "statecalc")
ETAPAS_CONFIG = ("validation", "curation", "synthesis", "statecalc")
INSUMOS = {"validation": "source-spec-validation.yaml", "curation": "source-spec-curation.yaml",
           "synthesis": "yaml-skill-synthesis.yaml", "statecalc": "yaml-skill-statecalc.yaml"}
PERFIL_RAMA = "colombia-java17"


def vacio(v) -> bool:
    return v is None or (isinstance(v, str) and not v.strip()) or (isinstance(v, (list, dict)) and not v)


def forma(inv: dict) -> list[str]:
    """Hallazgos de forma del inventario."""
    out = []
    for k in ("rama_integracion", "rama_trabajo", "fuente_evidencia"):
        if vacio(inv.get(k)):
            out.append(f"falta {k}")
    impl = inv.get("implementacion_existente") or {}
    if not isinstance(impl.get("existe"), bool):
        out.append("implementacion_existente.existe debe ser true o false")
    if impl.get("existe"):
        for k in ("archivos", "decision", "paquete_propio", "prefijo_clases"):
            if vacio(impl.get(k)):
                out.append(f"implementacion_existente.{k}: obligatorio si la fuente ya existe en la rama")
        if impl.get("decision") not in (None, "", "convivir", "reemplazar"):
            out.append("implementacion_existente.decision: convivir | reemplazar")
    bases = inv.get("clases_base") or {}
    for etapa, claves in (("validation", ("processor", "contexto", "evidencia")),
                          ("curation", ("processor", "curated_event", "evidencia"))):
        for k in claves:
            if vacio((bases.get(etapa) or {}).get(k)):
                out.append(f"clases_base.{etapa}.{k} vacío")
    for i, c in enumerate(inv.get("catalogos_registrados") or []):
        for k in ("tabla", "etapa", "archivo_registro", "indices", "evidencia"):
            if vacio((c or {}).get(k)):
                out.append(f"catalogos_registrados[{i}].{k} vacío")
    archivos = inv.get("archivos_configuracion") or {}
    for e in ETAPAS_CONFIG:
        if vacio(archivos.get(e)):
            out.append(f"archivos_configuracion.{e} vacío")
    runtime = inv.get("runtime_por_etapa") or {}
    for e in ETAPAS_RUNTIME:
        r = runtime.get(e) or {}
        if vacio(r.get("java")) or vacio(r.get("spark")) or vacio(r.get("scala")):
            out.append(f"runtime_por_etapa.{e}: java, spark y scala")
    if (inv.get("nombres_compartidos") or {}).get("revisados") is not True:
        out.append("nombres_compartidos.revisados debe ser true (cruce con nombres-comunes-colombia.yaml, HF-164)")
    return out


def coherencia(inv: dict, insumos: dict[str, dict]) -> list[str]:
    out = []
    impl = inv.get("implementacion_existente") or {}
    registrados: dict[tuple[str, str], set[str]] = {}
    for c in inv.get("catalogos_registrados") or []:
        registrados.setdefault((str(c.get("etapa")), str(c.get("tabla"))), set()).update(c.get("indices") or [])
    for etapa, datos in insumos.items():
        motor = datos.get("motor") or {}
        if etapa in ("validation", "curation"):
            if impl.get("existe") and impl.get("decision") == "convivir" and not motor.get("paquete"):
                out.append(f"{INSUMOS[etapa]}: la fuente ya existe en la rama y se decidió convivir; declara "
                           f"motor.paquete ({impl.get('paquete_propio')}) y motor.prefijo_clases")
            for clave, inv_clave in (("paquete", "paquete_propio"), ("prefijo_clases", "prefijo_clases")):
                if motor.get(clave) and impl.get(inv_clave) and motor[clave] != impl[inv_clave]:
                    out.append(f"{INSUMOS[etapa]}: motor.{clave} {motor[clave]!r} distinto del inventario "
                               f"{impl[inv_clave]!r}")
            for cat in datos.get("catalogos") or []:
                existente = cat.get("tabla_existente")
                if not existente:
                    continue
                indices = registrados.get((etapa, cat.get("tabla")))
                if indices is None:
                    out.append(f"{INSUMOS[etapa]}: {cat.get('tabla')} es tabla_existente pero no está en "
                               f"catalogos_registrados de {etapa}")
                    continue
                faltan = sorted(set(existente.get("indices") or []) - indices)
                if faltan:
                    out.append(f"{INSUMOS[etapa]}: {cat.get('tabla')} declara índices {faltan} que el inventario no "
                               "registra")
    return out


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--expediente", type=Path, required=True)
    args = ap.parse_args(argv)
    try:
        import yaml
    except ImportError:
        print("ERROR: falta PyYAML", file=sys.stderr)
        return 2
    exp = args.expediente
    if not exp.is_dir():
        print(f"ERROR: no existe {exp}", file=sys.stderr)
        return 2
    insumos = {}
    for etapa, nombre in INSUMOS.items():
        ruta = exp / "insumos" / nombre
        if ruta.is_file():
            insumos[etapa] = yaml.safe_load(ruta.read_text(encoding="utf-8")) or {}
    con_perfil = [INSUMOS[e] for e, d in insumos.items() if (d.get("motor") or {}).get("perfil") == PERFIL_RAMA]
    ruta_inv = exp / "analisis" / "inventario-rama-integracion.yaml"
    if not ruta_inv.is_file():
        if con_perfil:
            print(f"X INVENTARIO  falta {ruta_inv}: {', '.join(con_perfil)} declaran motor.perfil {PERFIL_RAMA}; el "
                  "inventario de la rama de integración es obligatorio antes de emitir insumos (HF-165)")
            return 1
        print("Sin inventario y sin insumos con perfil de rama: no aplica (HF-165).")
        return 0
    inv = (yaml.safe_load(ruta_inv.read_text(encoding="utf-8")) or {}).get("inventario_rama_integracion")
    if not isinstance(inv, dict):
        print(f"X INVENTARIO  {ruta_inv}: falta la raíz inventario_rama_integracion")
        return 1
    hallazgos = [f"X FORMA  {h}" for h in forma(inv)] + [f"X COHERENCIA  {h}" for h in coherencia(inv, insumos)]
    for h in hallazgos:
        print(f"  {h}")
    if hallazgos:
        print(f"RESULTADO: inventario de la rama con {len(hallazgos)} hallazgo(s) (HF-165).")
        return 1
    print(f"RESULTADO: inventario de la rama OK ({len(insumos)} insumo(s) cruzados; HF-165).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
