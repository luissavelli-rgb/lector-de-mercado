@echo off
chcp 65001 >nul
cd /d "%~dp0"
echo Instalando lo que necesita el robot...
py -m pip install --upgrade -r requirements-robot.txt
if not exist config.ini copy config.ejemplo.ini config.ini >nul
echo.
echo Listo. Ahora abre config.ini con el Bloc de notas, pon tu correo y contraseña de Exnova y guarda.
echo Despues abre iniciar_robot.bat
pause
