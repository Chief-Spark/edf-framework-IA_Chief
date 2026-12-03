#!/usr/bin/env python3
"""Generador de edf-synthesis en modo Colombia (HF-146): ART-061 y ART-062 desde yaml-skill-synthesis.yaml.

Uso (desde la raíz del framework):
    python3 .kiro/skills/edf-synthesis/scripts/render_synthesis_colombia.py --insumo <yaml-skill-synthesis.yaml> \
        --out <propuestas/synthesis>

Escribe (nombres fijos, SKILL.md «Modo Colombia»):
  - domaindictionary.json                       ART-061: entradas del GDD de la ingesta ("version": 1, la de la
                                                plantilla; HF-154), con la forma de la plantilla
                                                assets/domaindictionary.json.template: exactamente name, fieldType y
                                                handler, en ese orden, sin description (HF-154, AJ-003). El handler va
                                                siempre explícito (EUC, LAP o LFP; nunca null, HF-78) y fieldType es
                                                uno de los tipos del motor; si falta o no es válido, error.
  - consistency-application-block.<ingesta>.conf ART-062: solo comentarios; cabecera con el script y su sha256
                                                (AUD-S-10), la lista VERIFICAR copiada de la sección «Modo Colombia» de
                                                assets/consistency-application-block.conf.template y los pendientes de
                                                configuración del insumo.
  - generacion.json                             procedencia: script y sha256, framework (VERSION), insumo y sha256, y
                                                el sha256 de cada archivo generado. Los JSON del motor no admiten
                                                comentarios: la procedencia va aquí.
HF-163 (1.10.0): con `motor.perfil: colombia-java17` en el insumo, `domain` = motor.gdd_destino.domain (el del GDD que lee
el ambiente, p. ej. creditBureau; no la ingesta) y se escribe entrega.json (inserción TEXTUAL de las entradas en
motor.gdd_destino.archivo, que aplica tools/entrega_docker_colombia.py). Con --gdd-destino <GDD real>, una entrada cuyo
name ya existe ahí con el mismo fieldType y handler (ausente = LFP) se omite (generacion.json omitidos_por_existir); con
otro fieldType o handler, o un name que solo difiere en mayúsculas, error. Las listas van como Complex (convención de
Colombia; el insumo lo declara en fieldType). Sin `motor` la salida no cambia.
Antes de escribir, verifica la salida con tools/verificar-artefactos-etapa.py (GDD y bloque en modo Colombia, y el
borrado de HF-91 con carga.tipo_carga). Determinista: mismo insumo y mismo script dan los mismos bytes.
Salida: 0 OK; 1 si el insumo o la salida no pasan; 2 si falta un archivo o PyYAML.
"""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import re
import sys
import textwrap
from pathlib import Path

SKILL = Path(__file__).resolve().parent.parent
RAIZ = SKILL.parent.parent.parent
TPL_GDD = SKILL / "assets" / "domaindictionary.json.template"
TPL_BLOQUE = SKILL / "assets" / "consistency-application-block.conf.template"
VERIFICADOR = RAIZ / "tools" / "verificar-artefactos-etapa.py"
ANCHO = 78
MARCA_FIN = "# ── Fuera de modo Colombia"
# HF-154 (AJ-003): forma exacta de la entrada del GDD, la del diccionario del motor del equipo.
CLAVES_ENTRADA = ("name", "fieldType", "handler")
# Esa forma es la de DictionaryFieldV1 (DomainDictionaryV1.java:44-51); el lector se elige por version
# (DomainDictionaryInternal.scala:90-96) y DictionaryFieldV2 no tiene fieldType: el GDD va con version 1.
VERSION_GDD = 1
# Claves de campos_a_generar que son trazabilidad del insumo y no pasan al GDD (HF-135; cita del tipo, HF-154).
CLAVES_INSUMO_NO_GDD = {"decision_ref", "fuente"}


class ErrorUso(Exception):
    pass


def sha256(datos: bytes) -> str:
    return hashlib.sha256(datos).hexdigest()


