@echo off
rem Crea un acceso directo en Inicio de Windows para que el robot arranque solo al prender la PC.
cd /d "%~dp0"
powershell -NoProfile -Command "$s=(New-Object -ComObject WScript.Shell).CreateShortcut([Environment]::GetFolderPath('Startup')+'\Robot Prueba real.lnk');$s.TargetPath='%~dp0iniciar_robot.bat';$s.WorkingDirectory='%~dp0';$s.Save()"
echo Listo: el robot arrancara solo cada vez que inicies sesion en Windows.
echo Para quitarlo: borra "Robot Prueba real" de la carpeta shell:startup
pause
