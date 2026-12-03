"""Regresión de 1.10.0: HF-160 a HF-166 (integración con la rama de Colombia, piloto SISBEN).

HF-160 perfil de motor colombia-java17 (Validation y Curation) · HF-161 catálogos reutilizados y --lookups-destino ·
HF-162 contrato Validation -> Curation derivado · HF-163 bloques para los archivos que lee el ambiente (entrega.json) ·
HF-164 nombres comunes de Colombia · HF-165 inventario de la rama de integración · HF-166 herramienta de entrega.

Todos los datos son SINTÉTICOS: los ejemplos SISBEN de las skills, los fixtures de evals y archivos de configuración
inventados (una «fuente muric» de juguete, un GDD y un foundation de dominio sintético). Ningún archivo de un ambiente
real se copia aquí; del perfil solo se usan identificadores (FQCN, nombres de archivo y de tabla)."""
import copy
import difflib
import hashlib
import importlib.util
import json
import re
import shutil
import sys
from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parent.parent
SK = RAIZ / ".kiro" / "skills"
VAL, CUR, SYN, SC, ANA = (SK / n for n in ("edf-validation", "edf-curation", "edf-synthesis", "edf-statecalc",
                                          "edf-analisis"))
SPEC_VAL = VAL / "assets/examples/sisben/source-spec.sisben.yaml"
EJ_CUR = CUR / "assets/examples/sisben"
FIX_JURAD = SYN / "evals/fixtures/yaml-skill-synthesis-jurad-sintetico.yaml"
FIX_WHERE = SC / "evals/fixtures/yaml-skill-statecalc-where-sintetico.yaml"
COMPARTIDO_SC = SC / "evals/fixtures/foundation-compartido-sintetico.json"
RAMA = "feature/sisben_agentico_java17"


