"""Regresión documental de los defectos del framework hallados en la auditoría del insumo de State Calculation de la
corrida E2E SISBEN (1.9.11): HF-75 a HF-77 (`ejecuciones/sisben-e2e/auditorias/statecalc.md` §3).

Las herramientas (verificar-artefactos-etapa.py statecalc, verificar-claves.py; HF-73, HF-74 y la parte mecánica de
HF-75 y HF-77) tienen sus pruebas en test_verificar_artefactos_etapa.py y test_verificar_claves.py.
"""
import json
import re
from pathlib import Path

import yaml

RAIZ = Path(__file__).resolve().parent.parent
KIRO = RAIZ / ".kiro"
SC = KIRO / "skills" / "edf-statecalc"
ANA = KIRO / "skills" / "edf-analisis"
ORQ = KIRO / "skills" / "edf-orquestador"
SEED = ORQ / "templates" / "estado-ingesta.seed.json"
SCHEMA = ORQ / "templates" / "estado-ingesta.schema.json"
GOLDEN = SC / "evals" / "fixtures" / "golden"


def leer(ruta: Path) -> str:
    return ruta.read_text(encoding="utf-8")


def plano(texto: str) -> str:
    return " ".join(texto.split())


def skill() -> str:
    return leer(SC / "SKILL.md")


def _statecalc(estado: dict) -> dict:
    return next(e for e in estado["etapas"] if e["id"] == "state_calculation")


# ── HF-75: el CALCULATED lee el registro Foundation; el DERIVED de origen va declarado ──

def test_hf75_hf88_textos_ya_no_generan_calculated():
    """HF-75 (1.9.11) describía el CALCULATED con su DERIVED; HF-88 (1.9.16): JDK 17, solo DERIVED + aliases."""
    esquema = leer(SC / "references" / "esquema-foundation-calculation.md")
    logica = leer(ANA / "references" / "logica-statecalc.md")
    tpl = leer(SC / "assets" / "foundation-fields.json.template")
    calc = '{ "name": "personIdType", "dataType": "INTEGER", "type": "CALCULATED", "value": "return field.standardizedIdType" }'
    i = esquema.index(calc)                       # se conserva como ejemplo histórico del motor
    assert "histórico" in esquema[max(0, i - 900):i] and '"aliases": ["personIdType"]' in esquema
    assert "[S]` parcial (HF-88, 1.9.16)" in logica and "registro Foundation" in logica
    assert "NUNCA genera CALCULATED" in tpl and '"aliases": ["personIdType"]' in tpl
    assert '"type": "CALCULATED",' not in tpl
    paso2 = plano(skill()[skill().index("### 2. Genera"):skill().index("### 3. Genera")])
    assert "**Nunca `type: CALCULATED` (HF-88)**" in paso2 and "`StateCalculator.scala:11-12`" in paso2
    assert "**El `name` de un DERIVED es la clave curada que lee**" in paso2
    assert "o un CALCULATED." not in paso2


def test_hf75_golden_y_fixtures_declaran_el_derived():
    for p in sorted((SC / "evals" / "fixtures").rglob("statecalc-foundation-local.json")):
        texto = leer(p)
        if "return field.standardizedId" not in texto or "18-calculated-lee-campo-sin-origen" in str(p):
            continue                                   # 18 es el defecto deliberado (sin DERIVED de origen)
        for x in set(re.findall(r"return field\.(standardizedId\w+)", texto)):
            assert f'"name": "{x}"' in texto, (p, x)
    for carpeta in ("sisben-camino-feliz", "sisben-camino-feliz-corrida2"):
        assert "CALCULATED" not in leer(GOLDEN / carpeta / "statecalc-foundation-local.json"), carpeta


