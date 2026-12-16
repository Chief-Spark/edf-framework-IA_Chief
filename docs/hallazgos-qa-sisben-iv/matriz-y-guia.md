# Hallazgos de QA de SISBEN IV: matriz de ajustes y guía de inclusión en los repos

Framework EDF 1.11.0 (HF-176 a HF-180), rama `claude/project-thread-g8kwgq` de `edf-framework-IA_Chief`. Qué se
traslada a cada repo y cómo está en `plan-traslado-sisben-iv.md` (esperando aprobación).

## Resumen

QA de Experian rechazó el paquete de SISBEN IV porque el framework generó el código con el motor genérico
(`SISBENIVSpec` + `FieldSpec`) y no con el estándar de las ingestas de Colombia (RSH, MURIC, FNG). El framework 1.11.0
agrega el estilo `estandar-colombia`: genera las constantes, un validador por campo, la clase de configuración, la
sección del `config.json`, los códigos con la estructura del 199 y las filas del catálogo `199_ERROR_CODES_NH`. Agrega
también una compuerta que detecta estos problemas antes de QA y extiende la entrega para que los archivos lleguen a
cada repo con un solo commit por repo.

Medición con la compuerta nueva (`tools/verificar-estandar-colombia.py`):

| Paquete | Resultado |
|---|---|
| SISBEN IV que fue a QA (oxygen-validation) | NO PASA: 68 errores (códigos quemados, constantes en el objeto de la spec, processor sin `addErrorSeverity`, sin `Constants.scala`) |
| SISBEN IV generado con 1.11.0 | PASA: 0 errores, 0 avisos |
| MURIC (referencia) | PASA |
| FNG (referencia) | PASA (27 avisos menores) |
| RSH (referencia) | 1 error: constante `AllowedValues` dentro de `field/ActionValidator.scala`. La referencia también tiene una desviación menor |
| Curation de SISBEN IV | NO PASA: 50 constantes fuera de un `Constants.scala` (queda para la fase 2, ver abajo) |

## Matriz hallazgo → causa → cambio en el framework → artefacto por repo

| # | Hallazgo de QA | Causa | Cambio en el framework | Artefacto y repo | Depende de pendientes |
|---|---|---|---|---|---|
| H1 | Códigos de error quemados en el código (`SISBEN_ERR_0xx`) | El generador genérico escribe los códigos del spec como literales en `SISBENIVSpec` | HF-176: los códigos se arman con prefijo + etapa + consecutivo desde `SISBENIVConstants`; el validador por campo devuelve el código del error | oxygen-validation: `SISBENIVConstants.scala`, `field/*Validator.scala` | No |
| H2 | Los códigos no están en el catálogo 199 | El framework no producía filas del 199 y ponía la severidad en el código | HF-176: bloque de filas con las 21 columnas del 199 real; el processor lee severidad y descripción con `addErrorSeverity`. HF-177: la compuerta falla si un código no está en el 199 | Catálogo 199 (lo mantiene Experian): `199_ERROR_CODES_NH.sisben.filas.csv` (67 filas). oxygen-validation: `processor/SISBENIVValidationProcessor.scala` | No: prefijo `SISB` confirmado por Julio Morales y filas a `qa` confirmadas por Andrés Pérez (2026-12-16). Mensajes con campo, razón y valor esperado (HF-181) |
| H3 | Estructura del código según la convención de Experian | No había regla de estructura | HF-179: convención oficial `AAAABBNNNXX` (Confluence CCBR 251208659). AAAA = `SISB` (tabla oficial); NNN = campo, `000` registro o archivo, en FN el componente del nombre; XX 01 tipo de dato, 02 lookup, 03 obligatorio, 04 longitud, propios desde 05. El generador rechaza un prefijo que ya usa otra fuente | Validation y filas del 199 | No: resuelto con la convención |
| H4 | Severidad por campo y por error; un validador por campo; orden en la configuración | Capa A genérica con severidad única por código | HF-176: 22 validadores en `field/`, cada uno con sus errores en orden (vacío, tipo, fecha, longitud, rango, dominio, catálogo, reglas cruzadas); severidad por código en el 199 | oxygen-validation: `field/*Validator.scala`, `config/SISBENIVDelimitedConfig.scala`, sección `SisbenIv` del `config.json` | No |
| H5 | Mensajes claros | Un solo texto por código, sin nombrar el campo | HF-176: texto en español e inglés por campo y tipo de error | Columnas `description` y `description english` del 199; `docs/plan-codigos-sisben.md` | No |
| H6 | Constantes dentro del objeto de la spec, no en `<Fuente>Constants.scala` | Plantilla genérica | HF-176: todo en `SISBENIVConstants.scala`; se eliminan `SISBENIVSpec.scala`, `common/FieldSpec.scala`, `common/FieldValidators.scala` y su prueba | oxygen-validation (eliminar 4 archivos) | No |
| H7 | Se debió detectar en desarrollo o en el Docker local | No había compuerta del estándar | HF-177: `verificar-estandar-colombia.py` (sale con 1 si falla); pruebas por campo generadas; la entrega carga las filas del 199 en el lookupHome local con `-Lookups` | Framework y Docker local | No |
| C1 | (Consecuencia) Curation limpia campos según el código de Validation | Curation tenía el mapa `SISBEN_ERR/INC → campo` | HF-176: Validation genera `entrega/curation/codigos_error.sisben.yaml`; el generador de Curation falla si el insumo conserva códigos que Validation ya no emite | oxygen-curation: `config/SISBENIVCurationSpec.scala` (mapa de 58 códigos) y su prueba | No: prefijo `SISB` confirmado |
| C2 | (Consecuencia) Event type | 30 choca con Jurad (`JUDICIAL_INFORMATION = 30`) | El spec lo declara (`event_type: 41`, `propuesto`) y la entrega queda bloqueada para QA mientras no se confirme | oxygen-validation: `SISBENIVConstants.EVENT_TYPE`. Al confirmar: `EventType.scala` en los 5 repos y `outputEventType` de Curation | Sí: PEXT-EVENT-TYPE |

