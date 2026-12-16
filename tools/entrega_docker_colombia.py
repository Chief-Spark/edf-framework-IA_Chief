#!/usr/bin/env python3
"""Prepara la entrega de una ingesta a los repos de la rama de integración de Colombia (HF-166, framework 1.10.0).

Lee los `entrega.json` que escriben los generadores con el perfil `colombia-java17` (HF-163; Acceptance desde 1.10.2,
HF-169) en las propuestas del expediente (propuestas/<etapa>, etapas validation, acceptance, curation, synthesis y
statecalc), y la raíz de los repos del usuario: la de PoryectoDocker (`<raíz>/oxygen-<etapa>/oxygen-<etapa>`) o una
carpeta con los repos de Bitbucket (`<raíz>/oxygen-<etapa>`). NO modifica esos repos: solo los lee. Produce en --salida:

  archivos/<repo>/<ruta>   el contenido FINAL de cada archivo que cambia: el código generado (se copia tal cual) y cada
                           archivo de configuración con el bloque de la ingesta insertado o reemplazado de forma
                           TEXTUAL (tools/hocon_textual.py: el resto del archivo queda byte a byte igual, con su fin de
                           línea y su BOM; no se reformatea JSON ni HOCON ajenos)
  plan.json / plan.md      qué se crea, reemplaza o modifica en cada repo, con el sha256 antes y después
  entregar-<fuente>.ps1    script PowerShell que el usuario corre en Windows (ver abajo)

El script PowerShell, por cada repo y ANTES de tocar nada en ninguno:
  - verifica que el repo está en la rama de trabajo (--rama, por defecto feature/sisben_agentico_java17), que la rama
    base (--rama-base, por defecto origin/feature/colombia_java17) existe y es ancestro de HEAD, y que el árbol está
    limpio (el control center del Docker también lo exige);
  - verifica que cada archivo del repo tiene el sha256 que vio esta herramienta (si el repo cambió desde que se preparó
    la entrega, se detiene: hay que volver a correr la herramienta) y que cada archivo de la entrega está íntegro;
  - muestra el plan. Con -Simular termina ahí. Sin -Simular pide confirmación (salvo -SinConfirmar), anota el commit
    previo de cada repo en rollback-<fecha>.txt, copia los archivos, hace UN commit por repo y NO hace push.
  - Rollback: `git -C <repo> reset --hard <commit previo>` (queda escrito en rollback-<fecha>.txt). Si algo falla a
    mitad de la aplicación, el script deshace solo los repos que ya tocó.

Estilo estándar Colombia (HF-178, framework 1.11.0; generador render_estandar_colombia.py):
  - `eliminar`: archivos que la implementación nueva reemplaza (p. ej. SISBENIVSpec.scala). Se anota su sha256; el
    script se detiene si cambiaron y los quita con `git rm` en el mismo commit.
  - config `json_insertar_seccion`: agrega una sección de primer nivel al config.json del repo (texto, al final del
    objeto raíz; si ya existe igual se omite; si existe distinta es error).
  - datos `catalogo_199_filas`: filas nuevas para el 199_ERROR_CODES_NH.csv del lookupHome LOCAL. Con -Lookups el
    script agrega al final del archivo solo las filas cuyo `code/text` no está (UTF-8 sin BOM). En los ambientes de
    Experian el 199 lo carga el equipo de Experian (dev y demo a S3 a mano; producción por ticket).

Uso:
    python tools/entrega_docker_colombia.py --expediente <expediente> --destino <raíz PoryectoDocker o repos> \\
        --salida <carpeta de entrega> [--rama feature/sisben_agentico_java17] [--rama-base origin/feature/colombia_java17]
Salida: 0 bien; 1 una operación no se puede hacer sin riesgo (choque, lista no encontrada...); 2 error de uso.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import hocon_textual as ht  # noqa: E402

RAMA = "feature/sisben_agentico_java17"
RAMA_BASE = "origin/feature/colombia_java17"
ETAPAS = ("validation", "acceptance", "curation", "synthesis", "statecalc")   # acceptance: HF-169
FORMATO = "edf-entrega/1"
MARCA_SALIDA = "plan.json"


class ErrorEntrega(Exception):
    pass


def sha(datos: bytes) -> str:
    return hashlib.sha256(datos).hexdigest()


def leer_entregas(expediente: Path) -> list[tuple[Path, dict]]:
    """(carpeta base de la propuesta, entrega.json) por etapa, en el orden del pipeline."""
    out = []
    for etapa in ETAPAS:
        prop = expediente / "propuestas" / etapa
        for ruta in (prop / "entrega" / "entrega.json", prop / "entrega.json"):
            if ruta.is_file():
                datos = json.loads(ruta.read_text(encoding="utf-8"))
                if datos.get("formato") != FORMATO:
                    raise ErrorEntrega(f"{ruta}: formato {datos.get('formato')!r} (se espera {FORMATO})")
                out.append((prop, datos))
                break
    if not out:
        raise ErrorEntrega(f"no hay entrega.json en {expediente / 'propuestas'}/<etapa>: genera con motor.perfil "
                           "colombia-java17 (HF-163)")
    return out


def preparar_datos(expediente: Path) -> dict[str, dict]:
    """HF-172: archivos de datos que la entrega deja en el ambiente fuera de los repos (hoy, CSV de catálogos nuevos
    para el lookupHome). Junta los `datos` de todas las etapas y los deduplica por archivo: el mismo archivo con otro
    contenido en dos etapas es error (el lookupHome es uno solo)."""
    datos: dict[str, dict] = {}
    for base, entrega in leer_entregas(expediente):
        for d in entrega.get("datos") or []:
            if d.get("tipo") not in ("lookup_csv", "catalogo_199_filas"):
                raise ErrorEntrega(f"{entrega['etapa']}: dato de tipo desconocido {d.get('tipo')!r}")
            rel = ruta_segura(d["destino_relativo"])
            contenido = (base / d["origen"]).read_bytes()
            previo = datos.get(rel)
            if previo is not None and previo["contenido"] != contenido:
                raise ErrorEntrega(f"{rel}: {previo['etapas'][0]} y {entrega['etapa']} entregan el mismo catálogo con "
                                   "contenido distinto; el lookupHome es uno solo: igualar las filas en los insumos "
                                   "(HF-172)")
            if previo is None:
                datos[rel] = {"archivo": rel, "tabla": d.get("tabla"), "contenido": contenido, "sha": sha(contenido),
                              "etapas": [entrega["etapa"]], "evidencia": d.get("evidencia"),
                              "tipo": d.get("tipo")}
            else:
                previo["etapas"].append(entrega["etapa"])
    return datos


def repo_de(destino: Path, repo: str) -> Path:
    """Carpeta del repo: layout PoryectoDocker (<raíz>/<repo>/<repo>) o carpeta de repos (<raíz>/<repo>)."""
    for cand in (destino / repo / repo, destino / repo):
        if cand.is_dir() and ((cand / "src").is_dir() or (cand / ".git").exists() or any(cand.glob("configs*"))):
            return cand
    raise ErrorEntrega(f"no se encontró el repo {repo} en {destino} (se buscó {repo}/{repo} y {repo})")


def ruta_segura(rel: str) -> str:
    partes = rel.replace("\\", "/").split("/")
    if rel.startswith(("/", "\\")) or ".." in partes or ":" in partes[0]:
        raise ErrorEntrega(f"ruta de destino no relativa al repo: {rel!r}")
    return "/".join(partes)


def choque_mayusculas(repo: Path, rel: str) -> str | None:
    """Windows no distingue mayúsculas: un destino que existe con otra capitalización pisaría otro archivo."""
    actual = repo
    for parte in rel.split("/"):
        if not actual.is_dir():
            return None
        nombres = {p.name: p for p in actual.iterdir()}
        if parte in nombres:
            actual = nombres[parte]
            continue
        otro = next((n for n in nombres if n.lower() == parte.lower()), None)
        if otro is not None:
            return str((actual / otro).relative_to(repo)).replace("\\", "/")
        return None
    return None


def rama_actual(repo: Path) -> str | None:
    if not (repo / ".git").exists():
        return None
    try:
        r = subprocess.run(["git", "-C", str(repo), "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True,
                           text=True, timeout=20)
        return r.stdout.strip() if r.returncode == 0 else None
    except (OSError, subprocess.SubprocessError):
        return None


def insertar_seccion_json(texto: str, seccion: str, valor) -> tuple[str, str]:
    """HF-178: agrega `"<seccion>": {...}` al final del objeto raíz de un JSON, sin reformatear el resto."""
    try:
        actual = json.loads(texto.lstrip("\ufeff"))
    except json.JSONDecodeError as exc:
        raise ErrorEntrega(f"el archivo no es JSON válido: {exc}") from None
    if not isinstance(actual, dict):
        raise ErrorEntrega("el JSON no tiene un objeto en la raíz")
    if seccion in actual:
        if actual[seccion] == valor:
            return texto, f"sección {seccion} ya existe igual: se omite"
        raise ErrorEntrega(f"la sección {seccion} ya existe con otro contenido: revisarla a mano")
    otra = next((k for k in actual if k.lower() == seccion.lower()), None)
    if otra:
        raise ErrorEntrega(f"existe la sección {otra!r}, que solo difiere de {seccion!r} en mayúsculas")
    fin = "\r\n" if "\r\n" in texto else "\n"
    cierre = texto.rstrip().rfind("}")
    cuerpo = texto[:cierre].rstrip()
    sep = "," if actual else ""
    bloque = json.dumps({seccion: valor}, ensure_ascii=False, indent=2)[1:-1].strip("\n")
    nuevo = cuerpo + sep + fin + bloque.replace("\n", fin) + fin + texto[cierre:]
    json.loads(nuevo.lstrip("\ufeff"))
    return nuevo, f"sección {seccion} agregada al final"


def aplicar_config(texto: str, op: dict, base: Path) -> tuple[str, str]:
    """Aplica una operación de configuración a `texto` (contenido actual del archivo). Devuelve (texto, detalle)."""
    tipo = op["operacion"]
    if tipo == "hocon_insertar_elemento":
        bloque = (base / op["bloque"]).read_text(encoding="utf-8")
        nuevo, accion = ht.insertar_elemento_hocon(texto, op["lista"], bloque, op["clave"], op.get("despues_de"),
                                                   crear_si_falta=op.get("crear_si_falta"),
                                                   unico=tuple(op.get("unico") or ()))
        return nuevo, f"{accion} en {op['lista']} ({op['clave']} de {op['bloque']})"
    if tipo == "hocon_insertar_cadena":
        nuevo, accion = ht.insertar_cadena_lista(texto, op["lista"], op["valor"], op.get("despues_de"))
        return nuevo, f"{accion}: {op['valor']!r} en {op['lista']}"
    if tipo == "json_insertar_campos":
        origen = json.loads((base / op["origen"]).read_text(encoding="utf-8"))
        nuevo, info = ht.insertar_campos_json(texto, origen.get(op.get("arreglo", "fields")) or [],
                                              op.get("arreglo", "fields"), op.get("clave", "name"),
                                              tuple(op.get("comparar") or ()), op.get("por_defecto"),
                                              comparar_si_existe=tuple(op.get("comparar_si_existe") or ()),
                                              aliases=op.get("aliases"),
                                              requiere_existentes=op.get("requiere_existentes"))
        return nuevo, (f"{len(info['insertados'])} entradas insertadas en {op.get('arreglo', 'fields')}; "
                       f"{len(info['omitidos'])} omitidas por existir iguales"
                       + (f" ({', '.join(info['omitidos'])})" if info["omitidos"] else ""))
    if tipo == "hocon_agregar_indice_lookup":   # HF-182
        return ht.agregar_indice_lookup(texto, op["tabla"], op["indice"], op.get("lista", "lookups"))
    if tipo == "json_insertar_seccion":   # HF-178
        bloque = json.loads((base / op["bloque"]).read_text(encoding="utf-8"))
        valor = bloque.get(op["seccion"], bloque)
        return insertar_seccion_json(texto, op["seccion"], valor)
    raise ErrorEntrega(f"operación desconocida {tipo!r}")


def preparar(expediente: Path, destino: Path) -> dict:
    """Calcula en memoria el plan y el contenido final de cada archivo. No escribe nada."""
    repos: dict[str, dict] = {}
    for base, entrega in leer_entregas(expediente):
        nombre = entrega["repo"]
        r = repos.setdefault(nombre, {"repo": nombre, "dir": repo_de(destino, nombre), "etapas": [], "archivos": {},
                                      "fuente": entrega.get("fuente")})
        r["etapas"].append(entrega["etapa"])
        r.setdefault("verificar", []).extend(f"[{entrega['etapa']}] {v}" for v in entrega.get("verificar") or [])
        r.setdefault("pendientes", []).extend(entrega.get("pendientes_externos") or [])   # HF-178
        r["bloquea_qa"] = r.get("bloquea_qa", False) or bool(entrega.get("bloquea_entrega_qa"))
        for item in entrega.get("copiar") or []:
            rel = ruta_segura(item["destino"])
            choque = choque_mayusculas(r["dir"], rel)
            if choque and choque != rel:
                raise ErrorEntrega(f"{nombre}: {rel} chocaría en Windows con {choque} (solo difiere en mayúsculas)")
            datos = (base / item["origen"]).read_bytes()
            previo = r["dir"] / rel
            antes = previo.read_bytes() if previo.is_file() else None
            accion = "crear" if antes is None else ("sin_cambios" if antes == datos else "reemplazar")
            r["archivos"][rel] = {"ruta": rel, "accion": accion, "etapa": entrega["etapa"], "contenido": datos,
                                  "sha_antes": sha(antes) if antes is not None else "", "sha_despues": sha(datos),
                                  "detalle": f"copia de propuestas/{entrega['etapa']}/{item['origen']}"}
        for rel_el in entrega.get("eliminar") or []:   # HF-178
            rel = ruta_segura(rel_el)
            if rel in r["archivos"]:
                raise ErrorEntrega(f"{nombre}: {rel} se copia y se elimina en la misma entrega")
            ruta = r["dir"] / rel
            if not ruta.is_file():
                r["archivos"][rel] = {"ruta": rel, "accion": "sin_cambios", "etapa": entrega["etapa"], "contenido": b"",
                                      "sha_antes": "", "sha_despues": "", "detalle": "ya no existe: nada que eliminar"}
                continue
            antes = ruta.read_bytes()
            r["archivos"][rel] = {"ruta": rel, "accion": "eliminar", "etapa": entrega["etapa"], "contenido": b"",
                                  "sha_antes": sha(antes), "sha_despues": "",
                                  "detalle": "reemplazado por la implementación estándar Colombia (HF-178)"}
        for op in entrega.get("config") or []:
            rel = ruta_segura(op["archivo"])
            archivo = r["archivos"].get(rel)
            if archivo is not None and archivo["accion"] == "eliminar":
                raise ErrorEntrega(f"{nombre}: {rel} se modifica y se elimina en la misma entrega")
            if archivo is None:
                ruta = r["dir"] / rel
                if not ruta.is_file():
                    raise ErrorEntrega(f"{nombre}: no existe el archivo de configuración {rel}")
                crudo = ruta.read_bytes()
                archivo = {"ruta": rel, "accion": "modificar", "etapa": entrega["etapa"], "original": crudo,
                           "texto": crudo.decode("utf-8"), "sha_antes": sha(crudo), "detalle": ""}
                r["archivos"][rel] = archivo
            try:
                archivo["texto"], detalle = aplicar_config(archivo["texto"], op, base)
            except ht.ErrorEdicion as exc:
                raise ErrorEntrega(f"{nombre}/{rel}: {exc}") from None
            archivo["detalle"] = "; ".join(x for x in (archivo["detalle"], detalle) if x)
        r["rama_actual"] = rama_actual(r["dir"])
    for r in repos.values():
        for a in r["archivos"].values():
            if "texto" in a:
                a["contenido"] = a["texto"].encode("utf-8")
                a["sha_despues"] = sha(a["contenido"])
                if a["contenido"] == a["original"]:
                    a["accion"] = "sin_cambios"
    return repos


def ps_cadena(valor: str) -> str:
    return "'" + str(valor).replace("'", "''") + "'"


def guion_powershell(repos: dict, destino: Path, rama: str, rama_base: str, fuente: str, version: str,
                     datos: dict | None = None) -> str:
    lookups = ",\r\n".join(
        "  @{ Origen = " + ps_cadena("datos\\lookups\\" + d["archivo"].replace("/", "\\")) + "; Archivo = "
        + ps_cadena(d["archivo"].replace("/", "\\")) + "; Sha = " + ps_cadena(d["sha"])
        + "; Tipo = " + ps_cadena(d.get("tipo") or "lookup_csv") + " }"
        for d in (datos or {}).values())
    bloques = []
    for r in repos.values():
        archivos = [a for a in r["archivos"].values() if a["accion"] != "sin_cambios"]
        if not archivos:
            continue
        filas = ",\r\n".join(
            "      @{ Origen = " + ps_cadena(f"archivos\\{r['repo']}\\" + a["ruta"].replace("/", "\\"))
            + "; Destino = " + ps_cadena(a["ruta"].replace("/", "\\")) + "; Accion = " + ps_cadena(a["accion"])
            + "; ShaAntes = " + ps_cadena(a["sha_antes"]) + "; ShaDespues = " + ps_cadena(a["sha_despues"]) + " }"
            for a in archivos)
        rel = str(r["dir"].relative_to(destino)).replace("/", "\\")
        verificar = ", ".join(ps_cadena(v) for v in r.get("verificar") or [])
        bloques.append("  @{ Nombre = " + ps_cadena(r["repo"]) + "; Ruta = " + ps_cadena(rel)
                       + "; Etapas = " + ps_cadena(", ".join(r["etapas"])) + "; Verificar = @(" + verificar + ")"
                       + "; Archivos = @(\r\n" + filas + "\r\n    ) }")
    datos = ",\r\n".join(bloques)
    plantilla = PLANTILLA_PS1
    for k, v in {"__VERSION__": version, "__FUENTE__": fuente, "__RAIZ__": ps_cadena(str(destino)),
                 "__RAMA__": ps_cadena(rama), "__RAMA_BASE__": ps_cadena(rama_base), "__REPOS__": datos,
                 "__DATOS__": lookups}.items():
        plantilla = plantilla.replace(k, v)
    return plantilla.replace("\r\n", "\n").replace("\n", "\r\n")


PLANTILLA_PS1 = r"""<#
  entregar-__FUENTE__.ps1 - generado por tools/entrega_docker_colombia.py (framework EDF __VERSION__, HF-166).
  Aplica la entrega de la ingesta __FUENTE__ a los repos de la rama de trabajo. NO hace push.

  Uso (PowerShell, desde esta carpeta):
    .\entregar-__FUENTE__.ps1 -Simular          # verifica todo y muestra el plan; no cambia nada
    .\entregar-__FUENTE__.ps1                   # verifica, muestra el plan, pide confirmación, copia y hace commit
    .\entregar-__FUENTE__.ps1 -Raiz D:\otra\raiz # si los repos están en otra carpeta
    .\entregar-__FUENTE__.ps1 -Lookups <carpeta lookupHome>   # HF-172: copia antes los CSV de datos\lookups
                                                 # (sin sobrescribir uno distinto salvo con -Forzar)
  Rollback (después de aplicar): git -C <repo> reset --hard <commit previo>; los commits previos quedan en
  rollback-<fecha>.txt junto a este script.