def _verificador():
    spec = importlib.util.spec_from_file_location("verificar_artefactos_etapa_syn", VERIFICADOR)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def esqueleto_gdd(texto: str) -> tuple[list[str], list[str], int]:
    """(claves de primer nivel, claves de la entrada de fields[], version) de la plantilla del GDD, sin sus comentarios."""
    sin = re.sub(r"(?m)^\s*//.*$", "", texto)
    sin = re.sub(r"(?m)(\"[^\"]*\"|[\d\]\}])\s*,?\s*//.*$", lambda m: m.group(0).split("//")[0].rstrip(), sin)
    datos = json.loads(sin)
    entrada = datos["fields"][0]
    return list(datos), list(entrada), datos["version"]


def generar_gdd(insumo: dict) -> str:
    """HF-154 (AJ-003): cada entrada es exactamente {name, fieldType, handler}, en el orden de la plantilla, con el
    handler siempre explícito (EUC, LAP o LFP; nunca null ni ausente) y fieldType de los tipos del motor."""
    claves, claves_entrada, version = esqueleto_gdd(TPL_GDD.read_text(encoding="utf-8"))
    if claves != ["domain", "version", "fields"] or claves_entrada != list(CLAVES_ENTRADA):
        raise ValueError(f"la plantilla del GDD cambió de forma: {claves} / {claves_entrada}")
    if version != VERSION_GDD:
        raise ValueError(f"la plantilla del GDD declara version {version!r}: la entrada con fieldType es de "
                         "DictionaryFieldV1 y exige version 1 (DomainDictionaryInternal.scala:90-96; HF-154)")
    va = _verificador()
    campos = insumo["instruccion_generacion_gdd"]["contenido_a_escribir"]["campos_a_generar"] or []
    filas = []
    for i, c in enumerate(campos):
        if not isinstance(c, dict):
            raise ValueError(f"campos_a_generar[{i}] no es una entrada name/fieldType/handler: {c!r}")
        nombre = c.get("name")
        if not isinstance(nombre, str) or not nombre.strip():
            raise ValueError(f"campos_a_generar[{i}] sin name")
        sobran = sorted(set(c) - set(CLAVES_ENTRADA) - CLAVES_INSUMO_NO_GDD)
        if sobran:
            raise ValueError(f"campos_a_generar: {nombre!r} trae {', '.join(sobran)}; la entrada del GDD es exactamente "
                             "name, fieldType y handler (HF-154; sin description)")
        handler = c.get("handler")
        if handler is None:
            raise ValueError(f"campos_a_generar: {nombre!r} sin handler (o handler null); el handler va siempre "
                             f"explícito: {' | '.join(va.HANDLERS_MOTOR)} (HF-154; LFP también se escribe)")
        if handler not in va.HANDLERS_MOTOR:
            raise ValueError(f"campos_a_generar: {nombre!r} con handler {handler!r}; el motor solo acepta "
                             f"{' | '.join(va.HANDLERS_MOTOR)} (DomainDictionaryInternal.scala:36-38)")
        tipo = c.get("fieldType")
        if tipo is None:
            raise ValueError(f"campos_a_generar: {nombre!r} sin fieldType; se deriva del tipo_salida de Curation "
                             "(HF-154)")
        if tipo not in va.FIELD_TYPES_MOTOR:
            raise ValueError(f"campos_a_generar: {nombre!r} con fieldType {tipo!r}; el motor solo conoce "
                             f"{', '.join(va.FIELD_TYPES_MOTOR)} (DomainDictionaryInternal.scala:56-63)")
        entrada = {k: c[k] for k in claves_entrada}
        filas.append(json.dumps(entrada, ensure_ascii=False))
    ingesta = dominio_gdd(insumo)
    return ('{\n  "domain": ' + json.dumps(ingesta, ensure_ascii=False) + f',\n  "version": {version},\n  "fields": [\n    '
            + ",\n    ".join(filas) + "\n  ]\n}\n")


