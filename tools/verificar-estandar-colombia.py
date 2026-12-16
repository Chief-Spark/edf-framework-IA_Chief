#!/usr/bin/env python3
"""Compuerta previa a QA: verifica que el código de una fuente siga el estándar de Colombia (HF-177, framework 1.11.0).

Nace de la certificación de QA de SISBEN IV en Experian: los hallazgos (códigos quemados, códigos fuera del catálogo
199, constantes declaradas fuera de <Fuente>Constants.scala, severidad fija en el código) se podían ver en desarrollo o
en el Docker local, sin llegar a QA. Esta herramienta solo LEE archivos y reporta; no modifica nada.

Reglas (las E bloquean, las A son avisos):
  E1  literal de código de error en el código Scala (p. ej. "SISBEN_ERR_003", "RSHVB00607", "SBENVBMINOR"): los códigos
      se arman con el prefijo de <Fuente>Constants y FieldError.E_nn, y se registran en el 199
  E2  severidad escrita en el código: ObjectError(..., "1"/"2"/"3", ...) — la severidad sale del 199 (addErrorSeverity)
  E3  el processor de la fuente no resuelve los códigos contra el 199 (no usa ErrorSeverityUtil / addErrorSeverity)
  E4  falta <Algo>Constants.scala en la carpeta de la fuente
  E5  constante declarada fuera de *Constants.scala: `val NOMBRE = "literal"` / número / Set(...) / Seq(...) a nivel
      de objeto en config/, processor/, validator/, field/, metrics/ (las vals locales de un método no cuentan)
  E6  (con --plan y --catalogo-199) un código del plan de códigos no está en el 199 (catálogo real + filas nuevas)
  A1  no hay carpeta field/ con un validador por campo
  A2  el código importa la Capa A genérica (source.common.FieldSpec / FieldValidators / SourceSpec)
  A3  código completo dentro de <Fuente>Constants.scala (se tolera, como RSHVB00607 en RSHConstants)

Uso:
    python tools/verificar-estandar-colombia.py --fuente <carpeta del paquete de la fuente> [--fuente <otra>] \\
        [--plan docs/plan-codigos-<fuente>.csv] [--catalogo-199 <199 real>] [--catalogo-199 <filas nuevas>] \\
        [--salida informe.md]
Salida: 0 sin errores; 1 hay errores (E*); 2 error de uso.
"""
from __future__ import annotations

import argparse
import csv
import io
import re
import sys
from pathlib import Path

CODIGO_LITERAL = re.compile(
    r'"((?:[A-Z][A-Z0-9]{1,7}?(?:\d{3})?(?:FN|VH|VB|VF|FA|CC)(?:\d{4,7}|[A-Z]{3,}))|(?:[A-Z][A-Z0-9]*_(?:ERR|INC|ACC)_\d{2,4}))"')
SEVERIDAD_FIJA = re.compile(r'ObjectError\s*\(([^()]*?),\s*"([123])"\s*[,)]')
CONSTANTE_FUERA = re.compile(
    r'^(?P<sangria>\s*)(?:private\s+|protected\s+|final\s+|override\s+|lazy\s+)*val\s+(?P<nombre>\w+)\s*(?::\s*[\w\[\], ]+)?\s*=\s*'
    r'(?P<valor>"[^"]*"|-?\d+(?:\.\d+)?[LDF]?\b|Set\(|Seq\(|List\(|Map\()')
CAPA_A = re.compile(r"source\.common\.(?:_|\{[^}]*\b(?:FieldSpec|FieldValidators|SourceSpec|RecordValidator)\b|FieldSpec|SourceSpec|RecordValidator)")
CARPETAS_SIN_CONSTANTES = ("config", "processor", "validator", "field", "metrics", "header")