def test_hf88_golden_con_aliases_y_ps1_declarado_pendiente():
    campos = json.loads(leer(GOLDEN / "sisben-camino-feliz" / "statecalc-foundation-local.json"))["fields"]
    assert [(c["name"], c["aliases"]) for c in campos] == [("standardizedIdType", ["personIdType"]),
                                                           ("standardizedIdNumber", ["personIdNumber"])]
    leeme = plano(leer(GOLDEN / "LEEME.md"))
    assert "**Pendiente (HF-88):** `evals/verificar-artefacto.ps1` y `evals/probar-arnes.ps1`" in leeme
    assert "el verificador vigente es el de Python" in leeme
    # el .ps1 no se toca (sin PowerShell): sigue con la regla anterior, declarado pendiente
    assert "if ($campos.Count -ne 4)" in leer(SC / "evals" / "verificar-artefacto.ps1")


def test_hf88_evals_json_valido_con_los_casos_nuevos():
    ev = json.loads(leer(SC / "evals" / "evals.json"))
    assert ev["version"] == "1.4.0" and "HF-88" in ev["nota"] and "HF-155" in ev["nota"]   # 1.4.0: EVAL-SC-15 (1.9.27)
    casos = {c["id"]: c for c in ev["casos"]}
    assert "exactamente 2 entradas DERIVED" in casos["EVAL-SC-04"]["expected_behavior"][0]
    assert "aliases" in casos["EVAL-SC-07"]["expected_behavior"][2]
    assert "ni con uno confirmado por el usuario" in casos["EVAL-SC-11"]["expected_behavior"][0]
    c14 = plano(json.dumps(casos["EVAL-SC-14"], ensure_ascii=False))
    for frase in ("MostRecentValue.scala:20-24", "MostRecentValue.scala:22", "plugin.recentBy", "defaultValue",
                  "[PM]", "descarta secciones con todos sus valores nulos", "ContextUtils.scala:15-19",
                  "deltaMode", "--modo colombia", "decisión del PO"):
        assert frase in c14, frase
    assert "[A:OQ-TR-2]" not in c14 and "aggregated_where_<name>" not in c14


# ── HF-76: el patrón con flag queda condicionado a OQ-TR-2; migrate.md es antecedente ──

def test_hf76_hf88_steering_07_cierra_nashorn_para_la_generacion():
    t = leer(KIRO / "steering" / "07-contratos-frontera.md")
    sec = plano(t[t.index("### 5.7 State Calculation"):t.index("## 6.")])
    assert "**Patrón «flag aditivo por ingesta» (`isSisben`): no aplica (HF-88).**" in sec
    assert "**JDK 17: nunca `CALCULATED` ni `where` `[C]` (HF-88, 1.9.16).**" in sec
    assert "Mientras OQ-TR-2 siga abierta" not in sec and "condicionado a `[A:OQ-TR-2]`" not in sec
    assert "`Pregunta-R26.md` §2" in sec and "`Motor-Oxigen/oxygen-statecalculation/migrate.md:12-16`" in sec
    assert "solo DERIVED** (renombres con `aliases`) no depende de Nashorn" in sec
    assert "`[S]` superada" in sec
    t06 = leer(KIRO / "steering" / "06-riesgo-y-aprobaciones.md")
    assert "migrate.md:12-16" in t06 and "patrón de flag `isSisben`" in t06 and "Mitigado (HF-88" in t06
    lex = leer(KIRO / "steering" / "02-lexico-edf.md")
    assert "las skills nunca generan `CALCULATED` ni `where`" in lex


# ── HF-77: modo Colombia de edf-statecalc ──

