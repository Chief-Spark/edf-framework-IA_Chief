#!/usr/bin/env python3
"""Edición TEXTUAL de archivos HOCON y JSON ajenos (HF-161, HF-163, HF-166). Módulo, no CLI.

Los archivos de configuración del ambiente de integración (validation-application.conf, el inner de Curation, el GDD
y el foundation de Colombia) son de otro equipo: no se reformatean. Aquí no hay `json.dump` del archivo completo ni
un parser HOCON que reescriba: se ubica el punto exacto con un escáner que respeta cadenas y comentarios, y se
inserta o se reemplaza SOLO el elemento de la ingesta. Todo lo demás queda byte a byte igual (finales de línea CRLF o
LF y BOM incluidos).

Operaciones:
  - lookups_registrados(texto)                    tableName -> índices (keys[].index) de un archivo de lookups HOCON
  - insertar_elemento_hocon(texto, lista, bloque, clave, despues_de)
                                                  inserta un objeto `{...}` en la lista `<lista> = [ ... ]`; si ya hay
                                                  un elemento con el mismo valor de `clave` (filePattern, tableName)
                                                  lo REEMPLAZA (el motor indexa por esa clave: dos iguales se pisan)
  - insertar_cadena_lista(texto, lista, valor, despues_de)
                                                  agrega una cadena a una lista HOCON de cadenas (calculationConfigurations)
  - insertar_campos_json(texto, campos, arreglo, clave, comparar)
                                                  agrega objetos al arreglo `"fields"` de un JSON con la sangría del
                                                  archivo; omite los que ya existen iguales y falla si existen distintos

Errores: ErrorEdicion (mensaje en español). Sin dependencias fuera de la biblioteca estándar.
"""
from __future__ import annotations

import json
import re
from dataclasses import dataclass

BOM = "﻿"


class ErrorEdicion(Exception):
    """La edición no se puede hacer sin riesgo (lista no encontrada, choque, JSON inválido...)."""


# ----------------------------------------------------------------------------------------------- utilidades
def eol(texto: str) -> str:
    """Fin de línea dominante del archivo (CRLF si aparece alguno)."""
    return "\r\n" if "\r\n" in texto else "\n"


def separar_bom(texto: str) -> tuple[str, str]:
    return (BOM, texto[1:]) if texto.startswith(BOM) else ("", texto)


def _sangria_linea(texto: str, pos: int) -> str:
    ini = texto.rfind("\n", 0, pos) + 1
    m = re.match(r"[ \t]*", texto[ini:])
    return m.group(0) if m else ""


def _reindentar(bloque: str, sangria: str, fin: str) -> str:
    lineas = bloque.strip("\r\n").replace("\r\n", "\n").split("\n")
    base = min((len(l) - len(l.lstrip(" \t")) for l in lineas if l.strip()), default=0)
    return fin.join((sangria + l[base:]) if l.strip() else "" for l in lineas)


@dataclass
class _Token:
    tipo: str       # "{", "}", "[", "]", "cadena"
    ini: int
    fin: int        # exclusivo


def _tokens(texto: str, hocon: bool = True) -> list[_Token]:
    """Llaves, corchetes y cadenas fuera de comentarios. HOCON: comentarios `//` y `#` hasta el fin de línea y cadenas
    triples. JSON: solo cadenas."""
    out: list[_Token] = []
    i, n = 0, len(texto)
    while i < n:
        c = texto[i]
        if hocon and (c == "#" or texto.startswith("//", i)):
            j = texto.find("\n", i)
            i = n if j < 0 else j
            continue
        if hocon and texto.startswith('"""', i):
            j = texto.find('"""', i + 3)
            if j < 0:
                raise ErrorEdicion("cadena triple sin cerrar")
            while texto.startswith('"', j + 3):
                j += 1
            out.append(_Token("cadena", i, j + 3))
            i = j + 3
            continue
        if c == '"':
            j = i + 1
            while j < n and texto[j] != '"':
                j += 2 if texto[j] == "\\" else 1
            if j >= n:
                raise ErrorEdicion("cadena sin cerrar")
            out.append(_Token("cadena", i, j + 1))
            i = j + 1
            continue
        if c in "{}[]":
            out.append(_Token(c, i, i + 1))
        i += 1
    return out