#>
[CmdletBinding()]
param(
  [string]$Raiz = __RAIZ__,
  [switch]$Simular,
  [switch]$SinConfirmar,
  [switch]$Fetch,
  [string]$Lookups = '',
  [switch]$Forzar
)
$ErrorActionPreference = 'Stop'
$Rama = __RAMA__
$RamaBase = __RAMA_BASE__
$Entrega = Split-Path -Parent $MyInvocation.MyCommand.Path
$Repos = @(
__REPOS__
)
$Datos = @(
__DATOS__
)

function Get-Sha([string]$Ruta) {
  if (Test-Path -LiteralPath $Ruta -PathType Leaf) { return (Get-FileHash -Algorithm SHA256 -LiteralPath $Ruta).Hash.ToLower() }
  return ''
}
function Invoke-Git([string]$Dir, [string[]]$Argumentos) {
  # En Windows PowerShell 5.1, con 'Stop' el stderr de git redirigido (2>&1) sería un error terminante: aquí se
  # decide por el código de salida.
  $ErrorActionPreference = 'Continue'
  $salida = & git -C $Dir @Argumentos 2>&1
  return @{ Codigo = $LASTEXITCODE; Salida = (($salida | ForEach-Object { "$_" }) -join "`n").Trim() }
}
function Stop-Entrega([string]$Mensaje) { Write-Host "ERROR: $Mensaje" -ForegroundColor Red; exit 1 }

