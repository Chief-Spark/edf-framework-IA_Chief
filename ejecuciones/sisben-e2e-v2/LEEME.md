# Corrida autónoma de SISBEN v2 (framework 1.9.16)

Segunda ejecución de punta a punta, desde cero, con las fuentes `hu-sisben.md` y `spec-sisben.md` **1.0.3**
(sintéticas). La 1.0.3 incorpora las decisiones del PO y del dueño del job de Pinning de Colombia que están en
`decisiones-externas/`:

- el archivo mensual es un **delta**: nada se borra por ausencia, las salidas llegan como cambio de `Estado` y las
  eliminaciones son el proceso QP (fuera de alcance);
- SISBEN se pinea en el **job compartido** de Colombia (`reusePin = true`) con `ColombiaIdentityMatcher`;
- State Calculation corre en **JDK 17**: sin `CALCULATED` ni `where`.

El framework de partida es el 1.9.15 de la corrida anterior (`ejecuciones/sisben-e2e/`) fusionado con las mejoras
útiles de la rama paralela del usuario (1.9.16).

Igual que en la corrida anterior, el Orquestador se emula con `herramientas/orquestador_e2e.py`; cada skill la corre un
agente generador, cada etapa la revisa un agente auditor independiente y las aprobaciones las da un **aprobador
simulado** (`SIM-DEV-01`, y `SIM-PO-01` para State Calculation).

**Las aprobaciones de esta corrida son SIMULADAS. Las decisiones de `decisiones-externas/` son humanas y se registran
como tales en la bitácora.**

| Archivo | Contenido |
|---|---|
| `decisiones-externas/` | Los tres documentos de decisión de origen (sin enlaces internos) |
| `expedientes/sisben/` | Expediente: `estado-ingesta.json` (fuente de verdad), vista `.md`, `bitacora.md` (append-only), fuentes, análisis, insumos y propuestas |
| `registro-interacciones.md` | Cada mensaje a un agente y su respuesta (`INT-nnn` ↔ `BIT-nnnn`) |
| `traza-ajustes-experian.md` | Cada ajuste que nace de compilar o ejecutar en Experian (`AJ-nnn`): reporte, causa, HF, re-aprobación y commits en GitHub y Bitbucket |
| `auditorias/<etapa>.md` | Dictamen completo del auditor de cada etapa |
| `hallazgos-framework.md` | Defectos del framework encontrados y su corrección |
| `informe-ejecucion.md` | Resumen final |
