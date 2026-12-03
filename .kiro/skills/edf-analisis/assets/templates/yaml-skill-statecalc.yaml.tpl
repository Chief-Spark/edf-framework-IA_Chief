# yaml-skill-statecalc.yaml — insumo de edf-statecalc para la ingesta {{ingesta-id}}
# Estructura derivada de assets/examples/sisben/yaml-skill-statecalc.yaml (ejemplo completo de referencia).
# Secciones que edf-statecalc lee: modo_colombia, ambiente, decision_formato, mapeo_campos (filtra nivel_confianza "A"),
# instruccion_generacion_foundation, instruccion_generacion_calculation.
# State Calculation es riesgo N4 (steering 06 §2.2): el YAML lo aprueba el PO o el Aprobador designado.

# ── Cabecera: copiar _cabecera-yaml-skill.yaml.tpl con etapa_pipeline: "State Calculation" ──

motor:                                              # HF-163 (1.10.0), opcional: destino en la rama de integración
  perfil: generico                                  # generico | colombia-java17 (con inventario de la rama, HF-165)
  evidencia: ""                                     # obligatoria con colombia-java17: "[C] <decisión o inventario> (<cita>)"
  destino:                                          # opcional; por defecto los archivos de configs-colombia/
    foundation: "configs-colombia/statecalcAlpha-js-foundation-stage.json"   # se insertan las entradas (texto)
    conf: "configs-colombia/statecalculation-common-application-inner.conf"  # calculationConfigurations
    despues_de: "statecalc-aggregate-muric.json"    # nunca primero: el domain sale del primer aggregate

ambiente:                                           # HF-155: qué ejecuta el ambiente de State Calculation
  soporta_where: false                              # true SOLO con decisión humana registrada (p. ej. AJ-004): el ambiente
                                                    # ejecuta where (Nashorn). Con true se genera un único where por sección:
                                                    # return (field.containsKey('<bandera>') && field.<bandera>)
  evidencia: ""                                     # obligatoria con soporta_where: true: "[C] <decisión> (<cita>)"
  soporta_calculated: false                         # informativo: el framework no genera CALCULATED en ningún caso

modo_colombia:                                      # edf-statecalc SKILL «Modo Colombia» (HF-77)
  aplica: null                                      # true si la ingesta usa la configuración de State Calculation compartida
                                                    # de Colombia (un foundation y un calculation para todas las fuentes);
                                                    # el modo lo fija el expediente (orquestador, prompt 00, paso 2)
  fuente: ""                                        # HF-156: nombre de la fuente en minúsculas para los archivos
                                                    # statecalc-foundation-<fuente>.json y statecalc-aggregate-<fuente>.json
  foundation_compartido:                            # HF-156: el foundation compartido de Colombia del ambiente
    domain: ""                                      # su "domain" (el foundation de la ingesta lleva el mismo); con él, cada
                                                    # campos_a_generar lleva description
    referencia: ""                                  # nombre/versión del archivo consultado (se pasa al generador con
                                                    # --foundation-compartido; no se copia al repositorio)
  regla: ""                                         # en modo Colombia: ART-071 son entradas fields[] sin nombres existentes;
                                                    # ART-072 secciones SIN where (HF-88, JDK 17), cada una con su separación
                                                    # por fuente (edf-statecalc references/modo-colombia.md §3)
  separacion_por_fuente:                            # HF-88: sin where, MOST_RECENT_VALUE toma el registro más reciente de
                                                    # cualquier fuente del PIN (MostRecentValue.scala:20-24): sin separación es hallazgo
    mecanismo: ""                                   # "where" (HF-155, solo con ambiente.soporta_where) | "recentBy" | decisión del PO
    bandera_fuente: ""                              # HF-155/HF-157 (con mecanismo where): bandera BOOLEAN que Curation publica con
                                                    # true en cada evento (source-spec-curation parametros.bandera_fuente) y que
                                                    # existe en el foundation compartido o se declara en campos_a_generar
    campo_recent_by: ""                             # sin where: [P] campo DERIVED que solo emite la fuente, LONG y con defaultValue "0",
                                                    # para plugin.recentBy (sin defaultValue: NPE, MostRecentValue.scala:22).
                                                    # Con where: OPCIONAL (HF-159). Vacío o ausente = sin plugin: el orden es
                                                    # asOfPeriod, el defecto del motor (MostRecentValue.scala:17, :29), que está en
                                                    # todo registro; es la forma recomendada (la del aggregate MURIC del ambiente).
                                                    # Con un campo LONG de la fuente, SIN defaultValue, el generador escribe
                                                    # plugin.recentBy; todo registro que pase el where debe traerlo (si no, NPE y la
                                                    # etapa compartida falla) y la deserialización de plugin es [PM] (HF-131).
                                                    # Su elección sale de la spec o del PO
    orden: ""                                       # opcional, documental: el criterio de orden y su cita (p. ej. "asOfPeriod,
                                                    # defecto del motor, sin plugin (<decisión>)")
    decisiones_po: []                               # otro mecanismo (p. ej. groupBy [dataSource]) solo como decisión del PO:
                                                    # - {seccion, mecanismo, estado: "[C] …", fuente}; el verificador lo acepta solo así
    secciones_nulas_en_xpm: "[PM]"                  # ¿el XPM o Hydration descarta secciones con todos sus valores nulos?
  nombres_existentes_verificados: ""                # foundation y calculation compartidos contra los que se comprobó el choque
  modo_delta: ""                                    # deltaMode / deltaModeAccountLevel / doesComputeXpm del conf de Colombia:
                                                    # en modo delta un PIN sin cambios conserva su XPM anterior
  estado: ""

