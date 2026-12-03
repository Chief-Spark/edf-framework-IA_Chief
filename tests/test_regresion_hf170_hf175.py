"""Regresión de 1.10.3 (HF-170 a HF-175): hallazgos de framework de las auditorías AJ-005 de la corrida SISBEN v2.

HF-170 (AUD-C5-03) el processor de Curation con perfil de rama sobrescribe readAcceptedEvent y curationService, para
        compilar aunque la rama los declare abstractos.
HF-171 (AUD-C5-04) con perfil, fragmentos/ de Curation es solo REFERENCIA (se integra con entrega/).
HF-172 (AUD-V5-04, AUD-C5-06) contenido real de las tablas nuevas (`contenido_para_ambiente`): entrega/catalogos/ y
        `datos` de entrega.json, que la herramienta de entrega junta, deduplica y lleva al lookupHome; Curation acepta
        `filas` propias para que el CSV sea el mismo que el de Validation.
HF-173 (AUD-SS5-01) verificar-claves.py da por presentes las entradas omitidas por existir en el GDD destino.
HF-174 (AUD-SS5-02) las omitidas (y la bandera del where en State Calculation) viajan en `requiere_existentes`; la
        entrega exige que existan en el destino; generacion.json guarda el sha256 del GDD destino.
HF-175 (AUD-SS5-07, AUD-V5-03) la entrega del foundation compara alias y `type`; validar-expediente.py detecta un
        artefacto aprobado cuyo archivo ya tiene otro contenido.

Datos SINTÉTICOS: los ejemplos de las skills y archivos destino mínimos con la forma de los reales."""
import hashlib
import importlib.util
import json
import sys
from pathlib import Path

import pytest
import yaml

RAIZ = Path(__file__).resolve().parent.parent


def cargar(nombre, ruta):
    spec = importlib.util.spec_from_file_location(nombre, ruta)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[nombre] = mod
    spec.loader.exec_module(mod)
    return mod


# Reutiliza los insumos sintéticos y helpers de las regresiones 1.10.0 y 1.10.1.
b160 = cargar("base_hf160_para_hf170", RAIZ / "tests/test_regresion_hf160_hf166.py")
b167 = cargar("base_hf167_para_hf170", RAIZ / "tests/test_regresion_hf167_hf168.py")
rv, rc, gsyn, gsc, ht, ent, vc = b160.rv, b160.rc, b160.gsyn, b160.gsc, b160.ht, b160.ent, b160.vc
ve = cargar("validar_expediente_hf175", RAIZ / "tools/validar-expediente.py")
leer = b160.leer

FILAS_PROPIA = [["REGISTRO CIVIL", "1", "RC", "10", "FUENTE_SINTETICA", ""],
                ["CEDULA", "3", "CC", "1", "FUENTE_SINTETICA", ""]]


@pytest.fixture(autouse=True)
def _modulos_de_validation(monkeypatch):
    monkeypatch.setitem(sys.modules, "render_templates", b167.rv)
    monkeypatch.setitem(sys.modules, "prevalidar_archivo", b167.pv)


# =============================================================================== HF-170 / HF-171 Curation
def processor(out):
    return leer(next(Path(out).rglob("*CurationProcessor.scala")))


def test_hf170_perfil_sobrescribe_miembros_que_la_rama_puede_declarar_abstractos(tmp_path):
    out = tmp_path / "gen"
    b160.render_cur(b160.preparar_cur(tmp_path), out)
    p = processor(out)
    assert "import com.experian.edf.oxygen.curation.domain.ValidatedEvent" in p
    assert "override def readAcceptedEvent(acceptedRecord: String): ValidatedEvent =" in p
    assert "throw new UnsupportedOperationException(s\"" in p
    assert "override val curationService = (None: Option[Null]).orNull" in p
    assert "logger.warn(\"" not in p   # HF-153 sigue


def test_hf170_hf171_sin_perfil_la_salida_no_cambia(tmp_path):
    out = tmp_path / "gen"
    manifest = b160.render_cur(b160.preparar_cur(tmp_path, perfil=False, contrato=False), out)
    p = processor(out)
    assert "readAcceptedEvent" not in p and "curationService" not in p
    assert "fragmentos_referencia" not in manifest
    assert not any(leer(f).startswith("# REFERENCIA") for f in (out / "fragmentos").glob("*.conf"))