PERFIL_RAMA = "colombia-java17"


def motor_rama(insumo: dict) -> dict | None:
    """HF-163: bloque `motor` del insumo si declara el perfil de rama; None si no."""
    motor = insumo.get("motor") or {}
    if motor.get("perfil") in (None, "generico"):
        return None
    if motor.get("perfil") != PERFIL_RAMA:
        raise ValueError(f"motor.perfil {motor.get('perfil')!r} desconocido (generico | {PERFIL_RAMA})")
    destino = motor.get("gdd_destino") or {}
    if not motor.get("evidencia") or not destino.get("archivo") or not destino.get("domain"):
        raise ValueError("motor (perfil colombia-java17) exige evidencia y gdd_destino.archivo y gdd_destino.domain "
                         "(el GDD que lee el ambiente y su domain; HF-163)")
    return motor


def dominio_gdd(insumo: dict) -> str:
    """`domain` del GDD: el del GDD destino con perfil de rama (HF-163); si no, la ingesta (como antes)."""
    motor = motor_rama(insumo)
    return motor["gdd_destino"]["domain"] if motor else insumo["documento"]["ingesta"]


def omitir_existentes(gdd: str, destino: Path) -> tuple[str, list[str]]:
    """HF-163: quita del GDD las entradas que ya existen iguales en el GDD destino (handler ausente = LFP). Falla si
    existen con otro fieldType o handler, o si solo difieren en mayúsculas."""
    datos = json.loads(gdd)
    reales = json.loads(destino.read_text(encoding="utf-8-sig"))
    por_nombre = {f.get("name"): f for f in reales.get("fields") or [] if isinstance(f, dict)}
    minus = {str(n).lower(): n for n in por_nombre}
    quedan, omitidos, errores = [], [], []
    for f in datos["fields"]:
        previo = por_nombre.get(f["name"])
        if previo is not None:
            if previo.get("fieldType") == f["fieldType"] and previo.get("handler", "LFP") == f["handler"]:
                omitidos.append(f["name"])
                continue
            errores.append(f"{f['name']} ya existe en el GDD destino con fieldType {previo.get('fieldType')!r} y "
                           f"handler {previo.get('handler', 'LFP')!r}: no se pisa (N3, decisión humana)")
        elif f["name"].lower() in minus:
            errores.append(f"{f['name']} solo difiere en mayúsculas de {minus[f['name'].lower()]} del GDD destino (N4)")
        quedan.append(f)
    if errores:
        raise ValueError("--gdd-destino: " + "; ".join(errores))
    filas = [json.dumps(f, ensure_ascii=False) for f in quedan]
    texto = ('{\n  "domain": ' + json.dumps(datos["domain"], ensure_ascii=False) + f',\n  "version": {datos["version"]},'
             + '\n  "fields": [\n    ' + ",\n    ".join(filas) + "\n  ]\n}\n")
    return texto, omitidos


def entrega_synthesis(insumo: dict, requeridas: list[dict] | None = None) -> str | None:
    """HF-163: entrega.json (inserción textual de las entradas del GDD en el archivo que lee el ambiente). HF-174: las
    entradas omitidas por existir en el GDD destino al generar van en `requiere_existentes` de la operación;
    tools/entrega_docker_colombia.py exige que sigan iguales en el destino de la entrega."""
    motor = motor_rama(insumo)
    if motor is None:
        return None
    entrega = {
        "formato": "edf-entrega/1", "etapa": "synthesis", "perfil": PERFIL_RAMA, "repo": "oxygen-synthesis",
        "fuente": insumo["documento"]["ingesta"], "copiar": [],
        "config": [{"operacion": "json_insertar_campos", "archivo": motor["gdd_destino"]["archivo"], "arreglo": "fields",
                    "clave": "name", "comparar": ["fieldType", "handler"], "por_defecto": {"handler": "LFP"},
                    "origen": "domaindictionary.json",
                    **({"requiere_existentes": requeridas} if requeridas else {})}],
        "verificar": ["consistencycheck-common-application-inner.conf: eventTypeList incluye la fuente y "
                      "shouldFilterDeletedEvents (solo lectura; la ingesta no escribe claves de consistencyCheck)"],
    }
    return json.dumps(entrega, ensure_ascii=False, indent=2) + "\n"


