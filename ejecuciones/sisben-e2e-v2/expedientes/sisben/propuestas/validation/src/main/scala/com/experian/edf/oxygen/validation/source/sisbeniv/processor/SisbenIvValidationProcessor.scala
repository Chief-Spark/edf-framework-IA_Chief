// VAL-TPL-06 · Capa C · plantilla (esqueleto convertido en parametrizada: las reglas entre campos,
// el filtro, los duplicados y la normalización vienen como datos del source-spec).
// Generado por la skill edf-validation desde source-spec (sisben-iv-1.0.0). No editar a mano.
// Perfil de motor colombia-java17 (HF-160): imports de la rama de integración (Java 17 · Spark 3.5.3). decisión humana del usuario 2026-12-03 (rama base feature/colombia_java17, Alpha; paquete propio sisbeniv para convivir con el SISBEN existente); inventario de la rama (HF-165)
package com.experian.edf.oxygen.validation.source.sisbeniv.processor

import java.time.{Instant, LocalDate, ZoneId}

import scala.util.control.NonFatal

import com.experian.edf.oxygen.validation.source.sisbeniv.common.{Catalogo, CatalogoDeConsulta, FieldError, RecordValidator}
import com.experian.edf.oxygen.validation.source.sisbeniv.SisbenIvValidatedEvent
import com.experian.edf.oxygen.validation.source.sisbeniv.config.SisbenIvSpec
import com.experian.edf.oxygen.validation.source.sisbeniv.validator.SisbenIvFileMetadata
import com.experian.edf.oxygen.domain.TaggedValidatedEvent
import com.experian.edf.oxygen.domain.internal.{DomainData, FileMetadata}
import com.experian.edf.oxygen.domain.internal.events.QualityScore
import com.experian.edf.oxygen.domain.internal.processors.ProcessorContext
import com.experian.edf.oxygen.exception.MalformedFileException
import com.experian.edf.oxygen.lookup.OxygenLookup
import com.experian.edf.oxygen.validation.{ValidatedEvent, ValidatedEventValueObject, ValidationProcessor}
import com.experian.edf.oxygen.validation.ValidationContext
import com.experian.edf.oxygen.validation.util.constants.Constants
import com.experian.edf.oxygen.validation.utils.Util
import com.experian.edf.oxygen.validator.internal.{ObjectError, ValidationData, ValidationError, ValidationResult, ValidationSuccess}
import org.slf4j.LoggerFactory.getLogger

/** Catálogo sobre el lookup del framework (VAL-RC05).
  * ASSUMPTION VAL-PT03: se usa Util.getLookup del motor 2404, que devuelve "" si no hay coincidencia;
  * la columna consultada debe estar declarada en keys[].index del registro oxygen.lookups[].
  * ASSUMPTION VAL-SP09: el valor (ya con trim) se compara exacto contra el catálogo; no se normalizan
  * mayúsculas ni tildes porque no está verificado cómo lo hace el lookup real.
  * ADR-01: no envuelve la consulta en Try. Una falla del lookup se propaga y validarRegistro la convierte en el
  * código interno de nivel 1 (antes se tragaba como "valor fuera de catálogo"). La lógica está en
  * CatalogoDeConsulta (Capa A), que se prueba sin el JAR. */
final class OxygenCatalogo(lookup: () => OxygenLookup)
  extends CatalogoDeConsulta((tabla, filtro, columna) => Util.getLookup(tabla, filtro, columna, lookup()))

/** Processor de SisbenIv. Constructor exacto (ProcessorContext) (VAL-RC01). Serializable: el motor lo
  * difunde por broadcast; logger y catálogo son @transient lazy val (VAL-RC02). No accede a fileMetadata
  * en el constructor (VAL-RC03). Nunca lanza excepciones por registro (VAL-RC04). */
class SisbenIvValidationProcessor(processorContext: ProcessorContext) extends ValidationProcessor(processorContext) {

  @transient private lazy val logger = getLogger(this.getClass)

  private val spec = SisbenIvSpec.Spec
  private val nombreArchivo: String = Option(processorContext.fileName).getOrElse("")
  // Con searchAllHeaderFooter = true el motor instancia el processor con Array(""): no debe fallar.
  private val headers: Array[String] = Option(processorContext.headers).getOrElse(Array.empty[String])

  @transient private lazy val catalogo: Catalogo = new OxygenCatalogo(() => lookupService)

  private val MarcaDuplicado = ObjectError("OxygenDuplicateError", "OxygenDuplicate", "", "")  // posicional, como el motor de la rama (HF-160)

  // ASSUMPTION VAL-PA04: outputEventType = fuente.event_type del source-spec (30); perfil colombia-java17: la constante de la
  // rama Constants.EVENT_TYPE.SISBEN (HF-160).
  override val outputEventType: Int = Constants.EVENT_TYPE.SISBEN

  private def hoy: LocalDate = LocalDate.now(ZoneId.of(spec.zonaHoraria))

  private def aObjectError(e: FieldError): ObjectError = ObjectError(e.campo, e.codigo, e.nivel, e.causa, "event")  // posicional (HF-160)

  private def resultado(errores: Seq[FieldError]): ValidationResult =
    if (errores.isEmpty) new ValidationSuccess(new ValidationData, Array.empty[ObjectError])
    else new ValidationError(new ValidationData, errores.map(aObjectError).toArray)

