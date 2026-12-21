@echo off
cd /d "%~dp0"
echo apagado a mano %date% %time%> PARAR.txt
echo Robot APAGADO: no abre mas operaciones. Las abiertas terminan solas en Exnova.
echo Para volver a encenderlo: reanudar_robot.bat
pause