def test_hf77_hf88_skill_tiene_modo_colombia():
    s = skill()
    sec = plano(s[s.index("## Modo Colombia"):s.index("Este skill convierte")])
    for frase in ("**sin repetir un `name` (ni alias) existente**", "el último gana para **todas** las fuentes",
                  "`ContextUtils.scala:15-19`", "**sin `where`** (HF-88: JDK 17)", "`MostRecentValue.scala:20-24`",
                  "**toda sección lleva un mecanismo de separación por fuente**", "`\"plugin\": {\"recentBy\"",
                  "`MostRecentValue.scala:22`", "decisión del PO", "`[P]`", "`[PM]`",
                  "**si el XPM o Hydration descarta secciones con todos sus valores nulos**",
                  "**modo delta**", "`SparkStateCalculator.scala:187-188`", "(`:207-213`)", "`:246-271`",
                  "**conserva su XPM anterior**", "--modo colombia", "--campos-existentes", "--secciones-existentes",
                  "`modo_colombia.aplica`", "prompts/00-iniciar-ingesta.md", "(ART-071)", "(ART-072)", "ART-073"):
        assert frase in sec, frase
    for vieja in ("**Toda sección filtra por fuente**", "nunca se entrega sin filtro", "`[A:OQ-TR-2]`", "**sin `#`**"):
        assert vieja not in sec, vieja
    assert "`references/modo-colombia.md`" in s
    ref = leer(SC / "references" / "modo-colombia.md")
    for frase in ("ContextUtils.scala:15-19", "MostRecentValue.scala:16-24", "QueryFunctions.scala:22-29",
                  "FoundationStateCalculator.scala:37-42", "CalculationStateCalculator.scala:146-163",
                  "CalculationStateCalculator.scala:123-143", "NullPointerException", "SparkStateCalculator.scala:187-188",
                  "getAndSaveUnchangedV2", "un PIN sin eventos nuevos conserva su XPM anterior", "--modo colombia",
                  "**Sin él es hallazgo**", "decisiones_po"):
        assert frase in ref, frase


def test_hf77_sin_afirmacion_del_passthrough_ni_cita_inexistente():
    assert not (RAIZ / "Diseño" / "templates-scala" / "statecalc" / "README.md").exists()
    for p in [SC / "SKILL.md", *sorted((SC / "references").glob("*.md")), *sorted((SC / "assets").iterdir()),
              ORQ / "references" / "04-contratos-por-skill.md"]:
        t = plano(leer(p))
        assert "ya se confirmó que el passthrough" not in t, p
        assert "confirmado para SISBEN)" not in t, p
        # la cita solo puede aparecer en la nota que explica que no existe
        for m in re.finditer(r"templates-scala/statecalc/README\.md", t):
            assert "no existe" in t[m.start():m.start() + 200], p
    desc = skill().split("---")[1]
    assert "el passthrough `MOST_RECENT_VALUE` evita" not in desc and "modo Colombia" in desc
    ejemplo = leer(ANA / "assets" / "examples" / "sisben" / "yaml-skill-statecalc.yaml")
    assert "SUPERADO (HF-77)" in ejemplo


def test_hf77_caso_historico_rotulado():
    s = plano(skill())
    assert "En el ejemplo histórico del piloto SISBEN (no es fuente" in s
    assert "Para la ingesta de referencia de este proyecto, de 25 campos" not in s
    for ref in ("decisiones-pendientes.md", "esquema-foundation-calculation.md"):
        t = plano(leer(SC / "references" / ref))
        assert "ingesta de referencia de este proyecto (SISBEN), de 25" not in t, ref
        assert "ejemplo histórico del piloto SISBEN" in t, ref


def test_hf77_hf88_plantillas_de_la_skill():
    calc = leer(SC / "assets" / "calculation-section.json.template")
    assert "MODO COLOMBIA (HF-77, HF-88" in calc and "MostRecentValue.scala:20-24" in calc
    assert '"plugin": { "recentBy"' in calc and "NUNCA \"where\"" in calc and "es HALLAZGO" in calc
    assert "TODA sección lleva un where" not in calc
    found = leer(SC / "assets" / "foundation-fields.json.template")
    assert "MODO COLOMBIA (HF-77" in found and "ContextUtils.scala:15-19" in found and '"defaultValue": "0"' in found


