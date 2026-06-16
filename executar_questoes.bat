@echo off
setlocal

set "ROOT=%~dp0"
set "PY=%ROOT%.venv\Scripts\python.exe"
set "MPLCONFIGDIR=%ROOT%.matplotlib"

if not exist "%PY%" (
    echo Ambiente .venv nao encontrado.
    echo Crie a venv e instale numpy, scipy e matplotlib antes de executar.
    exit /b 1
)

if not exist "%MPLCONFIGDIR%" mkdir "%MPLCONFIGDIR%"

for /d %%D in ("%ROOT%Quest* 1") do "%PY%" "%%~fD\fir_filter.py"
for /d %%D in ("%ROOT%Quest* 2") do "%PY%" "%%~fD\iir_butterworth.py"
for /d %%D in ("%ROOT%Quest* 3") do "%PY%" "%%~fD\notch_filter.py"