# 1. Comprobaciones previas de TODOS los repos, antes de tocar ninguno.
foreach ($r in $Repos) {
  $dir = Join-Path $Raiz $r.Ruta
  $r.Dir = $dir
  if (-not (Test-Path -LiteralPath $dir -PathType Container)) { Stop-Entrega "no existe el repo $($r.Nombre) en $dir" }
  if ((Invoke-Git $dir @('rev-parse', '--git-dir')).Codigo -ne 0) { Stop-Entrega "$dir no es un repositorio git" }
  if ($Fetch) { $f = Invoke-Git $dir @('fetch', 'origin'); if ($f.Codigo -ne 0) { Stop-Entrega "$($r.Nombre): git fetch falló: $($f.Salida)" } }
  $actual = (Invoke-Git $dir @('rev-parse', '--abbrev-ref', 'HEAD')).Salida
  if ($actual -ne $Rama) { Stop-Entrega "$($r.Nombre) está en la rama '$actual'; haz checkout de '$Rama' (creada desde $RamaBase)" }
  if ((Invoke-Git $dir @('rev-parse', '--verify', '--quiet', "$RamaBase^{commit}")).Codigo -ne 0) { Stop-Entrega "$($r.Nombre): no existe $RamaBase (git fetch origin, o usa -Fetch)" }
  if ((Invoke-Git $dir @('merge-base', '--is-ancestor', $RamaBase, 'HEAD')).Codigo -ne 0) { Stop-Entrega "$($r.Nombre): $Rama no desciende de $RamaBase" }
  $estado = (Invoke-Git $dir @('status', '--porcelain')).Salida
  if ($estado) { Stop-Entrega "$($r.Nombre) tiene cambios sin commit:`n$estado" }
  foreach ($a in $r.Archivos) {
    if ($a.Accion -ne 'eliminar') {
      $origen = Join-Path $Entrega $a.Origen
      if ((Get-Sha $origen) -ne $a.ShaDespues) { Stop-Entrega "archivo de la entrega alterado o ausente: $($a.Origen)" }
    }
    $destino = Join-Path $dir $a.Destino
    $actualSha = Get-Sha $destino
    if ($actualSha -ne $a.ShaAntes) {
      Stop-Entrega "$($r.Nombre)\$($a.Destino) cambió desde que se preparó la entrega (sha256 $actualSha, se esperaba '$($a.ShaAntes)'). Vuelve a correr tools/entrega_docker_colombia.py"
    }
  }
}

