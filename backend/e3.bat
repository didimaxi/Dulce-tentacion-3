@echo off
rem ==========================================================
rem  e3.bat - atajo para las ejecuciones de la Etapa 4 (Windows)
rem  Verificacion y datos (e3_verificar.py):
rem    e3 producto 1 9 17        e3 pedido DT-XXXXXXXX
rem    e3 preparar-stock 17 20 --no-disponible
rem    e3 preparar-bloque C      (tambien D o E)
rem  Registro de la ejecucion (e3_run.py):
rem    e3 nuevo RUN05            e3 rid 3f2a9c1b7d4e
rem    e3 siguiente-e            e3 revisar RUN05      e3 cerrar RUN05
rem  Indicadores y matriz de trazabilidad (e3_indicadores.py):  e3 indicadores
rem  Para guardar una salida como evidencia, redirigirla a un archivo:
rem    e3 pedido DT-XXXXXXXX > ..\docs\e3\evidencias\RUN05\E031-P11-VAPI-pedido.txt
rem  Nunca muestra claves ni cookies. Requiere run_all.py en marcha (otra ventana).
rem ==========================================================
setlocal
chcp 65001 >nul
set PYTHONUTF8=1
set "B=%~dp0"
if not exist "%B%.venv\Scripts\python.exe" (
  echo Primero ejecuta iniciar-windows.bat para crear el entorno.
  exit /b 1
)
set "S=e3_verificar.py"
for %%c in (nuevo rid siguiente-e revisar cerrar) do if /i "%~1"=="%%c" set "S=e3_run.py"
if /i "%~1"=="indicadores" set "S=e3_indicadores.py"
"%B%.venv\Scripts\python.exe" "%B%scripts\%S%" %*
endlocal & exit /b %ERRORLEVEL%
