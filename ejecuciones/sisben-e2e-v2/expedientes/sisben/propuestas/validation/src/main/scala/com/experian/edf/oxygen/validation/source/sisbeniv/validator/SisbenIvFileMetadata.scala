// VAL-TPL-05 · plantilla parametrizada.
// Generado por la skill edf-validation desde source-spec (sisben-iv-1.0.0). No editar a mano.
// Guard-rails de archivo de SisbenIv extraídos del nombre. Nunca lanza si el nombre no coincide (VAL-RC03):
// el diagnóstico del nombre lo hace validateFilename; aquí solo se usan valores de respaldo.
package com.experian.edf.oxygen.validation.source.sisbeniv.validator

import java.time.ZoneId

import com.experian.edf.oxygen.validation.source.sisbeniv.common.RecordValidator
import com.experian.edf.oxygen.validation.source.sisbeniv.config.SisbenIvSpec
import com.experian.edf.oxygen.domain.internal.FileMetadata

// ASSUMPTION VAL-PT04: los miembros que se sobrescriben son los que usa el ejemplo del framework
// (headerRowCount, dataSource, subscriber, receivedDate, fileAsOfDate, fileTag); la clase base no está
// disponible para confirmar cuáles son abstractos.
class SisbenIvFileMetadata(fileName: String, headers: Array[String]) extends FileMetadata(fileName, headers) {

  override def headerRowCount: Int = 1

  override val dataSource: String = "DNP"

  override val subscriber: String = "999722"

  /** Fecha de recepción (marca de tiempo del nombre con su offset) en epoch ms; 0L si el nombre no coincide. */
  override val receivedDate: Long = RecordValidator.parsearNombre(SisbenIvSpec.Spec, fileName)
    .map(i => i.recibido.atOffset(i.offset).toInstant.toEpochMilli)
    .getOrElse(0L)

  /** RESUELTO VAL-SP07 (spec-sisben.md §2 (fileAsOfDate = último día del periodo AAAAMM)): fecha de corte = último día del periodo AAAAMM del nombre, en epoch ms; 0L si no coincide. */
  override val fileAsOfDate: Long = RecordValidator.parsearNombre(SisbenIvSpec.Spec, fileName)
    .map(i => i.periodo.atEndOfMonth.atStartOfDay(ZoneId.of("America/Bogota")).toInstant.toEpochMilli)
    .getOrElse(0L)

  /** RESUELTO F-07 (spec-sisben.md §2 (tipo de archivo siempre REGULAR; RT y EP fuera de alcance)): tipo de archivo según el prefijo del nombre. */
  override val fileTag: String = RecordValidator.parsearNombre(SisbenIvSpec.Spec, fileName)
    .map(_.fileTag)
    .getOrElse("")
}