def lista_verificar(texto: str) -> list[str]:
    """Líneas VERIFICAR de la sección «Modo Colombia» de la plantilla, tal cual."""
    lineas = texto.splitlines()
    ini = next(i for i, l in enumerate(lineas) if l.startswith("#   VERIFICAR oxygen.stage.consistencyCheck."))
    fin = next(i for i, l in enumerate(lineas) if l.startswith(MARCA_FIN))
    out = lineas[ini:fin]
    while out and out[-1].strip() in ("#", ""):
        out.pop()
    return out


def _parrafo(texto: str, prefijo: str = "#   ", sangria: str = "#     ") -> list[str]:
    return textwrap.fill(" ".join(texto.split()), ANCHO, initial_indent=prefijo, subsequent_indent=sangria,
                         break_long_words=False, break_on_hyphens=False).splitlines()


def generar_bloque(insumo: dict, insumo_nombre: str, insumo_sha: str, script_sha: str, version: str,
                   n_campos: int) -> str:
    ingesta = insumo["documento"]["ingesta"]
    carga = insumo.get("carga") or {}
    cab = [
        "# ─────────────────────────────────────────────────────────────────────────",
        f"# ART-062 · Bloque HOCON de Synthesis/Consistency para {ingesta} — MODO COLOMBIA",
        "# Lista de verificación: SOLO COMENTARIOS, ninguna clave activa (HF-68).",
        "# ─────────────────────────────────────────────────────────────────────────",
        "#",
        "# Generado por edf-synthesis/scripts/render_synthesis_colombia.py",
        f"# (framework EDF {version}); sha256 del script:",
        f"#   {script_sha}",
        "# desde assets/consistency-application-block.conf.template, sección «Modo",
        f"# Colombia», con el insumo {insumo_nombre} (versión {insumo['documento'].get('version', '?')}); sha256:",
        f"#   {insumo_sha}",
        "# Propuesta para revisión humana (Z1).",
        "#",
        "# NOTA DE NOMBRE REAL: la clave del motor es oxygen.stage.consistencyCheck, no",
        "# oxygen.stage.synthesis (references/convenciones-oxygen-synthesis.md §1).",
        "#",
        "# La configuración de Synthesis de Colombia es COMPARTIDA (SynthesisIOUtils.scala:",
        "# 146-171; SparkConsistencyChecker.scala:241-245): la ingesta no escribe ninguna",
        "# clave de oxygen.stage.consistencyCheck. Su pieza son sus "
        f"{n_campos} entradas del GDD",
        "# (ART-061, domaindictionary.json), que integra el ingeniero del fork sin",
        "# duplicar names existentes (HF-119, HF-134).",
        "#",
    ]
    if carga.get("tipo_carga"):
        cab += _parrafo(f"Carga de la ingesta: tipo_carga = {carga['tipo_carga']} (insumo carga.tipo_carga; HF-91, "
                        "HF-147).", "# ", "# ")
        cab.append("#")
    cab += [
        "# Verificación:",
        "#   python3 tools/verificar-artefactos-etapa.py synthesis --modo colombia \\",
        f"#     --gdd domaindictionary.json --hocon consistency-application-block.{ingesta}.conf \\",
        f"#     --insumo {insumo_nombre}",
        "#",
        "# ── Lista VERIFICAR (valor vigente que el equipo confirma en el conf compartido) ──",
        "#",
    ]
    pie = ["#", "# ── Pendientes de configuración del insumo (no se escriben) ──"]
    for p in (insumo.get("claves_configuracion_synthesis") or {}).get("pendientes_de_configuracion") or []:
        pie += _parrafo(f"{p.get('clave')}: {p.get('estado')}")
    if len(pie) == 2:
        pie.append("#   el insumo no trae pendientes de configuración")
    return "\n".join(cab + lista_verificar(TPL_BLOQUE.read_text(encoding="utf-8")) + pie) + "\n"