  @throws(classOf[MalformedFileException])
  override def createFileMetadata: FileMetadata = new SisbenIvFileMetadata(nombreArchivo, headers)

  // esHeader y debeFiltrar son totales (fila nula, vacía o truncada no lanzan): sin Try, una falla no se disfraza
  // de "no es header" o de "no se filtra" (AUD-V1).
  override def isHeaderRow(row: String): Boolean = RecordValidator.esHeader(spec, row)

  override def isFooterRow(row: String): Boolean = false

  /** Filtro silencioso, fuera de todo quality score (líneas vacías; TIP_DOCUMENTO en {1, 2}). */
  override def shouldFilterRow(row: String): Boolean = RecordValidator.debeFiltrar(spec, row)

  /** Nombre de archivo, con las reglas de fecha de la spec respecto del reloj del sistema (AUD-V-02). */
  override def validateFilename(validationContext: ValidationContext): ValidationResult =
    resultado(RecordValidator.validarNombre(spec, nombreArchivo, Instant.now()))

  override def validateHeader(validationContext: ValidationContext): ValidationResult =
    resultado(RecordValidator.validarHeader(spec, headers.toSeq))

  override def createValidatedEvents(rawRecord: String, validationContext: ValidationContext): Array[ValidatedEventValueObject] = {
    val linea = Option(rawRecord).getOrElse("")
    val evento = new SisbenIvValidatedEvent(linea)
    val (errores, scores) = try {
      val r = RecordValidator.validarRegistro(spec, linea, catalogo, hoy)
      (r.errores, r.qualityScores)
    } catch {
      // SILENCIO-INTENCIONAL VAL-RC04: segunda barrera (validarRegistro ya no lanza, ADR-01); el registro sale con el código interno.
      case NonFatal(_) =>
        // Sin PII: solo el código. El registro sale con error severidad 1, no se pierde ni tumba el job.
        logger.warn(s"Error interno al validar un registro; codigo=${spec.codigos.interno}") // HF-153: interpolación
        val interno = Seq(FieldError("REGISTRO", spec.codigos.interno, "1", "INTERNO"))
        (interno, RecordValidator.qualityScores(spec, interno))
    }
    // Guard-rails explícitos (VAL-P13): subscriberRelation siempre presente.
    // ASSUMPTION VAL-SP02: si el campo de as-of-date es inválido (ya diagnosticado), asOfDate = None. El motor usa
    // entonces la fecha de recepción del lineage y marca didCreateAsOfDateFromReceivedDate = true
    // (Validator.createTaggedValidatedEvent). Nunca se inventa 0L (1970) sin avisar al motor (AUD-V2).
    val asOfDate: Option[Long] = RecordValidator.asOfDate(spec, linea)
    val relacion: String = spec.campo(spec.campoSubscriberRelation)
      .map(c => evento.valores.lift(c.posicion - 1).map(_.trim).getOrElse("")).getOrElse("")
    Array(new ValidatedEventValueObject(
      evento,
      Some(DomainData(asOfDate, relacion)),
      scores.map { case (n, s) => QualityScore(name = n, score = s) }.toArray,
      errores.map(aObjectError).toArray))
  }

  /** Clave de duplicado (TIP_DOCUMENTO + NUM_DOCUMENTO, normalizados). Nunca vacía con dupKeyCheckEnabled (VAL-AP03). */
  override def keysForDuplicate(rawRecord: ValidatedEvent): Array[Any] = rawRecord match {
    case e: SisbenIvValidatedEvent => RecordValidator.claveDuplicado(spec, e.valores)
    case otro                        => Array[Any]("SIN_CLAVE", System.identityHashCode(otro))
  }

  /** deDupVersion = EXTN: el motor delega aquí y NO agrega la marca; se conserva uno y se marca el resto.
    * RESUELTO F-14 (spec-sisben.md §6 (mayor fec_actualizacion_cns; empate, mayor eventId)): "más reciente" = mayor asOfDate (FECHA_ACTUALIZACION_CNS); desempate por mayor eventId
    * (el orden de la lista no refleja el orden de las líneas). */
  override def listDuplicateEvents(events: List[TaggedValidatedEvent]): List[TaggedValidatedEvent] =
    if (events.size < 2) events
    else {
      val conservar = RecordValidator.indiceAConservar(events.map(e => (e.asOfDate, Option(e.eventId).getOrElse(""))))
      events.zipWithIndex.map {
        case (tve, i) if i == conservar => tve
        case (tve, _) =>
          // Mismos 17 argumentos con los que el motor 2404 crea el evento (Validator.createTaggedValidatedEvent):
          // se copian también inferredAsDeleted y fileTag, que el motor llena y Curation lee (AUD-V-17).
          new TaggedValidatedEvent(tve.lineage, tve.eventId, tve.validatedRecordJson, tve.payload,
            tve.qualityScores, tve.errorCodes :+ MarcaDuplicado, tve.eventType, tve.minFrequency,
            tve.asOfDate, tve.didCreateAsOfDateFromReceivedDate, tve.subscriberRelation, tve.subscriber,
            tve.headerErrors, tve.footerErrors, tve.keys, tve.inferredAsDeleted, tve.fileTag)
      }
    }
}
