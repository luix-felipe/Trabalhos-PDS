$ErrorActionPreference = "Stop"

$python = Join-Path $PSScriptRoot ".venv\Scripts\python.exe"
$mplConfig = Join-Path $PSScriptRoot ".matplotlib"

if (-not (Test-Path -LiteralPath $python)) {
    throw "Ambiente .venv nao encontrado. Crie a venv e instale numpy, scipy e matplotlib antes de executar."
}

New-Item -ItemType Directory -Force -Path $mplConfig | Out-Null
$env:MPLCONFIGDIR = $mplConfig

& $python (Join-Path $PSScriptRoot "Questão 1\fir_filter.py")
& $python (Join-Path $PSScriptRoot "Questão 2\iir_butterworth.py")
& $python (Join-Path $PSScriptRoot "Questão 3\notch_filter.py")
