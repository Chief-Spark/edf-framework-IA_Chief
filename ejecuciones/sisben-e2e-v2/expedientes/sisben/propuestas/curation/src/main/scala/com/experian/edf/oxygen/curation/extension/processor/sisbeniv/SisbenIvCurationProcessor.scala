// CUR-TPL-06 · Capa C · esqueleto · generado por el skill edf-curation v0.1.0
// Processor de SisbenIv que el motor (SparkCurator) carga por reflexión desde el bloque
// configs[] (CUR-P05). Compilación NO CERTIFICADA: sin JAR del framework (F-01).
//
// Contrato (CUR-RC01..06):
//  - constructor exacto (CurationProcessorContext);
//  - Serializable (se hace broadcast): logger y lookups como @transient lazy val;
//  - curateEvent nunca lanza: un valor no transformable queda nulo + advertencia (D13); un fallo
//    inesperado deja el registro vacío con registro:ERROR_INTERNO y un log sin datos (AUD-C2);
//  - lookups cargados una vez por ejecutor, sin consultas por registro;
//  - sin println, sin datos de negocio en logs;
//  - subscriberRelation se copia del evento aceptado (D3), salvo que el source-spec declare
//    extension_subscriber_relation (D14): entonces se arma con los campos curados indicados.
//    Si falta algún componente se conserva el aceptado y el registro lo advierte (AUD-C3).
package com.experian.edf.oxygen.curation.extension.processor.sisbeniv

import scala.util.Try
import scala.util.control.NonFatal
import com.experian.edf.oxygen.curation.common.util.constants.Constants
import com.experian.edf.oxygen.curation.domain.CuratedEvent
import com.experian.edf.oxygen.curation.domain.ValidatedEvent
import com.experian.edf.oxygen.curation.engines.CurationProcessor
import com.experian.edf.oxygen.domain.TaggedValidatedEvent
import com.experian.edf.oxygen.domain.internal.Payload
import com.experian.edf.oxygen.domain.processors.CurationProcessorContext
import com.experian.edf.oxygen.lookup.OxygenLookup
import org.slf4j.LoggerFactory.getLogger
import com.experian.edf.oxygen.curation.common.event.sisbeniv.common.{FieldMapping, Motivos, Resultado, Transformacion, Transformaciones}
import com.experian.edf.oxygen.curation.common.event.sisbeniv.{ SisbenIvAcceptedRecord, SisbenIvCuratedEvent, SisbenIvCuratedRecord }
import com.experian.edf.oxygen.curation.common.event.sisbeniv.config.SisbenIvCurationSpec

class SisbenIvCurationProcessor(context: CurationProcessorContext) extends CurationProcessor(context) {

  @transient private lazy val logger = getLogger(this.getClass)

  /**
   * Homologación cargada una sola vez por ejecutor (CUR-RC04). AUD-C6: fusión, no reemplazo. El valor del
   * lookup gana; la tabla embebida completa las claves que el lookup no devolvió.
   */
  @transient private lazy val homologacion: Map[String, String] = {
    val desdeLookup = SisbenIvCurationProcessor.cargarHomologacion(context.lookup)
    val sinRespuesta = SisbenIvCurationSpec.ClavesHomologacion.count(c => !desdeLookup.contains(c))
    if (sinRespuesta > 0) {
      // ASSUMPTION CUR-PT02: si el lookup no responde se usa la tabla embebida (misma tabla de la HU).
      // HF-153: interpolación, no marcadores {} de SLF4J: con dos argumentos Scala no distingue entre
      // warn(String, Object, Object) y warn(String, Object...) y la compilación falla por ambigüedad.
      val tabla = SisbenIvCurationSpec.TablaHomologacion
      logger.warn(s"Lookup $tabla: $sinRespuesta claves sin respuesta; se completan con la tabla de homologación embebida")
    }
    SisbenIvCurationSpec.Homologacion ++ desdeLookup
  }

  // outputEventType: @deprecated en CurationProcessor pero el motor lo usa. RESUELTO CUR-PA04 (spec-sisben.md §1 (event type 30)).
  // HF-160 (perfil colombia-java17): la constante de la rama Constants.EVENT_TYPE.SISBEN (= 30, fuente.output_event_type).
  override val outputEventType: Int = Constants.EVENT_TYPE.SISBEN

