// ACC-TPL-05 · Casos de prueba de las expresiones de Acceptance de SISBEN.
// Generado por edf-acceptance 0.1.0. Tipo: ESQUELETO.
// Compilación NO certificada (F-01): sin acceso al JAR del framework no se pudo compilar.
// Destino: src/test/scala/com/experian/edf/oxygen/acceptance/source/sisben/  ·  Fixture: src/test/resources/sisben/validated/
// Motivo: un error de sintaxis no falla en ejecución; acepta todos los registros o deja el archivo
// pendiente. Estos casos evalúan cada expresión con los mismos parsers del motor.
package com.experian.edf.oxygen.acceptance.source.sisben

import com.experian.edf.oxygen.acceptance.engines.dsl.{AcceptanceEvaluator, AcceptanceLexer}
import com.experian.edf.oxygen.acceptance.util.{AggregatesParserDF, RecordValidationParser}
import com.experian.edf.oxygen.configuration.configs.AcceptanceCondition
import com.experian.edf.oxygen.domain.internal.TaggedValidatedEvent
// ASSUMPTION S-ACC-04: JsonUtils está en com.experian.edf.oxygen.utils (el motor lo importa con comodín).
import com.experian.edf.oxygen.utils.JsonUtils
import org.apache.commons.io.FilenameUtils
import org.apache.spark.sql.{Dataset, SparkSession}
import org.junit.runner.RunWith
import org.scalatest.BeforeAndAfterAll
import org.scalatest.funsuite.AnyFunSuite
import org.scalatestplus.junit.JUnitRunner

import scala.io.Source
import scala.util.Try

@RunWith(classOf[JUnitRunner])
class SISBENAcceptanceExpressionsSpec extends AnyFunSuite with BeforeAndAfterAll {

  private val RecordAcceptance = "errorlevelNotIn(\"1\") and errorcodeNotIn(\"OxygenDuplicate\")"
  private val FileReject = "anyOf(FQS_BAJO_UMBRAL_SISBEN)"
  private val FileAccept = "average(\"qs.RQS\") >= 0.90"
  private val QualityScoreNames = Seq("RQS")
  private val AutomaticMarkers = Seq("errorInHeader", "errorInFooter", "errorInFileName", "errorInHistoricAttribute")
  private val CustomReasonForAutomaticRejection = false
  /** HF-109: decisión del insumo (rechazo_automatico.aceptar_cuerpo_vacio), no un valor del framework. */
  private val AceptarCuerpoVacio = false

  // HF-33 (AUD-A-16): el motor construye AcceptanceCondition con 5 argumentos (AcceptanceAST.scala:75,
  // SparkDatasetAcceptor.scala:284); el quinto (result) va explícito en false, sin suponer un valor por defecto.
  private val conditions: Map[String, AcceptanceCondition] = Map(
    "FQS_BAJO_UMBRAL_SISBEN" -> AcceptanceCondition("FQS_BAJO_UMBRAL_SISBEN", "average(\"qs.RQS\") < 0.90", "SISBEN_ACC_001", true, /* result = */ false),
  )

  // AUD-A1: el motor pasa buildReasonCodeSeverityMap(config.lookupMapping, conditions) (SparkAcceptor.scala:208 y
  // :224): reasonCode → severidad, solo de los reasonCode de las condiciones y solo si hay lookupMapping. Aquí sale
  // de severidades.filas cuando severidades.habilitado; sin lookupMapping el motor pasa un mapa vacío.
  private val ReasonSeverities: Map[String, Int] = Map[String, Int](
  ).filter { case (code, _) => conditions.values.exists(_.reasonCode == code) }

