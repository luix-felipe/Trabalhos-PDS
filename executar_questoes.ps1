$ErrorActionPreference = "Stop"

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$mplConfig = Join-Path $PSScriptRoot ".matplotlib"

if (-not (Test-Path -LiteralPath $python)) {
    throw "Ambiente .venv nao encontrado. Crie a venv e instale numpy, scipy e matplotlib antes de executar."
}

New-Item -ItemType Directory -Force -Path $mplConfig | Out-Null
$env:MPLCONFIGDIR = $mplConfig
$env:MPLBACKEND = "Agg"

function Get-QuestionDir([string] $number) {
    $dir = Get-ChildItem -LiteralPath $PSScriptRoot -Directory |
        Where-Object { $_.Name -like "Quest* $number" } |
        Select-Object -First 1

    if (-not $dir) {
        throw "Pasta da questao $number nao encontrada."
    }

    return $dir.FullName
}

$q1 = Get-QuestionDir "1"
$q2 = Get-QuestionDir "2"
$q3 = Get-QuestionDir "3"

& $python (Join-Path $q1 "analise_fft.py") --sem-plot
& $python (Join-Path $q1 "fir_filter.py")

& $python (Join-Path $q2 "analise_fft.py") --sem-plot
& $python (Join-Path $q2 "iir_butterworth.py")

& $python (Join-Path $q3 "analise_fft.py") --sem-plot
& $python (Join-Path $q3 "notch_filter.py")
