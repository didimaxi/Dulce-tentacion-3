@echo off
rem ==========================================================
rem  Dulce Tentacion - Suite E2E de la Etapa 4 (ejecucion 1 automatizada)
rem  Doble clic: ejecuta RUN01-RUN10 y RUN21 con Chrome o Edge reales.
rem  Desde cmd tambien acepta RUN sueltas:  ejecutar-suite-e2e.bat RUN05
rem  Antes: cerrar cualquier ventana de run_all (escribir "salir" en ella).
rem  Exige el protocolo en version 1.0 (revision cruzada hecha).
rem ==========================================================
chcp 65001 >nul
setlocal
cd /d "%~dp0backend"
set PYTHONUTF8=1
if not exist ".venv\Scripts\python.exe" (
  echo Primero ejecuta backend\iniciar-windows.bat una vez para crear el entorno.
  pause
  exit /b 1
)
echo IMPORTANTE: si hay una ventana de run_all abierta, escribe "salir" en ella antes de continuar.
echo.
echo [1/2] Instalando la herramienta de pruebas Playwright (solo la primera vez)...
".venv\Scripts\python.exe" -m pip install -q -r ..\pruebas-e2e\requirements-e2e.txt || (
  echo No se pudo instalar Playwright. Revisa tu conexion a internet.
  pause
  exit /b 1
)
echo.
if exist "..\pruebas-e2e\ejecutor.txt" (
  set /p E2E_EJECUTOR=<"..\pruebas-e2e\ejecutor.txt"
) else (
  set /p E2E_EJECUTOR=Tu nombre ^(queda en cada ficha como quien lanzo la suite^): 
)
echo Ejecutor: %E2E_EJECUTOR%
echo.
echo [2/2] Ejecutando. Dura alrededor de una hora (RUN03 espera 16 minutos a proposito).
echo       No cierres esta ventana ni uses el puerto 8000 mientras corre.
echo.
".venv\Scripts\python.exe" ..\pruebas-e2e\e2e.py %*
echo.
echo Terminado. Fichas y evidencias en docs\e3\evidencias; indicadores en docs\e3\06-resultados-calculo.md
pause