decision_formato:
  descripcion: ""                                   # passthrough MOST_RECENT_VALUE u otro tipo, y por qué
  estado: ""
  fuente: "logica-statecalc.md §5.2-5.3"

mapeo_campos:
  nota_general: ""
  campos:
    - campo_xpm_destino: ""
      campo_curado_{{ingesta}}_origen: ""           # clave publicada por Curation / sintetizada
      nombre_en_foundation: ""                      # [PM] si no está confirmado: NO se infiere del nombre de negocio.
                                                    # Un DERIVED se lee por name: su name ES la clave curada (HF-74)
      tipo_foundation: "DERIVED"                    # siempre DERIVED (HF-88: CALCULATED es Nashorn, no existe en JDK 17)
      aliases: []                                   # renombre: nombre de salida distinto de la clave curada (aliasEnabled = true [PM])
      dataType: ""
      nivel_confianza: ""                           # A = cadena completa confirmada (se genera) | B = solo nombre XPM (no se genera)
      estado: ""
      fuente: ""
  pendientes_del_mapeo: []

instruccion_generacion_foundation:
  archivo: "statecalc-foundation-local.json"
  seccion: "fields[]"
  contenido_a_escribir:
    regla: "solo campos nivel_confianza A"
    campos_a_generar: []                            # - {name, description, dataType, aliases, defaultValue}. Solo DERIVED: name =
                                                    # clave curada, sin value; renombre con aliases. Nunca CALCULATED (HF-88).
                                                    # Con where, sin defaultValue (HF-155). Un name que ya existe en el foundation
                                                    # compartido (p. ej. la bandera) se omite al generar (HF-156)
    campos_excluidos_hasta_resolver: []
    advertencia: ""
    estado: ""

instruccion_generacion_calculation:
  archivo: "statecalc-calculation-local.json"
  seccion: "calculations[]"
  contenido_a_escribir:
    regla: "una CalculationSection con groupBy PLANO (nunca grouping.groupBy anidado)"
    valor_resultante:
      name: ""
      description: ""
      type: "MOST_RECENT_VALUE"
      select: []                                    # con where: también los campos de groupBy (HF-155)
      groupBy: []                                   # plano; en modo Colombia solo con where o con decisión del PO (HF-150)
      where: null                                   # HF-155: omitir; con mecanismo where el generador lo construye de bandera_fuente
      plugin: {recentBy: ""}                        # campo de orden (ver separacion_por_fuente.campo_recent_by); vacío o
                                                    # ausente = sin plugin, orden por asOfPeriod (HF-159). Con where, si
                                                    # campo_recent_by trae un campo, el generador escribe el plugin con él
      enabled: true                                 # el generador no escribe enabled/transient si valen el defecto (HF-156)
      transient: false
    campos_select_pendientes_de_agregar: []
    estado: ""

fuera_de_alcance_frontera_xpm:
  temas_excluidos: []