def cargar(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = mod
    spec.loader.exec_module(mod)
    return mod


rv = cargar("render_validation_hf160", VAL / "scripts/render_templates.py")
rc = cargar("render_curation_hf160", CUR / "scripts/render_templates.py")
gsyn = cargar("render_synthesis_hf163", SYN / "scripts/render_synthesis_colombia.py")
gsc = cargar("render_statecalc_hf163", SC / "scripts/render_statecalc_colombia.py")
ht = cargar("hocon_textual_hf161", RAIZ / "tools/hocon_textual.py")
ent = cargar("entrega_docker_hf166", RAIZ / "tools/entrega_docker_colombia.py")
inv = cargar("verificar_inventario_hf165", RAIZ / "tools/verificar-inventario-integracion.py")
vc = cargar("verificar_claves_hf162", RAIZ / "tools/verificar-claves.py")

MOTOR_VAL = {"perfil": "colombia-java17", "evidencia": "decisión humana sintética de prueba (HF-165)",
             "paquete": "sisbeniv", "prefijo_clases": "SisbenIv", "event_type_constante": "SISBEN"}
IMPORTS_RAMA_VAL = ("import com.experian.edf.oxygen.domain.internal.processors.ProcessorContext",
                    "import com.experian.edf.oxygen.validation.ValidationContext",
                    "import com.experian.edf.oxygen.validation.{ValidatedEvent, ValidatedEventValueObject, "
                    "ValidationProcessor}",
                    "import com.experian.edf.oxygen.validator.internal.{ObjectError, ValidationData, ValidationError, "
                    "ValidationResult, ValidationSuccess}")
IMPORTS_GENERICOS_VAL = ("validation.context.", "validation.domain.", "validation.validator.", "domain.processors.")


def leer(p):
    return Path(p).read_text(encoding="utf-8")


def escribir_yaml(ruta, datos):
    Path(ruta).write_text(yaml.safe_dump(datos, allow_unicode=True, sort_keys=False, width=200), encoding="utf-8")
    return Path(ruta)


# ------------------------------------------------------------------------------------------- insumos sintéticos
def spec_val(perfil=True, existentes=False):
    s = rv.load_spec(SPEC_VAL)
    if perfil:
        s["motor"] = dict(MOTOR_VAL)
        s["paquetes"]["comun"] = "com.experian.edf.oxygen.validation.source.sisbeniv.common"
    if existentes:
        for c in s["catalogos"]:
            c["tabla_existente"] = {"archivo_registro": "configs/validation-lookup.conf",
                                    "indices": list(c["keys"]) + ["+".join(c["keys"] + ["otra"])],
                                    "evidencia": "registro sintético", "columnas_pm": c["columnas"][1:]}
    return s


def generar_val(tmp, **kw):
    out = tmp / "propuestas" / "validation"
    manifest = rv.render_all(spec_val(**kw), out)
    return out, manifest


def preparar_cur(tmp, perfil=True, contrato=True, mutar=None):
    """Copia el ejemplo SISBEN de Curation (spec + fixture) y le aplica el perfil y el contrato con Validation."""
    base = tmp / "insumos"
    shutil.copytree(EJ_CUR / "fixture", base / "fixture")
    s = yaml.safe_load(leer(EJ_CUR / "source-spec.sisben.yaml"))
    if perfil:
        b = "src/main/scala/com/experian/edf/oxygen/curation/"
        s["motor"] = {"perfil": "colombia-java17", "evidencia": "decisión humana sintética de prueba",
                      "paquete": "sisbeniv", "prefijo_clases": "SisbenIv", "event_type_constante": "SISBEN",
                      "utilidades_compartidas": [
                          {"transformacion": "nombre", "decision": "no_reutilizar", "motivo": "la spec define su regla"},
                          {"transformacion": "documento", "decision": "no_reutilizar", "motivo": "sin truncar"}]}
        s["paquetes"] = {"fuente": "com.experian.edf.oxygen.curation.common.event.sisbeniv",
                         "compartido": "com.experian.edf.oxygen.curation.common.event.sisbeniv.common",
                         "processor": "com.experian.edf.oxygen.curation.extension.processor.sisbeniv"}
        s["processor"] = {"nombre_clase": "SisbenIvCurationProcessor"}
        s["rutas_destino"].update(raiz_fuente=b + "common/event/sisbeniv/", raiz_compartido=b + "common/event/sisbeniv/common/",
                                  raiz_processor=b + "extension/processor/sisbeniv/",
                                  test_resources="src/test/resources/sisbeniv/")
    if contrato:
        shutil.copyfile(SPEC_VAL, base / "source-spec-validation.yaml")
        s["contrato_entrada"] = {"generador": "edf-validation", "source_spec": "source-spec-validation.yaml"}
    if mutar:
        mutar(s)
    return escribir_yaml(base / "source-spec-curation.yaml", s)


def render_cur(ruta, out):
    return rc.render(ruta, out, CUR / "assets/templates", CUR / "assets/schema/source-spec.schema.yaml")


def archivo(out, patron):
    return next(p for p in Path(out).rglob(patron))


# ======================================================================================== HF-160 Validation
def test_hf160_validation_perfil_imports_objecterror_y_constante(tmp_path):
    out, manifest = generar_val(tmp_path)
    proc = leer(archivo(out, "SisbenIvValidationProcessor.scala"))
    assert "package com.experian.edf.oxygen.validation.source.sisbeniv.processor" in proc
    for imp in IMPORTS_RAMA_VAL:
        assert imp in proc
    imports = [l for l in proc.splitlines() if l.startswith("import com.experian.edf.oxygen.")]
    assert not any(g in l for l in imports for g in IMPORTS_GENERICOS_VAL)
    assert "errorCodeName =" not in proc   # ObjectError posicional
    assert 'ObjectError("OxygenDuplicateError", "OxygenDuplicate", "", "")' in proc
    assert 'ObjectError(e.campo, e.codigo, e.nivel, e.causa, "event")' in proc
    assert "import com.experian.edf.oxygen.validation.util.constants.Constants" in proc
    assert "override val outputEventType: Int = Constants.EVENT_TYPE.SISBEN" in proc
    assert "ASSUMPTION VAL-PA04" in proc
    evento = leer(archivo(out, "SisbenIvValidatedEvent.scala"))
    assert "import com.experian.edf.oxygen.validation.ValidatedEvent\n" in evento
    assert manifest["motor"]["paquete_fuente"] == "com.experian.edf.oxygen.validation.source.sisbeniv"
    assert (out / "src/test/resources/sisbeniv").is_dir()


def test_hf160_validation_sin_perfil_no_cambia(tmp_path):
    out = tmp_path / "gen"
    rv.render_all(rv.load_spec(SPEC_VAL), out)
    gen = VAL / "assets/examples/sisben/generated"
    for p in gen.rglob("*"):
        if p.is_file() and p.name != "manifest.json":
            assert (out / p.relative_to(gen)).read_bytes() == p.read_bytes(), p
    assert not (out / "entrega").exists()


def test_hf160_validation_perfil_exige_paquete_propio():
    s = spec_val()
    del s["motor"]["paquete"]
    assert any("motor.paquete es obligatorio" in e for e in rv.verify_spec(s))
    s = spec_val()
    s["motor"]["paquete"] = "sisben"   # el paquete de la implementación existente de la rama
    assert any("ya existe en la rama" in e for e in rv.verify_spec(s))
    s = rv.load_spec(SPEC_VAL)
    s["motor"] = {"perfil": "generico", "evidencia": "x", "event_type_constante": "SISBEN"}
    assert any("solo aplica con un perfil de rama" in e for e in rv.verify_spec(s))


# ========================================================================================= HF-160 Curation
def test_hf160_curation_perfil_clase_base_paquetes_y_constante(tmp_path):
    ruta = preparar_cur(tmp_path)
    out = tmp_path / "gen"
    manifest = render_cur(ruta, out)
    proc = leer(out / "src/main/scala/com/experian/edf/oxygen/curation/extension/processor/sisbeniv/SisbenIvCurationProcessor.scala")
    assert proc.startswith("// CUR-TPL-06") and "package com.experian.edf.oxygen.curation.extension.processor.sisbeniv\n" in proc
    assert "import com.experian.edf.oxygen.curation.domain.CuratedEvent" in proc
    assert "import com.experian.edf.oxygen.domain.internal.{CuratedEvent" not in proc
    assert "import com.experian.edf.oxygen.domain.internal.Payload" in proc
    assert "override val outputEventType: Int = Constants.EVENT_TYPE.SISBEN" in proc
    assert "import com.experian.edf.oxygen.curation.common.util.constants.Constants" in proc
    evento = leer(out / "src/main/scala/com/experian/edf/oxygen/curation/common/event/sisbeniv/SisbenIvCuratedEvent.scala")
    assert "import com.experian.edf.oxygen.curation.domain.CuratedEvent\n" in evento
    spec_test = leer(next(out.rglob("SisbenIvCurationProcessorSpec.scala")))
    assert "import com.experian.edf.oxygen.curation.extension.processor.sisbeniv.SisbenIvCurationProcessor" in spec_test
    assert manifest["motor"]["processor_fqcn"].endswith("extension.processor.sisbeniv.SisbenIvCurationProcessor")


@pytest.mark.parametrize("mutar, mensaje", [
    (lambda s: s["motor"].pop("utilidades_compartidas"), "motor.utilidades_compartidas"),
    (lambda s: s["motor"]["utilidades_compartidas"][0].update(decision="reutilizar"), "no lo genera 1.10.0"),
    (lambda s: s["paquetes"].update(processor="com.experian.edf.oxygen.curation.extension.processor"), "ya existe en la rama"),
    (lambda s: s["rutas_destino"].update(raiz_processor="src/main/scala/otro/"), "no corresponde al paquete"),
    (lambda s: s["processor"].update(nombre_clase="SISBENCurationProcessor"), "debe empezar por"),
])
def test_hf160_curation_perfil_rechaza(tmp_path, mutar, mensaje):
    ruta = preparar_cur(tmp_path, mutar=mutar)
    with pytest.raises(rc.RenderError, match=re.escape(mensaje)):
        render_cur(ruta, tmp_path / "gen")


# ========================================================================================= HF-161 catálogos
def test_hf161_validation_reutiliza_tablas_y_no_emite_lookups(tmp_path):
    out, manifest = generar_val(tmp_path, existentes=True)
    assert not list(out.rglob("lookups-*.conf"))
    assert {c["tabla"] for c in manifest["catalogos_reutilizados"]} == {c["tabla"] for c in spec_val()["catalogos"]}
    entrega = json.loads(leer(out / "entrega/entrega.json"))
    assert [o["archivo"] for o in entrega["config"]] == ["configs/validation-application.conf"]


def test_hf161_validation_tabla_nueva_con_processor_de_la_rama(tmp_path):
    s = spec_val(existentes=True)
    nueva = s["catalogos"][0]
    del nueva["tabla_existente"]
    out = tmp_path / "gen"
    rv.render_all(s, out)
    lookups = leer(next(out.rglob("lookups-sisbeniv.conf")))
    assert lookups.count("tableName = ") == 1 and 'processor = "com.experian.edf.oxygen.validation.util.CSVLookupProcessor"' in lookups
    entrega = json.loads(leer(out / "entrega/entrega.json"))
    assert entrega["config"][1]["archivo"] == "configs/validation-lookup.conf"
    assert "processor =" in leer(out / entrega["config"][1]["bloque"])


def test_hf161_validation_consulta_solo_indices_reales():
    s = spec_val(existentes=True)
    s["catalogos"][0]["tabla_existente"]["indices"] = ["code/text"]
    assert any("no es un índice del registro real" in e for e in rv.verify_spec(s))


LOOKUPS_SINTETICO = """oxygen {
  lookups = [
    {
      tableName = "%s"
      keys = [{index = "%s"}, {index = "%s"}]
    },
    // { tableName = "COMENTADA" keys = [{index = "x"}] },
    {
      tableName = "TABLA_DE_OTRA_FUENTE"
      keys = [{index = "code/text"}]
    }
  ]
}
"""


def test_hf161_lookups_destino_cruza_el_registro_real():
    s = spec_val(existentes=True)
    cat = s["catalogos"][0]
    s["catalogos"] = [cat]
    bien = LOOKUPS_SINTETICO % (cat["tabla"], cat["tabla_existente"]["indices"][0], cat["tabla_existente"]["indices"][1])
    assert rv.verificar_lookups_destino(s, bien) == []
    assert "COMENTADA" not in ht.lookups_registrados(bien)
    sin = LOOKUPS_SINTETICO % ("OTRA", "a", "b")
    assert any("no está registrada" in e for e in rv.verificar_lookups_destino(s, sin))
    nueva = copy.deepcopy(s)
    del nueva["catalogos"][0]["tabla_existente"]
    assert any("declárala tabla_existente" in e for e in rv.verificar_lookups_destino(nueva, bien))


def test_hf161_curation_reutiliza_tabla_y_cruza_destino(tmp_path):
    def existente(s):
        cat = next(c for c in s["catalogos"] if c["registrar_en_curation"])
        cat["tabla_existente"] = {"archivo_registro": "inner.conf", "indices": cat["claves"], "evidencia": "sintético"}
    ruta = preparar_cur(tmp_path, mutar=existente)
    out = tmp_path / "gen"
    manifest = render_cur(ruta, out)
    assert not list((out / "fragmentos").glob("oxygen-lookup-inner*"))
    assert manifest["catalogos_reutilizados"][0]["consulta"]
    entrega = json.loads(leer(out / "entrega/entrega.json"))
    assert [o["lista"] for o in entrega["config"]] == ["configs"]
    s = yaml.safe_load(leer(ruta))
    cat = next(c for c in s["catalogos"] if c["registrar_en_curation"])
    texto = LOOKUPS_SINTETICO % (cat["tabla"], cat["claves"][0], "otro")
    assert rc.verificar_lookups_destino(s, texto) == []
    assert rc.verificar_lookups_destino(s, LOOKUPS_SINTETICO % ("X", "a", "b"))


def test_hf161_curation_tabla_nueva_con_processor_csv(tmp_path):
    out = tmp_path / "gen"
    render_cur(preparar_cur(tmp_path), out)
    entrega = json.loads(leer(out / "entrega/entrega.json"))
    lookup = next(o for o in entrega["config"] if o["lista"] == "lookups")
    assert lookup["archivo"] == "configs-colombia/curation-common-application-inner.conf"
    assert 'processor = "com.experian.edf.oxygen.curation.common.util.CSVLookupProcessor"' in leer(out / lookup["bloque"])


# ============================================================================== HF-162 contrato Validation -> Curation
def test_hf162_curation_lee_exactamente_las_claves_del_evento_validado(tmp_path):
    out_val, _ = generar_val(tmp_path / "v", perfil=False)
    evento = leer(next(out_val.rglob("*ValidatedEvent.scala")))
    publicadas = re.findall(r'm\.put\("([A-Z0-9_]+)", Campos\.crudo', evento)
    assert publicadas == rv.claves_evento_validado(rv.load_spec(SPEC_VAL))
    ruta = preparar_cur(tmp_path / "c", perfil=False)
    out = tmp_path / "c" / "gen"
    manifest = render_cur(ruta, out)
    assert manifest["contrato_entrada"]["claves"] == publicadas
    lector = leer(next(out.rglob("*AcceptedRecord.scala")))
    assert "RESUELTO C-CUR-07 (contrato derivado de edf-validation" in lector
    assert "ASSUMPTION C-CUR-07" not in lector
    assert f'val CamposEntrada: Seq[String] = Seq({", ".join(chr(34) + k + chr(34) for k in publicadas)})' in lector


def test_hf162_contrato_roto_falla(tmp_path):
    def desordenar(s):
        s["campos_entrada"][0], s["campos_entrada"][1] = s["campos_entrada"][1], s["campos_entrada"][0]
    with pytest.raises(rc.RenderError, match="otro orden"):
        render_cur(preparar_cur(tmp_path / "a", perfil=False, mutar=desordenar), tmp_path / "a" / "gen")

    def codigo_ajeno(s):
        s["codigos_error"]["NO_EXISTE_01"] = s["campos_entrada"][0]
    with pytest.raises(rc.RenderError, match="codigos_error que Validation no emite"):
        render_cur(preparar_cur(tmp_path / "b", perfil=False, mutar=codigo_ajeno), tmp_path / "b" / "gen")


def test_hf162_verificar_claves_cruza_validation_y_curation():
    val = rv.load_spec(SPEC_VAL)
    cur = yaml.safe_load(leer(EJ_CUR / "source-spec.sisben.yaml"))
    assert vc.contrato_validation_curation(val, cur) is None
    cur["campos_entrada"] = cur["campos_entrada"][1:]
    es_error, msg = vc.contrato_validation_curation(val, cur)
    assert not es_error and "faltan" in msg
    cur["contrato_entrada"] = {"generador": "edf-validation", "source_spec": "x.yaml"}
    assert vc.contrato_validation_curation(val, cur)[0] is True


# ========================================================================== HF-163 bloques para el ambiente
def test_hf163_validation_elemento_para_validation_application(tmp_path):
    out, manifest = generar_val(tmp_path)
    entrega = json.loads(leer(out / "entrega/entrega.json"))
    op = entrega["config"][0]
    assert (op["archivo"], op["lista"], op["clave"], op["despues_de"]) == (
        "configs/validation-application.conf", "configs", "filePattern", "muric")
    elemento = leer(out / op["bloque"])
    assert elemento.startswith("# EDF SisbenIv") and "source.sisbeniv.processor.SisbenIvValidationProcessor" in elemento
    assert "ASSUMPTION" not in elemento
    assert entrega["claves_validated_record_json"] == rv.claves_evento_validado(spec_val())
    rutas = {a["ruta"] for a in manifest["archivos"]}
    assert {"entrega/entrega.json", op["bloque"]} <= rutas
    assert all(c["origen"].startswith("src/") for c in entrega["copiar"])


def jurad(tmp, motor=True):
    i = yaml.safe_load(leer(FIX_JURAD))
    i["documento"]["ingesta"] = "jurad"
    i["modo_colombia"] = {"aplica": True}
    i["carga"] = {"tipo_carga": "delta"}
    if motor:
        i["motor"] = {"perfil": "colombia-java17", "evidencia": "sintética",
                      "gdd_destino": {"archivo": "configs-colombia/gdd-sintetico.json", "domain": "dominioSintetico"}}
    return escribir_yaml(tmp / "yaml-skill-synthesis.yaml", i), i


def test_hf163_synthesis_domain_del_destino_omite_existentes_y_entrega(tmp_path):
    ruta, i = jurad(tmp_path)
    campos = i["instruccion_generacion_gdd"]["contenido_a_escribir"]["campos_a_generar"]
    igual = {"name": campos[0]["name"], "fieldType": campos[0]["fieldType"]}   # sin handler = LFP
    if campos[0]["handler"] != "LFP":
        igual["handler"] = campos[0]["handler"]
    destino = tmp_path / "gdd.json"
    destino.write_text(json.dumps({"domain": "dominioSintetico", "version": 1, "fields": [igual]}), encoding="utf-8")
    salidas = gsyn.generar(ruta, destino)
    gdd = json.loads(salidas["domaindictionary.json"])
    assert gdd["domain"] == "dominioSintetico" and campos[0]["name"] not in {f["name"] for f in gdd["fields"]}
    assert json.loads(salidas["generacion.json"])["omitidos_por_existir"] == [campos[0]["name"]]
    op = json.loads(salidas["entrega.json"])["config"][0]
    assert op["operacion"] == "json_insertar_campos" and op["por_defecto"] == {"handler": "LFP"}
    otro = dict(igual, fieldType="Complex" if igual["fieldType"] != "Complex" else "String")
    destino.write_text(json.dumps({"domain": "d", "version": 1, "fields": [otro]}), encoding="utf-8")
    with pytest.raises(ValueError, match="no se pisa"):
        gsyn.generar(ruta, destino)
    (tmp_path / "x").mkdir()
    sin, _ = jurad(tmp_path / "x", motor=False)
    assert "entrega.json" not in gsyn.generar(sin)


def test_hf163_statecalc_entrega_foundation_aggregate_y_conf(tmp_path):
    i = yaml.safe_load(leer(FIX_WHERE))
    i["motor"] = {"perfil": "colombia-java17", "evidencia": "sintética"}
    salidas = gsc.generar(escribir_yaml(tmp_path / "sc.yaml", i), COMPARTIDO_SC)
    e = json.loads(salidas["entrega.json"])
    assert e["copiar"] == [{"origen": "statecalc-aggregate-fuentex.json",
                            "destino": "configs-colombia/statecalc-aggregate-fuentex.json"}]
    ops = {o["operacion"]: o for o in e["config"]}
    assert ops["json_insertar_campos"]["archivo"].endswith("statecalcAlpha-js-foundation-stage.json")
    assert ops["hocon_insertar_cadena"]["despues_de"] == "statecalc-aggregate-muric.json"
    assert "entrega.json" not in gsc.generar(FIX_WHERE, COMPARTIDO_SC)


def test_hf163_verificar_claves_acepta_complex_para_la_lista():
    errores, _ = vc.forma_gdd_synthesis(
        {"instruccion_generacion_gdd": {"contenido_a_escribir": {"campos_a_generar": [
            {"name": "advertencias", "fieldType": "Complex", "handler": "LFP"}]}}}, {}, "advertencias")
    assert errores == []


# ===================================================================================== textual (HF-161/163/166)
APP = """oxygen {
  stage {
    validation {
      configs = [
        {
          filePattern = ".*fuentea/A_\\\\d{8}\\\\.txt"
          processor = "x.y.FuenteAProcessor"
        },
        {
          filePattern = ".*muric/M_\\\\d{8}\\\\.json"
          processor = "x.y.MuricSinteticoProcessor"
        },
        // {
        //   filePattern = ".*comentado"
        // },
        {
          filePattern = ".*fuentez/Z_\\\\d{8}\\\\.txt"
          processor = "x.y.FuenteZProcessor"
        }
      ]
    }
  }
}
"""
BLOQUE = '# EDF prueba\n{\n  filePattern = ".*nueva/N_\\\\d{8}\\\\.txt"\n  processor = "x.y.NuevaProcessor"\n}\n'


def solo_inserciones(antes, despues):
    ops = difflib.SequenceMatcher(None, antes, despues, autojunk=False).get_opcodes()
    return all(op in ("equal", "insert") for op, *_ in ops)


@pytest.mark.parametrize("fin", ["\n", "\r\n"])
def test_textual_inserta_despues_de_muric_sin_tocar_lo_ajeno(fin):
    texto = "﻿" + APP.replace("\n", fin)
    nuevo, accion = ht.insertar_elemento_hocon(texto, "configs", BLOQUE, "filePattern", "muric")
    assert accion == "insertado" and nuevo.startswith("﻿") and solo_inserciones(texto, nuevo)
    assert nuevo.index("NuevaProcessor") > nuevo.index("MuricSinteticoProcessor")
    assert nuevo.index("NuevaProcessor") < nuevo.index("FuenteZProcessor")
    if fin == "\r\n":
        assert "\n" not in nuevo.replace("\r\n", "")
    otra, accion2 = ht.insertar_elemento_hocon(nuevo, "configs", BLOQUE.replace("NuevaProcessor", "Nueva2Processor"),
                                               "filePattern", "muric")
    assert accion2 == "reemplazado" and "NuevaProcessor" not in otra and otra.count("Nueva2Processor") == 1


def test_textual_lista_de_cadenas_y_json():
    conf = 'paths {\n  calculationConfigurations = [\n    "a.json",\n    "muric.json",\n    "z.json"\n  ]\n}\n'
    nuevo, accion = ht.insertar_cadena_lista(conf, "calculationConfigurations", "nueva.json", "muric.json")
    assert accion == "insertado" and '"muric.json",\n    "nueva.json",\n    "z.json"' in nuevo
    assert ht.insertar_cadena_lista(nuevo, "calculationConfigurations", "nueva.json", "muric.json")[1] == "ya_existe"
    gdd = '{\n  "domain": "d",\n  "version": 1,\n  "fields": [\n    {\n      "name": "a",\n      "fieldType": "Int"\n    }\n  ]\n}\n'
    nuevo, info = ht.insertar_campos_json(gdd, [{"name": "a", "fieldType": "Int", "handler": "LFP"},
                                               {"name": "b", "fieldType": "String", "handler": "LFP"}],
                                          comparar=("fieldType", "handler"), por_defecto={"handler": "LFP"})
    assert info == {"insertados": ["b"], "omitidos": ["a"]} and solo_inserciones(gdd, nuevo)
    assert '    {\n      "name": "b",' in nuevo
    with pytest.raises(ht.ErrorEdicion, match="mayúsculas"):
        ht.insertar_campos_json(gdd, [{"name": "A", "fieldType": "Int"}], comparar=("fieldType",))
    with pytest.raises(ht.ErrorEdicion, match="no se pisa"):
        ht.insertar_campos_json(gdd, [{"name": "a", "fieldType": "Long"}], comparar=("fieldType",))


# ============================================================================== HF-164 nombres comunes
def test_hf164_lista_real_y_avisos():
    datos = yaml.safe_load(leer(ANA / "assets/nombres-comunes-colombia.yaml"))
    assert datos["nombres_no_colombia"]["currentPartyType"]["usar"] == "counterpartyIdType"
    assert datos["nombres_no_colombia"]["subscriberBlockReason"]["usar"] == "blockReason"
    assert "currentParty" not in rc.NOMBRES_COMUNES_COLOMBIA
    s = yaml.safe_load(leer(EJ_CUR / "source-spec.sisben.yaml"))
    avisos = rc.avisos_nombres_colombia(s)
    assert len(avisos) == 3 and all(a.startswith("ADVERTENCIA HF-164") for a in avisos)
    s["nombres_comunes"] = {"desviaciones": [{"nombre": "currentPartyType", "cita": "spec §10.1"}]}
    avisos = rc.avisos_nombres_colombia(s)
    assert sum(a.startswith("NOTA HF-164") for a in avisos) == 1
    publicadas = {m["destino"] for m in s["campos_curados"]}
    assert len(vc.avisos_nombres_colombia(s, publicadas)) == 3


# ============================================================================== HF-165 inventario
def inventario_completo():
    texto = leer(ANA / "assets/templates/inventario-rama-integracion.yaml.tpl")
    i = yaml.safe_load(texto)["inventario_rama_integracion"]
    i.update(rama_integracion="feature/colombia_java17", rama_trabajo=RAMA, fuente_evidencia="árbol sintético")
    i["implementacion_existente"].update(existe=True, archivos=["validation: source/fuente/x"], decision="convivir",
                                         paquete_propio="sisbeniv", prefijo_clases="SisbenIv")
    i["clases_base"]["validation"].update(processor="a.B", contexto="a.C", evidencia="sintética")
    i["clases_base"]["curation"].update(processor="a.D", curated_event="a.E", evidencia="sintética")
    i["catalogos_registrados"] = [{"tabla": "T1", "etapa": "validation", "archivo_registro": "x.conf",
                                   "indices": ["code/text", "name"], "evidencia": "sintética",
                                   "codigos_comparados": "no_verificado"}]  # HF-167 (1.10.1)
    i["archivos_configuracion"] = {e: [f"{e}.conf"] for e in ("validation", "curation", "synthesis", "statecalc")}
    i["runtime_por_etapa"] = {e: {"java": 17, "spark": "3.5.3", "scala": "2.12"}
                              for e in ("validation", "acceptance", "curation", "pinning", "synthesis", "statecalc")}
    i["nombres_compartidos"]["revisados"] = True
    return {"inventario_rama_integracion": i}


def expediente_inventario(tmp, inventario, motor):
    (tmp / "insumos").mkdir(parents=True)
    (tmp / "analisis").mkdir()
    s = {"motor": motor, "catalogos": [{"tabla": "T1", "tabla_existente": {"indices": ["code/text"]}}]}
    escribir_yaml(tmp / "insumos/source-spec-validation.yaml", s)
    if inventario is not None:
        escribir_yaml(tmp / "analisis/inventario-rama-integracion.yaml", inventario)
    return tmp


def test_hf165_inventario_obligatorio_y_coherente(tmp_path, capsys):
    motor = {"perfil": "colombia-java17", "paquete": "sisbeniv", "prefijo_clases": "SisbenIv"}
    assert inv.main(["--expediente", str(expediente_inventario(tmp_path / "a", None, motor))]) == 1
    assert "obligatorio" in capsys.readouterr().out
    assert inv.main(["--expediente", str(expediente_inventario(tmp_path / "b", inventario_completo(), motor))]) == 0
    otro = dict(motor, paquete="otro")
    assert inv.main(["--expediente", str(expediente_inventario(tmp_path / "c", inventario_completo(), otro))]) == 1
    incompleto = inventario_completo()
    incompleto["inventario_rama_integracion"]["runtime_por_etapa"].pop("pinning")
    assert inv.main(["--expediente", str(expediente_inventario(tmp_path / "d", incompleto, motor))]) == 1
    assert inv.main(["--expediente", str(expediente_inventario(tmp_path / "e", None, {}))]) == 0


# ============================================================================== HF-166 entrega
CUR_INNER = """oxygen {
  stage {
    curation {
      configs = [
        {
          filePattern = ".*/M_\\\\d{8}\\\\.json.*"
          processor = "x.y.MuricSinteticoCurationProcessor"
        }
      ]
    }
  }
  lookups = [
    {
      tableName = "OTRA_TABLA"
      keys = [{index = "code/text"}]
    }
  ]
}
"""
SC_CONF = 'paths {\n  calculationConfigurations = [\n    "a.json",\n    "statecalc-aggregate-muric.json",\n    "z.json"\n  ]\n}\n'


def arbol_destino(raiz: Path) -> Path:
    """Árbol mínimo SINTÉTICO con la forma de PoryectoDocker (oxygen-<etapa>/oxygen-<etapa>)."""
    def poner(rel, texto, crlf=False):
        p = raiz / rel
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes((texto.replace("\n", "\r\n") if crlf else texto).encode("utf-8"))
    poner("oxygen-validation/oxygen-validation/configs/validation-application.conf", APP, crlf=True)
    poner("oxygen-validation/oxygen-validation/src/main/scala/LEEME.txt", "sintético\n")
    poner("oxygen-validation/oxygen-validation/configs/validation-lookup.conf",
          LOOKUPS_SINTETICO % ("TABLA_SINTETICA", "code/text", "name"))
    poner("oxygen-curation/oxygen-curation/configs-colombia/curation-common-application-inner.conf", CUR_INNER)
    poner("oxygen-curation/oxygen-curation/src/main/scala/LEEME.txt", "sintético\n")
    poner("oxygen-synthesis/oxygen-synthesis/configs-colombia/gdd-sintetico.json",
          json.dumps({"domain": "dominioSintetico", "version": 1, "fields": [{"name": "otro", "fieldType": "Int"}]},
                     indent=2) + "\n")
    poner("oxygen-statecalculation/oxygen-statecalculation/configs-colombia/statecalcAlpha-js-foundation-stage.json",
          json.dumps({"domain": "dominiosintetico", "fields": [{"name": "isFUENTEX", "dataType": "BOOLEAN"}]},
                     indent=2) + "\n")
    poner("oxygen-statecalculation/oxygen-statecalculation/configs-colombia/statecalculation-common-application-inner.conf",
          SC_CONF)
    return raiz


def hashes(raiz):
    return {str(p.relative_to(raiz)): hashlib.sha256(p.read_bytes()).hexdigest() for p in raiz.rglob("*") if p.is_file()}


def expediente_completo(tmp):
    exp = tmp / "exp"
    rv.render_all(spec_val(), exp / "propuestas/validation")
    render_cur(preparar_cur(tmp / "cur"), exp / "propuestas/curation")
    ruta, _ = jurad(tmp)
    (exp / "propuestas/synthesis").mkdir(parents=True)
    for n, t in gsyn.generar(ruta).items():
        (exp / "propuestas/synthesis" / n).write_text(t, encoding="utf-8")
    i = yaml.safe_load(leer(FIX_WHERE))
    i["motor"] = {"perfil": "colombia-java17", "evidencia": "sintética"}
    (exp / "propuestas/statecalc").mkdir(parents=True)
    for n, t in gsc.generar(escribir_yaml(tmp / "sc.yaml", i), COMPARTIDO_SC).items():
        (exp / "propuestas/statecalc" / n).write_text(t, encoding="utf-8")
    return exp


def test_hf166_entrega_completa_sin_tocar_los_repos(tmp_path):
    exp = expediente_completo(tmp_path)
    destino = arbol_destino(tmp_path / "PoryectoDocker")
    antes = hashes(destino)
    salida = tmp_path / "entrega"
    assert ent.main(["--expediente", str(exp), "--destino", str(destino), "--salida", str(salida)]) == 0
    assert hashes(destino) == antes   # la herramienta solo lee los repos
    plan = json.loads(leer(salida / "plan.json"))
    assert [r["repo"] for r in plan["repos"]] == ["oxygen-validation", "oxygen-curation", "oxygen-synthesis",
                                                  "oxygen-statecalculation"]
    app_antes = (destino / "oxygen-validation/oxygen-validation/configs/validation-application.conf").read_bytes().decode()
    app = (salida / "archivos/oxygen-validation/configs/validation-application.conf").read_bytes().decode()
    assert solo_inserciones(app_antes, app) and "\n" not in app.replace("\r\n", "")   # CRLF del archivo
    assert app.index("SisbenIvValidationProcessor") > app.index("MuricSinteticoProcessor")
    lookups = leer(salida / "archivos/oxygen-validation/configs/validation-lookup.conf")
    assert solo_inserciones(LOOKUPS_SINTETICO % ("TABLA_SINTETICA", "code/text", "name"), lookups)
    assert lookups.count("validation.util.CSVLookupProcessor") == len(spec_val()["catalogos"])
    inner = leer(salida / "archivos/oxygen-curation/configs-colombia/curation-common-application-inner.conf")
    assert solo_inserciones(CUR_INNER, inner) and "SisbenIvCurationProcessor" in inner and "CSVLookupProcessor" in inner
    conf = leer(salida / "archivos/oxygen-statecalculation/configs-colombia/statecalculation-common-application-inner.conf")
    assert '"statecalc-aggregate-muric.json",\n    "statecalc-aggregate-fuentex.json",' in conf
    assert (salida / "archivos/oxygen-statecalculation/configs-colombia/statecalc-aggregate-fuentex.json").is_file()
    assert (salida / "archivos/oxygen-validation/src/main/scala/com/experian/edf/oxygen/validation/source/sisbeniv"
            "/processor/SisbenIvValidationProcessor.scala").is_file()
    ps1 = (salida / "entregar-sisben.ps1").read_bytes()
    assert ps1.startswith(b"\xef\xbb\xbf")
    guion = ps1.decode("utf-8-sig")
    for necesario in (f"$Rama = '{RAMA}'", "$RamaBase = 'origin/feature/colombia_java17'", "'merge-base', '--is-ancestor'",
                      "'status', '--porcelain'", "[switch]$Simular", "'reset', '--hard'", "'commit', '-m'",
                      "rollback-$fecha.txt"):
        assert necesario in guion, necesario
    assert "'push'" not in guion and "git push" not in guion
    for r in plan["repos"]:
        for a in r["archivos"]:
            if a["accion"] != "sin_cambios":
                assert a["sha_despues"] in guion and (a["sha_antes"] in guion)
    # Segunda entrega a la misma carpeta: se reemplaza (es una entrega anterior).
    assert ent.main(["--expediente", str(exp), "--destino", str(destino), "--salida", str(salida)]) == 0


def test_hf166_reemplaza_el_elemento_con_el_mismo_filepattern(tmp_path):
    exp = tmp_path / "exp"
    rv.render_all(spec_val(), exp / "propuestas/validation")
    destino = arbol_destino(tmp_path / "repos")
    elemento = leer(exp / "propuestas/validation/entrega/validation-application.sisbeniv.elemento.conf")
    app = destino / "oxygen-validation/oxygen-validation/configs/validation-application.conf"
    previo, _ = ht.insertar_elemento_hocon(app.read_bytes().decode(), "configs",
                                           elemento.replace("SisbenIvValidationProcessor", "VersionViejaProcessor"),
                                           "filePattern", "muric")
    app.write_bytes(previo.encode())
    assert ent.main(["--expediente", str(exp), "--destino", str(destino), "--salida", str(tmp_path / "s")]) == 0
    nuevo = (tmp_path / "s/archivos/oxygen-validation/configs/validation-application.conf").read_bytes().decode()
    assert "VersionViejaProcessor" not in nuevo and nuevo.count("SisbenIvValidationProcessor") == 1
    assert "reemplazado" in leer(tmp_path / "s/plan.md")


def test_hf166_rechazos(tmp_path):
    exp = tmp_path / "exp"
    rv.render_all(spec_val(), exp / "propuestas/validation")
    destino = arbol_destino(tmp_path / "repos")
    # --salida dentro de los repos
    assert ent.main(["--expediente", str(exp), "--destino", str(destino), "--salida", str(destino / "x")]) == 1
    # carpeta de salida ajena y no vacía
    ajena = tmp_path / "ajena"
    ajena.mkdir()
    (ajena / "algo.txt").write_text("x")
    assert ent.main(["--expediente", str(exp), "--destino", str(destino), "--salida", str(ajena)]) == 1
    # choque de mayúsculas en Windows
    (destino / "oxygen-validation/oxygen-validation/src/main/scala/COM").mkdir(parents=True)
    with pytest.raises(ent.ErrorEntrega, match="mayúsculas"):
        ent.preparar(exp, destino)
    # sin entrega.json
    with pytest.raises(ent.ErrorEntrega, match="no hay entrega.json"):
        ent.preparar(tmp_path / "vacio", destino)


# ============================================================================== versión y changelog
def test_version_y_changelog():
    version = tuple(map(int, leer(RAIZ / "VERSION").strip().split(".")))
    assert version >= (1, 10, 0)
    changelog = leer(RAIZ / "CHANGELOG.md")
    assert "## [1.10.0]" in changelog
    for hf in range(160, 167):
        assert f"HF-{hf}" in changelog