def hallazgos_fuente(carpeta: Path) -> list[dict]:
    h: list[dict] = []
    scala = sorted(carpeta.rglob("*.scala"))
    if not scala:
        return [{"regla": "E4", "archivo": str(carpeta), "linea": 0, "detalle": "la carpeta no tiene archivos .scala"}]
    if not any(p.name.endswith("Constants.scala") for p in scala):
        h.append({"regla": "E4", "archivo": str(carpeta), "linea": 0,
                  "detalle": "no hay <Fuente>Constants.scala en la carpeta de la fuente"})
    if not (carpeta / "field").is_dir():
        h.append({"regla": "A1", "archivo": str(carpeta), "linea": 0,
                  "detalle": "no hay carpeta field/ con un validador por campo"})
    procesadores = [p for p in scala if "processor" in p.parts]
    for p in procesadores:
        texto = p.read_text(encoding="utf-8", errors="replace")
        if "ValidationProcessor" in texto and "addErrorSeverity" not in texto:
            h.append({"regla": "E3", "archivo": str(p), "linea": 0,
                      "detalle": "el processor no resuelve severidad y descripción en el 199 (addErrorSeverity)"})
    for p in scala:
        es_constantes = p.name.endswith("Constants.scala")
        rel_partes = p.relative_to(carpeta).parts
        en_carpeta_logica = len(rel_partes) > 1 and rel_partes[0] in CARPETAS_SIN_CONSTANTES
        prof_objeto = None
        for n, linea in enumerate(p.read_text(encoding="utf-8", errors="replace").splitlines(), start=1):
            limpia = linea.split("//")[0]
            for m in CODIGO_LITERAL.finditer(limpia):
                if es_constantes:   # en el archivo de constantes se tolera (RSH lo hace), pero se avisa
                    h.append({"regla": "A3", "archivo": str(p), "linea": n,
                              "detalle": f"código completo en el archivo de constantes: {m.group(1)} (mejor prefijo + consecutivo)"})
                else:
                    h.append({"regla": "E1", "archivo": str(p), "linea": n,
                              "detalle": f"código de error escrito en el código: {m.group(1)}"})
            m = SEVERIDAD_FIJA.search(limpia)
            if m and "OxygenDuplicate" not in limpia:
                h.append({"regla": "E2", "archivo": str(p), "linea": n,
                          "detalle": f"severidad \"{m.group(2)}\" escrita en ObjectError"})
            if CAPA_A.search(limpia):
                h.append({"regla": "A2", "archivo": str(p), "linea": n,
                          "detalle": "usa la Capa A genérica (source.common) en lugar de validadores por campo"})
            if re.match(r"^\s*(?:final\s+|case\s+)?(?:object|class)\s", limpia) and prof_objeto is None:
                prof_objeto = len(limpia) - len(limpia.lstrip())
            c = CONSTANTE_FUERA.match(limpia)
            if c and not es_constantes and prof_objeto is not None:
                sangria = len(c.group("sangria"))
                if sangria == prof_objeto + 2 and (en_carpeta_logica or len(rel_partes) == 1):
                    h.append({"regla": "E5", "archivo": str(p), "linea": n,
                              "detalle": f"constante {c.group('nombre')} declarada fuera de <Fuente>Constants.scala"})
    return h


def codigos_199(rutas: list[Path]) -> set[str]:
    codigos: set[str] = set()
    for ruta in rutas:
        filas = list(csv.reader(io.StringIO(ruta.read_text(encoding="utf-8-sig")), delimiter=";"))
        if not filas or "code/text" not in filas[0]:
            raise ValueError(f"{ruta}: no tiene la columna code/text del 199")
        i = filas[0].index("code/text")
        codigos.update(f[i].strip() for f in filas[1:] if len(f) > i and f[i].strip())
    return codigos


def hallazgos_plan(plan: Path, catalogos: list[Path]) -> list[dict]:
    registrados = codigos_199(catalogos)
    filas = list(csv.DictReader(io.StringIO(plan.read_text(encoding="utf-8-sig")), delimiter=";"))
    return [{"regla": "E6", "archivo": str(plan), "linea": i + 2,
             "detalle": f"{f['codigo']} no está en el 199 (ni en las filas nuevas)"}
            for i, f in enumerate(filas) if f["codigo"] not in registrados]


def informe(h: list[dict], fuentes: list[Path]) -> str:
    errores = [x for x in h if x["regla"].startswith("E")]
    avisos = [x for x in h if x["regla"].startswith("A")]
    lineas = ["# Verificación del estándar de Colombia (compuerta previa a QA, HF-177)", "",
              "Fuentes: " + ", ".join(f"`{f}`" for f in fuentes), "",
              f"Resultado: **{'NO PASA' if errores else 'PASA'}** ({len(errores)} errores, {len(avisos)} avisos).", ""]
    if h:
        lineas += ["| Regla | Archivo | Línea | Detalle |", "|---|---|--:|---|"]
        lineas += [f"| {x['regla']} | `{x['archivo']}` | {x['linea'] or ''} | {x['detalle']} |" for x in h]
    return "\n".join(lineas) + "\n"


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description="Compuerta previa a QA: estándar de Colombia (HF-177).")
    ap.add_argument("--fuente", action="append", type=Path, required=True, help="carpeta del paquete de la fuente")
    ap.add_argument("--plan", type=Path, help="docs/plan-codigos-<fuente>.csv del generador")
    ap.add_argument("--catalogo-199", action="append", type=Path, default=[], help="199 real y/o filas nuevas")
    ap.add_argument("--salida", type=Path, help="escribe el informe en Markdown")
    args = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, OSError):
            pass
    try:
        h: list[dict] = []
        for f in args.fuente:
            if not f.is_dir():
                print(f"ERROR: {f} no es una carpeta", file=sys.stderr)
                return 2
            h += hallazgos_fuente(f)
        if args.plan:
            if not args.catalogo_199:
                print("ERROR: --plan necesita --catalogo-199", file=sys.stderr)
                return 2
            h += hallazgos_plan(args.plan, args.catalogo_199)
    except (OSError, ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    texto = informe(h, args.fuente)
    if args.salida:
        args.salida.write_text(texto, encoding="utf-8")
    print(texto)
    return 1 if any(x["regla"].startswith("E") for x in h) else 0


if __name__ == "__main__":
    sys.exit(main())
