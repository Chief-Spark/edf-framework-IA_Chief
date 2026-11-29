# Lookups del fixture de Curation de SISBEN (SINTÉTICO)

**SINTÉTICO.** Carpeta de catálogos para las pruebas locales de Curation. No contiene datos personales.

- Curation solo registra y consulta la tabla `202_SISBEN_PROCESS_ID_TYPE_HO` (homologación del tipo de documento).
  Su CSV lo escribe el generador de `edf-curation` desde `homologacion_tipo_documento` del insumo, que reproduce el
  contenido completo de `spec-sisben.md` §9.4. Los otros cinco catálogos de spec §9 los consulta Validation.
- Columnas, llave y delimitador (`;`, con header) salen de `spec-sisben.md` §9.
- Este archivo es la marca de sintético de la carpeta (AC-30).
