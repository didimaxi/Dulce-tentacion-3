@echo off
rem ==========================================================
rem  Publica este repositorio en GitHub (una sola vez).
rem  Antes: crear en github.com un repositorio VACIO y PRIVADO
rem  (sin README, sin .gitignore, sin licencia) y copiar su URL .git
rem  El inicio de sesion lo pide Git Credential Manager en una
rem  ventana propia de GitHub: nadie mas ve tu contrasena.
rem ==========================================================
chcp 65001 >nul
cd /d "%~dp0"
echo Tu nombre y correo quedaran como autor de tus proximos commits.
set /p NOMBRE=Tu nombre (ej. Esteban Yanes): 
set /p CORREO=Tu correo de GitHub: 
set /p URL=URL del repositorio (ej. https://github.com/usuario/dulce-tentacion-e3.git): 
git config user.name "%NOMBRE%"
git config user.email "%CORREO%"
git remote remove origin >nul 2>nul
git remote add origin "%URL%"
git push -u origin main --tags
if errorlevel 1 (
  echo.
  echo El push fallo. Revisa que el repositorio exista, este vacio y que la URL sea correcta.
) else (
  echo.
  echo Listo: repositorio publicado con su historial y la etiqueta e3-linea-base.
)
pause
