@echo off
rem ==========================================================
rem  Dulce Tentacion - inicio con doble clic (Windows)
rem  1) crea el entorno virtual .venv la primera vez
rem  2) instala las dependencias de requirements.txt
rem  3) crea .env con secretos aleatorios si no existe
rem  4) levanta los 7 servicios en el estado inicial (--reset --seed)
rem  Para detener: escribir "salir" en esta ventana o cerrarla.
rem ==========================================================
chcp 65001 >nul
cd /d "%~dp0"
set PYTHONUTF8=1

set "PY="
where py >nul 2>nul && set "PY=py -3"
if not defined PY (where python >nul 2>nul && set "PY=python")
if not defined PY (
  echo No se encontro Python. Instala Python 3.11 o superior desde python.org
  echo marcando "Add python.exe to PATH", y vuelve a ejecutar este archivo.
  pause
  exit /b 1
)

if not exist ".venv\Scripts\python.exe" (
  echo [1/4] Creando entorno virtual .venv ...
  %PY% -m venv .venv || (echo No se pudo crear el entorno virtual. & pause & exit /b 1)
)
".venv\Scripts\python.exe" -c "import sys; sys.exit(0 if sys.version_info >= (3,11) else 1)" || (
  echo Se necesita Python 3.11 o superior. Instala una version reciente desde python.org,
  echo borra la carpeta .venv y vuelve a ejecutar este archivo.
  pause
  exit /b 1
)

echo [2/4] Instalando dependencias (la primera vez tarda unos minutos) ...
".venv\Scripts\python.exe" -m pip install -q -r requirements.txt || (echo Fallo la instalacion de dependencias. & pause & exit /b 1)

if not exist ".env" (
  echo [3/4] Creando .env con secretos aleatorios ...
  ".venv\Scripts\python.exe" scripts\gen_env.py
)

echo [4/4] Levantando los servicios. Abre http://localhost:8000
rem Argumentos extra se pasan a run_all.py, p. ej.: iniciar-windows.bat --demorar inventory=6000
".venv\Scripts\python.exe" scripts\run_all.py --reset --seed %*
pause
