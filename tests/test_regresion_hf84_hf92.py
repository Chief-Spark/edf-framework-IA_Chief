"""Regresión de 1.9.16: fusión de mejoras de la rama paralela y de las decisiones externas de la corrida SISBEN v2.

HF-84 matcher de Colombia (reference adaptada), HF-85 valor vigente esperado de reusePin, HF-86 advertencia de Curation,
HF-87 «prioridad 2 por nombre» como ambigüedad, HF-89 tipo de carga en Análisis y en los insumos, HF-92 fuentes
superadas y glosario. HF-88 (State Calculation JDK 17), HF-90 (Acceptance) y HF-91 (Synthesis) tienen sus pruebas en
test_verificar_artefactos_etapa.py, test_regresion_e2e_statecalc.py y edf-acceptance/scripts/tests/test_correcciones_1916.py.
Datos sintéticos: el fixture de modo Colombia de edf-pinning/evals.
"""
import hashlib
import importlib.util
import re
import sys
from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parent.parent
KIRO = RAIZ / ".kiro"
SK = KIRO / "skills"
PIN = SK / "edf-pinning"
ANA = SK / "edf-analisis"
REF_MATCHER = PIN / "references" / "comportamiento-colombia-matcher.md"
FIXTURE = PIN / "evals" / "fixtures" / "yaml-skill-pinning-colombia-sintetico.yaml"
R_REUSE = "oxygen.stage.pinning.reusePin"


def cargar(nombre: str, ruta: Path):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = mod
    spec.loader.exec_module(mod)
    return mod


rb = cargar("render_bloque_colombia_1916", PIN / "scripts" / "render_bloque_colombia.py")
vip = cargar("verificar_insumo_pinning_1916", RAIZ / "tools" / "verificar-insumo-pinning.py")


def leer(ruta: Path) -> str:
    return ruta.read_text(encoding="utf-8")


def plano(texto: str) -> str:
    return " ".join(texto.split())


def insumo_base() -> dict:
    return yaml.safe_load(leer(FIXTURE))


def reuse(insumo: dict) -> dict:
    return next(e for e in insumo["claves_configuracion_pinning"]["bloque_oxygen_stage_pinning"]
                if e["clave"] == R_REUSE)


# ── HF-84: reference del matcher de Colombia ──

def test_hf84_reference_cita_el_workspace_del_bureau_y_no_rutas_inexistentes():
    t = leer(REF_MATCHER)
    assert "código del workspace del bureau, según decisiones-externas" in t
    for ruta in ("linea-base/", "Repos-Oxygen/"):
        assert ruta not in t, ruta
    assert "http" not in t                                           # sin URLs internas


def test_hf84_marcadores_c_para_decisiones_y_p_para_comportamiento():
    t = plano(leer(REF_MATCHER))
    seccion6 = t[t.index("## 6. Decisiones de personas"):]
    for hecho in ("**job compartido**", "`reusePin = true`",
                  "com.experian.edf.oxygen.pinning.extension.ColombiaIdentityMatcher",
                  "innersource/pinning-common-application-inner.conf", "`identifying-attributes-new.json` existe"):
        assert hecho in seccion6, hecho
    assert seccion6.count("| `[C]` |") >= 6
    for titulo in ("## 0. Cómo se construye la identidad `[P]`", "## 2. Reglas de `doesMatch`, en orden `[P]`",
                   "## 3. Bloqueo (`nearNeighborKeys`) `[P]`"):
        assert titulo in t, titulo
    assert "**no está en `Motor-Oxigen/`**" in t and "references/03` §3e" in t
    assert "brief-herencia-pin.md` §6 (opción 2)" in t and "Opciones 1 (job propio, `reusePin = false`) y 3 descartadas" in t


def test_hf84_seccion_4_opcion_a_y_riesgo_null_enlazado_con_curation():
    t = plano(leer(REF_MATCHER))
    s4 = t[t.index("## 4. Relación con la spec"):t.index("## 5.")]
    assert "opción A" in s4 and "no se cambia código, matcher ni configuración" in s4 and "**condición de unión**" in s4
    assert "«prioridad 2 por nombre»" in s4 and "HF-87" in s4 and "estado: aplicada" not in t
    s5 = t[t.index("## 5."):t.index("## 6.")]
    for enlace in ("`parametros.omitir_si_nulas`", "AUD-C4", "Steering `11` §3", "`contrato-curation-pinning.md`",
                   "RG-019", "HF-34..41", "`[PM]`"):
        assert enlace in s5, enlace