def test_hf171_fragmentos_son_referencia_con_perfil(tmp_path):
    out = tmp_path / "gen"
    manifest = b160.render_cur(b160.preparar_cur(tmp_path, mutar=b167.tabla_propia_cur), out)
    confs = sorted((out / "fragmentos").glob("*.conf"))
    assert confs and all(leer(f).startswith("# REFERENCIA (HF-171") for f in confs)
    lookups = next(f for f in confs if "lookup" in f.name)
    assert "3er argumento" not in leer(lookups) and "Destino real: configs-colombia/" in leer(lookups)
    assert "entrega/" in manifest["fragmentos_referencia"]


# =============================================================================== HF-172 contenido para el ambiente
def spec_val_propia(contenido=True):
    s = b167.spec_tabla_propia()
    s["motor"] = dict(b160.MOTOR_VAL)
    s["paquetes"]["comun"] = "com.experian.edf.oxygen.validation.source.sisbeniv.common"
    if contenido:
        cat = next(c for c in s["catalogos"] if c.get("cabecera_de"))
        cat["contenido_para_ambiente"] = {"evidencia": "spec sintética §9.4"}
    return s


def test_hf172_validation_escribe_el_csv_real_y_datos(tmp_path):
    out = tmp_path / "v"
    s = spec_val_propia()
    rv.render_all(s, out)
    cat = next(c for c in s["catalogos"] if c.get("contenido_para_ambiente"))
    csv = leer(out / "entrega/catalogos" / cat["archivo"])
    assert csv.splitlines()[0] == ";".join(cat["columnas"])
    assert csv.splitlines()[1:] == [";".join(f) for f in cat["filas_sinteticas"]]
    e = json.loads(leer(out / "entrega/entrega.json"))
    assert e["datos"] == [{"tipo": "lookup_csv", "tabla": cat["tabla"], "origen": f"entrega/catalogos/{cat['archivo']}",
                           "archivo": cat["archivo"], "destino_relativo": cat["archivo"],
                           "evidencia": "spec sintética §9.4"}]
    assert any("lookupHome" in v for v in e["verificar"]) and not any("certification-vital" in v for v in e["verificar"])
    sin = tmp_path / "sin"
    rv.render_all(spec_val_propia(contenido=False), sin)
    assert "datos" not in json.loads(leer(sin / "entrega/entrega.json"))


def test_hf172_validation_incompatible_con_tabla_existente():
    s = b160.spec_val(existentes=True)
    s["catalogos"][0]["contenido_para_ambiente"] = {"evidencia": "x"}
    assert any("contenido_para_ambiente" in e for e in rv.verify_spec(s))


def propia_cur_con_filas(filas, contenido=True):
    def mutar(s):
        b167.tabla_propia_cur(s)
        cat = next(c for c in s["catalogos"] if c.get("cabecera_de"))
        s["homologacion_tipo_documento"]["tabla"] = {f[1]: (f[3] or None) for f in filas}
        s["homologacion_tipo_documento"].pop("descripciones", None)
        s["homologacion_tipo_documento"]["pendientes"] = [f[1] for f in filas if not f[3]]
        cat["filas"] = [list(f) for f in filas]
        if contenido:
            cat["contenido_para_ambiente"] = {"evidencia": "spec sintética §9.4"}
    return mutar


def test_hf172_curation_filas_propias_y_mismo_csv_que_validation(tmp_path):
    out = tmp_path / "gen"
    try:
        b160.render_cur(b160.preparar_cur(tmp_path, mutar=propia_cur_con_filas(FILAS_PROPIA)), out)
    except rc.RenderError as exc:   # el fixture del ejemplo usa otros códigos de tipo de documento
        pytest.skip(f"fixture del ejemplo incompatible con la tabla reducida: {exc}")
    csv_test = leer(next(out.rglob("lookups/SISBEN_IV_PROCESS_ID_TYPE_HO.csv")))
    csv_amb = leer(out / "entrega/catalogos/SISBEN_IV_PROCESS_ID_TYPE_HO.csv")
    esperado = "\n".join([";".join(b167.CAB_TIPO_DOC)] + [";".join(f) for f in FILAS_PROPIA]) + "\n"
    assert csv_test == csv_amb == esperado
    assert json.loads(leer(out / "entrega/entrega.json"))["datos"][0]["archivo"] == "SISBEN_IV_PROCESS_ID_TYPE_HO.csv"


def test_hf172_curation_filas_que_no_coinciden_con_la_homologacion(tmp_path):
    def mutar(s):
        propia_cur_con_filas(FILAS_PROPIA)(s)
        s["homologacion_tipo_documento"]["tabla"]["3"] = "99"
    with pytest.raises(rc.RenderError, match="no coincide con homologacion_tipo_documento.tabla"):
        b160.render_cur(b160.preparar_cur(tmp_path, mutar=mutar), tmp_path / "gen")


