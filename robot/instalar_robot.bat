@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Instalando lo que necesita el robot (en su propio Python, sin tocar el resto de la PC)...
if not exist "..\.venv-robot\Scripts\python.exe" py -m venv "..\.venv-robot"
"..\.venv-robot\Scripts\python.exe" -m pip install --upgrade -r requirements-robot.txt
if not exist config.ini copy config.ejemplo.ini config.ini >nul
echo.
echo Listo. Abre config.ini con el Bloc de notas, pon tu correo y contraseña de Exnova y guarda.
echo Despues abre iniciar_robot.bat
pause
