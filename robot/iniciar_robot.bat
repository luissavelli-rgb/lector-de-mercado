@echo off
chcp 65001 >nul
title Robot Prueba real - NO CERRAR esta ventana
cd /d "%~dp0"
set PYTHONIOENCODING=utf-8
if exist PARAR.txt (
  echo El robot esta APAGADO ^(PARAR.txt^). Usa reanudar_robot.bat para encenderlo.
  pause
  exit /b
)
:otra
if exist "..\.venv-robot\Scripts\python.exe" ("..\.venv-robot\Scripts\python.exe" robot.py) else (py robot.py)
if %errorlevel%==9 goto fin
echo El robot se detuvo ^(codigo %errorlevel%^). Lo vuelvo a arrancar en 20 segundos... ^(cierra esta ventana para no seguir^)
timeout /t 20 /nobreak >nul
goto otra
:fin
pause