# 1b. HF-172: datos para el lookupHome (CSV de catálogos nuevos), comprobados antes de tocar nada.
foreach ($d in $Datos) {
  $origen = Join-Path $Entrega $d.Origen
  if ((Get-Sha $origen) -ne $d.Sha) { Stop-Entrega "archivo de datos de la entrega alterado o ausente: $($d.Origen)" }
  $d.Destino = ''
  $d.Accion = 'manual'
  if ($Lookups) {
    if (-not (Test-Path -LiteralPath $Lookups -PathType Container)) { Stop-Entrega "no existe la carpeta de lookups $Lookups" }
    $d.Destino = Join-Path $Lookups $d.Archivo
    $actualSha = Get-Sha $d.Destino
    if ($d.Tipo -eq 'catalogo_199_filas') {
      # HF-178: se agregan al 199 existente solo las filas cuyo code/text (columna 16) no está.
      if (-not $actualSha) { Stop-Entrega "no existe $($d.Destino): el 199 del lookupHome debe existir antes de agregarle filas" }
      $presentes = @{}
      foreach ($l in [System.IO.File]::ReadAllLines($d.Destino)) { $c = $l.Split(';'); if ($c.Count -ge 16) { $presentes[$c[15].Trim()] = $true } }
      $nuevas = @()
      $lineas = [System.IO.File]::ReadAllLines($origen)
      for ($i = 1; $i -lt $lineas.Count; $i++) {
        $c = $lineas[$i].Split(';')
        if ($c.Count -ge 16 -and -not $presentes.ContainsKey($c[15].Trim())) { $nuevas += $lineas[$i] }
      }
      $d.Filas = $nuevas
      if ($nuevas.Count -eq 0) { $d.Accion = 'sin_cambios' } else { $d.Accion = "agregar $($nuevas.Count) filas" }
      continue
    }
    if (-not $actualSha) { $d.Accion = 'crear' }
    elseif ($actualSha -eq $d.Sha) { $d.Accion = 'sin_cambios' }
    elseif ($Forzar) { $d.Accion = 'reemplazar' }
    else { Stop-Entrega "$($d.Destino) ya existe con otro contenido; revísalo o usa -Forzar (se guarda una copia)" }
  }
}