def _cierre(tokens: list[_Token], k: int) -> int:
    """Índice del token que cierra el `{` o `[` de tokens[k]."""
    pares = {"{": "}", "[": "]"}
    pila = [tokens[k].tipo]
    for j in range(k + 1, len(tokens)):
        t = tokens[j].tipo
        if t in pares:
            pila.append(t)
        elif t in ("}", "]"):
            if not pila or pares[pila[-1]] != t:
                raise ErrorEdicion("llaves o corchetes desbalanceados")
            pila.pop()
            if not pila:
                return j
    raise ErrorEdicion("llave o corchete sin cerrar")


def _lista_hocon(texto: str, lista: str) -> tuple[list[_Token], int, int]:
    """(tokens, índice del `[`, índice del `]`) de la PRIMERA lista `<lista> = [` fuera de comentarios."""
    tokens = _tokens(texto)
    rx = re.compile(r"(?:^|[\s{,])" + re.escape(lista) + r"\s*[=:]?\s*$")
    for k, t in enumerate(tokens):
        if t.tipo == "[" and rx.search(texto[max(0, t.ini - len(lista) - 40):t.ini]):
            # descarta una coincidencia dentro de un comentario de la misma línea
            ini_linea = texto.rfind("\n", 0, t.ini) + 1
            previo = texto[ini_linea:t.ini]
            if "#" in previo or "//" in previo:
                continue
            return tokens, k, _cierre(tokens, k)
    raise ErrorEdicion(f"no se encontró la lista `{lista} = [` en el archivo")


def _elementos(tokens: list[_Token], k_ini: int, k_fin: int) -> list[tuple[int, int]]:
    """(índice token `{`, índice token `}`) de los objetos de primer nivel de la lista."""
    out, k = [], k_ini + 1
    while k < k_fin:
        if tokens[k].tipo == "{":
            c = _cierre(tokens, k)
            out.append((k, c))
            k = c + 1
        elif tokens[k].tipo == "[":
            k = _cierre(tokens, k) + 1
        else:
            k += 1
    return out


def _valor_clave(fragmento: str, clave: str) -> str | None:
    m = re.search(r"(?:^|[\s{,])" + re.escape(clave) + r"\s*[=:]\s*(\"(?:[^\"\\]|\\.)*\")", fragmento)
    return json.loads(m.group(1)) if m else None


def _sin_comentarios(fragmento: str) -> str:
    """Quita comentarios de línea (fuera de cadenas) para buscar claves solo en el contenido activo."""
    out, i, n = [], 0, len(fragmento)
    while i < n:
        c = fragmento[i]
        if c == '"':
            j = i + 1
            while j < n and fragmento[j] != '"':
                j += 2 if fragmento[j] == "\\" else 1
            out.append(fragmento[i:j + 1])
            i = j + 1
        elif c == "#" or fragmento.startswith("//", i):
            j = fragmento.find("\n", i)
            i = n if j < 0 else j
        else:
            out.append(c)
            i += 1
    return "".join(out)


# ------------------------------------------------------------------------------------------- lookups HOCON
def lookups_registrados(texto: str, lista: str = "lookups") -> dict[str, list[list[str]]]:
    """tableName -> lista de definiciones; cada definición es su lista de índices (keys[].index). Un tableName repetido
    aparece con varias definiciones (el motor se queda con una; HF-54)."""
    _, texto = separar_bom(texto)
    tokens, a, b = _lista_hocon(texto, lista)
    out: dict[str, list[list[str]]] = {}
    for k1, k2 in _elementos(tokens, a, b):
        cuerpo = _sin_comentarios(texto[tokens[k1].ini:tokens[k2].fin])
        tabla = _valor_clave(cuerpo, "tableName")
        if tabla is None:
            continue
        indices = [json.loads(m) for m in re.findall(r"index\s*[=:]\s*(\"(?:[^\"\\]|\\.)*\")", cuerpo)]
        out.setdefault(tabla, []).append(indices)
    return out