  // HF-170 (perfil colombia-java17): el motor no lo llama (la lectura va por curateEvent); se
  // sobrescribe para compilar aunque la rama lo declare abstracto, como el processor existente.
  override def readAcceptedEvent(acceptedRecord: String): ValidatedEvent =
    throw new UnsupportedOperationException(s"${getClass.getName}: readAcceptedEvent no se usa; la lectura va por curateEvent")

  // HF-170 (perfil colombia-java17): sin servicio de curation propio (misma forma que el processor
  // existente de la rama; sin tipo para no depender del FQCN del servicio).
  override val curationService = (None: Option[Null]).orNull

  /** El default Payload.empty pierde el payload de etapas anteriores (CUR-AP08). */
  override def enrichEventWithPayload(event: TaggedValidatedEvent): Payload = event.payload

  /**
   * HF-35 (AUD-C-05): Curator.curateEvent llama a curateEvent y después a subscriberRelation con el mismo
   * evento, en el mismo hilo. Se recuerda el último registro curado por hilo para no curar dos veces.
   */
  @transient private lazy val ultimoCurado = new ThreadLocal[(TaggedValidatedEvent, SisbenIvCuratedRecord)]

  private def recordarCurado(event: TaggedValidatedEvent, record: SisbenIvCuratedRecord): Unit =
    ultimoCurado.set((event, record))

  /**
   * subscriberRelation = standardizedIdType_standardizedIdNumber (extension_subscriber_relation). Usa el registro que ya curó
   * curateEvent (o, si no es el mismo evento, el mismo núcleo); si falta algún componente conserva el del
   * evento aceptado y el registro curado lleva subscriberRelation:COMPONENTE_FALTANTE (AUD-C3).
   * Nunca lanza: los errorCodes nulos se descartan como en curateEvent y todo va dentro del try (HF-35).
   * D14 (AUD-C8): firma del gancho verificada en la copia del motor (CurationProcessor.subscriberRelation(event): String;
   * Curator la invoca por evento). Falta compilar contra el JAR (F-01).
   */
  override def subscriberRelation(event: TaggedValidatedEvent): String = {
    val copiado = Option(event).map(_.subscriberRelation).orNull
    try {
      val previo = Option(ultimoCurado.get).collect { case (ev, record) if ev eq event => record }
      ultimoCurado.remove()
      previo match {
        case Some(record) => SisbenIvCurationProcessor.relacionDesde(record, copiado)
        case None =>
          val errores = Option(event.errorCodes).map(_.toSeq).getOrElse(Seq.empty)
            .flatMap(Option(_)).map(e => (e.errorCodeValue, e.errorLevel))
          val fileName = Option(event.lineage).map(_.fileName).orNull
          SisbenIvCurationProcessor.relacion(event.validatedRecordJson, fileName, errores, homologacion, copiado)
      }
    } catch { case NonFatal(_) => copiado }  // SILENCIO-INTENCIONAL D14: se conserva el aceptado
  }

  override def curateEvent(event: TaggedValidatedEvent): CuratedEvent = {
    val errores = Option(event.errorCodes).map(_.toSeq).getOrElse(Seq.empty)
      .flatMap(Option(_)).map(e => (e.errorCodeValue, e.errorLevel))
    val fileName = Option(event.lineage).map(_.fileName).orNull
    val record = SisbenIvCurationProcessor.curar(event.validatedRecordJson, fileName, errores, homologacion,
      String.valueOf(event.eventId))
    recordarCurado(event, record)  // HF-35: subscriberRelation lo reutiliza (no se cura dos veces)
    SisbenIvCuratedEvent(record)
  }

  // standardizedIdName: concatenacion de primerNombre, segundoNombre, primerApellido, segundoApellido con separador " "; se genera desde el source-spec (no es parte manual).
}

/** Núcleo puro (sin Spark ni framework salvo los tipos del evento): se prueba sin motor. */
object SisbenIvCurationProcessor {

  import SisbenIvCurationSpec._

  @transient private lazy val logger = getLogger(classOf[SisbenIvCurationProcessor])

