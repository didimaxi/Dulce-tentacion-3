@echo off
rem ==========================================================
rem  ENSAYO de la suite E2E en Windows (NO es evidencia formal)
rem  Comprueba Playwright, el navegador y el backend en este PC.
rem  Escribe solo en ensayos-e2e\ (ignorado por git); no toca docs\e3.
rem  Salta la espera de 16 minutos de P06 b).
rem ==========================================================
chcp 65001 >nul
setlocal
cd /d "%~dp0backend"
set PYTHONUTF8=1
set E2E_EJECUTOR=ensayo en Windows
if not exist "..\ensayos-e2e" mkdir "..\ensayos-e2e"
set REG=..\ensayos-e2e\ensayo-windows.log
echo Ensayo iniciado %date% %time% > "%REG%"
echo [1/2] Instalando Playwright (solo la primera vez)...
".venv\Scripts\python.exe" -m pip install -q -r ..\pruebas-e2e\requirements-e2e.txt >> "%REG%" 2>&1
if errorlevel 1 (
  echo PIP_FALLO >> "%REG%"
  echo No se pudo instalar Playwright. Detalle en ensayos-e2e\ensayo-windows.log
  pause
  exit /b 1
)
echo [2/2] Ensayando RUN01-RUN10 y RUN21 (unos 15 minutos). Detalle en ensayos-e2e\ensayo-windows.log
".venv\Scripts\python.exe" -u ..\pruebas-e2e\e2e.py ejecucion1 --ensayo --omitir-espera >> "%REG%" 2>&1
echo ENSAYO_TERMINADO codigo %errorlevel% >> "%REG%"
echo Terminado.