  // (directorio, eventId, resultado esperado de recordAcceptance)
  private val expectedRecords: Seq[(String, String, Boolean)] = Seq(
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "SINT-M-01", true),
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "SINT-M-02", true),
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "SINT-M-03", true),
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "SINT-M-04", true),
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "SINT-M-05", true),
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "SINT-M-06", true),
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "SINT-M-07", true),
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "SINT-M-08", true),
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "SINT-M-09", true),
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "SINT-M-10", true),
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "SINT-M-11", true),
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "SINT-M-12", true),
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "SINT-M-13", true),
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "SINT-M-14", true),
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "SINT-M-15", true),
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "SINT-M-16", true),
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "SINT-M-17", true),
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "SINT-M-18", true),
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "SINT-M-19", true),
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "SINT-M-20", false),
    ("SISBEN_EXPERIAN_202601.20260206093000-0500.txt.910002", "SINT-R-01", true),
    ("SISBEN_EXPERIAN_202601.20260206093000-0500.txt.910002", "SINT-R-02", true),
    ("SISBEN_EXPERIAN_202601.20260206093000-0500.txt.910002", "SINT-R-03", true),
    ("SISBEN_EXPERIAN_202601.20260206093000-0500.txt.910002", "SINT-R-04", true),
    ("SISBEN_EXPERIAN_202601.20260206093000-0500.txt.910002", "SINT-R-05", true),
    ("SISBEN_EXPERIAN_202601.20260206093000-0500.txt.910002", "SINT-R-06", false),
    ("SISBEN_EXPERIAN_202601.20260206093000-0500.txt.910002", "SINT-R-07", false),
    ("SISBEN_EXPERIAN_202601.20260206093000-0500.txt.910002", "SINT-R-08", false),
    ("SISBEN_EXPERIAN_202601.20260206093000-0500.txt.910002", "SINT-R-09", false),
    ("SISBEN_EXPERIAN_202601.20260206093000-0500.txt.910002", "SINT-R-10", false),
    ("SISBEN_EXPERIAN_202601.20260207093000-0500.txt.910003", "SINT-F-01", true),
    ("SISBEN_EXPERIAN_202601.20260207093000-0500.txt.910003", "SINT-F-02", true),
    ("SISBEN_EXPERIAN_202601.20260207093000-0500.txt.910003", "SINT-F-03", true),
    ("SISBEN_EXPERIAN_202601.20260207093000-0500.txt.910003", "SINT-F-04", true),
    ("SISBEN_EXPERIAN_202601.20260207093000-0500.txt.910003", "SINT-F-05", true),
    ("SISBEN_EXPERIAN_202601.20260207093000-0500.txt.910003", "SINT-F-06", true),
    ("SISBEN_EXPERIAN_202601.20260207093000-0500.txt.910003", "SINT-F-07", true),
    ("SISBEN_EXPERIAN_202601.20260207093000-0500.txt.910003", "SINT-F-08", true),
    ("SISBEN_EXPERIAN_202601.20260207093000-0500.txt.910003", "SINT-F-09", true),
    ("SISBEN_EXPERIAN_202601.20260207093000-0500.txt.910003", "SINT-F-10", false),
    ("SISBEN_EXPERIAN_202601.txt.errorInFileName.910004", "SINT-N-01", false),
    ("SISBEN_EXPERIAN_202601.20260208093000-0500.txt.errorInHeader.910005", "SINT-H-01", false),
    ("SISBEN_EXPERIAN_202601.20260209093000-0500.txt.errorInEmptyFileBody.910006", "SINT-V-01", true),
    ("SISBEN_EXPERIAN_202601.20260210093000-0500.txt.910011", "SINT-D-01", true),
    ("SISBEN_EXPERIAN_202601.20260210093000-0500.txt.910011", "SINT-D-02", true),
    ("SISBEN_EXPERIAN_202601.20260210093000-0500.txt.910011", "SINT-D-03", true),
    ("SISBEN_EXPERIAN_202601.20260210093000-0500.txt.910011", "SINT-D-04", true),
    ("SISBEN_EXPERIAN_202601.20260210093000-0500.txt.910011", "SINT-D-05", true),
    ("SISBEN_EXPERIAN_202601.20260210093000-0500.txt.910011", "SINT-D-06", true),
    ("SISBEN_EXPERIAN_202601.20260210093000-0500.txt.910011", "SINT-D-07", true),
    ("SISBEN_EXPERIAN_202601.20260210093000-0500.txt.910011", "SINT-D-08", true),
    ("SISBEN_EXPERIAN_202601.20260210093000-0500.txt.910011", "SINT-D-09", true),
    ("SISBEN_EXPERIAN_202601.20260210093000-0500.txt.910011", "SINT-D-10", false),
    ("SISBEN_EXPERIAN_202601.20260210093000-0500.txt.910011", "SINT-D-11", false),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-001", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-002", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-003", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-004", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-005", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-006", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-007", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-008", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-009", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-010", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-011", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-012", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-013", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-014", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-015", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-016", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-017", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-018", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-019", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-020", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-021", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-022", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-023", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-024", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-025", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-026", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-027", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-028", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-029", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-030", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-031", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-032", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-033", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-034", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-035", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-036", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-037", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-038", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-039", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-040", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-041", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-042", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-043", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-044", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-045", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-046", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-047", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-048", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-049", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-050", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-051", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-052", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-053", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-054", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-055", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-056", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-057", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-058", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-059", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-060", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-061", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-062", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-063", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-064", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-065", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-066", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-067", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-068", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-069", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-070", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-071", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-072", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-073", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-074", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-075", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-076", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-077", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-078", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-079", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-080", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-081", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-082", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-083", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-084", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-085", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-086", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-087", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-088", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-089", true),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-090", false),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-091", false),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-092", false),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-093", false),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-094", false),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-095", false),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-096", false),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-097", false),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-098", false),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-099", false),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "SINT-U-100", false),
    ("SISBEN_EXPERIAN_202601.20260212093000-0500.txt.errorInEmptyFileBody.910013", "SINT-S-01", true),
  )

  // (directorio, marcador, decisión esperada, reasonCode esperado)
  private val expectedFiles: Seq[(String, String, String, String)] = Seq(
    ("SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", "", "aceptado", ""),
    ("SISBEN_EXPERIAN_202601.20260206093000-0500.txt.910002", "", "rechazado", "SISBEN_ACC_001"),
    ("SISBEN_EXPERIAN_202601.20260207093000-0500.txt.910003", "", "aceptado", ""),
    ("SISBEN_EXPERIAN_202601.txt.errorInFileName.910004", "errorInFileName", "rechazo_automatico", ""),
    ("SISBEN_EXPERIAN_202601.20260208093000-0500.txt.errorInHeader.910005", "errorInHeader", "rechazo_automatico", ""),
    ("SISBEN_EXPERIAN_202601.20260209093000-0500.txt.errorInEmptyFileBody.910006", "errorInEmptyFileBody", "rechazo_automatico", ""),
    ("SISBEN_EXPERIAN_202601.20260210093000-0500.txt.910011", "", "aceptado", ""),
    ("SISBEN_EXPERIAN_202601.20260211093000-0500.txt.910012", "", "rechazado", "SISBEN_ACC_001"),
    ("SISBEN_EXPERIAN_202601.20260212093000-0500.txt.errorInEmptyFileBody.910013", "errorInEmptyFileBody", "rechazo_automatico", ""),
  )

  private val FilePattern = ".*SISBEN_EXPERIAN_\\d{6}(\\.\\d{14}[+-]\\d{4})?\\.(txt|TXT)"

  // (clave, valor, debe coincidir): archivo.claves_de_prueba del insumo
  private val fileKeyCases: Seq[(String, String, Boolean)] = Seq(
    ("ruta_validada", "s3://colombia-data/sisben/validation/validated/SISBEN_EXPERIAN_202601.20260205093000-0500.txt.910001", true),
    ("ruta_validada_mayusculas", "s3://colombia-data/sisben/validation/validated/SISBEN_EXPERIAN_202601.20260205093000-0500.TXT.910007", true),
    ("ruta_marcador_header", "s3://colombia-data/sisben/validation/validated/SISBEN_EXPERIAN_202601.20260208093000-0500.txt.errorInHeader.910005", true),
    ("ruta_marcador_sin_marca_de_tiempo", "s3://colombia-data/sisben/validation/validated/SISBEN_EXPERIAN_202601.txt.errorInFileName.910004", true),
    ("ruta_marcador_prefijo_rt", "s3://colombia-data/sisben/validation/validated/RT_SISBEN_EXPERIAN_202601.20260205093000-0500.txt.errorInFileName.910008", true),
    ("ruta_marcador_cuerpo_vacio", "s3://colombia-data/sisben/validation/validated/SISBEN_EXPERIAN_202601.20260209093000-0500.txt.errorInEmptyFileBody.910006", true),
    ("lineage_fileName", "SISBEN_EXPERIAN_202601.20260205093000-0500.txt", true),
    ("lineage_fileName_sin_marca_de_tiempo", "SISBEN_EXPERIAN_202601.txt", true),
    ("ruta_otra_fuente", "s3://colombia-data/otra/validation/validated/OTRA_FUENTE_202601.20260205093000-0500.txt.910009", false),
    ("ruta_otra_extension", "s3://colombia-data/sisben/validation/validated/SISBEN_EXPERIAN_202601.20260205093000-0500.csv.910010", false),
  )

  private lazy val spark: SparkSession =
    SparkSession.builder().master("local[1]").appName("sisben-acceptance-expressions").getOrCreate()

  override def afterAll(): Unit = {
    spark.stop()
    super.afterAll()
  }

  private def loadEvents(dir: String): Seq[TaggedValidatedEvent] = {
    val src = Source.fromResource("sisben/validated/" + dir + "/part-00000.json")
    try src.getLines().filter(_.trim.nonEmpty).map(l => JsonUtils.fromJson(l, classOf[TaggedValidatedEvent])).toList
    finally src.close()
  }

  /** AUD-A2: misma regla que SparkAcceptor.shouldAutomaticReject (SparkAcceptor.scala:193-200) sobre el nombre del
    * directorio de validados: marcador de header, footer, nombre o atributos históricos; cuerpo vacío si accept no
    * contiene isEmptyBodyFile. */
  private def automaticReject(dir: String): Boolean =
    AutomaticMarkers.exists(m => dir.contains(m)) ||
      (dir.contains("errorInEmptyFileBody") && !FileAccept.contains("isEmptyBodyFile"))

  /** HF-33 (AUD-A-17): misma regla que SparkAcceptor.removeFileExtension (SparkAcceptor.scala:152-157): una
    * extensión menos; dos si la ruta contiene errorIn. Con esa clave el motor elige la configuración
    * (`removeFileExtension(ruta) matches filePattern`, :131); si no coincide, el archivo queda sin procesar. */
  private def engineFileKey(path: String): String = {
    val stripped = FilenameUtils.removeExtension(path)
    if (path.contains("errorIn")) FilenameUtils.removeExtension(stripped) else stripped
  }

  private def aggregatesParser(dir: String): AggregatesParserDF = {
    import spark.implicits._
    val ds: Dataset[TaggedValidatedEvent] = spark.createDataset(loadEvents(dir))
    new AggregatesParserDF(spark.sqlContext, AggregatesParserDF.createQSDataFrame(spark, ds))
  }

  private def recordAccepted(event: TaggedValidatedEvent): Boolean = {
    val parser = new RecordValidationParser(Left(event))
    parser.parseAll(parser.boolExpr, RecordAcceptance).get
  }

  test("filePattern: cada clave de prueba del insumo coincide o no como se declaró (E3, ACC-R03, HF-33)") {
    assert(fileKeyCases.nonEmpty, "el insumo no declara archivo.claves_de_prueba")
    fileKeyCases.foreach { case (clave, valor, expected) =>
      // Las claves ruta_* son rutas de validados y se recortan como en el motor; las demás se comparan tal cual
      // (convención declarada en el esquema, archivo.claves_de_prueba[].clave, HF-44).
      // (misma regla que render_templates.verify_spec). String.matches exige coincidencia total, como el motor.
      val key = if (clave.startsWith("ruta_")) engineFileKey(valor) else valor
      assert(key.matches(FilePattern) == expected, clave + ": " + key + " debería " + (if (expected) "" else "no ") + "coincidir")
    }
  }

  test("recordAcceptance no contiene nombres de quality score (ACC-R02)") {
    QualityScoreNames.foreach(qs => assert(!RecordAcceptance.contains(qs), "QS dentro de la expresión: " + qs))
  }

  test("reject compila en la sintaxis nueva y solo cita condiciones definidas (ACC-P09)") {
    assert(AcceptanceLexer(FileReject).isDefined, "reject cae a la sintaxis antigua y no registra reasonCode")
    val evaluator = new AcceptanceEvaluator
    evaluator.apply(conditions, ReasonSeverities)
    assert(evaluator.compile(FileReject).isDefined)
    val cited = "[A-Za-z_][A-Za-z0-9_]*".r.findAllIn(FileReject).toSet -- Set("anyOf", "allOf", "hasErrorlevelIn", "hasErrorlevelNotIn")
    assert(cited.subsetOf(conditions.keySet), "condiciones no definidas: " + (cited -- conditions.keySet))
  }

  test("accept usa la sintaxis antigua y acepta el cuerpo vacío solo si el insumo lo decide (aceptar_cuerpo_vacio, HF-109)") {
    assert(AcceptanceLexer(FileAccept).isEmpty)
    assert(FileAccept.contains("isEmptyBodyFile") == AceptarCuerpoVacio,
      "accept y rechazo_automatico.aceptar_cuerpo_vacio no dicen lo mismo")
    if (AceptarCuerpoVacio) assert(FileAccept.startsWith("isEmptyBodyFile or "), "forma esperada: isEmptyBodyFile or <condición>")
    // SparkAcceptor.shouldAutomaticReject (:193-200): el marcador de cuerpo vacío se rechaza solo si accept no lo acepta.
    assert(automaticReject("SINTETICO.txt.errorInEmptyFileBody.000001") == !AceptarCuerpoVacio)
  }

  test("cada directorio del fixture encuentra configuración por filePattern (E3, HF-111)") {
    // Como el motor (SparkAcceptor.scala:131, :152-157): sin coincidencia el archivo no se procesa (:144-146).
    expectedFiles.map(_._1).distinct.foreach { dir =>
      val key = engineFileKey("/ruta/sintetica/validated/" + dir)
      assert(key.matches(FilePattern), dir + ": " + key + " no coincide con el filePattern; el motor no lo procesaría")
    }
  }

  test("toda expresión de archivo declarada parsea: accept y cada condición (AUD-A3)") {
    // En el motor nada de esto falla en ejecución: un accept que lanza vale false y deja el archivo pendiente
    // (SparkAcceptor.isFileActionValid) y una condición que lanza vale false (AcceptanceAST.evaluateNamedInternal).
    // Aquí se exige que parseen sobre los archivos que cumplen el contrato con Validation (traen el QS declarado):
    // si una lanza o no parsea, la prueba falla. Los archivos sin QS (S-ACC-03) se excluyen a propósito.
    val conContrato = expectedFiles.map(_._1).distinct.filterNot(automaticReject).filter { dir =>
      val events = loadEvents(dir)
      events.nonEmpty && events.forall(e => QualityScoreNames.forall(qs => Option(e.qualityScores).exists(_.exists(_.name == qs))))
    }
    assert(conContrato.nonEmpty, "el fixture no tiene archivos con el QS declarado que lleguen a evaluar accept")
    conContrato.foreach { dir =>
      val parser = aggregatesParser(dir)
      (("accept" -> FileAccept) +: conditions.values.toSeq.map(c => c.name -> c.expression)).foreach { case (name, expr) =>
        val parsed = parser.parseAll(parser.boolExpr, expr)
        assert(parsed.successful, name + " no parsea en " + dir + ": " + parsed)
      }
    }
  }

  test("regla de registro: un caso por fila de la tabla de IN-04") {
    expectedRecords.groupBy(_._1).foreach { case (dir, cases) =>
      val byId = loadEvents(dir).map(e => e.eventId -> e).toMap
      cases.foreach { case (_, eventId, expected) =>
        val result = Try(recordAccepted(byId(eventId)))
        assert(result.isSuccess, "la expresión falla y el motor ACEPTARÍA el registro " + eventId)
        assert(result.get == expected, "registro " + eventId)
      }
    }
  }

  test("decisión de archivo: se acepta, se rechaza con reasonCode, automático y pendiente") {
    val evaluator = new AcceptanceEvaluator
    evaluator.apply(conditions, ReasonSeverities)
    val rejectStatement = evaluator.compile(FileReject).get
    expectedFiles.foreach { case (dir, marker, expected, reasonCode) =>
      // AUD-A2: el rechazo automático se decide con la regla del motor, no se da por hecho.
      assert(marker.isEmpty || dir.contains(marker), "el marcador " + marker + " no está en el directorio " + dir)
      assert(automaticReject(dir) == (expected == "rechazo_automatico"), dir)
      if (automaticReject(dir)) {
        // Con customReasonForAutomaticRejectionEnabled el motor evalúa además reject sobre los eventos del marcador
        // y registra el reasonCode solo si alguna condición de reject es verdadera sobre ellos (E4). Si los eventos
        // del marcador no traen el QS de la condición, la condición vale false y no registra ninguno (AUD-A-09).
        assert(CustomReasonForAutomaticRejection || reasonCode.isEmpty, dir)
      } else {
        val parser = aggregatesParser(dir)
        val (rejected, partials) = evaluator.execute(rejectStatement, conditions.values.toList, parser)
        // SILENCIO-INTENCIONAL AUD-A3: igual que el motor (SparkAcceptor.isFileActionValid), un accept que lanza vale false.
        val accepted = !rejected && Try(parser.parseAll(parser.boolExpr, FileAccept).get).getOrElse(false)
        val decision = if (rejected) "rechazado" else if (accepted) "aceptado" else "pendiente"
        assert(decision == expected, dir)
        val logged = partials.filter(p => p.isLogged && p.result).map(_.reasonCode).mkString(",")
        assert(logged == reasonCode, dir)
      }
    }
  }

  // HF-23 (AUD-A-01): fixture.umbrales_alternativos. Prueba la MISMA configuración con otro umbral sin generar otra
  // configuración desplegable: accept y cada condición se evalúan con el literal del umbral sustituido (la regla
  // "escala única" garantiza que es su único número) sobre registros sintéticos con QS binario: registros_validos
  // con 1 y el resto con 0.
  private val UmbralDesplegado = "0.90"

  // (umbral, caso, registros válidos, registros totales, decisión esperada, reasonCode esperado)
  private val umbralesAlternativos: Seq[(String, String, Int, Int, String, String)] = Seq(
    ("0.95", "FQS_095", 19, 20, "aceptado", ""),
    ("0.95", "FQS_094", 47, 50, "rechazado", "SISBEN_ACC_001"),
  )

  /** Misma sustitución que render_templates.con_umbral y simular_decision.con_umbral. */
  private def conUmbral(expr: String, umbral: String): String =
    ("(?<![\\w.])" + java.util.regex.Pattern.quote(UmbralDesplegado) + "(?![\\w.])").r
      .replaceAllIn(expr, scala.util.matching.Regex.quoteReplacement(umbral))

  test("umbral alternativo: la misma configuración con otro umbral acepta y rechaza lo esperado (HF-23)") {
    import spark.implicits._
    umbralesAlternativos.foreach { case (umbral, caso, validos, totales, expected, reasonCode) =>
      val accept = conUmbral(FileAccept, umbral)
      assert(accept != FileAccept, "accept no contiene el umbral " + UmbralDesplegado)
      val alt = conditions.map { case (n, c) => n -> AcceptanceCondition(c.name, conUmbral(c.expression, umbral), c.reasonCode, c.isLogged, /* result = */ false) }
      val qs = (1 to totales).map(i => Tuple1(QualityScoreNames.map(_ -> (if (i <= validos) 1.0 else 0.0)).toMap)).toDF("qs")
      val parser = new AggregatesParserDF(spark.sqlContext, qs)
      val evaluator = new AcceptanceEvaluator
      evaluator.apply(alt, ReasonSeverities)
      val (rejected, partials) = evaluator.execute(evaluator.compile(FileReject).get, alt.values.toList, parser)
      // SILENCIO-INTENCIONAL AUD-A3: igual que el motor (SparkAcceptor.isFileActionValid), un accept que lanza vale false.
      val accepted = !rejected && Try(parser.parseAll(parser.boolExpr, accept).get).getOrElse(false)
      val decision = if (rejected) "rechazado" else if (accepted) "aceptado" else "pendiente"
      assert(decision == expected, "umbral " + umbral + ", caso " + caso)
      val logged = partials.filter(p => p.isLogged && p.result).map(_.reasonCode).mkString(",")
      assert(logged == reasonCode, "umbral " + umbral + ", caso " + caso)
    }
  }

  // PARTE MANUAL (ACC-TPL-05): si se activa ACC-TPL-04 (contextualOverride), agregue aquí un caso que
  // falle cuando la inferencia de borrados devuelve vacío en silencio (ACC-AP03).
}
