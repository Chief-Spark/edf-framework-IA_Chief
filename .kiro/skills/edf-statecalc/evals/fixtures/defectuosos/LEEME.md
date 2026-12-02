# Fixtures defectuosos - SINTETICOS
SINTETICO: cada carpeta contiene artefactos con UN defecto deliberado (15 carpetas, 01 a 15), para comprobar que `verificar-artefacto.ps1` los rechaza con el motivo correcto. NO son salidas reales del skill. Ningun dato representa personas o reglas de negocio reales.
El mapa carpeta -> defecto -> codigo de verificacion esperado esta en `Diseño/casos-prueba-skill-statecalc.md` (seccion "Validacion del arnes") y se ejecuta de forma automatica con `evals/probar-arnes.ps1`.

## Fixtures 16 a 19 (1.9.16, HF-88): verificador Python

Adaptados de la rama paralela del usuario (solo JSON, sin PowerShell). Los comprueba `tests/test_verificar_artefactos_etapa.py`
con `tools/verificar-artefactos-etapa.py statecalc` (salida 1 y el motivo indicado). Los fixtures 01 a 15 siguen siendo
del arnés PowerShell (pendiente de actualizar a HF-88: varios traen CALCULATED, que ahora es hallazgo).

| Carpeta | Defecto | Motivo esperado |
|---|---|---|
| `16-calculated-nashorn` | Un renombre hecho con CALCULATED (`return field.fechaDigitacion`) | `es CALCULATED` (Nashorn no existe en JDK 17) |
| `17-where-cualquiera` | Un `where` que filtra por fuente (`field.dataSource`); generaliza el 21 de la rama paralela: cualquier `where` es hallazgo sin `ambiente.soporta_where` en el insumo (HF-155); con él, este `where` tampoco tiene la forma admitida | `trae` + `where` |
| `18-calculated-lee-campo-sin-origen` | CALCULATED que lee una clave curada sin DERIVED de origen | `es CALCULATED` y `no es un campo del registro Foundation` |
| `19-select-alias-no-declarado` | La sección cita un nombre de salida que no es campo ni alias | `no existe en fields[] de Foundation` |

Descartado `14-alias-y-datatype-incorrectos` de la rama paralela: su defecto solo se ve contra `esperado-sisben.json` del perfil PowerShell EVAL-SC-04.
