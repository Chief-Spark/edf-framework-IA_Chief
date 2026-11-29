# Prompt 03 — Registrar una aprobación

**Reproducible:** misma decisión + mismo expediente → misma aprobación registrada.

## Invocación

```
Orquestador: apruebo la transición <N> → <N+1>.
Actor: Desarrollador / <identificador corporativo>
Justificación: <texto>   # obligatoria si el riesgo es alto o critico
```

Variante para el **insumo** de una etapa (`tipo: artefacto`, no habilita transición):
```
Orquestador: apruebo el insumo de <etapa> (<ART-nnn>).
Actor: Desarrollador / <identificador corporativo>
Justificación: <texto>   # obligatoria si el riesgo es alto o critico
```
Para el insumo: verificar que el artefacto esté `propuesto` o `prevalidado` (prompt 08), escribir `APR-nnn` con `tipo: artefacto`, poner ese artefacto en `aprobado` con su `hash`, apendizar bitácora y regenerar la vista. **No** cambia `transicion_habilitada` ni `etapa_actual`.

**Re-aprobación de un insumo ya aprobado** con la transición hacia su etapa habilitada (`references/03`): por defecto aplica §3c (insumo a `propuesto`, transición suspendida, nueva aprobación de la transición después). Solo si el aprobador de la etapa decide que el cambio es **no sustantivo** (§3d-bis, criterios (a)-(d)) y el insumo **no** es `critico`, el insumo sigue `aprobado` durante la revisión y la aprobación se registra sin tocar transiciones ni etapas, con:
- `condiciones` que incluya el marcador literal `revisión no sustantiva (§3d-bis)`;
- si un marcador nuevo califica solo la evidencia citada, `justificacion` nombra la aprobación vigente que ya fijó ese estado (`references/03` §3d-bis (c), HF-83);
- `justificacion` con la evidencia de la re-auditoría por diferencia citando (a), (b), (c) y (d);
- el mismo `riesgo` que la primera aprobación del insumo, y una aprobación `tipo: artefacto` por cada artefacto regenerado;
- evento `correccion` en la bitácora que cite la aprobación anterior.
Sin el marcador (o con él en un insumo crítico), `validar-expediente.py` lo marca con la regla 7g.


**Etapa con varias dependencias (HF-140, regla 7a del validador):** si la etapa N+1 depende de dos o más etapas (p. ej. `pinning` ← `curation_flow` y `curation_stock`), la habilitación necesita **una aprobación `tipo: transicion` por arista**, una desde cada etapa previa (`desde_etapa`: cada una; `hacia_etapa`: N+1), aunque sea una sola decisión del aprobador. Cada etapa previa lleva en `ref_aprobacion` su propia aprobación (regla 7a: la aprobación que habilita la transición sale de esa etapa). La decisión se registra una vez en la bitácora y las aprobaciones se citan entre sí en `justificacion` (precedente: APR-027 y APR-028 de la corrida SISBEN v2). `transicion_habilitada` es por etapa; la arista la dice `hacia_etapa` (HF-124).

## Qué debe hacer el Orquestador (transición)

1. **Verificar que exista una propuesta** en estado `pendiente_aprobacion` para esa transición. Si no existe → no registrar nada y remitir al prompt 02.
2. **Validar la aprobación** antes de escribirla:
   - `actor.rol` y `actor.identificador` presentes y **sin PII** (no nombre completo, no correo) — GR-6.
   - Si `riesgo = alto` o `critico` → `justificacion` obligatoria, mínimo 10 caracteres. **Sin ella, no se registra y la transición sigue bloqueada.**
   - Si `riesgo = critico` (N4, siempre en `state_calculation`) → `actor.rol` debe ser `PO` o `Aprobador designado`. Un Desarrollador no puede registrar esa aprobación.
   - Si `riesgo = alto` (N3) → basta la aprobación del Desarrollador con su justificación (steering `06` §3). Si el Desarrollador pide el visado del dueño del patrón, se registra como una segunda aprobación con `actor.rol: Dueno del patron`.
   - **Evidencia diferida** (`references/03` §3b): si el Desarrollador aprueba una etapa en `pendiente_evidencia` con riesgo `alto` y una justificación que diga "evidencia diferida", registrar la aprobación (`tipo: contexto`), pasar la etapa a `aprobada` con la evidencia en `null` y abrir el riesgo "evidencia diferida de <etapa>". En la transición posterior, la condición 5 se da por cumplida.
   - **Preguntas que bloquean la aprobación** (`references/03` §3f, HF-106): antes de registrar una aprobación `tipo: contexto` de una etapa (o de pasarla a `aprobada`), revisar `preguntas_abiertas[]`. Si hay alguna con `bloqueante: true`, `bloquea: aprobacion`, `etapa_afectada` = esa etapa (o sin etapa) y estado `abierta` o `en_consulta`, **no se registra** la aprobación: se responde con la lista de esas preguntas. La transición ya habilitada hacia la etapa **no** se suspende por ellas. Sin el campo `bloquea`, la pregunta vale `entrada` (condición 4).
   - Si `decision = condicional` → `condiciones[]` con al menos un elemento, y **no** se habilita la transición.
3. **Escribir** la aprobación en `aprobaciones[]` con `id` `APR-nnn` nuevo (nunca reusado), `tipo`, `desde_etapa`, `hacia_etapa`, `artefactos`, `decision`, `riesgo`, `nivel_friccion`, `resultado` y `ref_bitacora`.
4. **Actualizar la etapa N**: `estado: aprobada`, `cerrada_en`, `ref_aprobacion`, artefactos obligatorios a `aprobado` con su `hash`.
5. **Volver a correr el checklist** de bloqueo. Solo si pasa, poner `transicion_habilitada: true` y la etapa N+1 en `en_progreso`, y mover `etapa_actual`.
6. **Alimentar el feedback loop** (G4-RF-08): si el artefacto aprobado es un patrón reutilizable, agregarlo a `patrones_conocidos[]` para que una variación futura pueda clasificarse como riesgo bajo.
7. **Apendizar** `BIT-nnnn` tipo `aprobacion` con los 5 campos de R4.2.
8. **Regenerar** `estado-ingesta.md` y revalidar el JSON contra el esquema.

## Invariante
La aprobación es **append-only**: una aprobación registrada nunca se edita ni se borra. Un cambio de criterio es una **nueva** entrada (`tipo: correccion` en bitácora) que referencia la anterior.

## Salida esperada

```
✅ APR-00n registrada (BIT-00nn)
   <N> → <N+1> · decisión: aprobada · riesgo: <v> · fricción: <v>
   Actor: Desarrollador · `<id>`
   Justificación: <texto o "no requerida (riesgo <v>)">

Transición habilitada: SÍ
Etapa actual: <N+1> (en_progreso)
Artefactos obligatorios pendientes: <lista>
Patrón registrado: <PAT-nnn o "ninguno">

**Siguiente paso:** <uno solo>
```