# 2. Plan.
Write-Host "Plan de entrega ($Rama, base $RamaBase):" -ForegroundColor Cyan
foreach ($r in $Repos) {
  Write-Host "  $($r.Nombre) [$($r.Etapas)] -> $($r.Dir)"
  foreach ($a in $r.Archivos) { Write-Host ("    {0,-11} {1}" -f $a.Accion, $a.Destino) }
  foreach ($v in $r.Verificar) { Write-Host "    VERIFICAR: $v" -ForegroundColor Yellow }
}
foreach ($d in $Datos) {
  if ($d.Accion -eq 'manual') { Write-Host "  DATOS: copia $($d.Origen) al lookupHome del ambiente ANTES de correr (o usa -Lookups <carpeta>)" -ForegroundColor Yellow }
  else { Write-Host ("  DATOS {0,-11} {1}" -f $d.Accion, $d.Destino) }
}
if ($Simular) { Write-Host 'SIMULACIÓN: todas las comprobaciones pasaron; no se cambió nada.' -ForegroundColor Green; exit 0 }
if (-not $SinConfirmar) {
  $resp = Read-Host 'Escribe SI para aplicar (copiar y hacer commit, sin push)'
  if ($resp -ne 'SI') { Write-Host 'Cancelado: no se cambió nada.'; exit 0 }
}