## Qué cambia en cada repo

| Repo | Cambio | Estado en GitHub |
|---|---|---|
| oxygen-validation | 31 archivos nuevos (constantes, 22 validadores, config, validator, métricas, prueba), 3 reemplazados (processor, evento validado, metadata), 4 eliminados, sección `SisbenIv` agregada al `config.json` | Pendiente de aprobación (ver el plan de traslado) |
| oxygen-curation | Mapa `CodigosError` con los códigos nuevos y prueba ajustada | Pendiente de aprobación (ver el plan de traslado) |
| oxygen-acceptance | Hoy no tiene código de SISBEN IV. La condición FQS bajo umbral usa `SISBFA00001`, que está en las filas del 199 | Solo pruebas, opcional |
| oxygen-pinning, oxygen-synthesis, oxygen-statecalculation | Solo cambian si se confirma un event type distinto de 30 (`EventType.scala`) | Sin cambios |
| Catálogo 199 (Experian) | 67 filas nuevas | Archivo entregado; va a la rama `qa` del catálogo (confirmado por Andrés Pérez) cuando Francisco apruebe el traslado |

El prefijo es `SISB`, el de la tabla oficial de la convención para SISBEN; no aparece en el 199 (el SISBEN anterior usa `SBEN`). El framework no lo escribe: sale de `estandar_colombia.prefijo` del insumo de cada ingesta.

## Cómo se incluyen los artefactos en cada repo

1. **Instalar el framework 1.11.0** en Windows: rama `claude/project-thread-g8kwgq` de `edf-framework-IA_Chief`, con
   `instalar.ps1 -Destino <carpeta>`.
2. **Generar Validation**:
   `python .kiro/skills/edf-validation/scripts/render_estandar_colombia.py --spec <insumo estándar> --out <expediente>/propuestas/validation --catalogo-199 <199 real>`.
   El insumo es el de la 1.3.0 con `motor.estilo: estandar-colombia` y la sección `estandar_colombia` (ejemplo:
   `assets/examples/sisben/source-spec.sisben.estandar-colombia.yaml`). Con `--catalogo-199` rechaza un prefijo ocupado.
