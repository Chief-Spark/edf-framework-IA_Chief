"""Regresión de HF-169 (framework 1.10.2): entrega de Acceptance a la rama de integración de Colombia.

En el Docker de la rama Alpha de Colombia, Acceptance lee `configs-colombia/acceptance-application.conf`: una lista
`oxygen.stage.acceptance.configs` y NINGUNA lista `fileConditions` (el motor la soporta). edf-acceptance generaba solo
los bloques para el inner de innersource y la herramienta de entrega no cubría la etapa: el piloto no habría podido
cablear SISBEN en Acceptance. Con `motor.perfil: colombia-java17` el generador escribe `entrega/` y `entrega.json`, y
`tools/hocon_textual.py` crea la lista `fileConditions` si falta (`crear_si_falta`) y exige `reasonCode` único.
Todo el HOCON de estas pruebas es SINTÉTICO (misma forma que el archivo del ambiente, otros valores).
"""
import copy
import difflib
import importlib.util
import json
import sys
from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parent.parent
SK_ACC = RAIZ / ".kiro/skills/edf-acceptance"
SPEC_ACC = SK_ACC / "assets/examples/sisben/source-spec.sisben.yaml"
SCHEMA_ACC = SK_ACC / "assets/schema/source-spec.schema.yaml"


def cargar(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = mod
    spec.loader.exec_module(mod)
    return mod


ht = cargar("hocon_textual_hf169", RAIZ / "tools/hocon_textual.py")
ent = cargar("entrega_docker_hf169", RAIZ / "tools/entrega_docker_colombia.py")
ra = cargar("render_acceptance_hf169", SK_ACC / "scripts/render_templates.py")

ACC_CONF = """oxygen {
  stage {
    validation {
      paths {
        validationDir = "/data/sintetico-in"
      }
    }
    acceptance {
      paths {
        acceptedDir = "/data/sintetico/accepted"
      }
      datasetFormat {
        input = text
      }
      configs = [
        {
          filePattern = ".*(?i)fuentex[-]\\\\d{8}[.](txt|TXT)"
          fileActions {
            reject = false
            accept = true
          }
          recordAcceptance = "errorlevelNotIn(\\"1\\")"
        },
        {
          filePattern = ".*/fuentey_\\\\d{14}\\\\.txt"
          fileActions {
            reject = "average(\\"qs.RQS\\") < 0.90"
            accept = "average(\\"qs.RQS\\") >= 0.90"
          }
          recordAcceptance = "errorlevelNotIn(\\"1\\")"
          contextualOverride {}
        }
      ]
    }
  }
}
"""

COND = """# EDF sintético
{
  name = "%s"
  expression = "average(\\"qs.RQS\\") < 0.90"
  reasonCode = "%s"
  isLogged = true
}
"""
CFG = """{
  filePattern = ".*NUEVA_\\\\d{6}\\\\.(txt|TXT)"
  recordAcceptance = "errorlevelNotIn(\\"1\\")"
}
"""


def solo_inserciones(antes, despues):
    ops = difflib.SequenceMatcher(None, antes, despues, autojunk=False).get_opcodes()
    return all(op in ("equal", "insert") for op, *_ in ops)


# ------------------------------------------------------------------------------------------- hocon_textual
@pytest.mark.parametrize("fin", ["\n", "\r\n"])
def test_crea_file_conditions_dentro_de_acceptance_sin_tocar_lo_ajeno(fin):
    texto = "﻿" + ACC_CONF.replace("\n", fin)
    con_cfg, accion = ht.insertar_elemento_hocon(texto, "configs", CFG, "filePattern")
    assert accion == "insertado" and solo_inserciones(texto, con_cfg)
    nuevo, accion = ht.insertar_elemento_hocon(con_cfg, "fileConditions", COND % ("C_UNO", "R_001"), "name",
                                               crear_si_falta="oxygen.stage.acceptance", unico=["reasonCode"])
    assert accion.startswith("lista fileConditions creada")
    assert nuevo.startswith("﻿") and solo_inserciones(con_cfg, nuevo)
    if fin == "\r\n":
        assert "\n" not in nuevo.replace("\r\n", "")
    plano = nuevo.replace("\r\n", "\n")
    # dentro de acceptance, después de configs y con la sangría de los hijos de acceptance
    assert plano.index("      fileConditions = [\n        # EDF sintético\n        {\n") > plano.index("configs = [")
    assert plano.index("fileConditions") < plano.rindex("    }\n  }\n}")
    assert plano.count("fileConditions = [") == 1


def test_segunda_condicion_va_en_la_lista_creada_y_reentrega_es_idempotente():
    uno, _ = ht.insertar_elemento_hocon(ACC_CONF, "fileConditions", COND % ("C_UNO", "R_001"), "name",
                                        crear_si_falta="oxygen.stage.acceptance", unico=["reasonCode"])
    dos, accion = ht.insertar_elemento_hocon(uno, "fileConditions", COND % ("C_DOS", "R_002"), "name",
                                             crear_si_falta="oxygen.stage.acceptance", unico=["reasonCode"])
    assert accion == "insertado" and dos.count("fileConditions = [") == 1 and solo_inserciones(uno, dos)
    otra_vez, accion = ht.insertar_elemento_hocon(dos, "fileConditions", COND % ("C_UNO", "R_001"), "name",
                                                  crear_si_falta="oxygen.stage.acceptance", unico=["reasonCode"])
    assert accion == "reemplazado" and otra_vez == dos


def test_reason_code_repetido_en_otra_condicion_es_error():
    uno, _ = ht.insertar_elemento_hocon(ACC_CONF, "fileConditions", COND % ("C_UNO", "R_001"), "name",
                                        crear_si_falta="oxygen.stage.acceptance", unico=["reasonCode"])
    with pytest.raises(ht.ErrorEdicion, match="reasonCode"):
        ht.insertar_elemento_hocon(uno, "fileConditions", COND % ("C_OTRA", "R_001"), "name", unico=["reasonCode"])


def test_sin_crear_si_falta_o_con_ruta_inexistente_no_toca_el_archivo():
    with pytest.raises(ht.ErrorEdicion, match="fileConditions"):
        ht.insertar_elemento_hocon(ACC_CONF, "fileConditions", COND % ("C", "R"), "name")
    with pytest.raises(ht.ErrorEdicion, match="oxygen.stage.inexistente"):
        ht.insertar_elemento_hocon(ACC_CONF, "fileConditions", COND % ("C", "R"), "name",
                                   crear_si_falta="oxygen.stage.inexistente")


def test_crear_si_falta_con_claves_con_punto_y_comentarios():
    texto = "# raíz { no cuenta\noxygen.stage {\n  acceptance {\n    configs = []\n  }\n}\n"
    nuevo, accion = ht.insertar_elemento_hocon(texto, "fileConditions", COND % ("C", "R"), "name",
                                               crear_si_falta="oxygen.stage.acceptance")
    assert accion.startswith("lista") and solo_inserciones(texto, nuevo)
    assert "    configs = []\n    fileConditions = [\n      # EDF sintético\n      {\n" in nuevo


def test_llave_de_cierre_compartida_no_se_edita():
    with pytest.raises(ht.ErrorEdicion, match="sola en su línea"):
        ht.insertar_elemento_hocon("oxygen { stage { acceptance { configs = [] } } }\n", "fileConditions",
                                   COND % ("C", "R"), "name", crear_si_falta="oxygen.stage.acceptance")


# -------------------------------------------------------------------------------------------- generador
def spec_motor(**destino):
    s = yaml.safe_load(SPEC_ACC.read_text(encoding="utf-8"))
    s["motor"] = {"perfil": "colombia-java17", "evidencia": "sintética"}
    if destino:
        s["motor"]["destino"] = destino
    return s


def render(spec, tmp_path, nombre="out"):
    ruta = tmp_path / f"{nombre}.yaml"
    ruta.write_text(yaml.safe_dump(spec, allow_unicode=True, sort_keys=False), encoding="utf-8")
    out = tmp_path / nombre
    return ra.main(["--spec", str(ruta), "--out", str(out)]), out


def test_sin_motor_la_salida_no_cambia(tmp_path):
    spec = yaml.safe_load(SPEC_ACC.read_text(encoding="utf-8"))
    rc1, a = render(spec, tmp_path, "a")
    rc2, b = render(spec_motor(), tmp_path, "b")
    assert rc1 == rc2 == 0 and not (a / "entrega").exists()
    archivos_a = {p.relative_to(a): p.read_bytes() for p in a.rglob("*") if p.is_file()}
    archivos_b = {p.relative_to(b): p.read_bytes() for p in b.rglob("*") if p.is_file() and "entrega" not in p.parts}
    assert archivos_a == archivos_b


def test_con_motor_escribe_bloques_sueltos_y_entrega_json(tmp_path):
    spec = spec_motor(despues_de="fuentey")
    rc, out = render(spec, tmp_path)
    assert rc == 0
    entrega = json.loads((out / "entrega/entrega.json").read_text(encoding="utf-8"))
    assert entrega["formato"] == "edf-entrega/1" and entrega["etapa"] == "acceptance"
    assert entrega["repo"] == "oxygen-acceptance" and entrega["perfil"] == "colombia-java17"
    ops = entrega["config"]
    assert ops[0] == {"operacion": "hocon_insertar_elemento", "archivo": "configs-colombia/acceptance-application.conf",
                      "lista": "configs", "clave": "filePattern", "despues_de": "fuentey",
                      "bloque": f"entrega/acceptance-configs.{spec['fuente']}.elemento.conf"}
    nombres = [c["nombre"] for c in spec["condiciones"]]
    assert [o["bloque"] for o in ops[1:]] == [f"entrega/acceptance-fileConditions.{n}.elemento.conf" for n in nombres]
    assert all(o["crear_si_falta"] == "oxygen.stage.acceptance" and o["unico"] == ["reasonCode"] and
               o["lista"] == "fileConditions" and o["clave"] == "name" for o in ops[1:])
    assert entrega["copiar"] and all(c["origen"].startswith("src/test/") and c["origen"] == c["destino"]
                                     for c in entrega["copiar"])
    assert all((out / c["origen"]).is_file() for c in entrega["copiar"])
    bloque = (out / ops[0]["bloque"]).read_text(encoding="utf-8")
    assert "oxygen" not in bloque.split("\n", 1)[1] and "configs = [" not in bloque
    assert bloque.split("\n", 1)[1].startswith("{\n  # ") and bloque.rstrip().endswith("}")
    assert spec["archivo"]["filePattern"].replace("\\", "\\\\") in bloque
    # el elemento suelto es exactamente el elemento del ACC-TPL-01 aprobado (mismo texto, otra sangría)
    hocon01 = next((out / "hocon").glob("*-acc-tpl-01-*.conf")).read_text(encoding="utf-8")
    assert all(l.strip() in hocon01 for l in bloque.split("\n")[1:] if l.strip())
    assert any("reasonCode" in v and "name" in v for v in entrega["verificar"])


def test_el_bloque_se_aplica_al_hocon_sintetico(tmp_path):
    rc, out = render(spec_motor(), tmp_path)
    entrega = json.loads((out / "entrega/entrega.json").read_text(encoding="utf-8"))
    texto = ACC_CONF
    for op in entrega["config"]:
        texto, _ = ent.aplicar_config(texto, op, out)
    assert solo_inserciones(ACC_CONF, texto) and texto.count("fileConditions = [") == 1
    for c in yaml.safe_load(SPEC_ACC.read_text(encoding="utf-8"))["condiciones"]:
        assert f'reasonCode = "{c["reasonCode"]}"' in texto


@pytest.mark.parametrize("cambio,mensaje", [
    (lambda s: s["motor"].update(perfil="generico"), "colombia-java17"),
    (lambda s: s["motor"].pop("evidencia"), "evidencia"),
    (lambda s: s["severidades"].update(habilitado=True), "severidades"),
])
def test_motor_mal_declarado_falla(tmp_path, capsys, cambio, mensaje):
    spec = spec_motor()
    cambio(spec)
    rc, _ = render(spec, tmp_path)
    assert rc == 1 and mensaje in capsys.readouterr().out


def test_condiciones_con_name_o_reason_code_repetido_fallan_con_motor():
    spec = spec_motor()
    spec["condiciones"].append(copy.deepcopy(spec["condiciones"][0]))
    assert any("repetido" in e for e in ra.verificar_motor(spec))
    assert ra.verificar_motor(yaml.safe_load(SPEC_ACC.read_text(encoding="utf-8"))) == []


# ------------------------------------------------------------------------------------- herramienta de entrega
def test_entrega_acceptance_con_la_herramienta(tmp_path):
    exp = tmp_path / "exp"
    spec = spec_motor()
    ruta = tmp_path / "acc.yaml"
    ruta.write_text(yaml.safe_dump(spec, allow_unicode=True, sort_keys=False), encoding="utf-8")
    assert ra.main(["--spec", str(ruta), "--out", str(exp / "propuestas/acceptance")]) == 0
    destino = tmp_path / "PoryectoDocker"
    conf = destino / "oxygen-acceptance/oxygen-acceptance/configs-colombia/acceptance-application.conf"
    conf.parent.mkdir(parents=True)
    conf.write_bytes(ACC_CONF.replace("\n", "\r\n").encode("utf-8"))
    (destino / "oxygen-acceptance/oxygen-acceptance/src/main").mkdir(parents=True)
    antes = conf.read_bytes()
    salida = tmp_path / "entrega"
    assert ent.main(["--expediente", str(exp), "--destino", str(destino), "--salida", str(salida)]) == 0
    assert conf.read_bytes() == antes   # solo lee
    plan = json.loads((salida / "plan.json").read_text(encoding="utf-8"))
    assert [r["repo"] for r in plan["repos"]] == ["oxygen-acceptance"]
    assert plan["repos"][0]["etapas"] == ["acceptance"] and plan["repos"][0]["verificar"]
    nuevo = (salida / "archivos/oxygen-acceptance/configs-colombia/acceptance-application.conf").read_bytes().decode()
    assert solo_inserciones(antes.decode(), nuevo) and "\n" not in nuevo.replace("\r\n", "")
    assert "fileConditions = [" in nuevo and spec["condiciones"][0]["reasonCode"] in nuevo
    guion = (salida / f"entregar-{spec['fuente']}.ps1").read_bytes().decode("utf-8-sig")
    assert "VERIFICAR" in guion and "acceptance-application.conf" in guion
    assert "Verificar antes de aplicar" in (salida / "plan.md").read_text(encoding="utf-8")


def test_schema_declara_motor_opcional():
    schema = yaml.safe_load(SCHEMA_ACC.read_text(encoding="utf-8"))
    assert "motor" in schema["properties"] and "motor" not in schema["required"]
    assert schema["properties"]["motor"]["properties"]["perfil"] == {"const": "colombia-java17"}


@pytest.mark.parametrize("fin", ["\n", "\r\n"])
def test_reentrega_no_duplica_el_comentario_de_cabecera(fin):
    """La 1.10.0 reemplazaba solo el `{...}` y dejaba los comentarios de cabecera de la entrega anterior: cada
    re-entrega (también de Validation y Curation) sumaba una copia del comentario."""
    texto = ACC_CONF.replace("\n", fin)
    uno, _ = ht.insertar_elemento_hocon(texto, "configs", "# EDF cabecera\n" + CFG, "filePattern")
    dos, accion = ht.insertar_elemento_hocon(uno, "configs", "# EDF cabecera\n" + CFG, "filePattern")
    assert accion == "reemplazado" and dos == uno and dos.count("# EDF cabecera") == 1
    otro, _ = ht.insertar_elemento_hocon(uno, "configs", "# EDF cabecera nueva\n" + CFG, "filePattern")
    assert otro.count("# EDF cabecera") == 2   # comentario distinto: el anterior no se toca (no es de la entrega)