# 3. Aplicación: commit previo anotado, copia, verificación y un commit por repo (sin push).
$fecha = Get-Date -Format 'yyyyMMdd-HHmmss'
$rollback = Join-Path $Entrega "rollback-$fecha.txt"
$hechos = @()
try {
  foreach ($r in $Repos) {
    $r.Previo = (Invoke-Git $r.Dir @('rev-parse', 'HEAD')).Salida
    Add-Content -LiteralPath $rollback -Value "git -C `"$($r.Dir)`" reset --hard $($r.Previo)   # $($r.Nombre)"
  }
  foreach ($d in $Datos) {
    if ($d.Tipo -eq 'catalogo_199_filas' -and $d.Filas -and $d.Filas.Count -gt 0) {
      Copy-Item -LiteralPath $d.Destino -Destination "$($d.Destino).antes-$fecha" -Force
      $texto = [System.IO.File]::ReadAllText($d.Destino)
      $fin = if ($texto.Contains("`r`n")) { "`r`n" } else { "`n" }
      $prefijo = if ($texto.Length -gt 0 -and -not $texto.EndsWith("`n")) { $fin } else { '' }
      [System.IO.File]::AppendAllText($d.Destino, $prefijo + (($d.Filas -join $fin) + $fin), (New-Object System.Text.UTF8Encoding($false)))
      Add-Content -LiteralPath $rollback -Value "# 199: $($d.Filas.Count) filas agregadas a $($d.Destino) (copia previa: $($d.Destino).antes-$fecha)"
      continue
    }
    if ($d.Accion -eq 'crear' -or $d.Accion -eq 'reemplazar') {
      if ($d.Accion -eq 'reemplazar') { Copy-Item -LiteralPath $d.Destino -Destination "$($d.Destino).antes-$fecha" -Force }
      Copy-Item -LiteralPath (Join-Path $Entrega $d.Origen) -Destination $d.Destino -Force
      if ((Get-Sha $d.Destino) -ne $d.Sha) { throw "la copia de $($d.Archivo) al lookupHome no quedó íntegra" }
      Add-Content -LiteralPath $rollback -Value "# lookup $($d.Accion): $($d.Destino)"
    }
  }
  foreach ($r in $Repos) {
    $hechos += $r
    foreach ($a in $r.Archivos) {
      $destino = Join-Path $r.Dir $a.Destino
      if ($a.Accion -eq 'eliminar') {   # HF-178
        $g = Invoke-Git $r.Dir @('rm', '--quiet', '--', $a.Destino)
        if ($g.Codigo -ne 0) { throw "git rm $($a.Destino): $($g.Salida)" }
        continue
      }
      $padre = Split-Path -Parent $destino
      if (-not (Test-Path -LiteralPath $padre)) { New-Item -ItemType Directory -Force -Path $padre | Out-Null }
      Copy-Item -LiteralPath (Join-Path $Entrega $a.Origen) -Destination $destino -Force
      if ((Get-Sha $destino) -ne $a.ShaDespues) { throw "la copia de $($a.Destino) no quedó íntegra" }
      $g = Invoke-Git $r.Dir @('add', '--', $a.Destino)
      if ($g.Codigo -ne 0) { throw "git add $($a.Destino): $($g.Salida)" }
    }
    $c = Invoke-Git $r.Dir @('commit', '-m', "EDF: entrega __FUENTE__ ($($r.Etapas)) generada por el framework EDF __VERSION__ (HF-166)")
    if ($c.Codigo -ne 0) { throw "git commit en $($r.Nombre): $($c.Salida)" }
    Write-Host "  commit en $($r.Nombre): $((Invoke-Git $r.Dir @('rev-parse', '--short', 'HEAD')).Salida)" -ForegroundColor Green
  }
} catch {
  Write-Host "ERROR: $($_.Exception.Message). Se deshacen los repos tocados." -ForegroundColor Red
  foreach ($r in $hechos) {
    Invoke-Git $r.Dir @('reset', '--hard', $r.Previo) | Out-Null
    foreach ($a in $r.Archivos) {
      if ($a.Accion -eq 'crear') { Remove-Item -LiteralPath (Join-Path $r.Dir $a.Destino) -Force -ErrorAction SilentlyContinue }
    }
  }
  exit 1
}
Write-Host "Listo. Sin push. Rollback: ver $rollback (git reset --hard al commit previo de cada repo)." -ForegroundColor Cyan
"""


def plan_md(repos: dict, rama: str, rama_base: str, fuente: str, datos: dict | None = None) -> str:
    lineas = [f"# Plan de entrega de {fuente} (HF-166)", "",
              f"Rama de trabajo: `{rama}` (debe descender de `{rama_base}`). Sin push.", "",
              f"Aplicar en Windows: `./entregar-{fuente}.ps1 -Simular` y después `./entregar-{fuente}.ps1`.", "",
              "Rollback: `git -C <repo> reset --hard <commit previo>`; el script anota los commits previos en "
              "`rollback-<fecha>.txt` y, si falla a mitad, deshace solo los repos que tocó.", ""]
    if datos:   # HF-172
        lineas += ["## Datos para el lookupHome (fuera de los repos)", "",
                   "Copiar ANTES de aplicar los bloques de lookups (si falta el CSV, el job de la etapa puede caer para "
                   f"todas las fuentes). Con `./entregar-{fuente}.ps1 -Lookups <carpeta>` el script los copia.", "",
                   "| Archivo | Tabla | Etapas | sha256 | Evidencia |", "|---|---|---|---|---|"]
        lineas += [f"| `datos/lookups/{d['archivo']}` | {d.get('tabla') or ''} | {', '.join(d['etapas'])} | "
                   f"`{d['sha'][:12]}…` | {d.get('evidencia') or ''} |" for d in datos.values()]
        lineas.append("")
    for r in repos.values():
        lineas += [f"## {r['repo']} ({', '.join(r['etapas'])})", ""]
        if r.get("rama_actual") and r["rama_actual"] != rama:
            lineas += [f"> Aviso: el repo está hoy en `{r['rama_actual']}`; el script exige `{rama}`.", ""]
        lineas += ["| Acción | Archivo | Detalle |", "|---|---|---|"]
        lineas += [f"| {a['accion']} | `{a['ruta']}` | {a['detalle']} |" for a in r["archivos"].values()]
        lineas.append("")
        if r.get("pendientes"):   # HF-178
            lineas += [("> **No subir a QA todavía**: hay pendientes externos sin resolver." if r.get("bloquea_qa")
                        else "> Pendientes externos:"), ""]
            lineas += [f"- `{p['id']}`: {p['que']} (bloquea: {p.get('bloquea', '')})" for p in r["pendientes"]] + [""]
        if r.get("verificar"):
            lineas += ["Verificar antes de aplicar:", ""] + [f"- {v}" for v in r["verificar"]] + [""]
    return "\n".join(lineas)


def escribir(repos: dict, salida: Path, destino: Path, rama: str, rama_base: str, version: str,
             datos: dict | None = None) -> dict:
    if salida.exists() and any(salida.iterdir()):
        if not (salida / MARCA_SALIDA).is_file():
            raise ErrorEntrega(f"{salida} no está vacía y no es una entrega anterior: elige otra carpeta")
        shutil.rmtree(salida)
    fuente = next((r["fuente"] for r in repos.values() if r.get("fuente")), "ingesta")
    plan = {"formato": "edf-plan-entrega/1", "framework": version, "rama": rama, "rama_base": rama_base,
            "fuente": fuente, "generado": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"), "repos": []}
    for r in repos.values():
        entrada = {"repo": r["repo"], "carpeta": str(r["dir"].relative_to(destino)).replace("\\", "/"),
                   "etapas": r["etapas"], "rama_actual": r.get("rama_actual"),
                   "verificar": r.get("verificar") or [], "archivos": []}
        for a in r["archivos"].values():
            entrada["archivos"].append({k: a[k] for k in ("ruta", "accion", "etapa", "sha_antes", "sha_despues",
                                                          "detalle")})
            if a["accion"] not in ("sin_cambios", "eliminar"):
                ruta = salida / "archivos" / r["repo"] / a["ruta"]
                ruta.parent.mkdir(parents=True, exist_ok=True)
                ruta.write_bytes(a["contenido"])
        plan["repos"].append(entrada)
    for d in (datos or {}).values():   # HF-172
        ruta = salida / "datos" / "lookups" / d["archivo"]
        ruta.parent.mkdir(parents=True, exist_ok=True)
        ruta.write_bytes(d["contenido"])
    if datos:
        plan["datos"] = [{k: d.get(k) for k in ("archivo", "tabla", "sha", "etapas", "evidencia", "tipo")}
                         for d in datos.values()]
    (salida / MARCA_SALIDA).write_text(json.dumps(plan, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (salida / "plan.md").write_text(plan_md(repos, rama, rama_base, fuente, datos), encoding="utf-8")
    ps1 = guion_powershell(repos, destino, rama, rama_base, fuente, version, datos)
    (salida / f"entregar-{fuente}.ps1").write_bytes(b"\xef\xbb\xbf" + ps1.encode("utf-8"))   # BOM: Windows PS 5.1
    return plan


def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--expediente", type=Path, required=True, help="carpeta del expediente (con propuestas/<etapa>)")
    ap.add_argument("--destino", type=Path, required=True,
                    help="raíz de PoryectoDocker (oxygen-<etapa>/oxygen-<etapa>) o carpeta de repos (oxygen-<etapa>)")
    ap.add_argument("--salida", type=Path, required=True, help="carpeta de entrega a crear")
    ap.add_argument("--rama", default=RAMA)
    ap.add_argument("--rama-base", default=RAMA_BASE)
    args = ap.parse_args(argv)
    for stream in (sys.stdout, sys.stderr):
        try:
            stream.reconfigure(encoding="utf-8")
        except (AttributeError, OSError):
            pass
    try:
        destino = args.destino.resolve()
        if not destino.is_dir():
            raise ErrorEntrega(f"no existe --destino {destino}")
        salida = args.salida.resolve()
        if salida == destino or destino in salida.parents:
            raise ErrorEntrega("--salida no puede estar dentro de --destino (la herramienta no escribe en los repos)")
        version = (Path(__file__).resolve().parent.parent / "VERSION").read_text(encoding="utf-8").strip()
        repos = preparar(args.expediente.resolve(), destino)
        datos = preparar_datos(args.expediente.resolve())
        plan = escribir(repos, salida, destino, args.rama, args.rama_base, version, datos)
    except ErrorEntrega as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        return 1
    except (OSError, json.JSONDecodeError, KeyError) as exc:
        print(f"ERROR: {exc!r}", file=sys.stderr)
        return 2
    for r in plan["repos"]:
        print(f"{r['repo']} ({', '.join(r['etapas'])}):")
        for a in r["archivos"]:
            print(f"  {a['accion']:<11} {a['ruta']}  {a['detalle']}")
    for d in plan.get("datos") or []:
        print(f"datos (lookupHome): datos/lookups/{d['archivo']} ({', '.join(d['etapas'])})")
    print(f"OK: entrega en {args.salida} (plan.md, entregar-{plan['fuente']}.ps1). Nada se escribió en los repos.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
