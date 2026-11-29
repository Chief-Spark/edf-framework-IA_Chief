# Pregunta para el Product Owner: regla R-26 de SISBEN

**Fecha:** 2026-11-26
**Ingesta:** SISBEN (piloto EDF)
**Decisión que se solicita:** cómo se cumple la regla R-26 cuando una persona deja de aparecer en el archivo mensual.

## 1. La regla

Fuente: HU de SISBEN, R-26, y spec §13.

> State Calculation genera la sección `#sisben` solo para los PIN presentes en el archivo vigente.

Escenario de la HU (§5.6): un PIN está en el archivo 202512 y no está en el de 202601. El XPM de 202601 no debe tener la sección `#sisben` para ese PIN.

## 2. Por qué es un problema

El archivo mensual es una carga completa. Una persona que deja de venir **no genera ningún evento nuevo**, así que nada reemplaza su último `#sisben`.

- Synthesis conserva el valor del evento más reciente de cada campo (R-25). El evento viejo sigue siendo el más reciente.
- State Calculation solo descarta los eventos marcados como no visibles. No revisa si la persona está en el último archivo.
- Sin una acción adicional, el XPM de 202601 seguiría mostrando el `#sisben` de 202512 para esa persona. Eso contradice R-26.

Por eso el filtro debe actuar antes de State Calculation, o State Calculation necesita código propio.

**Restricción ya decidida:** State Calculation corre en JDK 17. No se pueden usar campos `CALCULATED` ni filtros `where` (dependen de Nashorn).

## 3. Opciones

### A. Borrado inferido (recomendada)

Es el mecanismo del motor para "carga completa que reemplaza todo". No usa JavaScript.

1. **Acceptance** (`inferDelete`): por cada persona que estaba en el periodo anterior y falta en el archivo actual, genera un evento "borrado".
2. **Curation:** conserva ese marcador sin cambios.
3. **Synthesis** (`shouldFilterDeletedEvents = true`): descarta el evento borrado y los anteriores de esa relación. La persona desaparece de la salida.
4. **State Calculation:** no cambia. La persona ya no llega, así que su PIN no tiene `#sisben`.

- Si la persona vuelve en un archivo posterior, su evento nuevo es más reciente que el borrado y vuelve a verse.
- La clave del borrado es `subscriberRelation = <tipo de documento>_<número de documento>`, la misma identidad que usa Pinning.
- **Riesgo (N3):** `contextualOverride` cambia qué datos llegan al cliente y requiere una decisión humana registrada. No se pudo ejecutar contra el motor real.
- **Por confirmar con plataforma:** que `inferDelete` ve el periodo anterior de SISBEN y que `lookBackPeriod = 1` basta si un mes falla y se reprocesa.

### B. "Infer Delete V2" con `voidIndicator` (no recomendada)

Synthesis marca los eventos anteriores a la última carga con `voidIndicator = true`. State Calculation **no lee** ese marcador. Para filtrarlo haría falta un `where` (descartado) o código propio. Además depende de Process Management y de datos que hoy están sin confirmar. No cierra la regla sin código nuevo.

### C. Filtrar fuera de Oxygen (Hydration o Data Provisioning)

El XPM de 202601 se genera con el `#sisben` viejo y la capa de consulta lo oculta si el PIN no está en el último corte. No cambia las Skills. El producto N4 sale de State Calculation con datos vencidos y la regla pasa a depender de otro equipo.

### D. Código propio en State Calculation (enricher)

Código Scala fuera del alcance de las Skills y de riesgo N4. Solo si A y C no son viables.

## 4. Qué se necesita del PO

1. ¿Qué opción se adopta: A, C o D? (B no cierra la regla.)
2. Si es A: aprobar `inferDelete` con `lookBackPeriod = 1` y predicado `subscriberRelation`, como decisión humana registrada, aceptando el riesgo N3.
3. Quién confirma, en un ambiente real, que la cadena produce el resultado del escenario §5.6.

## 5. Estado mientras no haya decisión

- Synthesis no activa `shouldFilterDeletedEvents`. Los parámetros relacionados quedan marcados `[A:R26]`.
- State Calculation no genera filtro de vigencia. El escenario "persona que ya no aparece" queda como caso pendiente.
- Hoy el comportamiento del XPM para personas ausentes **no está definido**.

## 6. Límites de este análisis

Se leyó el código fuente de Oxygen disponible en el workspace. Puede no coincidir con la versión de producción y no se ejecutó nada contra el motor.

Detalle técnico con referencias a archivos y líneas: `linea-base/decision-r26.md`.

## 7. Respuestas

### Num1. Respuesta

La información de 202601 agrega o modifica registros en el XPM; no quita información. Cada persona conserva el valor más reciente que haya llegado. Si una persona no viene en el archivo de 202601, se mantiene con lo cargado en 202512 hasta que un archivo posterior la modifique o un proceso QP la bloquee.

Las salidas que reporta el DNP sí llegan en la ingesta, pero como cambio de estado y no como ausencia del registro. Por ejemplo, `Estado = 10` (Excluido - Fallecido) o los estados de verificación (40 a 91) actualizan el registro de esa persona en el XPM.

La única forma de eliminar información ya cargada sería retirar el archivo 202512 de aceptación, para que al reejecutar curation stock ese archivo no se tenga en cuenta. Eso no hace parte de este requerimiento y no se ha solicitado.

### Num2. Corrección

El archivo mensual es un delta: no se repobla toda la información del SISBEN. Llegan solo registros nuevos o modificaciones de la base de datos del proveedor, incluidas las personas que cambian de estado (fallecido, en verificación, excluido de publicación).

### Num3. Respuesta

Como mencionamos en la sesión, las eliminaciones y modificaciones fuera de la ingesta se hacen con un proceso llamado QP. Por lo general es una ingesta adicional que hace eliminaciones lógicas, conocidas como bloqueos. Todo bloqueo va acompañado de una razón de bloqueo y puede ser de dos tipos:

- **Permanente:** no se puede desbloquear.
- **Temporal:** se puede desbloquear con el mismo proceso QP.

QP es una ingesta distinta y no está en el alcance de este requerimiento.

### Num4. Respuesta

Ninguna. Esto correspondería a un QP, que aún no se ha solicitado.