  /**
   * Consulta cada clave conocida UNA vez. ASSUMPTION CUR-PT02: API de Util.getLookup. Si el lookup falla
   * devuelve un mapa vacío: el processor avisa las claves sin respuesta y usa la tabla embebida (AUD-C6).
   */
  def cargarHomologacion(lookup: OxygenLookup): Map[String, String] =
    // SILENCIO-INTENCIONAL C-CUR-09: lookup caído → tabla embebida; el warn de claves sin respuesta lo hace visible.
    Try {
      ClavesHomologacion.flatMap { clave =>
        Option(lookup).flatMap(_.get(TablaHomologacion, Map(ColumnaClaveHomologacion -> clave)))
          .toSeq.flatten.headOption
          .flatMap(_.get(ColumnaValorHomologacion)).flatMap(v => Option(v))
          .map(v => clave -> v.toString.trim)
      }.toMap
    }.getOrElse(Map.empty)

  /** Campos curados que forman subscriberRelation y su separador (extension_subscriber_relation, D14). */
  private val CamposRelacion: Seq[String] = Seq("standardizedIdType", "standardizedIdNumber")
  private val SeparadorRelacion: String = "_"

  /** AUD-C3: si falta algún componente, subscriberRelation conserva el aceptado y el registro lo advierte. */
  private def advertenciaRelacion(valores: Map[String, Option[Any]]): Option[String] =
    if (CamposRelacion.forall(c => valores.getOrElse(c, None).exists(_.toString.trim.nonEmpty))) None
    else Some("subscriberRelation:" + Motivos.ComponenteFaltante)

  /**
   * subscriberRelation desde un registro ya curado (HF-35: sin volver a curar); si falta algún campo, el del
   * evento aceptado (`copiado`). Nunca lanza. No se devuelve "" (AUD-C3): el doesMatch base de Pinning une
   * registros con igual subscriber y subscriberRelation, y un valor vacío uniría personas distintas.
   */
  def relacionDesde(record: SisbenIvCuratedRecord, copiado: String): String =
    try {
      val m = record.toJavaMap
      val partes = CamposRelacion.map(c => Option(m.get(c)).map(_.toString.trim).filter(_.nonEmpty))
      if (partes.forall(_.isDefined)) partes.flatten.mkString(SeparadorRelacion) else copiado
    } catch { case NonFatal(_) => copiado }  // SILENCIO-INTENCIONAL D14: se conserva el aceptado

  /** subscriberRelation curando el registro (curar nunca lanza); lo usan las pruebas y el gancho sin caché. */
  def relacion(json: String, fileName: String, errores: Seq[(String, String)], homologacion: Map[String, String],
               copiado: String): String =
    relacionDesde(curar(json, fileName, errores, homologacion), copiado)

  /**
   * Cura un registro. Nunca lanza (D13, CUR-RC03): ante un fallo inesperado devuelve un registro vacío marcado y
   * registra la clase de la excepción y el eventId, nunca valores del registro (AUD-C2, CUR-RC06).
   */
  def curar(json: String, fileName: String, errores: Seq[(String, String)], homologacion: Map[String, String],
            eventId: String = ""): SisbenIvCuratedRecord =
    try curarSinGuarda(json, fileName, errores, homologacion)
    catch {
      // SILENCIO-INTENCIONAL D13: red de seguridad por registro; el error queda en el log y en registro:ERROR_INTERNO.
      case NonFatal(e) =>
        logger.error(s"Error interno al curar el evento $eventId (${e.getClass.getName}); se publica vacío con advertencia")
        SisbenIvCuratedRecord.vacio(Seq("registro:" + Motivos.ErrorInterno))
    }

