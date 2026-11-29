# yaml-skill-statecalc.yaml — insumo de edf-statecalc para la ingesta {{ingesta-id}}
# Estructura derivada de assets/examples/sisben/yaml-skill-statecalc.yaml (ejemplo completo de referencia).
# Secciones que edf-statecalc lee: modo_colombia, decision_formato, mapeo_campos (filtra nivel_confianza "A"),
# instruccion_generacion_foundation, instruccion_generacion_calculation.
# State Calculation es riesgo N4 (steering 06 §2.2): el YAML lo aprueba el PO o el Aprobador designado.

# ── Cabecera: copiar _cabecera-yaml-skill.yaml.tpl con etapa_pipeline: "State Calculation" ──

modo_colombia:                                      # edf-statecalc SKILL «Modo Colombia» (HF-77)
  aplica: null                                      # true si la ingesta usa la configuración de State Calculation compartida
                                                    # de Colombia (un foundation y un calculation para todas las fuentes);
                                                    # el modo lo fija el expediente (orquestador, prompt 00, paso 2)
  regla: ""                                         # en modo Colombia: ART-071 son entradas fields[] sin nombres existentes;
                                                    # ART-072 secciones SIN where (HF-88, JDK 17), cada una con su separación
                                                    # por fuente (edf-statecalc references/modo-colombia.md §3)
  separacion_por_fuente:                            # HF-88: sin where, MOST_RECENT_VALUE toma el registro más reciente de
                                                    # cualquier fuente del PIN (MostRecentValue.scala:20-24): sin separación es hallazgo
    campo_recent_by: ""                             # [P] campo DERIVED que solo emite la fuente, LONG y con defaultValue "0", para
                                                    # plugin.recentBy (sin defaultValue: NPE, MostRecentValue.scala:22); su elección
                                                    # sale de la spec o del PO; [PM] en el fork que solo la fuente lo emite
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
    campos_a_generar: []                            # - {name, dataType, aliases, defaultValue}. Solo DERIVED: name = clave
                                                    # curada, sin value; renombre con aliases. Nunca CALCULATED (HF-88)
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
      select: []
      groupBy: []
      enabled: true
      transient: false
    campos_select_pendientes_de_agregar: []
    estado: ""

fuera_de_alcance_frontera_xpm:
  temas_excluidos: []
