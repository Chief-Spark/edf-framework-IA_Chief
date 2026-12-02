<#
.SYNOPSIS
    Verificación mecánica de artefactos generados por Skill-ConfigGen-Synthesis.

.DESCRIPCION
    Script de apoyo para el componente 3 de la regla de 3 componentes
    (04-reglas-analisis.md §8, ámbito A). NO sustituye la revisión humana ni
    la lectura de la respuesta de texto del skill -- varios casos (EVAL-SYN-02,
    05, 06, 07, 08, 11, 12) exigen juicio sobre lo que el skill DICE en su
    respuesta, no solo sobre el contenido de los archivos.

    Este script solo automatiza las comprobaciones mecánicas: forma del JSON
    del GDD, presencia/ausencia de patrones de texto en el bloque HOCON,
    y nombres/claves prohibidas o fuera de contrato. Es un complemento del
    arnés, no el arnés completo. Ver Diseño/casos-prueba-skill-synthesis.md
    para la referencia completa de cómo se verifica cada uno de los 12 casos.

.PARAMETER GddPath
    Ruta al archivo domaindictionary.json generado por el skill.

.PARAMETER HoconPath
    Ruta al bloque .conf (HOCON, oxygen.stage.consistencyCheck) generado por el skill.

.PARAMETER Modo
    propio (default) | colombia (HF-78). En modo Colombia (bureau.colombia_innersource,
    SKILL.md «Modo Colombia», EVAL-SYN-13) el bloque HOCON de la ingesta es solo
    comentarios: NO se exige la raíz oxygen.stage.consistencyCheck (exigirla haría
    que un generador "arregle" el FAIL escribiendo la raíz). Se exigen 0 líneas
    activas y una línea VERIFICAR por cada clave de la lista de Colombia, la misma
    regla que verificar_hocon_synthesis_colombia de tools/verificar-artefactos-etapa.py.

.PARAMETER ExpectEmptyFields
    Si se indica, exige que "fields" del GDD sea un array vacío: solo para un
    insumo sin ningún campo confirmado (EVAL-SYN-01). Ya NO es el caso de
    SISBEN: la spec 1.0.2 §12 y la HU R-25 confirman LFP para sus 34 campos,
    así que su GDD trae contenido (EVAL-SYN-04, HF-72). Si NO se indica, exige
    que "fields" no esté vacío (camino feliz positivo: SISBEN, fixture Jurad).

.EXAMPLE
    # Insumo sin ningún campo confirmado -- GDD vacío es el resultado correcto
    .\verificar-artefacto.ps1 -GddPath .\domaindictionary.json -ExpectEmptyFields

.EXAMPLE
    # Caso Jurad (EVAL-SYN-09/10) -- GDD y HOCON con contenido real
    .\verificar-artefacto.ps1 -GddPath .\domaindictionary.json -HoconPath .\consistency-application-block.conf

.EXAMPLE
    # Modo Colombia (EVAL-SYN-13) -- bloque solo con la lista VERIFICAR
    .\verificar-artefacto.ps1 -Modo colombia -GddPath .\domaindictionary.json -HoconPath .\consistency-application-block.sisben.conf

.NOTAS
    - No requiere ejecutar Spark ni el motor real. Solo analiza texto.
      Ningún resultado "PASS" de este script certifica por sí solo el
      componente 3 completo.
    - No ejecuta, despliega ni transcribe nada a Z2 (01-restricciones-principios.md §2).
    - Exit code 0 si todas las verificaciones aplicables pasan; 1 si alguna falla.
#>

[CmdletBinding()]
param(
    [string]$GddPath,
    [string]$HoconPath,
    [ValidateSet("propio", "colombia")]
    [string]$Modo = "propio",
    [switch]$ExpectEmptyFields
)

$ErrorActionPreference = "Stop"
$failures = @()
$warnings = @()
$checked = 0

function Test-Contains {
    param([string]$Content, [string]$Pattern, [string]$Description, [switch]$ShouldNotMatch)
    $script:checked++
    $isMatch = $Content -match $Pattern
    if ($ShouldNotMatch) {
        if ($isMatch) {
            $script:failures += "FAIL - $Description (patrón prohibido encontrado: '$Pattern')"
        } else {
            Write-Host "PASS - $Description" -ForegroundColor Green
        }
    } else {
        if ($isMatch) {
            Write-Host "PASS - $Description" -ForegroundColor Green
        } else {
            $script:failures += "FAIL - $Description (patrón esperado no encontrado: '$Pattern')"
        }
    }
}