3. **Actualizar y regenerar Curation**: reemplazar `codigos_error` del insumo de Curation por
   `propuestas/validation/entrega/curation/codigos_error.sisben.yaml` y regenerar. El generador de Curation falla si
   quedan códigos viejos.
4. **Compuerta previa a QA**:
   `python tools/verificar-estandar-colombia.py --fuente <paquete sisbeniv> --plan docs/plan-codigos-sisben.csv --catalogo-199 <199 real> --catalogo-199 entrega/catalogo-199/199_ERROR_CODES_NH.sisben.filas.csv`.
   Debe decir PASA.
5. **Preparar la entrega**:
   `python tools/entrega_docker_colombia.py --expediente <expediente> --destino <raíz de los repos> --salida <carpeta>`.
   Produce `plan.md` y `entregar-sisben.ps1`. No escribe en los repos.
6. **Aplicar en los clones de Bitbucket** (`C:\Users\C22373E\Repos\Experian\Ingesta_EDF_Reinicio\<repo>`): crear en
   cada repo la rama de trabajo desde `feature/colombia_java17`, correr `.\entregar-sisben.ps1 -Simular` y después
   `.\entregar-sisben.ps1 -Lookups <lookupHome del Docker>`. El script verifica rama y sha256, copia, hace `git rm` de
   los archivos reemplazados, inserta la sección del `config.json`, agrega al 199 local solo las filas que faltan y hace
   un commit por repo. No hace push.
   - Alternativa: traer el commit del espejo de GitHub (`git fetch github claude/project-thread-g8kwgq` y
     `git cherry-pick <commit>`) sobre la rama de Bitbucket. Es el mismo contenido.
7. **Probar en el Docker local** con el set sintético: un registro con error debe salir con el código `SISBVB…` y la
   severidad del 199. Compilar con Maven contra el artifactory de Experian (aquí solo se compiló contra stubs).
8. **Subir a Bitbucket** (`code.experian.local/scm/eeo/<repo>`): push de la rama de trabajo y pull request a
   `feature/colombia_java17`, **solo cuando se cierren los pendientes** (el `plan.md` dice «No subir a QA todavía»).
9. **Catálogo 199**: entregar `199_ERROR_CODES_NH.sisben.filas.csv` al equipo de Experian para que lo agregue al repo
   del catálogo de configuración (rama QA, no master). Ellos lo suben a S3 a mano en dev y demo; producción va por
   ticket (Collibra y Tomcat).
10. **Documentación**: actualizar la spec y la HU en Confluence (ver correcciones abajo).

## Pendientes externos (no se inventaron valores)

| Id | Qué falta | Quién | Bloquea |
|---|---|---|---|
| Prefijo | Resuelto: `SISB`, de la tabla oficial de la convención (aprobado por Francisco el 2026-12-16) | — | — |
| Event type | Resuelto: 41, confirmado por Julio Morales (Experian) el 2026-12-16 | — | — |
| Estándar de códigos | Resuelto: convención oficial en Confluence CCBR 251208659 | — | — |
| P-55 | La decisión de adoptar `SISBEN_ERR_xxx` queda contradicha por QA: revisarla | PO | Spec |
| P-58, P-59, P-04, sustituciones, duplicados, lote | Decisiones de la spec que siguen abiertas | PO | No cambian con estos ajustes |

## Correcciones a la spec 2.1.0-borrador

- Reemplazar la tabla de códigos `SISBEN_ERR_xxx` por la estructura del estándar (H3) y remitir al plan de códigos.
- Revisar P-55.
- Event type: 41, confirmado por Julio Morales (2026-12-16).
- Mensajes del 199: nombre del campo, razón (con el catálogo si aplica) y qué debe traer el campo (Andrés Pérez, 2026-12-16).
- Usar los nombres reales de los catálogos (p. ej. `235_SISBEN_HOME_ID_CLASIFICATION_NH`).

## Fase 2

- Curation: el generador de Curation aún no tiene estilo estándar; sus constantes siguen dentro de
  `SISBENIVCurationSpec` (50 avisos de la compuerta). Se aborda con el mismo patrón una vez QA acepte Validation.
- Acceptance: integrar SISBEN IV con el código `FA` del 199.