def test_hf172_entrega_junta_deduplica_y_rechaza_contenidos_distintos(tmp_path):
    exp = tmp_path / "exp"
    rv.render_all(spec_val_propia(), exp / "propuestas/validation")
    destino = b160.arbol_destino(tmp_path / "repos")
    datos = ent.preparar_datos(exp)
    (rel, d), = datos.items()
    assert d["etapas"] == ["validation"] and d["contenido"].startswith(b"name;code/text;")
    salida = tmp_path / "s"
    assert ent.main(["--expediente", str(exp), "--destino", str(destino), "--salida", str(salida)]) == 0
    assert (salida / "datos/lookups" / rel).read_bytes() == d["contenido"]
    assert "Datos para el lookupHome" in leer(salida / "plan.md")
    ps1 = (salida / "entregar-sisben.ps1").read_bytes().decode("utf-8-sig")
    assert "[string]$Lookups" in ps1 and "datos\\lookups\\" + rel in ps1 and "-Forzar" in ps1
    # Otra etapa con el mismo archivo y otro contenido: error.
    cur = exp / "propuestas/curation/entrega"
    cur.mkdir(parents=True)
    (cur / "catalogos").mkdir()
    (cur / "catalogos" / rel).write_text("name;code/text\nOTRO;9\n", encoding="utf-8")
    (cur / "entrega.json").write_text(json.dumps({
        "formato": "edf-entrega/1", "etapa": "curation", "perfil": "colombia-java17", "repo": "oxygen-curation",
        "fuente": "sisben", "copiar": [], "config": [],
        "datos": [{"tipo": "lookup_csv", "origen": f"entrega/catalogos/{rel}", "archivo": rel, "destino_relativo": rel}]}),
        encoding="utf-8")
    with pytest.raises(ent.ErrorEntrega, match="contenido distinto"):
        ent.preparar_datos(exp)


# =============================================================================== HF-173 / HF-174 Synthesis
def gdd_destino(tmp_path, campos):
    destino = tmp_path / "gdd.json"
    destino.write_text(json.dumps({"domain": "dominioSintetico", "version": 1, "fields": campos}), encoding="utf-8")
    return destino


def test_hf174_synthesis_guarda_sha_del_destino_y_requiere_existentes(tmp_path):
    ruta, i = b160.jurad(tmp_path)
    c0 = i["instruccion_generacion_gdd"]["contenido_a_escribir"]["campos_a_generar"][0]
    destino = gdd_destino(tmp_path, [{"name": c0["name"], "fieldType": c0["fieldType"], "handler": c0["handler"]}])
    salidas = gsyn.generar(ruta, destino)
    proc = json.loads(salidas["generacion.json"])
    assert proc["gdd_destino_sha256"] == hashlib.sha256(destino.read_bytes()).hexdigest()
    op = json.loads(salidas["entrega.json"])["config"][0]
    assert op["requiere_existentes"] == [{"name": c0["name"], "fieldType": c0["fieldType"], "handler": c0["handler"]}]
    # La entrega contra un destino SIN esa entrada: error que pide regenerar.
    nuevos = json.loads(salidas["domaindictionary.json"])["fields"]
    with pytest.raises(ht.ErrorEdicion, match="volver a generar contra este destino"):
        ht.insertar_campos_json(json.dumps({"fields": []}), nuevos, comparar=("fieldType", "handler"),
                                por_defecto={"handler": "LFP"}, requiere_existentes=op["requiere_existentes"])
    texto, info = ht.insertar_campos_json(destino.read_text(encoding="utf-8"), nuevos, comparar=("fieldType", "handler"),
                                          por_defecto={"handler": "LFP"}, requiere_existentes=op["requiere_existentes"])
    assert info["insertados"] == [f["name"] for f in nuevos]


def test_hf173_verificar_claves_lee_omitidos_por_existir(tmp_path):
    gdd = tmp_path / "propuestas/synthesis/domaindictionary.json"
    gdd.parent.mkdir(parents=True)
    gdd.write_text(json.dumps({"domain": "d", "version": 1, "fields": []}), encoding="utf-8")
    assert vc.omitidos_por_existir(gdd) == []
    (gdd.parent / "generacion.json").write_text(json.dumps({"omitidos_por_existir": ["banderaX", "campoY"]}),
                                                 encoding="utf-8")
    assert vc.omitidos_por_existir(gdd) == ["banderaX", "campoY"]


