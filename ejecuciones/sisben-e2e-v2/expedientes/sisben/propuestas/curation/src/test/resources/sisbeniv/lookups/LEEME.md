# Lookups del fixture de Curation de SISBEN (SINTÉTICO)

**SINTÉTICO.** Carpeta de catálogos para las pruebas locales de Curation. No contiene datos personales.

- Curation solo registra y consulta la tabla propia `SISBEN_IV_PROCESS_ID_TYPE_HO` (homologación del tipo de documento;
  decisión humana PA-020, nombre provisional). Su CSV lo escribe el generador de `edf-curation` desde
  `homologacion_tipo_documento` del insumo, que reproduce el contenido completo de `spec-sisben.md` §9.4. Los demás
  catálogos los consulta Validation.
- Columnas: la cabecera de la tabla 202 del ambiente (`name;code/text;abbreviation;type id homologated;file type;description`),
  llave `code/text`, valor `type id homologated`, delimitador `;` con header (inventario-rama-integracion.yaml).
- Este archivo es la marca de sintético de la carpeta (AC-30).