# ------------------------------------------------------------------------------------------- inserción HOCON
def insertar_elemento_hocon(texto: str, lista: str, bloque: str, clave: str,
                            despues_de: str | None = None) -> tuple[str, str]:
    """Inserta el objeto `bloque` (texto `{...}`, con comentarios opcionales antes) en `<lista> = [ ... ]`.

    Si un elemento de la lista tiene el mismo valor de `clave` que el bloque, lo reemplaza ("reemplazado"). Si no, lo
    inserta después del elemento cuyo texto contiene `despues_de` (sin distinguir mayúsculas) o, si no hay, después
    del último ("insertado"). Devuelve (texto nuevo, acción)."""
    bom, cuerpo = separar_bom(texto)
    fin = eol(cuerpo)
    valor = _valor_clave(_sin_comentarios(bloque), clave)
    if valor is None:
        raise ErrorEdicion(f"el bloque a insertar no trae `{clave}`")
    tokens, a, b = _lista_hocon(cuerpo, lista)
    elems = _elementos(tokens, a, b)
    for k1, k2 in elems:
        actual = _valor_clave(_sin_comentarios(cuerpo[tokens[k1].ini:tokens[k2].fin]), clave)
        if actual == valor:
            ini, fin_e = tokens[k1].ini, tokens[k2].fin
            sangria = _sangria_linea(cuerpo, ini)
            nuevo = _reindentar(bloque, sangria, fin).lstrip(" \t")
            return bom + cuerpo[:ini] + nuevo + cuerpo[fin_e:], "reemplazado"
    if not elems:
        sangria_lista = _sangria_linea(cuerpo, tokens[a].ini)
        sangria = sangria_lista + "  "
        pos = tokens[a].fin
        nuevo = fin + _reindentar(bloque, sangria, fin)
        return bom + cuerpo[:pos] + nuevo + cuerpo[pos:], "insertado"
    ancla = elems[-1]
    if despues_de:
        for e in elems:
            if despues_de.lower() in cuerpo[tokens[e[0]].ini:tokens[e[1]].fin].lower():
                ancla = e
    k1, k2 = ancla
    sangria = _sangria_linea(cuerpo, tokens[k1].ini)
    pos = tokens[k2].fin
    resto = cuerpo[pos:]
    m = re.match(r"[ \t]*,", resto)
    nuevo_bloque = _reindentar(bloque, sangria, fin)
    if m:   # el ancla ya tiene coma: el nuevo va después de esa coma y lleva la suya
        pos += m.end()
        return bom + cuerpo[:pos] + fin + nuevo_bloque + "," + cuerpo[pos:], "insertado"
    siguiente = ancla != elems[-1]
    return (bom + cuerpo[:pos] + "," + fin + nuevo_bloque + ("," if siguiente else "") + cuerpo[pos:], "insertado")


def insertar_cadena_lista(texto: str, lista: str, valor: str, despues_de: str | None = None) -> tuple[str, str]:
    """Agrega `"valor"` a una lista HOCON de cadenas después del elemento `despues_de` (o al final). Si ya está, no
    cambia nada ("ya_existe")."""
    bom, cuerpo = separar_bom(texto)
    fin = eol(cuerpo)
    tokens, a, b = _lista_hocon(cuerpo, lista)
    cadenas = [t for t in tokens[a + 1:b] if t.tipo == "cadena"]
    valores = [json.loads(cuerpo[t.ini:t.fin]) for t in cadenas]
    if valor in valores:
        return texto, "ya_existe"
    literal = json.dumps(valor, ensure_ascii=False)
    if not cadenas:
        sangria = _sangria_linea(cuerpo, tokens[a].ini) + "  "
        pos = tokens[a].fin
        return bom + cuerpo[:pos] + fin + sangria + literal + cuerpo[pos:], "insertado"
    ancla = cadenas[-1]
    if despues_de and despues_de in valores:
        ancla = cadenas[valores.index(despues_de)]
    sangria = _sangria_linea(cuerpo, ancla.ini)
    pos = ancla.fin
    m = re.match(r"[ \t]*,", cuerpo[pos:])
    if m:
        pos += m.end()
        return bom + cuerpo[:pos] + fin + sangria + literal + "," + cuerpo[pos:], "insertado"
    siguiente = ancla is not cadenas[-1]
    return bom + cuerpo[:pos] + "," + fin + sangria + literal + ("," if siguiente else "") + cuerpo[pos:], "insertado"


# -------------------------------------------------------------------------------------------- inserción JSON
def _render_entrada(entrada: dict, sangria: str, paso: str, fin: str) -> str:
    lineas = json.dumps(entrada, ensure_ascii=False, indent=len(paso) or 2).split("\n")
    return fin.join(sangria + l for l in lineas)


