# Registro de interacciones de la corrida autónoma

Cada mensaje enviado a un agente (analista, generador, auditor, aprobador simulado), con lo que se le pidió, lo que respondió y la decisión que se tomó. `INT-nnn` se enlaza con el evento `BIT-nnnn` del expediente.

## INT-001 · Analista (edf-analisis) · `analisis`

- **Cuándo:** 2026-11-29T12:04:37-05:00
- **Pedido:** Modo 1 (4 documentos de etapa 0, con las preguntas obligatorias de 1.9.16: delta/salidas, prioridad 2 por nombre, JDK 17) y Modo 2 (source-spec-validation.yaml) desde hu-sisben.md y spec-sisben.md 1.0.3.
- **Respuesta:** 4 documentos en analisis/ (22 campos + 10 del proceso), insumo = Anexo A byte a byte; --solo-verificar OK (22 campos, 29 códigos); prevalidación coincide con spec §15; preguntas obligatorias 1.9.16: delta [C], prioridad 2 ya no existe en 1.0.3, JDK 17 [C] con consecuencias abiertas. Propone PA-004..PA-010 (6 bloqueantes, ninguna de analisis/validation) y RG-003..RG-008; reporta 7 posibles defectos del framework.
- **Decisión:** Registrar ART-001..004 y ART-010 prevalidados, PA-004..PA-010 y RG-003..RG-008 (BIT-0010..BIT-0022); defectos como HF-93..HF-99 para el auditor; pasar a auditoría.
- **Bitácora:** —

## INT-002 · Auditor independiente (etapa 0 e insumo de Validation) · `analisis`

- **Cuándo:** 2026-11-29T12:19:08-05:00
- **Pedido:** Auditar ART-001..004 y ART-010 contra HU/spec 1.0.3, edf-analisis 1.9.16, steering y la muestra; validar PA-004..PA-010, RG-003..RG-008 y los defectos HF-93..HF-99.
- **Respuesta:** (pendiente)
- **Decisión:** (pendiente)
- **Bitácora:** —