def test_hf84_no_trae_reuse_pin_false_ni_herencia_pin():
    for ruta in (REF_MATCHER, PIN / "SKILL.md", PIN / "assets" / "pinning-application-block.conf.template"):
        t = leer(ruta)
        assert "[A:herencia-pin]" not in t, ruta
        assert not re.search(r"^\s*reusePin\s*=\s*false", t, re.M), ruta
    skill = leer(PIN / "SKILL.md")
    assert "`references/comportamiento-colombia-matcher.md`" in skill and "(HF-84)" in skill


# ── HF-85: valor vigente esperado de reusePin ──

def test_hf85_plantilla_del_insumo_declara_el_valor_vigente_como_dato():
    tpl = leer(ANA / "assets" / "templates" / "yaml-skill-pinning.yaml.tpl")
    entrada = reuse(yaml.safe_load(tpl.replace("{{ingesta}}", "x")))
    assert entrada["valor_vigente_esperado"] == "" and "no se escribe" in entrada["valor_a_escribir"]
    assert "HF-85" in tpl and "N4 solo si el" in tpl


def test_hf85_bloque_lleva_el_valor_declarado_y_no_escribe_reuse_pin(tmp_path):
    insumo = insumo_base()
    reuse(insumo)["valor_vigente_esperado"] = "true"
    reuse(insumo)["estado"] = "[C] decisión del dueño del job (acta sintética §6)"
    ruta = tmp_path / "yaml-skill-pinning.yaml"
    ruta.write_text(yaml.safe_dump(insumo, allow_unicode=True, sort_keys=False), encoding="utf-8")
    bloque = rb.generar(ruta)
    assert rb.activas(bloque) == []                                  # ninguna línea activa: reusePin no se escribe
    parrafo = rb._normal(rb.parrafo_verificar(bloque, R_REUSE))
    assert "Valor vigente esperado (dato del insumo, se verifica, no se escribe): true" in parrafo
    assert "solo si el valor vigente verificado en el fork difiere del valor vigente esperado" in parrafo
    sha = hashlib.sha256(ruta.read_bytes()).hexdigest()
    assert rb.verificar_bloque(bloque, insumo=insumo, sha256=sha) == []
    borrado = bloque.replace("escribe): true", "escribe): no declarado en el insumo")
    assert any("valor vigente esperado «true»" in h for h in rb.verificar_bloque(borrado, insumo=insumo))


def test_hf85_sin_valor_declarado_el_bloque_lo_dice(tmp_path):
    ruta = tmp_path / "yaml-skill-pinning.yaml"
    ruta.write_text(leer(FIXTURE), encoding="utf-8")
    assert "escribe): no declarado en el insumo" in rb._normal(rb.parrafo_verificar(rb.generar(ruta), R_REUSE))


@pytest.mark.parametrize("valor", [True, False, "verdadero", "reusePin = true"])
def test_hf85_valor_vigente_que_no_es_texto_true_false_es_error(valor):
    insumo = insumo_base()
    reuse(insumo)["valor_vigente_esperado"] = valor
    errores, _ = vip.verificar(insumo, "", None)
    assert any("valor_vigente_esperado" in e and "HF-85" in e for e in errores), errores
    reuse(insumo)["valor_vigente_esperado"] = "true"
    assert not vip.verificar(insumo, "", None)[0]


# ── HF-86: advertencia de Curation ──

def test_hf86_curation_advierte_pin_nuevo_duplicado():
    t = plano(leer(SK / "edf-curation" / "references" / "interpretar-salida.md"))
    assert "**Advertencia (HF-86): `HOMOLOGACION_PENDIENTE` deja la persona sin unir en Pinning.**" in t
    assert "**PIN nuevo duplicado**" in t and "regla 0" in t and "`omitir_si_nulas`" in t and "`[P]`" in t
    assert "HF-86" in leer(SK / "edf-curation" / "references" / "decisiones-y-abiertos.md")


# ── HF-87: «prioridad 2 por nombre» es ambigüedad ──