def insertar_campos_json(texto: str, campos: list[dict], arreglo: str = "fields", clave: str = "name",
                         comparar: tuple[str, ...] = (), por_defecto: dict | None = None) -> tuple[str, dict]:
    """Agrega `campos` al final del arreglo `arreglo` de primer nivel con la sangría del archivo.

    Un campo cuyo `clave` ya existe igual (mismas claves `comparar`, o todo el objeto si `comparar` es vacío) se omite;
    si existe distinto, ErrorEdicion. `por_defecto` da el valor de una clave ausente al comparar (p. ej. handler ausente
    = LFP en el GDD, DomainDictionaryInternal). Un nombre que solo difiere en mayúsculas también es ErrorEdicion (N4: un
    consumidor que no distingue mayúsculas los confunde). Devuelve (texto, {"insertados": [...], "omitidos": [...]})."""
    bom, cuerpo = separar_bom(texto)
    fin = eol(cuerpo)
    try:
        datos = json.loads(cuerpo)
    except json.JSONDecodeError as exc:
        raise ErrorEdicion(f"el archivo destino no es JSON válido: {exc}") from None
    existentes = {f.get(clave): f for f in datos.get(arreglo) or [] if isinstance(f, dict)}
    minus = {str(k).lower(): k for k in existentes}
    insertar, omitidos = [], []
    for c in campos:
        nombre = c[clave]
        if nombre in existentes:
            previo = existentes[nombre]
            pd = por_defecto or {}
            val = lambda d, k: d.get(k, pd.get(k))  # noqa: E731
            iguales = all(val(previo, k) == val(c, k) for k in comparar) if comparar else previo == c
            if not iguales:
                distinto = {k: (val(previo, k), val(c, k)) for k in (comparar or c.keys()) if val(previo, k) != val(c, k)}
                raise ErrorEdicion(f"{nombre} ya existe en el destino con otro valor {distinto}: no se pisa (decisión "
                                   "humana)")
            omitidos.append(nombre)
            continue
        if str(nombre).lower() in minus:
            raise ErrorEdicion(f"{nombre} solo difiere en mayúsculas de {minus[str(nombre).lower()]} del destino (N4)")
        insertar.append(c)
    if not insertar:
        return texto, {"insertados": [], "omitidos": omitidos}
    tokens = _tokens(cuerpo, hocon=False)
    k_arr = None
    nivel = 0
    for k, t in enumerate(tokens):
        if t.tipo in "{[":
            nivel += 1
        elif t.tipo in "}]":
            nivel -= 1
        elif t.tipo == "cadena" and nivel == 1 and cuerpo[t.ini:t.fin] == json.dumps(arreglo):
            j = k + 1
            if j < len(tokens) and tokens[j].tipo == "[":
                k_arr = j
                break
    if k_arr is None:
        raise ErrorEdicion(f"no se encontró el arreglo \"{arreglo}\" de primer nivel")
    k_fin = _cierre(tokens, k_arr)
    elems = _elementos(tokens, k_arr, k_fin)
    if elems:
        k1, k2 = elems[-1]
        sangria = _sangria_linea(cuerpo, tokens[k1].ini)
        interior = cuerpo[tokens[k1].fin:tokens[k2].ini]
        m = re.search(r"\n([ \t]+)\"", interior)
        paso = (m.group(1)[len(sangria):] if m and m.group(1).startswith(sangria) else "  ") or "  "
        pos = tokens[k2].fin
    else:
        sangria = _sangria_linea(cuerpo, tokens[k_arr].ini) + "  "
        paso = "  "
        pos = tokens[k_arr].fin
    nuevos = ("," if elems else "") + "".join(fin + _render_entrada(c, sangria, paso, fin) if i == 0
                                               else "," + fin + _render_entrada(c, sangria, paso, fin)
                                               for i, c in enumerate(insertar))
    resultado = cuerpo[:pos] + nuevos + cuerpo[pos:]
    try:
        nuevos_datos = json.loads(resultado)
    except json.JSONDecodeError as exc:  # pragma: no cover - defensa: la inserción no debe romper el JSON
        raise ErrorEdicion(f"la inserción dejaría un JSON inválido: {exc}") from None
    if nuevos_datos[arreglo][:len(datos[arreglo])] != datos[arreglo]:  # pragma: no cover - defensa
        raise ErrorEdicion("la inserción cambiaría entradas existentes")
    return bom + resultado, {"insertados": [c[clave] for c in insertar], "omitidos": omitidos}
