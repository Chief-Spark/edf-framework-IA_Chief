# Contexto de la ingesta — {{Ingesta}}

<!-- Compuerta de entrada. La HU y la spec de Confluence son obligatorias. Si falta alguna, el análisis no arranca: se dice cuál falta y se detiene. La fila "Fuentes" registra las dos con su ruta; si falta una, no se llena esta plantilla. -->

| Campo | Valor |
|---|---|
| Ingesta (`id` del expediente) | `{{ingesta-id}}` |
| Versión | 1.0.0 |
| Fecha | {{AAAA-MM-DD}} |
| Fuentes | {{HU y spec de Confluence (obligatorias), con ruta; layout y archivo de muestra sintético (opcionales)}} |
| Skill | `edf-analisis` (modo etapa 0, tipo T1) |

## 1. Identidad de la fuente

| Atributo | Valor | Estado | Fuente |
|---|---|---|---|
| Entidad que entrega | | | |
| ¿Fuente oficial? (`si` / `no` / `mixto` / `indeterminado`) — opcional, informativo | | | |
| Posición en la jerarquía de best data para PIN — opcional, informativo | | | |
| Business Light Code (batch / oficial / high frequency) | | | |
| ¿Ingesta nueva? → `reusePIN` | | | |
| Periodicidad y volumen | | | |
| Tipo de carga (`completa` = cada archivo reemplaza lo anterior · `delta` = solo nuevos o modificados) — obligatorio (HF-89) | | | |
| Cómo llegan las salidas (por ausencia del registro · por cambio de estado · por QP, otra ingesta) — obligatorio (HF-89) | | | |

## 2. Contrato del archivo (las seis dimensiones de `04` §4.2)

| Dimensión | Valor | Estado | Fuente |
|---|---|---|---|
| Patrón de nombre | | | |
| Delimitador | | | |
| Encoding | | | |
| Encabezado / pie | | | |
| Tipo de evento | | | |
| Número de columnas | | | |

## 3. Reglas de negocio extraídas

| # | Regla | Etapa donde aplica | Estado | Fuente |
|---|---|---|---|---|

## 4. Contradicciones entre fuentes (no se resuelven aquí)

| # | Fuente A dice | Fuente B dice | Pregunta abierta |
|---|---|---|---|

## 5. Supuestos

Formato de `04-reglas-analisis.md` §6 (HF-97): ID `SUP-<tipo>-<NNN>`, una columna por campo obligatorio. Un supuesto con
consecuencia irreversible no habilita generación: se escala antes.

| ID (`SUP-<tipo>-<NNN>`) | Supuesto | Por qué se asume (y qué evidencia falta) | Dueño | Fecha límite | Consecuencia si es falso (¿reversible?) | Artefactos que dependen de él |
|---|---|---|---|---|---|---|

## 6. Preguntas abiertas

| ID | Pregunta | Etapa afectada | Bloqueante | Origen |
|---|---|---|:-:|---|

## 7. Riesgos

Mismos datos que `riesgos[]` del expediente (HF-97): nivel (`bajo` / `medio` / `alto` / `critico`) y `etapa_afectada`
(identificador de `00-framework-edf.md` §2), más el marcador y la cita de cada afirmación (`05` §3, §6).

| ID (`RG-NNN`) | Riesgo | Nivel | Etapa afectada | Impacto | Mitigación | Estado | Fuente |
|---|---|---|---|---|---|---|---|

## Checklist de cierre (`04` §4.3)

- [ ] Insumos obligatorios presentes y leídos (la HU y la spec de Confluence; si falta alguna, el análisis no arranca).
- [ ] Todos los campos mapeados con las nueve dimensiones (`mapeo-campos.md`).
- [ ] Contrato del archivo completo (seis dimensiones).
- [ ] Reglas de negocio extraídas y trazadas.
- [ ] Dependencias listadas con dueño (`dependencias.md`).
- [ ] Toda afirmación con marcador de estado y cita.
- [ ] Ambigüedades registradas como preguntas abiertas con ID.
- [ ] Supuestos con dueño y consecuencia.
- [ ] Contradicciones explicitadas, no resueltas.
- [ ] Clasificación público/PII campo a campo completa.
- [ ] Solo fixtures sintéticos.
- [ ] Plan de ruta propuesto (`plan-de-ruta.md`).
- [ ] Riesgos con impacto y mitigación.