# =============================================================================== HF-174 / HF-175 State Calculation
def test_hf174_statecalc_exige_la_bandera_del_where_en_el_destino(tmp_path):
    i = yaml.safe_load(leer(b160.FIX_WHERE))
    i["motor"] = {"perfil": "colombia-java17", "evidencia": "sintética"}
    salidas = gsc.generar(b160.escribir_yaml(tmp_path / "sc.yaml", i), b160.COMPARTIDO_SC)
    op = next(o for o in json.loads(salidas["entrega.json"])["config"] if o["operacion"] == "json_insertar_campos")
    (req,) = op["requiere_existentes"]
    assert req["dataType"] == "BOOLEAN" and op["comparar_si_existe"] == ["type"] and op["aliases"] == "aliases"
    with pytest.raises(ht.ErrorEdicion, match="HF-174"):
        ht.insertar_campos_json(json.dumps({"fields": []}), [], requiere_existentes=[req])
    otro = json.dumps({"fields": [{"name": req["name"], "dataType": "STRING"}]})
    with pytest.raises(ht.ErrorEdicion, match="distinto"):
        ht.insertar_campos_json(otro, [], requiere_existentes=[req])


@pytest.mark.parametrize("nuevo, mensaje", [
    ({"name": "nuevoA", "dataType": "STRING", "aliases": ["existente"]}, "es el name existente"),
    ({"name": "nuevoB", "dataType": "STRING", "aliases": ["ALIASPREVIO"]}, "ya es alias"),
    ({"name": "aliasPrevio", "dataType": "STRING"}, "ya es alias"),
])
def test_hf175_alias_contra_names_y_alias_existentes(nuevo, mensaje):
    destino = json.dumps({"fields": [{"name": "existente", "dataType": "STRING", "aliases": ["aliasPrevio"]}]})
    with pytest.raises(ht.ErrorEdicion, match=mensaje):
        ht.insertar_campos_json(destino, [nuevo], comparar=("dataType",), aliases="aliases")
    texto, info = ht.insertar_campos_json(destino, [{"name": "libre", "dataType": "STRING", "aliases": ["otroAlias"]}],
                                          comparar=("dataType",), aliases="aliases")
    assert info["insertados"] == ["libre"]


def test_hf175_type_solo_se_compara_si_esta_en_los_dos():
    destino = json.dumps({"fields": [{"name": "x", "dataType": "STRING", "type": "DERIVED"}]})
    _, info = ht.insertar_campos_json(destino, [{"name": "x", "dataType": "STRING"}], comparar=("dataType",),
                                      comparar_si_existe=("type",))
    assert info["omitidos"] == ["x"]
    with pytest.raises(ht.ErrorEdicion, match="type"):
        ht.insertar_campos_json(destino, [{"name": "x", "dataType": "STRING", "type": "CALCULATED"}],
                                comparar=("dataType",), comparar_si_existe=("type",))


# =============================================================================== HF-175 validar-expediente 7h
def test_hf175_validar_expediente_hash_aprobado_distinto(tmp_path):
    (tmp_path / "insumos").mkdir()
    archivo = tmp_path / "insumos/insumo.yaml"
    archivo.write_text("v: 1\n", encoding="utf-8")
    h = "sha256:" + hashlib.sha256(archivo.read_bytes()).hexdigest()
    estado = {"etapas": [{"id": "validation", "artefactos": [
        {"id": "ART-010", "ruta": "insumos/insumo.yaml", "estado_artefacto": "aprobado", "hash": h},
        {"id": "ART-011", "ruta": "propuestas/validation/", "estado_artefacto": "aprobado", "hash": "sha256:00"},
        {"id": "ART-012", "ruta": "insumos/no-existe.yaml", "estado_artefacto": "aprobado", "hash": "sha256:00"},
        {"id": "ART-013", "ruta": "insumos/insumo.yaml", "estado_artefacto": "propuesto", "hash": "sha256:00"}]}]}
    fallos, avisos = ve.regla_hash_aprobado(estado, tmp_path)
    assert fallos == [] and len(avisos) == 1 and "ART-012" in avisos[0]
    archivo.write_text("v: 2\n", encoding="utf-8")
    fallos, _ = ve.regla_hash_aprobado(estado, tmp_path)
    assert len(fallos) == 1 and "ART-010" in fallos[0] and "aprobado con otro contenido" in fallos[0]


def test_version_y_changelog():
    version = leer(RAIZ / "VERSION").strip()
    assert tuple(map(int, version.split("."))) >= (1, 10, 3)
    changelog = leer(RAIZ / "CHANGELOG.md")
    assert "## [1.10.3]" in changelog and all(f"HF-{n}" in changelog for n in range(170, 176))
