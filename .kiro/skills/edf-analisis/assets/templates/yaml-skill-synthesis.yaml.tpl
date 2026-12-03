# yaml-skill-synthesis.yaml — insumo de edf-synthesis para la ingesta {{ingesta-id}}
# Estructura derivada de assets/examples/sisben/yaml-skill-synthesis.yaml (ejemplo completo de referencia).
# Secciones que edf-synthesis lee: modo_colombia, decision_nomenclatura_handlers, mapeo_campos_handler,
# instruccion_generacion_gdd, claves_configuracion_synthesis.

# ── Cabecera: copiar _cabecera-yaml-skill.yaml.tpl con etapa_pipeline: "Synthesis/Consistency" ──

motor:                                              # HF-163 (1.10.0), opcional: destino en la rama de integración
  perfil: generico                                  # generico | colombia-java17 (con inventario de la rama, HF-165)
  evidencia: ""                                     # obligatoria con colombia-java17: "[C] <decisión o inventario> (<cita>)"
  gdd_destino:                                      # con colombia-java17: el GDD que lee el ambiente (pipeline.yaml)
    archivo: "configs-colombia/colombia-domain-dictionary-inner.json"
    domain: ""                                      # el "domain" de ese archivo (p. ej. creditBureau); el GDD generado
                                                    # lleva el mismo, no la ingesta. Las listas van como Complex y con
                                                    # --gdd-destino se omiten las entradas que ya existen iguales

modo_colombia:                                      # edf-synthesis SKILL «Modo Colombia» (HF-68)
  aplica: null                                      # true si la ingesta usa la configuración compartida de Synthesis de
                                                    # Colombia (un GDD, un diccionario y un customRulesFile para todo el HC);
                                                    # el modo lo fija el expediente (orquestador, prompt 00, paso 2)
  regla: ""                                         # en modo Colombia: ninguna clave de oxygen.stage.consistencyCheck se
                                                    # escribe; ART-062 es la lista VERIFICAR y ART-061 las entradas del GDD
                                                    # que se integran en el GDD compartido (sin duplicar ni modificar names)
  estado: ""

carga:                                              # HF-89 / HF-91: tipo de carga del archivo (edf-analisis, contexto-ingesta.md §1)
  tipo_carga: null                                  # "completa" | "delta" (obligatorio: pregunta de apertura de la etapa 0)
  salidas: ""                                       # cómo llegan las salidas: por ausencia | por cambio de estado | por QP
                                                    # (QP = otra ingesta de eliminaciones lógicas y bloqueos; no se diseña aquí)
  shouldFilterDeletedEvents:
    valor_a_escribir: "no se escribe (default false, SynthesisOptions.scala:21)"
                                                    # delta: PROHIBIDO true (tools/verificar-artefactos-etapa.py synthesis da
                                                    # hallazgo). completa: true solo con decisión humana registrada en decision_ref
    decision_ref: null                              # id de la decisión humana (APR-nnn / acta) si se activa con carga completa
    ruta_hocon: "[PM] oxygen.stage.consistencyCheck.shouldFilterDeletedEvents"
                                                    # el parser está en oxygen-global, fuera de la copia: el conf local la comenta
                                                    # bajo consistencyCheck (consistency-application.conf:61) y logica-synthesis.md
                                                    # (fila de la tabla de claves) la nombra bajo contextualOverrideAttributes
  estado: ""
  fuente: ""

decision_nomenclatura_handlers:
  version_adoptada: "A"                             # logica-synthesis.md §5.1.1 — no cambiar sin decisión registrada
  definiciones:
    LFP: "Latest For Period"
    LAP: "Latest Across Period"
    EUC: "Earliest Until Corrected"
  estado: "[C]"
  fuente: "logica-synthesis.md §5.1.1"

mapeo_campos_handler:
  nota_general: ""
  campos_con_mapeo_confirmado:
    - campo_curado_{{ingesta}}: ""                  # clave publicada por Curation
      nombre_en_gdd: ""
      handler_propuesto: ""                         # LFP | LAP | EUC (pasa tal cual a campos_a_generar.handler, HF-154)
      justificacion: ""
      nivel_confianza: ""                           # cita textual de fuente | propuesta razonada (NO genera)
      estado: ""                                    # solo [C] se genera, salvo HF-135: una clave [P] creada por una decisión
                                                    # registrada que otra etapa necesita, con decision_ref
      decision_ref: null                            # HF-135: id de la decisión registrada (APR-nnn / PA-nnn) si estado no es [C]
      fuente: ""
  campos_propuestos_en_bloque_sin_desglose:
    descripcion: ""
    estado: ""
  pendientes_del_mapeo: []

instruccion_generacion_gdd:
  archivo: "domaindictionary.json"
  seccion: "fields[]"
  contenido_a_escribir:
    regla: "solo campos con handler [C]; handler explícito (LFP también) y fieldType del tipo_salida de Curation (HF-154)"
    campos_a_generar:                               # forma de cada entrada = la del GDD (HF-154, AJ-003): name, fieldType,
                                                    # handler, en ese orden y sin description; [] si no hay ninguna
      - name: ""                                    # literal de campos_curados[].destino (nombre_en_gdd está deprecado)
        fieldType: ""                               # del tipo_salida de source-spec-curation.yaml: texto -> "String",
                                                    # entero -> "Int", largo -> "Long", booleano -> "Boolean" (la bandera
                                                    # de fuente, parametros.bandera_fuente, HF-157: {name, "Boolean", "LFP"});
                                                    # campo de advertencias (lista de
                                                    # texto) -> "String" [P] (el motor no tiene tipo lista). Otro tipo_salida:
                                                    # pregunta abierta, no se elige. Tipos del motor: String, Int, Integer,
                                                    # Long, Double, Boolean, Complex, Period (DomainDictionaryInternal.scala:56-63)
        handler: ""                                 # SIEMPRE explícito: "LFP" | "EUC" | "LAP" (HF-154); nunca null (HF-78)
    fuente_fieldType: ""                            # cita del tipo: source-spec-curation.yaml (versión) campos_curados[].tipo_salida
                                                    # + spec §; el [P] del campo de advertencias va aquí
    razon_de_lista_vacia: ""                        # obligatorio si campos_a_generar queda vacío
    estado: ""

claves_configuracion_synthesis:
  claves:
    - clave: "oxygen.stage.consistencyCheck.eventTypeList"
      valor_a_escribir: ""                          # por completar (HF-69). Guarda TIPOS DE ARCHIVO (fileTag), no el event
                                                    # type: el motor la lee como listFileTypes (SparkConsistencyChecker.scala:46)
                                                    # y NO filtra eventos; solo se usa con checkFileTagEnabled = true para el
                                                    # voidIndicator (:87, :119-131). Solo los fileTag reales confirmados de una
                                                    # aplicación propia; en modo Colombia no se escribe (la lista es de Colombia).
                                                    # Nunca el nombre de la ingesta ni el ejemplo ["sisben","jurad","judicial"]
      estado: ""
      fuente: ""
    - clave: "oxygen.stage.consistencyCheck.dateType"
      valor_a_escribir: ""                          # campo de fecha del voidIndicator (HCUtil.scala:76-87); NO agrupa por
                                                    # periodo (el periodo sale de getPeriod, HCUtil.scala:109-124). Obligatoria
                                                    # (dateType.get, :47). En modo Colombia no se escribe: se verifica
      estado: ""
      fuente: ""
  pendientes_de_configuracion: []

resumen_de_cierre:
  claves_si_generables: ""
  bloqueo_principal: ""
  # Sin estado de aprobación (HF-32): vive solo en estado-ingesta.json.