def test_hf87_verificador_marca_prioridad_por_nombre_sin_diferencia_o_como_c():
    insumo = insumo_base()
    assert not vip.verificar(insumo, "", None)[0]                    # el fixture registra la diferencia con [A:]
    umbral = insumo["modo_colombia"]["umbral_y_matcher_determinista"]
    for cambio in ({"diferencia": ""}, {"estado": "[C] spec §11"}):
        malo = yaml.safe_load(yaml.safe_dump(insumo))
        malo["modo_colombia"]["umbral_y_matcher_determinista"].update(cambio)
        assert any("HF-87" in e for e in vip.verificar(malo, "", None)[0]), cambio
    umbral.update(texto_spec="match por documento y nombre (spec §11)", diferencia="", estado="[C] spec §11")
    assert not any("HF-87" in e for e in vip.verificar(insumo, "", None)[0])


def test_hf87_analisis_detecta_la_ambiguedad():
    det = plano(leer(ANA / "references" / "deteccion-ambiguedades.md"))
    assert "7b. **Modo Colombia: la regla de identidad contra el matcher compartido (HF-87).**" in det
    assert "«prioridad 2 por nombre»" in det and "bloqueante de `pinning`" in det and "nunca como `[C]`" in det
    assert "(HF-87)" in plano(leer(ANA / "SKILL.md"))


# ── HF-89: tipo de carga en Análisis y en los insumos ──

def test_hf89_pregunta_obligatoria_y_dato_tipo_carga():
    skill = plano(leer(ANA / "SKILL.md"))
    assert "¿el archivo es carga completa o delta?, y ¿cómo llegan las salidas: por ausencia, por cambio de estado o por QP?" in skill
    det = plano(leer(ANA / "references" / "deteccion-ambiguedades.md"))
    assert "7a. **Tipo de carga (HF-89, obligatoria).**" in det
    assert "El tipo de carga (`completa` o `delta`)" in det                           # §4 bloqueante
    ctx = leer(ANA / "assets" / "templates" / "contexto-ingesta.md.tpl")
    assert "| Tipo de carga (`completa`" in ctx and "| Cómo llegan las salidas" in ctx
    syn = yaml.safe_load(leer(ANA / "assets" / "templates" / "yaml-skill-synthesis.yaml.tpl")
                         .replace("{{ingesta}}", "x").replace("{{ingesta-id}}", "x"))
    carga = syn["carga"]
    assert carga["tipo_carga"] is None and carga["shouldFilterDeletedEvents"]["decision_ref"] is None
    assert carga["shouldFilterDeletedEvents"]["valor_a_escribir"].startswith("no se escribe")
    assert carga["shouldFilterDeletedEvents"]["ruta_hocon"].startswith("[PM]")
    esquema = yaml.safe_load(leer(SK / "edf-acceptance" / "assets" / "schema" / "source-spec.schema.yaml"))
    assert esquema["properties"]["tipo_carga"]["enum"] == ["completa", "delta"]


# ── HF-92: fuentes superadas y glosario ──

def test_hf92_fuentes_viejas_superadas_con_cita():
    cps = leer(ANA / "references" / "fuentes" / "curation-pinning-sisben.md")
    assert cps.count("`[S]` superado (HF-92, 1.9.16)") == 2 and "`Pregunta-R26.md` §7" in cps
    assert "no hay delta. `[S]` HF-92: es delta" in cps
    for ej in ("yaml-skill-pinning.yaml", "yaml-skill-synthesis.yaml", "yaml-skill-statecalc.yaml"):
        assert "HF-92" in leer(ANA / "assets" / "examples" / "sisben" / ej), ej
    assert "`[S]` (HF-92)" in leer(ANA / "assets" / "examples" / "sisben" / "LEEME.md")


def test_hf92_glosario_qp_tipo_de_carga_e_infer_delete():
    lex = leer(KIRO / "steering" / "02-lexico-edf.md")
    qp = next(l for l in lex.splitlines() if l.startswith("| **QP** |"))
    assert "una skill no la diseña salvo que se pida" in qp and "bloqueos" in qp and "Num3" in qp
    assert "| **Carga completa / delta (`tipo_carga`)** |" in lex
    infer = next(l for l in lex.splitlines() if l.startswith("| **`inferDelete` / borrado inferido** |"))
    assert "Mecanismo de **Acceptance**" in infer and "con **delta** está prohibido" in infer
    assert "Mecanismo por el cual Pinning infiere" not in lex