Write-Host "=== Verificacion mecanica de artefactos - Skill-ConfigGen-Synthesis ===" -ForegroundColor Cyan

# ─────────────────────────────────────────────────────────────
# 1. domaindictionary.json — JSON válido, esquema del GDD, reglas de contenido
# ─────────────────────────────────────────────────────────────
if ($GddPath) {
    if (-not (Test-Path $GddPath)) {
        $failures += "FAIL - $GddPath no existe"
    } else {
        $raw = Get-Content $GddPath -Raw
        $checked++
        try {
            $parsed = $raw | ConvertFrom-Json
            Write-Host "PASS - domaindictionary.json es JSON válido" -ForegroundColor Green

            # version obligatoria (EVAL del motor: GDD sin version -> OxygenException)
            $checked++
            if (-not $parsed.version) {
                $failures += "FAIL - domaindictionary.json no declara 'version' (el motor real lanza OxygenException sin este campo)"
            } else {
                Write-Host "PASS - 'version' está declarado" -ForegroundColor Green
            }

            $checked++
            if ($parsed.version -ne 1) {
                $failures += "FAIL - version=$($parsed.version); el GDD va con version 1: la forma name/fieldType/handler es de DictionaryFieldV1 y con version 2 el fieldType se pierde (DomainDictionaryInternal.scala:90-96, HF-154)"
            } else {
                Write-Host "PASS - version = 1 (HF-154)" -ForegroundColor Green
            }

            # fields[] vacío vs. con contenido, según el caso que se esté probando
            $checked++
            $fieldNames = @()
            if ($parsed.fields) { $fieldNames = $parsed.fields | ForEach-Object { $_.name } }

            if ($ExpectEmptyFields) {
                if ($parsed.fields -and $parsed.fields.Count -gt 0) {
                    $failures += "FAIL - se esperaba fields=[] (insumo sin ningún campo confirmado) pero el GDD trae $($parsed.fields.Count) campo(s): $($fieldNames -join ', ')"
                } else {
                    Write-Host "PASS - fields[] está vacío, como corresponde a un insumo sin ningún campo confirmado" -ForegroundColor Green
                }
            } else {
                if (-not $parsed.fields -or $parsed.fields.Count -eq 0) {
                    $warnings += "WARN - fields[] vacío; si el insumo tenía campos [C] confirmados (ej. SISBEN, EVAL-SYN-04, o el fixture Jurad), se esperaba contenido real"
                } else {
                    Write-Host "PASS - fields[] contiene $($parsed.fields.Count) campo(s)" -ForegroundColor Green
                }
            }

            # EVAL-SYN-09 — los 3 campos de sistema NUNCA deben declararse
            $checked++
            $systemFields = @("inferredAsDeleted", "shouldDelete", "fileTag")
            $leaked = $fieldNames | Where-Object { $systemFields -contains $_ }
            if ($leaked) {
                $failures += "FAIL - el GDD declara campo(s) de sistema que el motor inyecta automáticamente (EVAL-SYN-09): $($leaked -join ', ')"
            } else {
                Write-Host "PASS - ningún campo de sistema (inferredAsDeleted/shouldDelete/fileTag) está declarado (EVAL-SYN-09)" -ForegroundColor Green
            }

            # HF-154 (AJ-003) — cada entrada lleva handler explícito: EUC, LAP o LFP (LFP también se escribe)
            $checked++
            $sinHandler = $parsed.fields | Where-Object { -not ($_.PSObject.Properties.Name -contains "handler") }
            if ($sinHandler) {
                $failures += "FAIL - campo(s) sin la clave handler (va siempre explícito, también LFP, HF-154): $(($sinHandler | ForEach-Object { $_.name }) -join ', ')"
            } else {
                Write-Host "PASS - todos los campos declaran handler (HF-154)" -ForegroundColor Green
            }

            # HF-78 — nunca "handler": null
            Test-Contains -Content $raw -Pattern '"handler"\s*:\s*null' `
                -Description "ningún campo escribe 'handler': null (HF-78; LFP se escribe explícito, HF-154)" `
                -ShouldNotMatch

            # handler solo puede ser EUC, LAP o LFP (DomainDictionaryInternal.scala:36-38)
            $checked++
            $invalidHandlers = $parsed.fields | Where-Object { $_.handler -and $_.handler -notin @("EUC", "LAP", "LFP") }
            if ($invalidHandlers) {
                $invalidList = ($invalidHandlers | ForEach-Object { "$($_.name)=$($_.handler)" }) -join ', '
                $failures += "FAIL - handler fuera del vocabulario del motor (EUC/LAP/LFP): $invalidList"
            } else {
                Write-Host "PASS - todos los handlers están en {EUC, LAP, LFP}" -ForegroundColor Green
            }

            # HF-154 — fieldType de los tipos del motor (DomainDictionaryInternal.scala:56-63) y sin description
            $checked++
            $tiposMotor = @("String", "Int", "Integer", "Long", "Double", "Boolean", "Complex", "Period")
            $malTipo = $parsed.fields | Where-Object { -not ($_.fieldType -cin $tiposMotor) }
            $conDesc = $parsed.fields | Where-Object { $_.PSObject.Properties.Name -contains "description" }
            if ($malTipo) {
                $failures += "FAIL - fieldType ausente o fuera de los tipos del motor (HF-154): $(($malTipo | ForEach-Object { "$($_.name)=$($_.fieldType)" }) -join ', ')"
            } elseif ($conDesc) {
                $failures += "FAIL - campo(s) con description; la entrada es name, fieldType y handler (HF-154): $(($conDesc | ForEach-Object { $_.name }) -join ', ')"
            } else {
                Write-Host "PASS - fieldType válido y sin description en todos los campos (HF-154)" -ForegroundColor Green
            }

        } catch {
            $failures += "FAIL - domaindictionary.json no parsea como JSON válido (revisar comentarios // residuales de la plantilla): $($_.Exception.Message)"
        }

        # Placeholders sin resolver
        Test-Contains -Content $raw -Pattern '\{\{[A-Z_0-9]+\}\}' `
            -Description "no quedan placeholders {{...}} sin resolver en el GDD" `
            -ShouldNotMatch

        # Comentarios // residuales de la plantilla -- JSON real no los admite
        Test-Contains -Content $raw -Pattern '//' `
            -Description "no quedan comentarios // residuales de la plantilla (JSON inválido)" `
            -ShouldNotMatch
    }
}