  private def curarSinGuarda(json: String, fileName: String, errores: Seq[(String, String)], homologacion: Map[String, String]): SisbenIvCuratedRecord = {
    val (registro, advIniciales) = SisbenIvAcceptedRecord.parse(json) match {
      case Right(r) => (r, Vector.empty[String])
      case Left(_) => (SisbenIvAcceptedRecord.vacio, Vector("registro:" + Motivos.RegistroIlegible))
    }
    // RF-CUR-10: un nivel de NivelesNoAlmacenar omite la clave y uno de NivelesAnular la anula; los dos conjuntos
    // salen de parametros del source-spec (vacíos = el campo se publica estandarizado; HF-49). errores nulo = sin
    // errores (AUD-C5).
    val porCampo = Option(errores).getOrElse(Seq.empty).flatMap(Option(_)).flatMap { case (codigo, nivel) =>
      CodigosError.get(codigo).map(_ -> Option(nivel))
    }
    // AUD-C7: un nivel nulo conserva el campo, pero el registro lo advierte (antes quedaba implícito). HF-53: la
    // advertencia va con el campo CURADO (formato <campo curado>:<MOTIVO>), una por destino del campo de entrada.
    val advNivel = porCampo.collect { case (c, None) => c }.flatMap(c =>
      Mapeos.filter(_.origen == c).map(m => s"${m.destino}:${Motivos.NivelDesconocido}"))
    val omitirEntrada = porCampo.collect { case (c, Some(n)) if NivelesNoAlmacenar(n) => c }.toSet
    val anularEntrada = porCampo.collect { case (c, Some(n)) if NivelesAnular(n) => c }.toSet

    val (tipoArchivo, fechaCorte) = Transformaciones.infoArchivo(fileName, RegexArchivo, TipoPorPrefijo, ZonaFechas)

    val inicial = (Map.empty[String, Option[Any]], advIniciales ++ advNivel, Set.empty[String])
    val (valores, advertencias, omitidos) = Mapeos.foldLeft(inicial) { case ((acc, advs, omit), m) =>
      if (m.origen.nonEmpty && omitirEntrada(m.origen)) (acc, advs, omit + m.destino)
      else {
        // HF-34 (AUD-C-01): `original` lee el valor sin recortar; las demás transformaciones, el recortado.
        val crudo =
          if (m.origen.isEmpty || anularEntrada(m.origen)) None
          else if (m.transformacion == Transformacion.Original) registro.crudo(m.origen)
          else registro.get(m.origen)
        val r = aplicar(m, crudo, registro, acc, tipoArchivo, fechaCorte, homologacion)
        (acc + (m.destino -> r.valor), advs ++ r.advertencia.map(mot => s"${m.destino}:$mot"), omit)
      }
    }
    SisbenIvCuratedRecord.fromMap(valores, advertencias ++ advertenciaRelacion(valores), omitidos)
  }

  private def aplicar(m: FieldMapping, crudo: Option[String], registro: SisbenIvAcceptedRecord,
                      acc: Map[String, Option[Any]], tipoArchivo: Option[String], fechaCorte: Option[Long],
                      homologacion: Map[String, String]): Resultado[Any] = {
    val transformado: Resultado[Any] = m.transformacion match {
      case Transformacion.Texto => Transformaciones.texto(crudo)
      case Transformacion.Original => Transformaciones.original(crudo)
      case Transformacion.Nombre => Transformaciones.nombre(crudo, ConservarEnie)
      case Transformacion.PaddingIzquierda(n) => Transformaciones.paddingIzquierda(crudo, n)
      case Transformacion.FechaEpoch => Transformaciones.fechaEpoch(crudo, Formateadores, ZonaFechas)
      case Transformacion.Homologacion => Transformaciones.homologar(crudo, homologacion, Pendientes)
      case Transformacion.Documento => Transformaciones.documento(crudo, reglaDocumento(registro.get(CampoTipoDocumento)))
      case Transformacion.DesdeArchivo(atributo) =>
        val v: Option[Any] = if (atributo == "tipo_archivo") tipoArchivo else fechaCorte
        if (v.isEmpty) Resultado.advertir(Motivos.ArchivoNoReconocido) else Resultado(v)
      case Transformacion.CopiaDe(campo) => Resultado(acc.getOrElse(campo, None))
      case Transformacion.Concatenacion(campos, separador) =>
        Transformaciones.concatenar(campos.map(c => acc.getOrElse(c, None)), separador)
      case Transformacion.Constante(valor) => Resultado(valor)
    }
    if (transformado.advertencia.isDefined) transformado
    else Transformaciones.convertir(transformado.valor, m.tipoSalida)
  }
}
