# Hallazgos del framework durante la corrida v2

Defectos del framework (skills, herramientas, plantillas) encontrados durante la corrida. Regla acordada: se registran,
se corrigen con su prueba de regresión (commit aparte en esta rama) y la corrida sigue. La numeración continúa la de la
corrida anterior (HF-01..HF-83 en `ejecuciones/sisben-e2e/hallazgos-framework.md`).

| ID | Etapa | Hallazgo | Evidencia | Corrección | Commit |
|---|---|---|---|---|---|

## Herramienta de la corrida (HC)

| ID | Hallazgo | Corrección |
|---|---|---|
| HC-06 | La herramienta de la corrida anterior fijaba la spec 1.0.2, `reuse_pin = false` y la versión 1.9.0 en la cabecera de la bitácora | Copia para v2: spec 1.0.3, `reuse_pin = true` (job compartido), versión leída de `VERSION`, nota de decisiones humanas en la vista |
