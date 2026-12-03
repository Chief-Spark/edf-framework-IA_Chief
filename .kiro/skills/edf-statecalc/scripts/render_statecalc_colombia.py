#!/usr/bin/env python3
"""Generador de edf-statecalc en modo Colombia (HF-149, HF-156): ART-071 y ART-072 desde yaml-skill-statecalc.yaml.

Uso (desde la raíz del framework):
    python3 .kiro/skills/edf-statecalc/scripts/render_statecalc_colombia.py --insumo <yaml-skill-statecalc.yaml> \
        --out <propuestas/statecalc> [--foundation-compartido <foundation compartido .json>]

Escribe (convención de nombres del equipo, HF-156; <fuente> = modo_colombia.fuente o documento.ingesta, en minúsculas):
  - statecalc-foundation-<fuente>.json  ART-071: {"domain", "fields"}. `domain` = modo_colombia.foundation_compartido
                                        .domain (el del foundation compartido); sin él, documento.ingesta. Cada entrada
                                        con las claves y el orden de assets/foundation-fields.json.template: name,
                                        description, dataType (siempre escrito), aliases, defaultValue (nunca con
                                        where), nullable. Solo DERIVED: nunca type ni value (HF-88; tampoco con where).
  - statecalc-aggregate-<fuente>.json   ART-072: raíz SOLO {"calculations"} (sin domain). La sección con el orden de la
                                        Opción A de assets/calculation-section.json.template: name, description, type,
                                        select, groupBy (vacío se omite, HF-148), where, plugin; enabled y transient
                                        solo si no valen el defecto (true / false, CalculationSection.java:33, :35).
  - generacion.json                     procedencia (AUD-S-10): script y sha256, framework (VERSION), insumo y sha256,
                                        foundation compartido y sha256 (si se pasó), avisos y el sha256 de cada archivo.
HF-155: el `where` solo se escribe si el insumo declara ambiente.soporta_where: true con evidencia, y solo con la forma
`return (field.containsKey('<bandera>') && field.<bandera>)` (bandera = modo_colombia.separacion_por_fuente
.bandera_fuente; si valor_resultante no trae where, se construye de la bandera). HF-156: con --foundation-compartido, una
entrada cuyo name ya existe en el compartido con el mismo dataType se omite con aviso (no se re-declara, p. ej. la
bandera); con otro dataType, o un alias que ya existe, es error (N4). HF-159 (AUD-SC3C-09): un name o alias que coincide
con uno del compartido SOLO en mayúsculas es aviso N4 (el motor distingue mayúsculas; en generacion.json sin el nombre
del compartido, que se ve en la consola, HF-158). HF-159: con where, plugin.recentBy es opcional; sin
modo_colombia.separacion_por_fuente.campo_recent_by ni valor_resultante.plugin.recentBy no se escribe plugin y el orden es
asOfPeriod (MostRecentValue.scala:17, :29); si solo viene campo_recent_by, el plugin se construye de él; si vienen los
dos y difieren, error.
HF-163 (1.10.0): con `motor.perfil: colombia-java17` en el insumo se escribe además entrega.json, que aplica
tools/entrega_docker_colombia.py: inserta (TEXTUAL) las entradas del foundation en el foundation que lee el ambiente
(motor.destino.foundation, por defecto configs-colombia/statecalcAlpha-js-foundation-stage.json), copia el aggregate a
configs-colombia/ y agrega su nombre a calculationConfigurations del conf (motor.destino.conf) después de
motor.destino.despues_de (por defecto statecalc-aggregate-muric.json; nunca primero, el domain sale del primero). Sin
`motor` la salida no cambia.
Antes de escribir, verifica la salida con tools/verificar-artefactos-etapa.py statecalc --modo colombia (con las
decisiones del PO, el ambiente y la bandera del insumo, y el compartido). Determinista. Salida: 0 OK; 1 si el insumo o
la salida no pasan; 2 si falta un archivo.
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
FUENTE_VALIDA = re.compile(r"^[a-z0-9][a-z0-9_-]*$")
# Defectos de CalculationSection (CalculationSection.java:33 isTransient = false, :35 enabled = true): no se escriben.
DEFECTOS_SECCION = {"enabled": True, "transient": False}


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


def campo_foundation(c: dict, orden: list[str], *, con_where: bool = False, con_description: bool = False) -> dict:
    """Entrada de ART-071 (HF-156): name, description, dataType (siempre escrito), aliases, defaultValue, nullable."""
    if c.get("type") not in (None, "DERIVED") or c.get("value") not in (None, ""):
        raise ValueError(f"campo {c.get('name')!r}: solo DERIVED, sin type ni value (HF-88; HF-155 no cambia esta regla)")
    if c.get("name") in INYECTADOS:
        raise ValueError(f"campo {c['name']!r}: lo inyecta el motor, no se declara")
    if con_where and c.get("defaultValue") not in (None, ""):
        raise ValueError(f"campo {c.get('name')!r}: con where el foundation va sin defaultValue (el where ya deja solo "
                         "los registros de la fuente; HF-155)")
    if con_description and not str(c.get("description") or "").strip():
        raise ValueError(f"campo {c.get('name')!r}: sin description; la forma del foundation compartido lleva name, "
                         "description, dataType y aliases (HF-156)")
    f = {}
    for k in orden:
        v = c.get(k)
        if k == "dataType":
            v = str(v or "STRING").upper()     # HF-156: siempre escrito, como en el foundation compartido
        elif k == "description":
            if not str(v or "").strip():
                continue
            v = str(v).strip()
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


def seccion(v: dict, orden: list[str], *, evidencia: str | None = None, bandera: str | None = None,
            forma_where=None, campo_recent_by: str | None = None) -> dict:
    """Sección de ART-072 (HF-156). HF-155: `where` solo con ambiente.soporta_where (evidencia) y con la forma de la
    bandera; si el insumo declara la bandera y valor_resultante no trae where, se construye."""
    if str(v.get("type") or "").upper() != "MOST_RECENT_VALUE":
        raise ValueError("valor_resultante: solo MOST_RECENT_VALUE (HF-88)")
    v = dict(v)
    if "where" in v and v["where"] is not None:
        if not evidencia:
            raise ValueError("valor_resultante: trae where y el insumo no declara ambiente.soporta_where: true con su "
                             "evidencia: sin where (HF-88; HF-155)")
        if not bandera or v["where"] != forma_where(bandera):
            raise ValueError(f"valor_resultante: where {v['where']!r}: con ambiente.soporta_where solo se admite "
                             f"{forma_where(bandera or '<bandera>')!r} con la bandera de "
                             "modo_colombia.separacion_por_fuente.bandera_fuente (HF-155)")
    elif evidencia and bandera:
        v["where"] = forma_where(bandera)
    else:
        v.pop("where", None)
    if evidencia and campo_recent_by:                # HF-159: el orden lo declara el insumo
        rb = (v.get("plugin") or {}).get("recentBy") if isinstance(v.get("plugin"), dict) else None
        if rb and rb != campo_recent_by:
            raise ValueError(f"valor_resultante: plugin.recentBy {rb!r} distinto de modo_colombia.separacion_por_fuente"
                             f".campo_recent_by {campo_recent_by!r} (HF-159)")
        v["plugin"] = {"recentBy": campo_recent_by}
    s = {}
    for k in orden:
        if k not in v or v[k] is None:
            continue
        if k == "groupBy" and not v[k]:
            continue  # HF-148: sin groupBy la sección es un objeto (CalculationStateCalculator.scala:116)
        if k in ("select", "groupBy"):
            s[k] = list(v[k])
        elif k == "plugin":
            rb = (v[k] or {}).get("recentBy") if isinstance(v[k], dict) else None
            if rb:                                   # plantilla del insumo con recentBy vacío: sin plugin
                s[k] = {"recentBy": rb}
        elif k in DEFECTOS_SECCION:
            if bool(v[k]) != DEFECTOS_SECCION[k]:   # HF-156: el defecto no se escribe
                s[k] = bool(v[k])
        else:
            s[k] = v[k]
    return s


def volcar_foundation(dominio: str, items: list[dict]) -> str:
    cuerpo = ",\n".join("    " + json.dumps(i, ensure_ascii=False) for i in items)
    return '{\n  "domain": %s,\n  "fields": [\n%s\n  ]\n}\n' % (json.dumps(dominio, ensure_ascii=False), cuerpo)


def volcar_aggregate(items: list[dict]) -> str:
    """HF-156: raíz solo `calculations` (convención del equipo, AJ-004)."""
    cuerpo = ",\n".join("    " + json.dumps(i, ensure_ascii=False, indent=2).replace("\n", "\n    ") for i in items)
    return '{\n  "calculations": [\n%s\n  ]\n}\n' % cuerpo


def _verificador():
    spec = importlib.util.spec_from_file_location("verificar_artefactos_etapa_sc", VERIFICADOR)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def nombres_archivo(fuente: str) -> tuple[str, str]:
    """HF-156: convención del equipo, fuente en minúsculas."""
    return f"statecalc-foundation-{fuente}.json", f"statecalc-aggregate-{fuente}.json"


def fuente_de(y: dict) -> str:
    mc = y.get("modo_colombia") or {}
    fuente = str(mc.get("fuente") or (y.get("documento") or {}).get("ingesta") or "").strip().lower()
    if not FUENTE_VALIDA.match(fuente):
        raise ValueError(f"modo_colombia.fuente (o documento.ingesta) {fuente!r}: hace falta un nombre de fuente en "
                         "minúsculas (letras, dígitos, _ o -) para statecalc-<foundation|aggregate>-<fuente>.json (HF-156)")
    return fuente


def entrega_statecalc(y: dict, fuente: str, nombre_f: str, nombre_a: str, bandera: str | None = None) -> str | None:
    """HF-163: entrega.json con las operaciones sobre los archivos que lee el ambiente (perfil colombia-java17)."""
    motor = y.get("motor") or {}
    if motor.get("perfil") in (None, "generico"):
        return None
    if motor.get("perfil") != "colombia-java17" or not motor.get("evidencia"):
        raise ValueError("motor: perfil colombia-java17 con evidencia (HF-163)")
    d = motor.get("destino") or {}
    carpeta = d.get("carpeta", "configs-colombia")
    entrega = {
        "formato": "edf-entrega/1", "etapa": "statecalc", "perfil": "colombia-java17", "repo": "oxygen-statecalculation",
        "fuente": fuente,
        "copiar": [{"origen": nombre_a, "destino": f"{carpeta}/{nombre_a}"}],
        "config": [
            {"operacion": "json_insertar_campos", "archivo": d.get("foundation", f"{carpeta}/statecalcAlpha-js-foundation-stage.json"),
             "arreglo": "fields", "clave": "name", "comparar": ["dataType"], "comparar_si_existe": ["type"],
             "aliases": "aliases",
             "origen": nombre_f,
             # HF-174 (AUD-SS5-02): la bandera del where no la declara la ingesta (ya está en el compartido): la
             # entrega exige que exista allí como BOOLEAN; si no, cada PIN recibiría la sección vacía sin aviso.
             **({"requiere_existentes": [{"name": bandera, "dataType": "BOOLEAN"}]} if bandera else {})},
            {"operacion": "hocon_insertar_cadena",
             "archivo": d.get("conf", f"{carpeta}/statecalculation-common-application-inner.conf"),
             "lista": "calculationConfigurations", "valor": nombre_a,
             "despues_de": d.get("despues_de", "statecalc-aggregate-muric.json")},
        ],
        "verificar": ["aliasEnabled = true en el conf (los alias del foundation solo existen con él)"],
    }
    return json.dumps(entrega, ensure_ascii=False, indent=2) + "\n"


def generar(insumo_ruta: Path, foundation_compartido: Path | None = None) -> dict[str, str]:
    try:
        import yaml
    except ImportError as exc:  # pragma: no cover
        raise ErrorUso("falta PyYAML: pip install pyyaml") from exc
    for ruta in (insumo_ruta, TPL_FOUNDATION, TPL_CALCULATION, VERIFICADOR) + \
            ((foundation_compartido,) if foundation_compartido is not None else ()):
        if not ruta.is_file():
            raise ErrorUso(f"falta {ruta}")
    crudo = insumo_ruta.read_bytes()
    y = yaml.safe_load(crudo.decode("utf-8")) or {}
    mc = y.get("modo_colombia") or {}
    if mc.get("aplica") is not True:
        raise ValueError("insumo: modo_colombia.aplica no es true; este generador solo cubre el modo Colombia")
    va = _verificador()
    fuente = fuente_de(y)
    evidencia = va.ambiente_where(y)                     # HF-155
    bandera = va.bandera_insumo(y)
    if bandera and not evidencia:
        raise ValueError("modo_colombia.separacion_por_fuente.bandera_fuente sin ambiente.soporta_where: true con su "
                         "evidencia: la bandera solo separa por fuente con where (HF-155)")
    avisos: list[str] = []
    fc_decl = mc.get("foundation_compartido") if isinstance(mc.get("foundation_compartido"), dict) else {}
    compartido = comp = None
    crudo_comp = b""
    if foundation_compartido is not None:
        crudo_comp = foundation_compartido.read_bytes()
        compartido = json.loads(crudo_comp.decode("utf-8"))
        comp = va.modelo_compartido(compartido)
        for aviso in va.aviso_datatype_minuscula(comp):  # nombres solo en la consola (HF-158)
            print(f"AVISO {aviso}", file=sys.stderr)
        avisos += va.aviso_datatype_minuscula(comp, con_nombres=False)
    dominio = str(fc_decl.get("domain") or "").strip()
    if comp is not None and comp.get("domain") and dominio and comp["domain"] != dominio:
        raise ValueError(f"modo_colombia.foundation_compartido.domain {dominio!r} distinto del domain del foundation "
                         f"compartido {comp['domain']!r} (HF-156)")
    if not dominio:
        dominio = (comp or {}).get("domain") or y["documento"]["ingesta"]
        avisos.append(f"sin modo_colombia.foundation_compartido.domain: el foundation usa domain {dominio!r} "
                      "(se ignora en el merge, ContextUtils.scala:17; la convención es el del compartido) (HF-156)")
    if comp is None:
        avisos.append("sin --foundation-compartido: no se cruzaron los nombres con el foundation compartido "
                      "(lista del fork, [PM]) (HF-156)")
    tpl_f = TPL_FOUNDATION.read_text(encoding="utf-8")
    tpl_c = TPL_CALCULATION.read_text(encoding="utf-8")
    orden_f = claves_de_bloque(tpl_f, '"fields": [', None)
    orden_c = claves_de_bloque(tpl_c, "Opción A", "Opción B")
    if orden_f[:3] != ["name", "description", "dataType"] or not {"type", "select", "where", "plugin"} <= set(orden_c):
        raise ValueError(f"las plantillas cambiaron de forma: {orden_f} / {orden_c}")
    campos = []
    for c in y["instruccion_generacion_foundation"]["contenido_a_escribir"]["campos_a_generar"] or []:
        f = campo_foundation(c, orden_f, con_where=bool(evidencia), con_description=bool(fc_decl))
        if comp is not None:
            final = va.nombre_registro(f["name"])
            for n, e in va.choques_mayusculas([final] + list(f.get("aliases") or []), comp["nombres"]):  # HF-159
                print(f"AVISO `{n}` " + va.AVISO_MAYUSCULAS.format(existente=f"`{e}`"), file=sys.stderr)
                avisos.append(f"campo `{n}` " + va.AVISO_MAYUSCULAS.format(
                    existente="un nombre que se muestra en la consola"))
            chocan_alias = [a for a in f.get("aliases") or [] if a in comp["nombres"]]
            if chocan_alias:
                raise ValueError(f"campo {f['name']!r}: alias {chocan_alias} ya existe(n) en el foundation compartido: "
                                 "un nombre repetido gana para todas las fuentes (ContextUtils.scala:15-19); escala (N4)")
            if final in comp["nombres"]:
                tipo = comp["tipos"].get(final)
                if tipo != f["dataType"]:
                    raise ValueError(f"campo {f['name']!r}: ya existe en el foundation compartido con dataType {tipo} "
                                     f"(el insumo pide {f['dataType']}): bloqueo N4, se escala (HF-156)")
                avisos.append(f"campo {f['name']!r}: ya existe en el foundation compartido con dataType {tipo}: no se "
                              "re-declara, se reutiliza (HF-156)")
                continue
        campos.append(f)
    nivel_a = {m.get("nombre_en_foundation") for m in (y.get("mapeo_campos") or {}).get("campos") or []
               if str(m.get("nivel_confianza")) == "A"}
    fuera = sorted({f["name"] for f in campos} - nivel_a)
    if fuera:
        raise ValueError(f"campos sin cadena de mapeo de nivel A en mapeo_campos: {fuera}")
    campo_rb = va.recent_by_insumo(y)                    # HF-159: opcional con where
    sec = seccion(y["instruccion_generacion_calculation"]["contenido_a_escribir"]["valor_resultante"], orden_c,
                  evidencia=evidencia, bandera=bandera, forma_where=va.forma_where,
                  campo_recent_by=campo_rb if isinstance(campo_rb, str) else None)
    if evidencia and "plugin" not in sec and str(sec.get("type")) == "MOST_RECENT_VALUE":
        avisos.append(f"sección `{sec.get('name')}`: sin plugin.recentBy: orden por asOfPeriod, el defecto del motor "
                      "(MostRecentValue.scala:17, :29) (HF-159)")
    foundation = volcar_foundation(dominio, campos)
    aggregate = volcar_aggregate([sec])
    decisiones = va.decisiones_separacion(y)
    hallazgos, _ = va.verificar_statecalc(json.loads(aggregate), json.loads(foundation), modo="colombia",
                                          decisiones=decisiones, soporta_where=evidencia, compartido=compartido,
                                          bandera_fuente=bandera, campo_recent_by=campo_rb)
    if hallazgos:
        raise ValueError("la salida no pasa tools/verificar-artefactos-etapa.py statecalc --modo colombia:\n  - "
                         + "\n  - ".join(hallazgos))
    nombre_f, nombre_a = nombres_archivo(fuente)
    salidas = {nombre_f: foundation, nombre_a: aggregate}
    entrega = entrega_statecalc(y, fuente, nombre_f, nombre_a, bandera if evidencia else None)   # HF-163, HF-174
    if entrega:
        salidas["entrega.json"] = entrega
    procedencia = {
        "generador": "edf-statecalc/scripts/render_statecalc_colombia.py",
        "generador_sha256": sha256(Path(__file__).read_bytes()),
        "framework": (RAIZ / "VERSION").read_text(encoding="utf-8").strip(),
        "insumo": insumo_ruta.name, "insumo_sha256": sha256(crudo),
        "plantillas": [TPL_FOUNDATION.name, TPL_CALCULATION.name],
    }
    if foundation_compartido is not None:
        procedencia.update(foundation_compartido=foundation_compartido.name,
                           foundation_compartido_sha256=sha256(crudo_comp))
    procedencia["where"] = {"admitido": bool(evidencia), "evidencia": evidencia, "bandera_fuente": bandera}
    procedencia["avisos"] = avisos
    procedencia["archivos"] = [{"archivo": k, "sha256": sha256(v.encode("utf-8"))} for k, v in salidas.items()]
    salidas["generacion.json"] = json.dumps(procedencia, ensure_ascii=False, indent=2) + "\n"
    return salidas


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--insumo", type=Path, required=True)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--foundation-compartido", type=Path,
                    help="HF-156: foundation compartido (JSON): no se re-declaran sus nombres; avisa `datatype` en "
                         "minúscula")
    args = ap.parse_args(argv)
    try:
        salidas = generar(args.insumo, args.foundation_compartido)
    except ErrorUso as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 2
    except (ValueError, KeyError) as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    args.out.mkdir(parents=True, exist_ok=True)
    for nombre, texto in salidas.items():
        (args.out / nombre).write_text(texto, encoding="utf-8", newline="\n")
    for aviso in json.loads(salidas["generacion.json"]).get("avisos") or []:
        print(f"  ! AVISO {aviso}")
    print(f"OK: {', '.join(salidas)} en {args.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
