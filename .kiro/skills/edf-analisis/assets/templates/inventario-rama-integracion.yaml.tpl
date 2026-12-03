# analisis/inventario-rama-integracion.yaml — inventario de la rama de integración de la ingesta {{ingesta-id}}
# HF-165 (framework 1.10.0; HF-167 en 1.10.1). OBLIGATORIO antes de emitir insumos cuando el código va a una rama de integración existente
# (p. ej. Alpha de Colombia, feature/colombia_java17) y en todo insumo con `motor.perfil: colombia-java17`.
# Lo verifica `python3 tools/verificar-inventario-integracion.py --expediente expedientes/<id>` (salida 0).
#
# Qué se registra y por qué: la implementación existente de la fuente (para no chocar FQCN), las clases base y los
# imports reales (perfil del motor), los catálogos ya registrados con sus columnas llave reales (no se registran otra
# vez), los archivos de configuración que de verdad lee el ambiente (destino de los bloques), el runtime por etapa y la
# lista de nombres compartidos. CONFIDENCIALIDAD: solo identificadores (FQCN, nombres de archivo, de tabla y de
# columna, claves de configuración) con su cita archivo:línea. Nunca código ni valores de los repos de la empresa.
# Marcadores (steering 05 §3): [C] confirmado en archivo · [P] propuesto · [PM] pendiente-manual.

inventario_rama_integracion:
  rama_integracion: ""            # p. ej. feature/colombia_java17 (de donde sale la rama de trabajo)
  rama_trabajo: ""                # p. ej. feature/sisben_agentico_java17 (donde se entrega; nunca la de integración)
  fuente_evidencia: ""            # dónde se leyó: copia del Docker (pipeline.yaml y carpetas oxygen-<etapa>), zip de la
                                  # rama, repos de Bitbucket; con fecha
  implementacion_existente:
    existe: null                  # true si la rama ya tiene código o configuración de la fuente
    archivos: []                  # rutas (sin contenido) por etapa, p. ej. "validation: source/sisben/processor/..."
    fqcn_en_conflicto: []         # FQCN o rutas que el código generado no puede usar (mismo nombre o solo mayúsculas)
    cableada_en: []               # archivos de configuración del ambiente que la registran (vacío si no está cableada)
    decision: ""                  # convivir | reemplazar (decisión humana, con su cita)
    paquete_propio: ""            # segmento de paquete del código generado (motor.paquete), p. ej. sisbeniv
    prefijo_clases: ""            # prefijo de clases (motor.prefijo_clases), p. ej. SisbenIv
  clases_base:                    # FQCN y miembros que se sobrescriben (solo identificadores), con su cita
    validation: {processor: "", contexto: "", evento: "", validator: "", object_error: "", evidencia: ""}
    curation: {processor: "", contexto: "", curated_event: "", event_type: "", utilidades_compartidas: [], evidencia: ""}
  catalogos_registrados:          # tablas que el ambiente ya registra: los insumos las declaran tabla_existente
    # HF-167 (1.10.1): por tabla, la cabecera LITERAL del CSV real y el cruce de los códigos de la spec contra su
    # contenido. Nunca se copian filas del catálogo real al expediente: solo la cabecera y el resultado del cruce.
    #   codigos_comparados: igual | difiere | no_verificado
    #   difiere ⇒ `pregunta` (ID de la pregunta abierta, p. ej. PA-020) y `decision`:
    #     tabla_propia  (tabla nueva con la forma de esta; el insumo la declara con cabecera_de)
    #     solo_dominio  (el campo se valida con el dominio de la spec, sin el catálogo)
    #     reutilizar    (la spec se ajusta al catálogo; decisión humana)
    #     agregar_filas (filas nuevas en el catálogo compartido; PROHIBIDO si otra fuente lo consulta por una llave
    #                    parcial: el lookup devuelve varias filas y su código toma la primera)
    #   otras_fuentes_llave_parcial: true si otra fuente consulta la tabla por una llave que no distingue la fuente
    #     (p. ej. solo code/text en una tabla con file type)
    - {tabla: "", etapa: "", archivo_registro: "", indices: [], columnas_contenido_pm: [], evidencia: "",
       cabecera_real: [], evidencia_cabecera: "", codigos_comparados: "", otras_fuentes_llave_parcial: null,
       pregunta: "", decision: ""}
  archivos_configuracion:         # lo que lee el ambiente (pipeline.yaml configFiles y montajes), por etapa
    validation: []                # p. ej. configs/validation-application.conf, configs/validation-lookup.conf
    curation: []
    synthesis: []
    statecalc: []
  runtime_por_etapa:              # pipeline.yaml (runtime) y pom: Java, Spark y Scala
    validation: {java: null, spark: "", scala: ""}
    acceptance: {java: null, spark: "", scala: ""}
    curation: {java: null, spark: "", scala: ""}
    pinning: {java: null, spark: "", scala: ""}
    synthesis: {java: null, spark: "", scala: ""}
    statecalc: {java: null, spark: "", scala: ""}
  nombres_compartidos:
    fuente: ".kiro/skills/edf-analisis/assets/nombres-comunes-colombia.yaml"
    revisados: null               # true cuando cada nombre publicado se cruzó con la lista (HF-164)
    desviaciones: []              # nombres de la spec que no son los compartidos, con su cita (se escalan al PO)
