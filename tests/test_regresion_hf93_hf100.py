"""Regresión de 1.9.17: HF-93 a HF-99 (INT-001 de la corrida SISBEN v2) y la parte documental de HF-100 (AUD-E0-11).

La parte mecánica de HF-100 (avisos de `render_templates.py --solo-verificar`) está en
edf-validation/scripts/tests/test_correcciones_1917.py.
"""
import json
from pathlib import Path

import jsonschema

RAIZ = Path(__file__).resolve().parent.parent
KIRO = RAIZ / ".kiro"
ST = KIRO / "steering"
ANA = KIRO / "skills" / "edf-analisis"
ORQ = KIRO / "skills" / "edf-orquestador"
TPL = ANA / "assets" / "templates"


def leer(ruta: Path) -> str:
    return ruta.read_text(encoding="utf-8")


def plano(texto: str) -> str:
    return " ".join(texto.split())


def fila(texto: str, inicio: str) -> str:
    return next(l for l in texto.splitlines() if l.startswith(inicio))


def artefactos_statecalc() -> dict:
    seed = json.loads(leer(ORQ / "templates" / "estado-ingesta.seed.json"))
    jsonschema.validate(seed, json.loads(leer(ORQ / "templates" / "estado-ingesta.schema.json")))
    sc = next(e for e in seed["etapas"] if e["id"] == "state_calculation")
    return {a["id"]: a["nombre"] for a in sc["artefactos"]}


# ── HF-93: la semilla es coherente con HF-88 ──

def test_hf93_semilla_sin_calculated_ni_nashorn():
    arts = artefactos_statecalc()
    f, ca1 = arts["ART-071"], arts["ART-073"]
    assert "CALCULATED solo sobre" not in f and "nunca CALCULATED (JDK 17)" in f and "aliases" in f
    assert "Nashorn" not in ca1 and "OQ-TR-2" not in ca1 and "JDK 17" in ca1
    assert "PIN de otra fuente sin la seccion" not in ca1
    assert "un PIN sin eventos de la ingesta recibe la seccion con valores nulos" in ca1
    assert "si el XPM o Hydration descarta secciones con todos sus valores nulos" in ca1
    assert "HF-93" in ca1
    c04 = plano(leer(ORQ / "references" / "04-contratos-por-skill.md"))
    assert "un caso de PIN de otra fuente |" not in c04 and "recibe la sección con nulos" in c04


# ── HF-94: reusePIN = false solo en el job propio ──

def test_hf94_reuse_pin_false_solo_en_job_propio():
    lex = fila(leer(ST / "02-lexico-edf.md"), "| **`reusePIN`** |")
    assert "`false` para una ingesta nueva |" not in lex
    for texto in (lex, plano(leer(ST / "03-pipeline.md")), plano(leer(ST / "07-contratos-frontera.md"))):
        assert "`false` solo en el **job propio** de una ingesta nueva" in texto
        assert "se hereda y no se escribe (HF-57)" in texto and "`brief-herencia-pin.md` §6" in texto
    assert "- `reusePIN = false` para una ingesta nueva." not in leer(ST / "07-contratos-frontera.md")
    assert "que es `false` para una ingesta nueva. `[C]`" not in leer(ST / "03-pipeline.md")
    p00 = plano(leer(ORQ / "prompts" / "00-iniciar-ingesta.md"))
    assert "(`false` en ingesta nueva)" not in p00
    assert "En **modo Colombia** (job compartido) el valor se hereda del job y no se escribe" in p00 and "(HF-94)" in p00


# ── HF-95: BDIIREGI deja de ser [C] ──

def test_hf95_bdiiregi_sin_implementacion_no_es_c():
    lex = leer(ST / "02-lexico-edf.md")
    b = fila(lex, "| **BDIIREGI** |")
    assert "`[A:bdiiregi-pinning]`" in b and "**Sin implementación en el código**" in b and "| `[C]` |" not in b
    assert "con validación contra Registraduría. Tiene" not in lex
    p03 = fila(leer(ST / "03-pipeline.md"), "| 4 | Pinning |")
    assert "`[A:bdiiregi-pinning]`" in p03 and "no tiene implementación en el código" in p03
    t07 = leer(ST / "07-contratos-frontera.md")
    assert "- Matching por `NearNeighborKeys`; validación binaria contra Registraduría (`BDIIREGI`)." not in t07
    assert "**no tiene implementación**" in t07 and "| 15 | Validación contra BDIIREGI" in t07
    assert "decisiones-pendientes.md` §3" in t07