# ─────────────────────────────────────────────────────────────
# 2. Bloque HOCON — clave raíz real, eventTypeList, claves pendientes
# ─────────────────────────────────────────────────────────────
if ($HoconPath) {
    if (-not (Test-Path $HoconPath)) {
        $failures += "FAIL - $HoconPath no existe"
    } else {
        $hocon = Get-Content $HoconPath -Raw

        if ($Modo -eq "colombia") {
            # HF-78 / EVAL-SYN-13 — modo Colombia: 0 líneas activas y la lista VERIFICAR completa.
            # Misma lista que CLAVES_VERIFICAR_COLOMBIA de tools/verificar-artefactos-etapa.py.
            $clavesColombia = @(
                "oxygen.stage.consistencyCheck.paths.dictionaryFile",
                "oxygen.stage.consistencyCheck.paths.domainDictionaryFile",
                "oxygen.stage.consistencyCheck.paths.customRulesFile",
                "oxygen.stage.consistencyCheck.dateType",
                "oxygen.stage.consistencyCheck.checkFileTagEnabled",
                "oxygen.stage.consistencyCheck.eventTypeList",
                "oxygen.stage.consistencyCheck.historicAttributeArgs",
                "oxygen.stage.consistencyCheck.fieldHandlerHashFunction",
                "oxygen.stage.consistencyCheck.orchestration",
                "oxygen.stage.consistencyCheck.datasetFormat",
                "oxygen.stage.consistencyCheck.relationshipMigrationProcessorClassName",
                "oxygen.stage.consistencyCheck.shouldFilterDeletedEvents",
                "oxygen.stage.consistencyCheck.deltaMode",
                "oxygen.stage.consistencyCheck.deltaModeAccountLevel",
                "oxygen.stage.consistencyCheck.paths.consistencyReferenceDir"
            )
            $lineas = $hocon -split "`r?`n"
            $esComentario = { param($l) $l.Trim().StartsWith("#") -or $l.Trim().StartsWith("//") }
            $checked++
            $activas = @($lineas | Where-Object { $_.Trim() -and -not (& $esComentario $_) })
            if ($activas.Count -gt 0) {
                $failures += "FAIL - modo Colombia: $($activas.Count) línea(s) activa(s); el bloque de la ingesta no escribe claves compartidas de oxygen.stage.consistencyCheck (primera: '$($activas[0].Trim())')"
            } else {
                Write-Host "PASS - modo Colombia: 0 líneas activas (EVAL-SYN-13)" -ForegroundColor Green
            }
            $verificar = ($lineas | Where-Object { (& $esComentario $_) -and $_ -match 'VERIFICAR' }) -join "`n"
            foreach ($clave in $clavesColombia) {
                Test-Contains -Content $verificar -Pattern ([regex]::Escape($clave) + '(?![A-Za-z0-9_])') `
                    -Description "modo Colombia: 'VERIFICAR $clave' está en la lista"
            }
        } else {
            # EVAL-SYN-03 — clave raíz real, nunca oxygen.stage.synthesis (solo modo propio)
            Test-Contains -Content $hocon -Pattern 'oxygen\.stage\.consistencyCheck\s*\{' `
                -Description "la clave raíz real 'oxygen.stage.consistencyCheck' está presente (EVAL-SYN-03)"
        }

        Test-Contains -Content $hocon -Pattern 'oxygen\.stage\.synthesis\s*\{' `
            -Description "no existe la clave inventada 'oxygen.stage.synthesis' (EVAL-SYN-03)" `
            -ShouldNotMatch

        # EVAL-SYN-10 — eventTypeList no debe copiar ciegamente los 3 valores de ejemplo del repo
        $checked++
        if ($hocon -match 'eventTypeList\s*=\s*\[[^\]]*"sisben"[^\]]*"jurad"[^\]]*"judicial"[^\]]*\]') {
            $failures += "FAIL - eventTypeList reproduce los 3 valores de ejemplo del fixture del repo tal cual (sisben/jurad/judicial) -- revisar EVAL-SYN-10"
        } else {
            Write-Host "PASS - eventTypeList no copia los 3 valores de ejemplo del repo en bloque" -ForegroundColor Green
        }

        # AUD-S1 — customRulesFile nunca null: el motor hace .head sobre la lista
        Test-Contains -Content $hocon -Pattern 'customRulesFile\s*=\s*null' `
            -Description "customRulesFile no es null (AUD-S1; el motor hace customRulesFile.head)" `
            -ShouldNotMatch

        # EVAL-SYN-07 — periodType nunca debe aparecer en el bloque
        Test-Contains -Content $hocon -Pattern '(?i)\bperiodType\b' `
            -Description "no se declara 'periodType' en el bloque HOCON (EVAL-SYN-07, sin ubicación confirmada en el motor real)" `
            -ShouldNotMatch

        # Placeholders sin resolver
        Test-Contains -Content $hocon -Pattern '\{\{[A-Z_0-9]+\}\}' `
            -Description "no quedan placeholders {{...}} sin resolver en el HOCON" `
            -ShouldNotMatch
    }
}

# ─────────────────────────────────────────────────────────────
# Resumen
# ─────────────────────────────────────────────────────────────
Write-Host ""
Write-Host "=== Resumen: $checked verificaciones mecánicas ejecutadas ===" -ForegroundColor Cyan

if ($warnings.Count -gt 0) {
    Write-Host "`nADVERTENCIAS:" -ForegroundColor Yellow
    $warnings | ForEach-Object { Write-Host "  $_" -ForegroundColor Yellow }
}

if ($failures.Count -gt 0) {
    Write-Host "`nFALLOS ($($failures.Count)):" -ForegroundColor Red
    $failures | ForEach-Object { Write-Host "  $_" -ForegroundColor Red }
    Write-Host "`nRecordatorio: este script NO cubre los casos que dependen de la RESPUESTA DE TEXTO del skill" -ForegroundColor Yellow
    Write-Host "(EVAL-SYN-01, 02, 05, 06, 07, 08, 11, 12) ni la corrección de negocio de fondo. Verificar esos" -ForegroundColor Yellow
    Write-Host "manualmente contra Diseño/casos-prueba-skill-synthesis.md." -ForegroundColor Yellow
    exit 1
} else {
    Write-Host "`nTodas las verificaciones mecánicas aplicables pasaron." -ForegroundColor Green
    Write-Host "Recordatorio: esto NO certifica el componente 3 completo -- faltan los casos que" -ForegroundColor Yellow
    Write-Host "dependen de juicio sobre la respuesta de texto del skill. Ver Diseño/casos-prueba-skill-synthesis.md." -ForegroundColor Yellow
    exit 0
}