def test_hf77_semilla_trae_artefactos_de_statecalc_de_modo_colombia():
    import jsonschema
    seed = json.loads(leer(SEED))
    jsonschema.validate(seed, json.loads(leer(SCHEMA)))
    arts = {a["id"]: a for a in _statecalc(seed)["artefactos"]}
    assert all(arts[a]["obligatorio"] for a in ("ART-070", "ART-071", "ART-072", "ART-073"))
    f, c, ca1 = arts["ART-071"]["nombre"], arts["ART-072"]["nombre"], arts["ART-073"]["nombre"]
    assert "integrar en el statecalc-foundation compartido de Colombia" in f and "sin repetir un name ni alias" in f
    assert "sin where ni CALCULATED (JDK 17)" in c and "plugin.recentBy con defaultValue [P]" in c
    assert "decision del PO" in c and "where de filtro por fuente" not in c and arts["ART-072"]["riesgo"] == "critico"
    assert "XPM compartido" in ca1 and "modo delta" in ca1 and "conserva su XPM anterior" in ca1
    assert arts["ART-073"]["riesgo"] == "critico"


def test_hf77_validador_acepta_state_calculation_de_modo_colombia_aprobada():
    import importlib.util
    spec = importlib.util.spec_from_file_location("validar_expediente_hf77", RAIZ / "tools" / "validar-expediente.py")
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    estado = json.loads(leer(SEED))
    sc = _statecalc(estado)
    sc["estado"] = "aprobada"
    for a in sc["artefactos"]:
        a["estado_artefacto"] = "aprobado"
    assert not any(f.startswith("7e.") and "ART-07" in f for f in mod.reglas_gobierno(estado))
    next(a for a in sc["artefactos"] if a["id"] == "ART-072")["estado_artefacto"] = "propuesto"
    assert any(f.startswith("7e.") and "ART-072" in f for f in mod.reglas_gobierno(estado))


def test_hf77_contrato_04_y_prompt_00_distinguen_los_dos_modos():
    c04 = leer(ORQ / "references" / "04-contratos-por-skill.md")
    etapa6 = plano(c04[c04.index("## Etapa 6"):c04.index("## Diferencias")])
    for frase in ("**modo de State Calculation**", "Modo propio", "Modo Colombia",
                  "**entradas `fields[]` de la ingesta**", "**sin repetir un `name` ni alias existente**",
                  "**sin `where` ni `CALCULATED` (JDK 17, HF-88), cada una con separación por fuente**",
                  "`plugin.recentBy`", "(`--modo colombia`)", "**modo delta**", "JDK 17",
                  "**lista de verificación del fork**", "`modo_colombia.aplica`", "`[A:CQ-006]`",
                  "«fields[] de statecalc-foundation-local.json»"):
        assert frase in etapa6, frase
    assert "**cada una con `where` de filtro por fuente**" not in etapa6
    assert "| Out | Bloque `fields[]` de `statecalc-foundation-local.json` | ✅ |" not in etapa6
    p00 = plano(leer(ORQ / "prompts" / "00-iniciar-ingesta.md"))
    for frase in ("**Modo de State Calculation**", "pregunta abierta bloqueante de `state_calculation`",
                  "ART-072 las secciones sin `where` (JDK 17), con separación por fuente", "incluido el modo delta",
                  "«CalculationSection de statecalc-calculation-local.json»"):
        assert frase in p00, frase


def test_hf77_plantilla_del_insumo_declara_el_modo():
    tpl = leer(ANA / "assets" / "templates" / "yaml-skill-statecalc.yaml.tpl")
    insumo = yaml.safe_load(tpl)
    assert {"aplica", "separacion_por_fuente", "nombres_existentes_verificados", "modo_delta"} <= set(insumo["modo_colombia"])
    assert "filtro_fuente" not in insumo["modo_colombia"]
    sep = insumo["modo_colombia"]["separacion_por_fuente"]
    assert {"campo_recent_by", "decisiones_po", "secciones_nulas_en_xpm"} <= set(sep) and sep["decisiones_po"] == []
    assert insumo["mapeo_campos"]["campos"][0]["tipo_foundation"] == "DERIVED"
    assert "modo_colombia" in tpl.splitlines()[2]