# ── HF-96: paso de JDK 17 en la detección de ambigüedades ──

def test_hf96_paso_jdk17_y_version():
    t = leer(ANA / "references" / "deteccion-ambiguedades.md")
    assert "| Versión | 1.1.0" in t
    paso = plano(t[t.index("7c. **State Calculation en JDK 17 (HF-96).**"):t.index("8. Clasificar")])
    for frase in ("ningún campo `CALCULATED` ni sección con `where`", "la separación por fuente se hace sin `where`",
                  "`plugin.recentBy`", "recibe la sección con todos sus valores nulos",
                  "`CalculationStateCalculator.scala:146-163`", "`[PM]` del fork", "bloqueante de `state_calculation`"):
        assert frase in paso, frase


# ── HF-97: plantilla de contexto con supuestos de 04 §6 y riesgos con nivel y etapa ──

def test_hf97_columnas_de_supuestos_y_riesgos():
    t = leer(TPL / "contexto-ingesta.md.tpl")
    sup = t[t.index("## 5. Supuestos"):t.index("## 6.")]
    cab = next(l for l in sup.splitlines() if l.startswith("| ID"))
    for col in ("`SUP-<tipo>-<NNN>`", "Por qué se asume", "Dueño", "Fecha límite", "Consecuencia si es falso",
                "Artefactos que dependen de él"):
        assert col in cab, col
    assert len(cab.strip("|").split("|")) == 7
    rg = t[t.index("## 7. Riesgos"):t.index("## Checklist")]
    cab = next(l for l in rg.splitlines() if l.startswith("| ID"))
    for col in ("Nivel", "Etapa afectada", "Estado", "Fuente"):
        assert f"| {col} |" in cab, col
    # los niveles de la plantilla son los del esquema del expediente
    esquema = json.loads(leer(ORQ / "templates" / "estado-ingesta.schema.json"))
    assert {"nivel", "etapa_afectada"} <= set(esquema["$defs"]["riesgo"]["properties"])
    assert "`bajo` / `medio` / `alto` / `critico`" in rg


# ── HF-98: sección de campos que agrega el proceso ──

def test_hf98_mapeo_tiene_campos_del_proceso():
    t = leer(TPL / "mapeo-campos.md.tpl")
    sec = t[t.index("## Campos que agrega el proceso"):t.index("## Notas por campo")]
    assert "`standardizedId*`" in sec and "constantes" in sec and "§2.1" in sec and "HF-98" in sec
    assert next(l for l in sec.splitlines() if l.startswith("| # | Nombre curado |"))
    assert "No cuentan en la cobertura de campos de la fuente" in sec


# ── HF-99: --dir para una corrida fuera de la raíz ──

def test_hf99_skill_indica_dir():
    s = plano(leer(ANA / "SKILL.md"))
    assert "`python3 tools/verificar-insumo-pinning.py --dir <carpeta-de-insumos>` (HF-99" in s
    assert "`python3 tools/verificar-claves.py --dir <carpeta-de-insumos>` (HF-99)" in s
    p08 = plano(leer(ORQ / "prompts" / "08-registrar-artefactos.md"))
    assert "`python3 tools/validar-expediente.py <expediente>/estado-ingesta.json --cruzado <expediente>/bitacora.md` (HF-99)" in p08
    for tool in ("verificar-claves.py", "verificar-insumo-pinning.py"):
        assert "--dir" in leer(RAIZ / "tools" / tool)


# ── HF-100: checklist de Validation en el Modo 2 de edf-analisis ──

def test_hf100_analisis_aplica_el_checklist_de_validation():
    s = plano(leer(ANA / "SKILL.md"))
    paso = s[s.index("Insumo de Validation (HF-100)"):]
    for frase in ("`--solo-verificar` no basta", "`edf-validation/assets/checklist-entrega.md` §1-§2",
                  "`supuestos_resueltos`", "`periodo_no_futuro`", "`tipo: solo_ceros`", "**desviación**",
                  "nunca «Desviaciones: ninguna»", "`archivo.nombre.reglas_fecha_no_aplican`", "`lista_literal_intencional`"):
        assert frase in paso, frase