def generar(insumo_ruta: Path, gdd_destino: Path | None = None) -> dict[str, str]:
    try:
        import yaml
    except ImportError as exc:  # pragma: no cover - depende del equipo
        raise ErrorUso("falta PyYAML: pip install pyyaml") from exc
    for ruta in (insumo_ruta, TPL_GDD, TPL_BLOQUE, VERIFICADOR):
        if not ruta.is_file():
            raise ErrorUso(f"falta {ruta}")
    crudo = insumo_ruta.read_bytes()
    insumo = yaml.safe_load(crudo.decode("utf-8")) or {}
    if (insumo.get("modo_colombia") or {}).get("aplica") is not True:
        raise ValueError("insumo: modo_colombia.aplica no es true; este generador solo cubre el modo Colombia")
    script_sha = sha256(Path(__file__).read_bytes())
    version = (RAIZ / "VERSION").read_text(encoding="utf-8").strip()
    gdd = generar_gdd(insumo)
    omitidos: list[str] = []
    completo = json.loads(gdd)["fields"]
    if gdd_destino is not None:   # HF-163
        gdd, omitidos = omitir_existentes(gdd, gdd_destino)
    n = len(json.loads(gdd)["fields"])
    ingesta = insumo["documento"]["ingesta"]
    nombre_bloque = f"consistency-application-block.{ingesta}.conf"
    bloque = generar_bloque(insumo, insumo_ruta.name, sha256(crudo), script_sha, version, n)
    va = _verificador()
    hallazgos = [f"GDD: {h}" for h in va.verificar_gdd(json.loads(gdd))]
    hallazgos += [f"HOCON: {h}" for h in va.verificar_hocon_synthesis(bloque, "colombia")]
    carga = insumo.get("carga") or {}
    ref = (carga.get("shouldFilterDeletedEvents") or {}).get("decision_ref") \
        if isinstance(carga.get("shouldFilterDeletedEvents"), dict) else None
    hallazgos += [f"HOCON: {h}" for h in va.verificar_borrado_synthesis(bloque, carga.get("tipo_carga"), ref)]
    if hallazgos:
        raise ValueError("la salida no pasa tools/verificar-artefactos-etapa.py:\n  - " + "\n  - ".join(hallazgos))
    salidas = {"domaindictionary.json": gdd, nombre_bloque: bloque}
    requeridas = [f for f in completo if f["name"] in set(omitidos)]   # HF-174 (AUD-SS5-02)
    entrega = entrega_synthesis(insumo, requeridas)
    if entrega:
        salidas["entrega.json"] = entrega
    procedencia = {
        "generador": "edf-synthesis/scripts/render_synthesis_colombia.py", "generador_sha256": script_sha,
        "framework": version, "insumo": insumo_ruta.name, "insumo_sha256": sha256(crudo),
        "archivos": [{"archivo": k, "sha256": sha256(v.encode("utf-8"))} for k, v in salidas.items()],
    }
    if gdd_destino is not None:   # HF-163: solo con la opción (sin ella generacion.json no cambia)
        procedencia["gdd_destino"] = gdd_destino.name
        procedencia["gdd_destino_sha256"] = sha256(gdd_destino.read_bytes())   # HF-174 (AUD-SS5-02)
        procedencia["omitidos_por_existir"] = omitidos
    salidas["generacion.json"] = json.dumps(procedencia, ensure_ascii=False, indent=2) + "\n"
    return salidas


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--insumo", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--gdd-destino", type=Path, help="HF-163: GDD que lee el ambiente; se omiten las entradas que ya "
                                                        "existen iguales")
    args = ap.parse_args(argv)
    try:
        salidas = generar(args.insumo, args.gdd_destino)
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
