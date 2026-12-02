"""Regresión de HF-153: el código Scala que generan las skills no usa los marcadores {} de SLF4J.

Desde Scala, `logger.warn("... {} ... {}", a, b)` es ambiguo entre warn(String, Object, Object) y
warn(String, Object...) y la compilación falla («ambiguous reference to overloaded definition»). Lo detectó la
compilación de SISBENCurationProcessor en el ambiente de Experian. Las plantillas usan interpolación (s"...").
"""
import re
from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parent.parent
SKILLS = RAIZ / ".kiro/skills"
CORRIDA = RAIZ / "ejecuciones/sisben-e2e-v2/expedientes/sisben/propuestas"

# Literal SIN prefijo s/f/raw que contiene {} como primer argumento de una llamada al logger.
LLAMADA_CON_MARCADORES = re.compile(
    r'\blogger\.(?:trace|debug|info|warn|error)\(\s*"(?:[^"\\]|\\.)*\{\}', re.MULTILINE)


def llamadas_con_marcadores(texto: str) -> list[str]:
    return [m.group(0) for m in LLAMADA_CON_MARCADORES.finditer(texto)]


def archivos_scala():
    rutas = list(SKILLS.glob("*/assets/templates/**/*.scala.tpl"))
    rutas += list(SKILLS.glob("*/assets/examples/**/*.scala"))
    if CORRIDA.exists():
        rutas += list(CORRIDA.glob("**/*.scala"))
    return sorted(rutas)


def test_hay_archivos_que_revisar():
    nombres = {p.name for p in archivos_scala()}
    assert "CurationProcessor.scala.tpl" in nombres
    assert "ValidationProcessor.scala.tpl" in nombres


@pytest.mark.parametrize("ruta", archivos_scala(), ids=lambda p: str(p.relative_to(RAIZ)))
def test_sin_marcadores_slf4j_en_scala_generado(ruta):
    encontradas = llamadas_con_marcadores(ruta.read_text(encoding="utf-8"))
    assert not encontradas, (
        f"HF-153: {ruta.relative_to(RAIZ)} llama al logger con marcadores {{}}; use interpolación s\"...\": "
        f"{encontradas}")


@pytest.mark.parametrize("linea,esperado", [
    ('logger.warn("Lookup {}: {} claves", tabla, n)', True),
    ('logger.error("Error en {}", id)', True),
    ('logger.warn(s"Lookup $tabla: $n claves")', False),
    ('logger.error(s"Error en ${e.getClass.getName}")', False),
    ('logger.info("sin marcadores")', False),
])
def test_control_del_detector(linea, esperado):
    assert bool(llamadas_con_marcadores(linea)) is esperado
